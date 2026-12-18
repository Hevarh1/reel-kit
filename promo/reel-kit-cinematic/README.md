# Reel Kit — Obsidian

A second Kurdish Sorani promo in a different visual language: obsidian glass, mint and violet light, moving architecture, camera travel and depth. 22 seconds, 1080×1920, 60 fps, H.264 Rec.709 with stereo AAC sound. No narration.

Finished film: [out/reel-kit-cinematic-master.mp4](out/reel-kit-cinematic-master.mp4)

## Creative direction

One luminous film portal connects the whole story. A macro camera pulls back from the glass object; the camera dives through its face into light architecture, whips into a field of film frames at different depths, then passes through the central film to reveal Reel Kit. The final copy reads “Turn your idea into video” and “Write less. Create more.”

The moving scenery and glass surfaces are original procedural SVG/CSS artwork. There is no fabricated app UI. The shots demonstrate this project's animation output, rather than promising a specific app feature. All Sorani text is rendered as complete joined strings in local Vazirmatn, preserving shaping and right-to-left order.

## Cinetic tools actually used

- Camera and At: keyframed 3D camera orbit, pullback, perspective and depth.
- FaceDive: an actual six-sided portal containing the next scene, then full-frame immersion.
- RackFocus: the corridor resolves into focus on landing.
- WhipGate: accelerating directional scene handoff with a blurred gate and braking arrival.
- DepthField: six film frames distributed across multiple distances, plus the sharp central film, then a push through the layers.
- GrowIris: the central film becomes the next scene.
- PullTilt: close detail pulls back while the glass film rotates into view.
- LightSweep: a broad restrained sheen passes across the final glass surface.
- stage.Cue / stage.finish: frame-aligned stereo transition sound and measured two-pass loudness normalization.
- rhythm.py / review.py: soundtrack structure and actual decoded export checks.

Editable scene code: [src/films/main/Film.tsx](src/films/main/Film.tsx). Timing and translations: [BEATS.md](BEATS.md). Original sound synthesis and mix: [sound.py](sound.py). Music and font credits: [CREDITS.md](CREDITS.md).

## Rebuild

This project currently reuses the installed dependency tree from `examples/motion/exports/remotion-bilingual` by symlink. For a standalone copy remove that symlink and run `npm install` with Node 22 or later.

```sh
npm run check
npx remotion render src/index.ts main out/picture-new.mp4 --concurrency=1 --gl=angle
../../.venv-motion/bin/python sound.py --picture picture-new.mp4 --out master-new.mp4 --cues cues-new.json
```

Use fresh output names because the Cinetic mastering helper preserves prior exports. Full-resolution output defaults to 1080×1920; use `--scale=0.5` for a proof. Run `npx remotion browser ensure` to install the matching browser on another machine. The checked delivery uses Chrome Headless Shell 158.0.8127.2, rather than system Chrome 159.

## Credits for posting

'Machina' by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au
Source: https://www.scottbuckley.com.au/library/machina/
License: https://creativecommons.org/licenses/by/4.0/
Edited: 48–70s excerpt, trimmed, faded, ducked, mixed with original effects and loudness normalized. Retain this attribution when posting. Font and Cinetic notices are in CREDITS.md.

## Review

The native GPU export showed intermittent image corruption and was rejected. The delivery uses Remotion’s matching Chrome Headless Shell and one rendering worker. A software-rendered proof was also checked. The render is checked for joined Sorani, safe text placement, transition boundaries, duration, actual frame cadence, color tags, audio loudness and peak. Direct perceptual audio listening is unavailable in this session; soundtrack validation uses decoded measurements and frame synchronization. Nothing is published or uploaded.

Decoded delivery: 1,320 distinct-cadence frames, exactly 22.000s at 60fps, 1080×1920, progressive Rec.709 H.264, stereo AAC 48kHz, zero audio offset, −14.4 LUFS integrated and −2.7 dBTP. The review reports no export errors, irregular timestamps, doubled frames or isolated spikes. The corrected opening and all three handoffs were inspected as decoded frame strips. See `out/master-review/report.json`, `out/master-review/index.html` and `out/final-joins`.
