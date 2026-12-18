# Cinematic direction inside Reel Kit

Use this recipe when the brief calls for cinematic depth, strong transitions,
glass, an Obsidian-like treatment, or a comparable visual result. It is a
construction guide, not a fixed promo with replaceable captions.

1. Choose an object or consequence that belongs to the subject. Start with a
   macro detail or an action already underway; show the useful change early.
2. Use `Camera` and `At` from `src/kit/camera` for perspective and real parallax.
   Keyframe the camera at the project's actual 60 fps. Keep the important copy
   in a separate foreground reading plane with `zIndex: 50000` when a DepthField
   contains positive z-index layers.
3. Search `FaceDive`, `WhipGate`, `DepthField`, `RackFocus`, `PullTilt`,
   `GrowIris`, `ShapeMatch`, `LightSweep` and the rest of the catalog by the
   visual job. Read each component's source and caution before using it.
   Choose a few connected handoffs, not every effect in succession.
4. Match transition geometry to the actual object. A FaceDive preview begins
   after the object settles; the picture inside must really be the next scene.
   A GrowIris starts at the position/size of the object seen in the prior shot.
   WhipGate should carry the ground tone and direction across the cut. Depth
   layers should pass the camera while the main subject stays sharp.
5. `src/reel-kit/CinematicWorld.tsx` is reusable original light architecture:
   `<CinematicWorld variant={1} accent="#a4ffe0" background="#060b12" />`.
   Use it only if appropriate to the idea; author other scenery and materials
   for other briefs. The composition, motion, words and sound remain original.
6. Use `ReelText` for every Sorani run, with `language="ckb" direction="rtl"`.
   English uses Inter/LTR; Sorani uses Vazirmatn/RTL. Keep mixed brand names
   intact. Never split Kurdish letters to feed a Latin per-character component.
7. Score the connected actions, attach restrained stereo sound to the transfer
   and landing, and retain soundtrack licenses in CREDITS.md. Put Audio in the
   Remotion film or master with Cinetic's `stage.finish` after picture rendering.

Use the Reel Kit production runner with Remotion's matching headless browser.
System Chrome 159 produced intermittent black patches and tiled frames during
the original promo; the matching Headless Shell 158 and one worker were clean.
Run a short moving proof across the hardest handoff, then inspect the exported
opening and all joins at native cadence. An empty QA errors list alone does not
certify visual quality. Validate the mastered file again after adding sound.

The reference Obsidian promo used 22 seconds, portrait 1080×1920 at 60fps, an
obsidian/mint/violet palette, a face dive, whip and central-film expansion.
Keep its standard of connected motion; change the palette, story and devices
to serve the next prompt. Do not copy Reel Kit's promo claims into another ad.

## Live subjects and stable handoffs

Read LIVING-CINEMA.md in each new project. The newer Film Foundry showcase
adds assembling models, evolving material, live UI changes, moving pixels and
independently animated scenes at several depths. Its construction standard is
now part of prompt jobs; its 84-second chapter layout and artwork are specific
to that showcase. Use CinematicSequence when it serves the edit: shot start
includes the transfer and its local clock continues after landing. Match its
iris/face geometry to the actual outgoing subject. Use SceneFrame for nested
canvases; keep internal action alive while the camera and frame remain fixed.
