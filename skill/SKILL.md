---
name: reel-kit
description: Turn simple prompts into original motion films with built-in Cinetic Studio and the complete Remotion motion library, or edit footage into vertical reels. Choose a style, typography, camera, effects and sound from the idea. Supports editable source, joined Kurdish Sorani/English text and RTL/LTR footage workflows.
---

# Reel Kit

Choose the workflow from the user's intent:

- **Prompt, animation, launch film, explainer, kinetic typography or a reference such as Cinetic Jump:** read [motion.md](motion.md). Use the bundled Cinetic director and tools to author an original film. No footage is required. Build and review a moving proof, then render and check the export. Routine stage approvals below apply to talking-head editorial work, not to this path.
- **General footage reel:** use `workflows/general/README.md` to assemble clips, choose a look and captions, then add custom graphics or motion scenes as the story needs them.
- **Talking-head editing:** follow the workflow below.

The assistant interprets the prompt and writes the creative plan/source. The local renderer runs that plan; it does not contain its own language model. Cinetic Studio is already part of this repository at `vendor/cinetic/skills/cinetic-studio`.

Start simple prompt-to-video requests with `start_motion_film(prompt)` and
complete its author/proof/sound/render/review handoff. The user should not need
to name effects, fonts or transitions. An English prompt can request Kurdish
output and a Kurdish prompt can request English output. Cinematic jobs have a
built-in camera/depth recipe and a matching-browser production runner.

## Talking-head reel

Uses the scripts in this repository (`cut/`, `subs/`, `graphics/`, `compose/`, `sound/`, `qa/`). Read `README.md` for the commands. This file is about judgement: order of work, what to check, what to avoid.

## Work in stages and get approval between them

1. **Clean cut.** Send a low-res numbered preview (`cut/preview.py`) and the table of kept clips with their source times. Wait for the OK. People answer with clip numbers.
2. **High-quality clean export**, then an **MP3/WAV of the clean cut** for transcription. Transcribe the clean cut, not the raw file, so word times match the video being animated.
3. **Subtitle proof.** Give the numbered `subs.txt`. Apply the user's corrections exactly and add recurring ones to their fixes file so they never have to repeat them.
4. **Plan the graphics.** Run `subs/outline.py` on the transcript and show the user a short table: each line with its seconds, the visual you propose (split-screen steps, bigWord, note, 3D shape, takeover, none) and why. Wait for the OK before building. It saves a full render round.
5. **Animated reel**, then fix rounds on the same file name.
6. **Delivery check** (`qa/check.py`) before handing over; fix every FAIL and say what each WARN is.

Do not run ahead a stage. Do not make content decisions (which section to drop to hit a length) for the user: list sections with their seconds and let them pick.

## Clean cut rules

- Work in source frame numbers. Always ffprobe frame rate, rotation and colour range first.
- Never run full-resolution video through a slow link; make a small proxy and a 16 kHz mono WAV for analysis.
- Repeated line: keep the last clean take. No transcript yet: `cut/repeats.py`, then confirm by looking at frames. If two readings are plausible, export two previews and let the user choose.
- Word endings: use `cut/bounds.py` (sound ends when the level stays below -72 dB for 100 ms; pads 0.12 s before, 0.22 s after). Use `hard_start`/`hard_end` only when two takes are closer than the pads.
- Also shorten pauses inside kept material that run longer than about 0.6 s.
- Verify: frame count equals the sum of clip lengths; look at stills around every join.

## Subtitles

- Set `TEXT.dir` and `TEXT.font` in `graphics/config.js` to the language of the video first (`rtl` + Vazirmatn for Sorani, `ltr` + Inter for English). Wrong direction shows the words of a line in reverse order.
- Word-level timing is required for good results. Without it, timing is guesswork; ask for the JSON.
- 1 to 4 words per chunk, never split a noun from its modifier, break at commas and breaths. Hand-pick `--sizes`.
- In RTL text, keep loanwords the user writes in Latin as Latin, without commas or full stops stuck to them (`chunks.py` does this when Latin words are the minority). English text keeps its punctuation.
- Sorani: normalise ي/ى to ی and ك to ک; speech-to-text misspells common words consistently, so read every line against its context and list doubtful words for the user instead of guessing silently.
- The first chunk is visible from frame 0.

