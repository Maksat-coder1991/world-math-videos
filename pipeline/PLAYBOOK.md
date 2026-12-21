# World Math Discover — daily video playbook

Channel: YouTube "world-math-discover" (English, adult audience, NO children in footage, no cartoons).
Owner writes in Kazakh: every message to the owner is in Kazakh. On-screen text and voice are English.
Goal: grow views/subscribers toward YouTube Partner Program — quality and variety over volume.

## Hard rules
- Free tools only. Never use vidIQ or any paid generator/credits.
- Footage: Pexels videos only (free licence), downloaded through the built-in browser. No YouTube clips, no copyrighted music, no photos of real public figures, no children.
- Music: synthesised in code by engine.py (original). Voice: Kokoro (free, local).
- Facts: verify every number/claim with a web search before scripting. If unsure, cut it.
- Every video must look and sound different (change voice, music style, colours, structure, hook). YouTube rejects "mass-produced/repetitive" channels.
- Only one PRIVATE upload per day via Windsor (see Daily output). Never publish, schedule or change other videos.

## Daily output (one folder per day)
GitHub push works (repo Maksat-coder1991/world-math-videos). Windsor free plan = 1 YouTube upload per day: upload the best video as PRIVATE from its raw.githubusercontent.com URL; the rest go to Downloads for manual upload.
`C:\Users\pc\Downloads\World Math Videos\<YYYY-MM-DD>\`
- 3 Shorts: 9:16, 30–55 s, file names `Short 1 - <Title>.mp4` …
- 3 long videos: 16:9, 3–6 min, `Video 1 - <Title>.mp4` … + a 1280x720 thumbnail JPG for each (`Video 1 - thumbnail.jpg`)
- `UPLOAD GUIDE.txt`: for each file — title (≤70 chars, curiosity hook), description (3–5 lines + 3 hashtags), tags, suggested publish time (spread Shorts ~3 h apart; long videos at 18:00 Moscow).
Then append the day's topics to `world-math-pipeline\topics_done.md`.

## Setup in a fresh session (≈3 min)
1. get_device_info; stage everything in `C:\Users\pc\Downloads\world-math-pipeline\` (and fonts/, examples/) with device_stage_files; copy to `/home/claude/wm/`.
2. `pip install --break-system-packages kokoro-onnx soundfile cairocffi pyworld scipy pillow numpy`
3. `mkdir -p /home/claude/kokoro && cd /home/claude/kokoro && curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx && curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin`
4. Existing clip library: `C:\Users\pc\Downloads\mx_*.mp4` (stage the ones you need into /home/claude/wm/clips/). New clips: open https://www.pexels.com in the built-in browser, paste pexels_helpers.js via javascript_tool, search (orientation 'portrait' for Shorts, 'landscape' for long), download as `mx_<name>`, wait 30–90 s, then stage. Check each clip with a contact sheet of frames before using it (no children, no logos, fits the line).

## Making a video (see examples/)
- Script → `scripts_<day>.py` with `S = {name: dict(voice, lines=[(key, text, speed)])}` → `python3 voice.py scripts_<day>.py <dir>`.
- Visuals → a module like `examples/shorts_day1.py`: `shots` per line key (`('clipname', start_s, share[, crop_x])` or a solid colour `'#101828'`), an `overlay(c, B, lt, T, S)` function drawing kinetic text/charts with cairo, a music style (`pluck` | `pad` | `lofi`).
- Long videos: `ASPECT=16:9 python3 ...` (engine switches to 1920x1080; lay out overlays for landscape). Structure: hook (≤10 s) → promise → 3–5 chapters with on-screen chapter titles → recap → CTA "subscribe for a new math idea every day".
- Run `prep`, then render stills and LOOK at them (Read the jpg) and fix overlaps, then render. Check duration with ffprobe.
- Thumbnail (long): bold 3–5 word text + one striking frame, high contrast, PIL.
- Deliver: write files to /mnt/user-data/outputs/, then device_commit_files into the day folder.

## Topic bank (pick unused ones; mix money / mind-blowing / history / everyday life)
Shorts: birthday paradox; 0.999… = 1; why you can't divide by zero; multiply by 11 trick; Monty Hall in 40 s; 1 in a million odds feel; how many times to fold paper to reach the Moon; percentages trick (8% of 25 = 25% of 8); Benford's law; magic square; why a dozen is 12; Fermi estimate; casino house edge; tipping in your head; 7-day week math; how big is a billion (seconds); pi day facts; golden ratio myths; Pascal's triangle patterns; Kaprekar 6174.
Long: history of zero; how GPS uses math; compound interest vs debt (with real calculations); how credit scores/loan interest work (educational, no advice); prime numbers and online security; Fibonacci in nature — truth vs myth; lottery odds explained; the math of sports betting losses; how computers store numbers; famous unsolved problems explained simply; statistics lies in news; exponential growth (pandemics, chessboard rice); the math behind music; maps & projections; probability in everyday decisions.

## Report to the owner (Kazakh, via SendUserMessage at the end)
List the 6 files with titles, where they are saved, and remind: upload from YouTube Studio, Shorts ~3 h apart.
