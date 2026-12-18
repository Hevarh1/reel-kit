# Reel Kit director

Read /Users/hevarh/Downloads/reel_kit_public/skill/motion.md and /Users/hevarh/Downloads/reel_kit_public/workflows/motion/CAPABILITIES.md.

All 192 library entries are in src/kit/library. Search via motion_library or the Reel Kit CLI.
Use src/reel-kit/ReelText for Kurdish/Arabic and mixed lines. Never split joined-script characters into HTML spans.

Install once with npm install, then npm run check. Use scripts/frames.mjs for previews, joins, sound and final renders. Read the bundled rendering guide before final delivery.

For cinematic work read CINEMATIC.md and LIVING-CINEMA.md. CinematicSequence provides stable local clocks through real transitions. CinematicWorld is optional original scenery; choose subject-specific imagery instead when appropriate. Keep headlines above DepthField layers with an explicit foreground z-index.

Use Reel Kit production.py setup/render for the matched headless browser, serial rendering, type-checking and decoded QA. Do not substitute system Chrome. Inspect actual frames; format checks cannot detect every GPU artifact. Do not deliver a silent picture as a scored film. The simple-prompt job instructions are in reel-kit-job.json when present.

Make the subject act and change inside the scene. A moving box/camera is not a substitute. ActiveScene provides original evolving artwork; SceneFrame gives embedded scenes their own live dimensions and time. Never Freeze a scene to fit it into a frame. Write internal event times in BEATS.md and review a locked-camera proof that isolates content motion. Honor a detailed brief just as carefully as a short prompt. Joined-script compatibility overlays are recorded in reel-kit-compatibility.json; upstream remains untouched. Demo images are original offline test illustrations, not supplied stock photos.
