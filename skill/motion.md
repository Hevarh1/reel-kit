# Direct an original Reel Kit film from a prompt

This workflow makes launch films, animated explainers, motion typography and
original visual stories with or without footage. The connected coding assistant
is the director. Reel Kit supplies Cinetic Studio's local production tools.
Do not claim that the renderer contains a language model or automatically
understands a prompt. Do the creative work yourself.

## Start with the idea

If the user wants to choose a look, or names one, search `browse_styles` (or
`cli.py browse`) and show the preview clips. Pass their ids as `picks` (CLI
`--pick`) and use those pieces in the film. Without picks, choose yourself.

For a short prompt, call `start_motion_film(prompt)` through MCP or
`python workflows/motion/cli.py make PROMPT --workspace PATH`. It creates a
full-library job with language/treatment direction and setup/proof/final commands.
Complete those steps in the same request. A job packet is not a finished video.
The `make_video` MCP prompt is also available in clients that expose prompts.
Output-language requests outrank the prompt's script: “a promo in Kurdish”
selects Sorani/RTL even when the request itself is English.

Use `workflows/motion/production.py setup PROJECT`, author the original film,
then run `production.py render PROJECT --proof --frames A-B` around the hard
handoff. After visual review run `production.py render PROJECT`. It type-checks,
uses Remotion's matching headless browser, draws two frames at once
(`REEL_CONCURRENCY` overrides), waits for any other Reel Kit render, masters composed
audio with Cinetic and produces decoded QA sheets and a report. Inspect those
and the actual moving film. A silent picture needs a score and a fresh review
before delivery unless silence was requested. Full-source production uses the
coding assistant's terminal tools; the MCP plan renderer does not execute source.

For cinematic requests read `workflows/motion/recipes/cinematic.md`. New projects
include this guide and the optional original `CinematicWorld` component alongside
`ReelText`. Choose camera, focus, depth and handoffs for the subject; do not turn
every prompt into the same light-portal promo.

Read `vendor/cinetic/skills/cinetic-studio/SKILL.md`, then
`references/effects.md` and `references/launch.md` inside that skill.
They are part of Reel Kit, so the user does not need to install another plugin.
Use `motion_guidance` when working through MCP.

Read `workflows/motion/CAPABILITIES.md` to choose among the entire integration,
not only the sample scene renderer. Use `direct_motion_brief` for language,
treatment and production defaults and `motion_library` to find devices by job.
For Kurdish or mixed text, read `workflows/motion/KURDISH.md` before authoring.
The full 192-entry Remotion library, Studio tools and their guides are bundled.

Infer reasonable choices from the brief. Default to portrait 1080×1920, 60 fps,
and the shortest duration that makes the point (usually 12–25 seconds). Ask only
for information that materially blocks the idea. Work through script, proof,
render and QA without requesting routine stage approvals unless the user asks
for a storyboard or review first. The talking-head approval workflow does not
apply to an original motion film.

Save the user's brief and references in a new project with `create_motion_project`
or `python workflows/motion/cli.py new PROJECT --brief "..."`. Original projects
start with an empty plan deliberately: author the film rather than substituting
the prompt into a fixed opening-title template.

The user should only need to describe the idea. Choose the palette, typeface,
motion vocabulary, timing, sound contacts and renderer yourself. Seven treatment
directions are available in the brief packet; select and adapt one, rather than
asking the user to choose component names or frame values. Search the catalog
for the opening, the main transformation, the handoff and the payoff. Prefer
connected changes over an unrelated showcase of effects.

## What makes it a film

Write one clear promise or question. Plan three different openings and choose
the one whose movement could only belong to this subject. Script the visible
words and actual reading windows. Carry a shape, word, image or consequence
through connected scenes. Sketch the most obscured transition frame too.

For a reference such as Jump, study anticipation, compression, launch, the late
dot, landing and ink release. These are directable motion decisions. A different
word pasted over the sample is not an original animation. Match the ambition of
the reference with artwork made for the new idea. The bundled Jump shot has
fixed outlined lettering; `ink` changes its palette, not its wording.

Use product evidence, supplied assets or original vector artwork. Honor the
language, reading direction and brand. Solve the first two seconds and the
hardest handoff in a short moving proof before committing the long render.
Review at phone size. Do not fill the film with unrelated demo images,
floating cards, generic taglines or a succession of preset titles.

## Choose the authoring path

**Full Remotion library for custom films.** Choose
`create_motion_project(engine="remotion", language="ckb" or "en")` when the
brief benefits from typography, transitions, finishing effects, camera moves,
objects, 3D, UI choreography, grounds or design presets. The project ships all
source plus `ReelText` and the bundled fonts; install its dependencies once.
Author `BEATS.md` and `src/films/main/Film.tsx`. Use the library source and guide
returned by search, then type-check, render a short proof and inspect it. The
catalog is not a promise that every component fits portrait or Kurdish unchanged.

