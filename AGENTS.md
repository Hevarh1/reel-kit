# Reel Kit

For a simple prompt to make an original video, start with MCP
`start_motion_film(prompt)` or `workflows/motion/cli.py make PROMPT --workspace PATH`.
Complete the returned author/proof/sound/render/review workflow in the same
request; creating a project is not delivery. The user supplies the idea, while
the connected coding assistant chooses production details and authors the film.
Use `production.py setup/render` for the matching headless browser, serial
rendering, audio mastering and decoded QA. For cinematic work read
`workflows/motion/recipes/cinematic.md`, which captures the Obsidian promo's
camera/depth/handoff construction without making that promo a fixed template.

For requests to make a video from a prompt, animate an idea, create an explainer,
or make a launch film, read `skill/SKILL.md` and `skill/motion.md`. Reel Kit bundles
Cinetic Studio under `vendor/cinetic`; use it as part of the creative workflow.
Author original motion when the brief calls for it. Do not reduce every prompt
to caption overlays or a fixed demo template.

Read `workflows/motion/CAPABILITIES.md` and search the full library by visual job.
Choose Studio source/data or the complete Remotion library according to the idea;
do not make Jump the default. Choose style, palette, type, motion and timing from
the brief without requiring technical prompting. For Kurdish/English films read
`workflows/motion/KURDISH.md`, use the bundled fonts and preserve full shaped runs.
Use the native bidi adapter or Remotion `ReelText`; per-letter Latin components
must be adapted before using joined scripts. Render and inspect the actual copy.

For footage editing and talking-head work, follow the corresponding workflow in
`skill/SKILL.md`. Preserve existing user edits. Keep personal media and finished
films in a separate project workspace. Test motion renderer changes with
`python -m unittest discover -s tests -p 'test_motion*.py'` in an environment with
`workflows/motion/requirements.txt` installed. Do not modify upstream vendored
files to implement Reel Kit features; keep adapters in `workflows/motion/`.

Short and detailed briefs use the same production workflow; honor the user's
constraints. Plan what changes inside each shot, beyond camera/container movement.
Use live SceneFrame canvases for embedded compositions, and optional ActiveScene
artwork when it serves the idea. Do not freeze children to fit them into panels.
Use review_content_motion on fixed interior regions of a locked-camera proof,
then inspect the subject action; pixel change alone does not establish quality.
Current bilingual sampled coverage and its limits are in
workflows/motion/VALIDATION.md and the searchable full-audit gallery.

New prompt jobs include LIVING-CINEMA.md and CinematicSequence. Use the
Film Foundry standard of meaningful internal subject action and cinematic
handoffs, adapting the story/style to each description. The scene clock must
continue through its transition and landing. Plain descriptions default to
cinematic direction; explicit other styles and user constraints take priority.

For brand films, read BRAND-DIRECTION.md in new projects and fill brand-plan.json
from the brief. Choose the subject, action, intermediate states and result for
that brand; do not reuse coffee objects/palette/copy as a template. Physical,
digital, graphic and footage approaches are available. MorphSurface builds
frame-specific geometry with fresh normals/bounds; review the actual full render
from its opening so cached geometry visibility cannot hide missing parts.
