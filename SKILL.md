---
name: jacksons-toonfacts
description: Make a vertical animated cartoon "unbelievable fact" short. Offers 10 ideas, writes the script, then turns the user's voiceover into a finished 1080x1920 MP4 with music and SFX at half the voice level. Flat 2D bean-head toon characters in a colourful inked 3D world. Use for any cartoon short, animated history/fact short, or "ToonFacts"-style request.
---

# Jackson's ToonFacts — idea → script → voiceover → finished MP4

The look: flat 2D bean-head cartoon characters (canvas-drawn "cards" with plum ink outlines) inside a colourful cel-shaded 3D world with black ink outlines, painted textures, depth-of-field and gliding cameras. Output is 1080x1920, 30 fps, exactly as long as the voiceover. The user's voice is never retimed. Music bed and SFX are synthesized and sit at **50% of the voice level**. Proven on the worked example "The Soldier Who Never Left" (19.7 s, 8 shots).

**This whole kit is self-contained and offline.** Everything the render needs ships inside this folder: the engine (`kit/engine/`), the tools (`kit/tools/`), the worked example (`kit/example/`), the vendored three.js r160 and the `toon.ts` character library (`kit/vendor/`), and **the reference videos (`reference/`)**. Nothing is downloaded. (The engine and `toon.ts` are from github.com/mromidev/claude-animated-shorts, MIT — keep that notice; the workflow and this skill are the user's own.)

## Rules
- **Analyze the reference videos first (mandatory).** Before planning or building any scene, open and study every clip in `reference/` (Ref-1…Ref-6). They define the target: the bean-head character art, the inked 3D world, lighting / time-of-day shifts, expressive acting, multi-angle cameras, and pacing. Match that quality and style. **Never copy a reference shot-for-shot** — learn the look and make an original take. If the model cannot read videos that are inside the zip, ask the user to also upload 2–3 of the `reference/` clips as separate files, then proceed.
- Stories, characters and shots are always original. Never recreate another creator's video shot for shot.
- No real, named living people as characters, and no brand mascots or logos.
- No captions unless the user asks. Diegetic text (a carved message, a sign) is fine, and must read correctly (not mirrored).
- Never edit or re-time the voice. The picture is timed to it; every visual reaction lands 0–3 frames before its word.
- **Audio levels:** music bed sits at 50% of the voice level (−6 dB, gated RMS). SFX sit at 50% or slightly less, peaks capped so no hit pokes over the narration. Always mix with `mix.py`, never by hand. One linear gain plus a peak limiter on the whole mix — no ducking or compression that changes the ratio.
- **Every scene is multi-shot and alive.** A visual change every 2–4 seconds, never a static hold past ~4 frames. Vary shot sizes and angles (drone/crane wide, low-angle close-up, two-shot, insert, reaction, environment move). Dynamically shift environment, lighting, time of day, and color per beat — never wash the whole video one monotone colour.
- **The script must hit.** Powerful 0–3s hook stated as plain fact, escalating beats, a memorable twist on the final line. (See Stage 3.)
- Keep the user informed with a task list. Send a stills contact sheet before the long render.

## Stage 1: Intake (always first)
If an audio file is already attached, skip to Stage 4. If a script was also given, use it for timing.
Otherwise ask one question: **"Where are you starting from?"**
- **Voiceover ready**: ask them to upload it, plus the script text if they have it (the script makes timing exact). Go to Stage 4 when it arrives.
- **I have a script, need the voiceover**: tighten it per Stage 3, give it back with recording tips, ask for the upload, then Stage 4.
- **Need ideas and a script**: go to Stage 2.
Also ask the target length if unstated. Default 20–30 s; 45–60 s allowed.

## Stage 2: 10 video ideas
Give exactly 10 ideas in one reply, numbered, and ask the user to reply with a number, type their own idea, or say "more". The user is never limited to the 10 — their own idea always wins. Each idea gets:
- **Title** (5–8 words, curiosity-driven, e.g. "The Soldier Who Never Left").
- **Hook line**: the first spoken sentence, a paradox stated as fact ("A man sold the Eiffel Tower. Twice.").
- **The twist** in one line (the ironic payoff that ends the video).
- **Why it animates well**: the 2–3 big visual moments (a collapse, a reveal, a chase).
- **True or legend**: say plainly whether it is documented history, a disputed account, or folklore.

Highlight your **Top 2 picks** for viral potential and say why.

What makes an idea perfect for this format:
- One surprising story with a physical cause-and-effect you can show.
- A clear everyman character, escalating stakes, and a twist in the last line.
- A setting buildable from simple 3D shapes + cartoon cards (towns, bridges, ships, castles, deserts, labs, palaces).
- Mix the 10 across eras/themes: ancient, medieval, 1800s, modern, science, animals, inventions, disasters, weird laws, lucky accidents.
- For anything presented as true, verify the key facts with a web search before offering it. Don't present a viral legend as fact; if the user wants it anyway, frame it as "legend says".
- No real living people as the butt of a joke, nothing graphic, nothing political.

## Stage 3: Script (after they pick)
Write narration only (no stage directions in the spoken text), ~3.7 words/s: 20 s ≈ 75 words, 30 s ≈ 110, 60 s ≈ 220. Write **two versions** and recommend one:
- **Version 1 — Natural storytelling**: simple, conversational, straight at the most intriguing fact, lands cleanly on the twist.
- **Version 2 — High-retention hook**: punchier 0–3s curiosity hook, faster re-hook beats, sharp punchline.

Formula for both:
1. **Hook** (sentence 1, no setup): the absurd fact.
2. **Setting** in 1–2 lines: when, where, who, a concrete detail.
3. **Escalation**, 2–4 beats, each bigger. Others doubt or mock. One exaggeration joke.
4. **Mystery / pivot**: "But when…" / "You see," introduces the real mechanism, often an everyday analogy.
5. **Twist / payoff**: short, ironic, the last words of the video.
Plain spoken English, contractions, 8–15 word sentences, numbers as words. Never describe what the viewer already sees.

Then reply with: the two scripts in copyable blocks with word counts + estimated length; your recommendation and why; a one-paragraph visual plan; and recording tips (one steady warm narrator; ElevenLabs deep narrator voice, speed ~1.05–1.1, stability ~45–55%; export without music; natural pauses at sentence ends). Ask: **"Upload the voiceover when it's ready and I'll make the full video."** Keep the final script text — it drives Stage 4 timing.

## Stage 4: Build the video (after the voiceover is uploaded)
Do everything from here without stopping. Ask only if timing cannot be resolved.

### 4.0 Get the kit (offline — everything is already here)
The kit ships inside this skill folder. Find it with `find / -path "*jacksons-toonfacts*/kit/tools/setup.sh" 2>/dev/null` and treat `kit/` as read-only. Then run a single pre-flight check + setup:
`command -v ffmpeg chromium chromedriver node; python3 -c "import selenium, numpy, PIL"`
`bash <kit>/tools/setup.sh ~/shorts/<slug>`
It copies the engine + tools (`render.py`, `render.mjs`, `mix.py`, `finish.sh`, `timing.py`, `sheet.py`) into the project, installs the **vendored** three.js from `kit/vendor/three.module.js`, copies the pre-stripped `kit/vendor/toonbase.js` (no Node 22.6+ or `tsc` needed), and optionally links Playwright if installed. **No network needed** — the vendored files are bundled, so the npm/git fallbacks never run.
- Requirements: Python 3 with `numpy` + `Pillow`, `ffmpeg`, and either **Selenium + Chromium + chromedriver** (used by `render.py` — preferred for parallel rendering and `about:blank` Blob-module loading that bypasses `localhost` proxy blocks) or **Node + Playwright** (`render.mjs`).
- Chromium flags (handled automatically by `render.py` and `render.mjs`): `--no-proxy-server --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist` → CPU WebGL at ~3–10 s per frame (4× faster with `--workers 4` in `render.py`).

### 4.1 Timing
Run `python3 timing.py voice.mp3 script.txt --out work`. With whisper/faster-whisper it uses word timestamps; otherwise it aligns script phrases to silence-detected segments. No ASR and no script → ask for the script (unless you can transcribe/align directly from the audio). Check `work/phrases.json`: pauses at sentence ends; total frames = round(duration × 30).

### 4.2 Shot plan (`work/PLAN.md` before code)
One row per shot: frames, words, setting, light, camera move, characters/poses/expressions, effects + SFX cue. Frame 0 is the hook image. Usually one shot per phrase (merge tiny phrases). Illustrate every sentence literally — props carry the jokes. **Vary shot sizes**: hook MCU → wide reveal → two-shot → insert close-up on the key object → reaction close-up → environment move for the payoff. Use light for beats (day normal, golden for decline/drama, night-blue for explanation); a time jump gets a 6-frame white flash. The twist line gets a sting (music stops, low hit, push-in with roll); the last shot's physical payoff lands on the final word.

### 4.3 World (`web/main.js`)
Keep the engine sections (toon materials, ink contract, `add`/`tbox`, sky, lights, cards, render targets/post, `applyLight`, `drawActors`, `swapForNd`, `renderFrame`). Replace the example world between `// ---------- world ----------` and `// ---------- cards ----------`, plus the story parts of `worldState()`. Build from primitives with painted canvas textures (`paint.js`), `tbox` for constant texel density + 2-step toon gradient, fog = horizon colour. Background: hills (half-buried spheres), mountains (cones + snow caps), cypress/pine, distant houses, painted cloud billboards. Set pieces (collapses, falls, doors) are pivoted groups driven by 0..1 progress from `worldAt(f)`, eased and staggered. Curved diegetic text uses planar UVs — check it isn't mirrored.

### 4.4 Cast (`web/roman.js` → `web/toon.js`)
`romanFront(p, outfitKey, opts)` draws on a 600x1000 design canvas, soles at y=975; the card is 2.25 m tall (1 unit = 0.00225 m). Add outfits to `OUTFITS` and new headgear/props in the same style. Arm poses: hang, spear, point, up, wave, hip, belly, temple(+swirl), lift, reach(+lift), cheek, shield, cross, thumb. Expressions: the toon.ts FACE set plus snore, stubborn, squint. **Rebuild after edits: `cat web/toonbase.js web/roman.js > web/toon.js`.** Because `toon.js` is concatenated from `toonbase.js` + `roman.js`, avoid reusing top-level names from `toonbase.js` (`mul`, `shade`, `mix`, `SKIN`, `INK`, `fx*`) in `roman.js`. Render a character test sheet before using new designs. Billboards turn on yaw only, get a contact blob + alpha-tested shadow, never inked by the world pass. Build card keys from `q()`-rounded values. A detached part (lifted helmet) is its own card aligned with `headCenter(seed)`.

### 4.5 Motion: smooth and alive (`web/motion.js`)
- **Cameras**: `camFromKeys(keys, f, {kicks})`; smootherstep glides (18–45 f), `easeOut` for reveals/whips, `path` via-points (Catmull-Rom) for curves. Every hold creeps; nothing static 4+ frames. 3–5° rolls on drama, 7-frame flip-shakes on impacts.
- **Continuity**: prefer continuous moves (pull back from close-up into wide, rack focus, crane through the deck, push into an object). Hard cut only on place/time jumps, with a flash.
- **Characters never freeze**: `idle(f, seed)` on every card, `blinkAt` blinks, head bobs on stressed words.
- **Actions**: anticipation → `back` overshoot → `spring` settle. Stamp = 2-frame dip + dust puff + kick. Laughs = alternating tilt + bob.
- **Secondary motion**: banner cloth, leaves/dust/drips/Zzz cards, flowing water. Something always moves.
- **Walks**: `walk()` gives distance + step phase; feet planted, bob 3–7%.
- **Lens**: DOF on close-ups/mediums (cInf 8–14 px), focus on eyes; wides sharp; racks ~14 f.

### 4.6 Look check (before the full render)
Render stills at each shot's middle plus transitions/key actions: `python3 render.py stills/a "5,40,..." --workers 4` (or `node render.mjs stills/a "5,40,..."` if using Playwright), then `python3 sheet.py stills/a stills/sheet_a.jpg`. Look at the sheet and fix: narrow-vertical-frame staging (horizontal half-width = d·tan(hfov/2), hfov = 2·atan(tan(vfov/2)·0.5625); at 4 m, fov 40 → ±0.8 m, so stage in depth); railings/posts across faces; camera through houses/roofs/bushes; foreground props under ~2 m; hero hidden behind a pillar; mirrored text; wrong detached-part offset; extrude groups (0 = caps, 1 = sides+top); missing ink (radius ~2.5 px at 1080; sky = far depth, not a card). Send the sheet to the user with a one-line shot summary, then start the full render.

### 4.7 Sound (`audio.py` → stems → `mix.py`)
Rewrite the cue table for the story; the synths stay. `audio.py` writes only stems (`music.wav`, `sfx.wav`). Music: a short march-like loop (kick/snare, plucked bass, brass pad) that stops at the twist, then a low drone. SFX on events (frames/30): whooshes on big moves, thunk on stamps, rumble+crash on collapses, scrape on metal, ting on reveals, sting on the twist, creaks, snap, splash, snore, leaves, water. Mix: `python3 mix.py voice.mp3 music.wav sfx.wav` — music to exactly 50% of the voice's gated RMS (−6 dB), SFX 50% with peaks capped at 0.7× the voice peak. Confirm it prints music −6.0 dB vs voice. Lock picture timing before sound; any timing change means re-running audio.py + mix.py.

### 4.8 Render + finish
`python3 render.py frames "0-<N-1>" --workers 4` (or `node render.mjs frames "0-<N-1>"`) with Bash `run_in_background`, watched by a Monitor loop that reports progress and catches errors/exit. `RESUME=1` (or `--resume`) continues after an interruption. Then `bash finish.sh "Title"` — one linear gain to ~−14 LUFS + a −1 dBFS limiter, H.264 CRF 17 + AAC, freeze/black + loudness QA, writes `out/qa_sheet.jpg`. Look at the sheet; frozen spans ≥0.4 s or black frames need a fix. Deliver the MP4 with a few lines on what each shot shows. Then ask **once** whether they want to make another video — if yes, give 10 fresh ideas (the kit is already loaded; only a new voiceover is needed) and loop back to Stage 2; if no, close out cleanly. Never force another; it's the user's call. Also offer small tweaks on the current video.

## Phases 5–6 (after the MP4): metadata + thumbnail
Everything in English only — do not offer other languages or dubbing.
- **YouTube pack**: a high-CTR English title (+ 1 alternate) and a description with viral hashtags (#shorts #animatedshorts …).
- **Thumbnail**: a 9:16 HD image matching the exact look — flat 2D bean-head toon characters (oval heads, no noses, simple eyes, thin stick arms, thick dark outlines) in the inked cel-shaded 3D world, bright high-contrast natural colours (never monotone), optional bold 2–3 word hook text top-center. Never Disney/Pixar or detailed Western-comic style.

## Engine gotchas (kept in the kit)
- `#include <fog_vertex>` / `<fog_fragment>` on their own lines. Final pass writes `linearToOutputTexel(...)` (RTs are linear HalfFloat). Normal+depth pass swaps materials per mesh (world → normal/depth, cards → alpha-tested mask rgb 0 a=depth, blobs/clouds/sky hidden, water → flat normal; fog + shadows off). Ink on the near side of depth jumps only; creases from the normal dot; card neighbours skipped; ink fades ~140–520 m. DOF: 48 taps with per-sample CoC test. Sun from az/el per light preset; shadow camera centred on each shot's action.

## Architecture (reference for editing the kit)
`web/index.html` loads `main.js` (ES module) over a local HTTP server (or `render.py` injects all `web/*.js` as Blob ES modules on `about:blank`). `main.js`: renderer, toon materials, world, cards (1200x2000 CanvasTexture planes, origin at soles), passes colour → normal/depth → ink+grade → DOF to screen; exposes `window.renderFrame(f)` + `window.ready`. `story.js` exports SHOTS, `shotAt`, `camAt`, `dofAt`, LIGHTS/`lightFor`, `worldAt`, `actorsAt(f,T)`, `fxAt(f,T)` — all pure functions of the frame. `render.py`: parallel Selenium Chromium + Blob-module → jpeg (`render.mjs`: Playwright alternative). `mix.py`: gated-RMS level lock. `finish.sh`: loudness gain, limiter, encode, QA. Characters: the Pen API from `kit/vendor/toon.ts` (pre-stripped in `kit/vendor/toonbase.js`), extended by the cast file.