**Data scenes, including MCP-only assistants.** Author `plan.json` using the
schema in `workflows/motion/README.md`. Layers support shaped text, images,
rectangles, ellipses and arbitrary vector paths; animate position, scale,
rotation, opacity and reveal with absolute keyframes. Cinetic supplies the scene
handoffs. A `jump` scene invokes the original upstream five-second animation.
Use `preview_motion_film` to inspect the actual rendered pixels, and
`render_motion_film` for the final movie. Read or save the plan in the project
using the client's file tools; the render tool also accepts the plan directly.

**Custom source for ambitious shots.** If the idea needs deforming letter
outlines, a particle transfer, procedural ink, physics, 3D, custom masks or a
new effect, write an original `film.py` in the project using the bundled Cinetic
`stage.py`, `lettering.py`, `fx.py` and `motion.py`. Add their scripts directory to
`sys.path` using the repository root. Use Skia, Reel Kit's deterministic browser
renderer or another appropriate renderer. Do not squeeze an ambitious prompt
into the declarative scene vocabulary when custom source will serve it better.
Coding agents with terminal access can execute this original source. The MCP
data renderer intentionally does not execute Python/JavaScript supplied in a
plan. All motion must remain a pure function of time, including random seeds.

Examples: `examples/motion/jump.json` runs the real reference with contact SFX;
`examples/motion/original.json` shows custom typography and Cinetic transitions.
They are starting points and regression examples, not a ceiling on creativity.

## Sound, proof and delivery

Score before locking the picture. Cinetic's sound catalog is included, but its
recordings are separately licensed. Audition tracks when available, keep their
source/terms and include required attribution. Use supplied music for the data
renderer; original tick, whoosh and impact synthesis is available for contacts.
Do not promise a complete music score if the brief has only isolated effects.

Inspect a PNG sheet, then a moving proof. Run Cinetic's `tempo.py` to locate
accidental waits. Review the weak moments alongside the strongest one; intentional
reading time is allowed. Check actual full-speed playback, mute and sound.

Inspect the exported file with Cinetic `review.py`: dimensions, frame count,
cadence, Rec.709 tags, seeking and audio. Final sound should start near −14 LUFS
and stay below −1 dBTP after encoding. Fix failures and inspect flagged cuts.
State if listening or playback was unavailable. Deliver the playable MP4,
editable source/plan, rebuild command, and asset/music credits. Never publish
unless the user authorizes it.

## Motion inside the scene

Briefs may be short or detailed. Choose sensible defaults for short briefs and
honor detailed constraints. Name the subject's action, consequence and internal
event times in BEATS.md. Camera travel, entrances and transitions support that
action; they do not replace evolving contents. Preserve intentional reading holds.

Generated Remotion projects include `src/reel-kit/SceneFrame.tsx`, a live nested
canvas with local dimensions and time. Use it to contain/cover library scenes
without freezing them. `ActiveScene.tsx` offers original assembly, deforming
flow/terrain and network artwork as optional construction material; author other
subject-specific motion when appropriate. Do not turn these into a fixed promo.

Review a locked-camera proof with fixed panel frames. `review_content_motion`
measures selected normalized interior rectangles, excluding borders and captions.
It detects pixel evolution, not meaning, and cannot subtract camera motion.
Inspect actual subject/state changes in decoded frames as well. Generated projects
apply compatibility overlays automatically. Read `reel-kit-compatibility.json` and
keep joined Kurdish words intact; retain the upstream warning metadata.

Every new full-library project includes LIVING-CINEMA.md and CinematicSequence.
Use the Film Foundry construction standard for cinematic briefs: live subject
transformations, matched masks, continuous local clocks, score and final review.
An ordinary description defaults to cinematic direction; do not override a
user's requested minimal, editorial, playful or other style. Shot starts include
handoffs. Review the clock during the transfer and after landing; resetting it
can make a scene jump backward. Honor the idea rather than copying the reference
palette, chapter layout or assembly/flow artwork into every movie.

## Brand-independent direction

New projects include BRAND-DIRECTION.md, brand-plan.json and MorphSurface.ts.
Complete the internal brand plan from the user's description: preserve identity,
assets and constraints; choose the subject, meaningful transformation, render
path, shots and review. The user supplies ordinary language, not schema fields.
A coffee film teaches construction. New brands get their own objects, materials,
actions, copy, pacing and sound. Use physical volume, live UI, shaped graphics or
footage according to the subject. Read the geometry/bounds and full-render review
notes in BRAND-DIRECTION.md before authoring new parametric 3D transformations.
