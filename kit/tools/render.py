#!/usr/bin/env python3
"""Parallel headless Chromium WebGL renderer using about:blank + Blob ES modules.

Usage:
  python3 render.py <outdir> <frames: "a-b" or "1,2,3"> [step] [quality] [--workers N] [--resume]

Environment variables (compatible with render.mjs):
  WEB=web          Web root directory (default: ./web)
  RESUME=1         Skip already-rendered frames
  HASH=#nd         Optional hash (#nd or #e) to enable debug modes
  WORKERS=4        Number of parallel Chromium workers
  CHROME_BIN       Override Chromium binary path
  CHROMEDRIVER_BIN Override chromedriver binary path
"""
import argparse
import base64
import concurrent.futures
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

IMPORT_RE = re.compile(r"""((?:from|import)\s*\(?\s*)(['"])(\./[^'"]+)\2""")


def parse_frames(spec: str, step: int) -> list[int]:
    frames: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = map(int, part.split("-", 1))
            frames.extend(range(a, b + 1, step))
        else:
            frames.append(int(part))
    return frames


def find_binary(env_key: str, candidates: list[str]) -> str | None:
    if os.environ.get(env_key):
        return os.environ[env_key]
    for name in candidates:
        found = shutil.which(name)
        if found:
            return found
    return None


def collect_modules(web_root: Path) -> dict[str, str]:
    """Read all .js files under web_root keyed by './relpath'."""
    modules: dict[str, str] = {}
    for p in sorted(web_root.rglob("*.js")):
        rel = "./" + p.relative_to(web_root).as_posix()
        modules[rel] = p.read_text(encoding="utf-8")
    return modules


def topo_order(modules: dict[str, str]) -> list[str]:
    """Order modules so dependencies are turned into Blob URLs before dependents."""
    deps: dict[str, list[str]] = {}
    for name, src in modules.items():
        # Skip scanning huge vendor bundles like three.module.js
        if "three.module.js" in name:
            deps[name] = []
            continue
        found = []
        for m in IMPORT_RE.finditer(src):
            target = m.group(3)
            if target in modules:
                found.append(target)
        deps[name] = found

    ordered: list[str] = []
    seen: set[str] = set()

    def visit(n: str) -> None:
        if n in seen:
            return
        seen.add(n)
        for d in deps.get(n, []):
            visit(d)
        ordered.append(n)

    for k in modules:
        visit(k)
    return ordered


def make_driver(chrome_bin: str | None, driver_bin: str | None) -> webdriver.Chrome:
    opts = Options()
    if chrome_bin:
        opts.binary_location = chrome_bin
    for arg in [
        "--headless=new",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--no-proxy-server",
        "--use-angle=swiftshader",
        "--enable-unsafe-swiftshader",
        "--ignore-gpu-blocklist",
        "--force-device-scale-factor=1",
        "--window-size=1080,1920",
    ]:
        opts.add_argument(arg)
    opts.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    service = Service(executable_path=driver_bin) if driver_bin else Service()
    driver = webdriver.Chrome(service=service, options=opts)
    driver.set_window_size(1080, 1920)
    return driver


def init_blob_page(driver: webdriver.Chrome, modules: dict[str, str], order: list[str], hash_str: str) -> None:
    """Load about:blank, inject canvas + Blob ES modules, and wait for window.ready."""
    driver.get("about:blank")
    if hash_str:
        driver.execute_script("window.location.hash = arguments[0];", hash_str)

    driver.execute_script(
        """
        document.documentElement.style.margin = '0';
        document.body.style.margin = '0';
        document.body.style.background = '#000';
        const c = document.createElement('canvas');
        c.id = 'c';
        c.width = 1080;
        c.height = 1920;
        c.style.display = 'block';
        document.body.appendChild(c);
        window.addEventListener('error', (e) => {
          window.err = String(e.message || e);
          console.error('ERR ' + window.err);
        });
        window.__blobs = {};
        """
    )

    # Create Blob URLs in topological order, rewriting relative './...' imports
    for name in order:
        src = modules[name]
        driver.execute_script(
            """
            const name = arguments[0];
            let src = arguments[1];
            const blobs = window.__blobs;
            if (!name.includes('three.module.js')) {
              src = src.replace(/((?:from|import)\\s*\\(?\\s*)(['"])(\\.\\/[^'"]+)\\2/g,
                (m, pre, q, rel) => blobs[rel] ? (pre + q + blobs[rel] + q) : m);
            }
            const blob = new Blob([src], { type: 'text/javascript' });
            blobs[name] = URL.createObjectURL(blob);
            """,
            name,
            src,
        )

    driver.execute_script(
        """
        const s = document.createElement('script');
        s.type = 'module';
        s.src = window.__blobs['./main.js'];
        s.onerror = (e) => { window.err = 'Failed to load main.js module'; };
        document.body.appendChild(s);
        """
    )

    deadline = time.time() + 180.0
    while time.time() < deadline:
        state = driver.execute_script("return { ready: !!window.ready, err: window.err || null };")
        if state["err"]:
            logs = driver.get_log("browser")
            raise RuntimeError(f"Page error: {state['err']}\nBrowser logs: {json.dumps(logs, indent=2)}")
        if state["ready"]:
            return
        time.sleep(0.1)
    logs = driver.get_log("browser")
    raise TimeoutError(f"Timed out waiting for window.ready. Logs: {json.dumps(logs, indent=2)}")


