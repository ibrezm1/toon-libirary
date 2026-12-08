# Jackson's ToonFacts Kit

Offline, self-contained toolkit for turning a voiceover and script into a vertical (`1080×1920`, `30 fps`) animated cartoon short: 2D bean-head character cards inside an inked, cel-shaded 3D world with synthesized music and SFX.

---

## Repository Artifacts

### Top-Level
| Artifact | Purpose |
| :--- | :--- |
| [SKILL.md](SKILL.md) | End-to-end agent workflow: intake, 10-idea pitch, scriptwriting, timing, shot planning, 3D world/cast building, rendering, audio mixing, QA, and YouTube metadata/thumbnail specs. |
| [kit/README.md](kit/README.md) | Quick-start summary and attribution notes for the `kit/` directory. |
| `reference/Ref-1.mp4` … `Ref-6.mp4` | Target look-and-feel reference clips (character acting, inked 3D worlds, lighting shifts, camera pacing). |

---

### `kit/engine/` — 3D + 2D Card Rendering Engine
Copied into `<project>/web/` by `setup.sh`.

| Artifact | Purpose |
| :--- | :--- |
| [kit/engine/index.html](kit/engine/index.html) | Minimal `1080×1920` `<canvas id="c">` host page that loads `main.js` as an ES module and captures `window.err`. |
| [kit/engine/main.js](kit/engine/main.js) | Three.js WebGL renderer: builds toon materials, 3D world geometry, `1200×2000` character/prop billboard cards, multi-pass pipeline (colour → normal/depth → ink outline + grade → 48-tap DOF), and exposes `window.renderFrame(f)` + `window.ready`. |
| [kit/engine/motion.js](kit/engine/motion.js) | Deterministic animation helpers: easing curves (`smooth`, `easeOut`, `easeIn`, `back`, `anticip`, `spring`), Catmull-Rom 3D camera paths, keyframed camera evaluation (`camFromKeys`), idle motion, blinks, and walks. |
| [kit/engine/paint.js](kit/engine/paint.js) | Deterministic Canvas2D procedural textures (`planks`, `beam`, `rotten`, `stone`, `mossy`, etc.) wrapped as `THREE.CanvasTexture`. |
| [kit/engine/roman.js](kit/engine/roman.js) | Cast-drawing layer built on top of `toonbase.js`: defines `OUTFITS`, `romanFront(...)`, headgear/props (`galea`, `cheeks`, `helmetCard`), and 2D FX cards (`fxZ`, `fxLeaf`, `fxDust`, `fxDrip`, `fxWood`). Concatenated with `toonbase.js` into `web/toon.js`. |

---

### `kit/vendor/` — Offline Vendored Libraries
| Artifact | Purpose |
| :--- | :--- |
| [kit/vendor/three.module.js](kit/vendor/three.module.js) | Vendored Three.js r160 ES module build (no network download needed). |
| [kit/vendor/toon.ts](kit/vendor/toon.ts) | Original TypeScript Pen / bean-head / expression / FX library (from `mromidev/claude-animated-shorts`, MIT). Kept as the source reference. |
| [kit/vendor/toonbase.js](kit/vendor/toonbase.js) | Pre-stripped JavaScript build of `toon.ts` so `setup.sh` works without Node 22.6+ or a TypeScript compiler. |

---

### `kit/tools/` — CLI Pipeline Scripts
Copied into `<project>/` by `setup.sh`.

| Artifact | Purpose |
| :--- | :--- |
| [kit/tools/setup.sh](kit/tools/setup.sh) | Initializes a new short project (`bash kit/tools/setup.sh <dir>`): copies `engine/`, `tools/`, `example/soldier/` starter files, `three.module.js`, and `toonbase.js`, and builds `web/toon.js`. |
| [kit/tools/timing.py](kit/tools/timing.py) | Aligns `voice.mp3` + `script.txt` into `work/words.json` and `work/phrases.json` using `faster-whisper`/`openai-whisper` if available, or `ffmpeg silencedetect` + syllable-weighted DP alignment. |
| [kit/tools/render.py](kit/tools/render.py) | **Primary frame renderer.** Uses parallel headless Chromium workers (Selenium + SwiftShader WebGL) and injects `web/*.js` as `Blob` ES modules on `about:blank` (bypassing `localhost` proxy blocks and `file://` CORS). Supports `--workers N` and `--resume` / `RESUME=1`. |
| [kit/tools/render.mjs](kit/tools/render.mjs) | **Alternative frame renderer** using Node + Playwright over a local HTTP server (`http://localhost`). |
| [kit/tools/sheet.py](kit/tools/sheet.py) | Stitches rendered `stills/*/f*.jpg` frames into a grid contact sheet (`sheet.jpg`) for visual look-checking before the full render. |
| [kit/tools/mix.py](kit/tools/mix.py) | Gated-RMS audio stem mixer: scales `music.wav` to 50% of the voice's gated RMS (`-6.0 dB`), scales `sfx.wav` to 50% gated RMS with peaks capped at `0.7×` voice peak, applies a soft limiter, and writes `mix_raw.wav`. |
| [kit/tools/finish.sh](kit/tools/finish.sh) | Final encode & QA: applies `loudnorm` (`-14 LUFS`, `-1.5 TP`) to `mix_raw.wav` → `mix.wav`, encodes `frames/f%04d.jpg` + `mix.wav` to H.264 CRF 17 + AAC MP4 in `out/`, runs `freezedetect`/`blackdetect`/`ebur128`, and writes `out/qa_sheet.jpg`. |

---