## Graphics

- Plan from the transcript: jump-cut times, lists, named things, the one or two strongest words, the call to action. A visual beat every 2 to 4 seconds, varied; never the same device twice in a row.
- Use split screens for lists and explanations, return to the speaker for personal or emphatic lines, hide jump cuts with a zoom change and a soft light dip.
- Never cut the speaker out, never put anything behind them, never frame them in a box.
- Motion should flow in every design: drawn lines, mask reveals, drifting, gentle push-ins. Cards and glow belong to `night` only; do not add boxes to `flow`.
- `bigWord` goes in front of the speaker for verdicts and the strongest word; `stepMarker` above the head for numbered points; `codeWall` or another takeover at most once or twice.
- Choose the design with the user before building: `THEME` `'flow'` (soft, drawn, no boxes), `'night'` (dark, neon, cards) or `'punch'` (heavy type, highlighter). Show a still sheet of one scene in the candidates if they are unsure. Do not mix designs within one video.
- Take the palette from the user's brand (two accent tones, an ink colour, a paper colour). Few colours.
- Real logos only from files the user supplies or official sources; place them, do not redraw them.
- Respect safe zones: top 220 px, bottom 420 px, right column x > 940 between y 900 and 1500. Subtitles at y 1330, y 800 in split mode, lower them when a title sits on the chest area (`CAPDOWN`), hide them when a title says the same words (`CAPHIDE`).
- Tell the user about any on-screen text they did not say.
- Check a still sheet (`graphics/shot.py`) of every scene with your own eyes before a full render: overlap, overflow, clipped tops, captions crossing the face.
- Everything must be a pure function of `t`. No CSS animations, timers or `Math.random`.
- **3D** (`shape3d`, `scene3d`, `solid3d`/`lights3d` in `graphics/lib.js`, three.js): a lit solid or your own scene beside the head, or inside a takeover. It needs `npm install` in `graphics/`. Keep it small and rare (one or two per video), the same rule as other graphics: never behind or over the face, `x` outside the head, and nothing in the safe-zone margins. Inside `scene3d`, use the seeded `rand()` it passes to `setup` (never `Math.random`), set everything in `update` from `t`/`p` alone, and prefer `solid3d` so the object follows the chosen design. Check a still sheet in the real theme and text direction.
- **Motion blur** is optional: `python3 render.py F0 F1 tag --blur 4` (about 4 times slower). Use it when drifting lines or 3D spin look steppy; render every part of one video with the same setting.

## Compositing and sound

- Render layers in parts whose frame ranges match the composite parts exactly; give `comp.py` the matching layer files. Never seek into layer files.
- Render the parts with `python3 graphics/parts.py F0 F1` and let it decide how many run at once (it reads the cores, free memory, fan and low power mode). Do not start several `render.py` by hand on a laptop: too many at once only adds heat and memory pressure. Run the composite parts one after another; x264 already uses every core.
- Zoom range 1.00 to about 1.08, slow. If the user dislikes camera movement, set every zoom to 1.0 and recomposite; layers do not need re-rendering.
- Zoom/shift change = recomposite only. Text or graphic change = re-render that part. Audio change = re-mux.
- SFX quiet: whooshes -22 to -25 dB, ticks -27 to -31, at most one impact. Voice chain and mix are in `sound/voice.sh`; aim for about -14 LUFS.

## Before handing over

- ffprobe: 1080x1920, expected frame rate, frame count equals the clean cut, AAC 48 kHz.
- Pixel-compare frame 0 of the result with the clean video to prove the overlay is present from the start.
- Run `python3 qa/check.py final.mp4 --frames <clean cut frames> --clean clean_video.mp4 --sheet safe.jpg`: it checks size, rate, codec, frame count, audio, loudness, black or frozen picture, long silences and frame 0, and shades the platform-covered zones on a sheet. Look at the sheet yourself.
- Still sheet across the final file; no test numbers left.
- If the user wants to finish by hand in an editor: `python3 cut/export_timeline.py source.mov cuts.json cut.edl` (not yet tested in an editor, say so).
- Report in a few lines: file name, what changed, anything you added, and what you could not judge without watching playback (motion smoothness, timing feel).