def render_chunk(
    worker_id: int,
    chunk: list[int],
    outdir: Path,
    qual: float,
    modules: dict[str, str],
    order: list[str],
    hash_str: str,
    chrome_bin: str | None,
    driver_bin: str | None,
) -> int:
    if not chunk:
        return 0
    driver = make_driver(chrome_bin, driver_bin)
    rendered = 0
    try:
        init_blob_page(driver, modules, order, hash_str)
        for f in chunk:
            out_path = outdir / f"f{f:04d}.jpg"
            data_url = driver.execute_script(
                """
                const f = arguments[0], q = arguments[1];
                if (window.location.hash === '#nd') window.DEBUG_ND = 1;
                if (window.location.hash === '#e') window.DEBUG_E = 1;
                window.renderFrame(f);
                return document.getElementById('c').toDataURL('image/jpeg', q);
                """,
                f,
                qual,
            )
            out_path.write_bytes(base64.b64decode(data_url.split(",", 1)[1]))
            rendered += 1
    finally:
        driver.quit()
    return rendered


def main() -> None:
    ap = argparse.ArgumentParser(description="Parallel headless Chromium frame renderer (Blob ES modules)")
    ap.add_argument("outdir", help="Output directory for frames")
    ap.add_argument("spec", help="Frame spec: 'a-b' or '1,2,3'")
    ap.add_argument("step", nargs="?", type=int, default=1, help="Frame step (default: 1)")
    ap.add_argument("quality", nargs="?", type=float, default=0.96, help="JPEG quality 0..1 (default: 0.96)")
    ap.add_argument("--workers", type=int, default=int(os.environ.get("WORKERS", "4")), help="Parallel workers (default: 4)")
    ap.add_argument("--resume", action="store_true", default=bool(os.environ.get("RESUME")), help="Skip existing frames")
    ap.add_argument("--web", default=os.environ.get("WEB", "web"), help="Web root directory (default: web)")
    args = ap.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    frames = parse_frames(args.spec, args.step)
    if args.resume:
        frames = [f for f in frames if not (outdir / f"f{f:04d}.jpg").exists()]
    if not frames:
        print("0 frames to render (all skipped or empty spec)")
        return

    web_root = Path(args.web).resolve()
    modules = collect_modules(web_root)
    if "./main.js" not in modules:
        raise SystemExit(f"Error: {web_root / 'main.js'} not found")
    order = topo_order(modules)

    chrome_bin = find_binary("CHROME_BIN", ["chromium", "chromium-browser", "google-chrome"])
    driver_bin = find_binary("CHROMEDRIVER_BIN", ["chromedriver"])
    hash_str = os.environ.get("HASH", "")

    n_workers = max(1, min(args.workers, len(frames)))
    chunks = [frames[i::n_workers] for i in range(n_workers)]
    t0 = time.time()
    print(f"Rendering {len(frames)} frames across {n_workers} Chromium worker(s)...")

    total_done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=n_workers) as pool:
        futs = [
            pool.submit(render_chunk, i, c, outdir, args.quality, modules, order, hash_str, chrome_bin, driver_bin)
            for i, c in enumerate(chunks)
        ]
        for fut in concurrent.futures.as_completed(futs):
            total_done += fut.result()

    elapsed = time.time() - t0
    print(f"done {total_done} frames in {elapsed:.1f}s ({elapsed / max(1, total_done):.2f} s/frame effective)")


if __name__ == "__main__":
    main()