### `kit/example/soldier/` — Worked Example ("The Soldier Who Never Left")
| Artifact | Purpose |
| :--- | :--- |
| [kit/example/soldier/story.js](kit/example/soldier/story.js) | Reference 8-shot (`592` frames, `19.72 s`) choreography exporting `SHOTS`, `shotAt`, `camAt`, `dofAt`, `LIGHTS`/`lightFor`, `worldAt`, `actorsAt`, and `fxAt`. Copied as the starting template for new projects. |
| [kit/example/soldier/audio.py](kit/example/soldier/audio.py) | Reference Python synthesizer that generates `music.wav` and `sfx.wav` stems from frame-timed cues. Copied as the starting template for new projects. |
| [kit/example/soldier/stills.jpg](kit/example/soldier/stills.jpg) | Reference contact sheet from the worked example. |

---

## Step-by-Step Video Generation Process

### 1. Pre-flight Check & Project Setup
Verify your environment has Python 3 (`numpy`, `Pillow`, `selenium`), `ffmpeg`, and `chromium` + `chromedriver` (or Node + Playwright):
```bash
command -v ffmpeg chromium chromedriver node
python3 -c "import selenium, numpy, PIL"
```
Initialize a new short project (copies `engine/`, `tools/`, `three.module.js`, pre-stripped `toonbase.js`, and starter templates):
```bash
bash kit/tools/setup.sh ~/shorts/my-short
cd ~/shorts/my-short
```

### 2. Study References & Prepare Script / Voiceover
* Review `reference/Ref-1.mp4` … `Ref-6.mp4` for target framing, inked 3D style, lighting shifts, and pacing.
* Place your narrator audio (`voice.mp3`) and transcript (`script.txt`) in the project directory. Never re-time or speed-alter the voiceover.

### 3. Align Voiceover Timing
Generate word- and phrase-level timestamps (`work/words.json`, `work/phrases.json`):
```bash
python3 timing.py voice.mp3 script.txt --out work
```
* Uses `faster-whisper` / `openai-whisper` if installed; otherwise falls back to `ffmpeg silencedetect` + syllable-weighted alignment against `script.txt`.
* Total frame count is `round(duration × 30)` at `30 fps`.

### 4. Write the Shot Plan (`work/PLAN.md`)
Map each phrase in `work/phrases.json` to a shot row: frame range (`a`–`b`), spoken words, setting, lighting preset (`day`, `golden`, `night`, etc.), camera move, character poses/expressions, and SFX cues. Keep a visual change every 2–4 seconds and land reactions 0–3 frames before their trigger word.

### 5. Build Cast, 3D World, and Choreography
1. **Cast (`web/roman.js` → `web/toon.js`)**: Add outfits, headgear, props, and expressions on top of `toonbase.js`. Avoid reusing top-level names from `toonbase.js` (`mul`, `shade`, `mix`, `SKIN`, `INK`, `fx*`). Rebuild `web/toon.js` after every edit:
   ```bash
   cat web/toonbase.js web/roman.js > web/toon.js
   ```
2. **3D World (`web/main.js`)**: Replace the world section between `// ---------- world ----------` and `// ---------- cards ----------` and update `worldState()` using `paint.js` textures and toon/ink materials.
3. **Shot Choreography (`web/story.js`)**: Define `SHOTS`, `TOTAL`, `shotAt`, `camAt`, `dofAt`, `LIGHTS`/`lightFor`, `worldAt`, `actorsAt(f, T)`, and `fxAt(f, T)` using `motion.js` helpers.

### 6. Stills Look-Check & Staging QA
Render representative frames across every shot and stitch a contact sheet before committing to a full render:
```bash
python3 render.py stills/a "5,40,120,240" --workers 4
python3 sheet.py stills/a stills/sheet_a.jpg
```
Inspect `stills/sheet_a.jpg` for:
* Narrow `9:16` vertical framing (stage in depth; pull cameras back if props/characters clip).
* Occluded faces/hero characters behind pillars, roofs, or railings.
* Missing ink outlines, mirrored diegetic text, or missing facial expressions.
* Patch `web/main.js`, `web/story.js`, or `web/roman.js` and re-check stills until clean.

### 7. Synthesize & Mix Audio Stems
1. Update the cue table in `audio.py` to match your shot frames, then generate `music.wav` and `sfx.wav`:
   ```bash
   python3 audio.py
   ```
2. Mix stems with gated-RMS level locking (`music.wav` at **-6.0 dB** / 50% of voice gated RMS; `sfx.wav` at 50% gated RMS with peaks capped at `0.7×` voice peak):
   ```bash
   python3 mix.py voice.mp3 music.wav sfx.wav
   ```
   Confirm the output prints `music -6.0 dB vs voice` and writes `mix_raw.wav`.

### 8. Render All Frames
Run the parallel headless Chromium renderer (uses `about:blank` + `Blob` ES modules with SwiftShader WebGL):
```bash
python3 render.py frames "0-<TOTAL-1>" --workers 4
```
* **Resume after interruption:** add `--resume` (or `RESUME=1`) to skip already-rendered `frames/f*.jpg` files.
* **Animation on twos (optional speedup):** pass step `2` (`python3 render.py frames "0-<TOTAL-1>" 2 0.96 --workers 4`) and duplicate odd frames or adjust `finish.sh` input framerate if you want 2× faster rendering.

### 9. Encode Final MP4 & Run QA
Normalize loudness to `-14 LUFS` (`-1.5 dBTP`), encode `1080×1920` `30 fps` H.264 (`CRF 17`) + AAC, and run automated freeze/black-frame and loudness checks:
```bash
bash finish.sh "My Short Title"
```
Inspect `out/qa_sheet.jpg` and verify:
* No `freeze_start` (≥ 0.4 s) or `black_start` warnings in the QA output.
* Integrated loudness (`I:`) is near `-14.0 LUFS`.
* Final video `out/My-Short-Title.mp4` matches the voiceover duration and `1080×1920` resolution.
