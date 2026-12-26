# Reel Kit motion capabilities

The integration includes both Cinetic generations: Studio's current direction
and local Python tools, and the complete optional Remotion motion library. The
assistant chooses an engine and adapts the building blocks to the user's idea.
Jump is one reference example, not the default structure of a film.

## What was reviewed and brought in

| Area | Included and reachable from Reel Kit |
| --- | --- |
| Direction | Launch and feature direction, film grammar, concepts, composition, typography, worlds, formats, taste and polish guides. |
| Type | 43 Remotion typography entries; Studio shaped outlines, shared-text replacements, word motion, split/roll treatments, ink flow and local pixel passes. |
| Handoffs | 23 Remotion transition entries; all eight Studio compositor operations are exposed in scene plans: `resolution`, `matte`, `seam`, `bands`, `ink`, `focus`, `passing`, `light`. |
| Depth and finishing | 21 Remotion effect entries, 11 camera moves, local focus, light, blur, contour alignment and camera registration. |
| Objects and scenes | 26 objects, 35 UI pieces and 7 host surfaces. These are adaptable source, not claims about a real product's interface. |
| Looks | 12 grounds, 14 design-token presets, plus seven Reel Kit treatment directions, including cinematic. |
| Sound | Licensed-source catalog, auditioning, music cuts, ducking, transient placement, pressure-driven motion and a listening room. Recordings are fetched separately under their own terms. |
| Iteration | Reference study and side-by-side players, timed-script rehearsal, beat and join sheets, weak-passage review, resumable rendering and export checks. |
| Examples | Jump, a seamless cover loop, and launch edit-map references. These teach construction; they are not automatic substitutes for the brief. |
| Languages | Bundled Inter and Vazirmatn, a bilingual outline adapter and a browser `ReelText` adapter. See `KURDISH.md` for verification and limits. |

The library indexes **192 upstream entries across nine categories**, plus 22
Studio tools/techniques. `motion_library` searches names, purposes, subjects,
moods and use notes. `node workflows/motion/build_catalog.mjs` rebuilds the
catalog from the bundled upstream metadata and adds source inspection warnings.
Every entry points to its source and usage guide.
The [verification record](VALIDATION.md) distinguishes source coverage,
type-checking, rendered language tests and individual visual certification.

## Starting from a simple prompt

`start_motion_film(prompt)` is the default entry point. It creates a full-library
job with automatic output-language direction, cinematic/other treatment guidance
and a complete production handoff. `production.py setup/render` provides matched
browser setup, type-checking, proof/final rendering, composed-audio mastering and
decoded export QA. The assistant still authors original source, reviews the
moving proof and delivers the film. The `make_video` MCP prompt and CLI `make`
command reach the same workflow. No local LLM or chat UI is implied.

The user supplies the idea, language and any constraints they care about. The
assistant uses `direct_motion_brief` to establish useful defaults, chooses one
treatment, searches by the visual job, and authors an original script and film.
It chooses fonts, palette, tempo, transitions, sound contacts and the renderer.
Do not make the user name components, give frame numbers or learn API terms.

Examples:

- “Make a polished 15-second film about my app.”
- “بیرۆکەکانم بکە بە ڤیدیۆیەکی جوان.”
- “Explain this idea in Kurdish with expressive typography.”
- “Use a quiet editorial style, then a strong color transformation.”

Use **Studio plans** for data-driven vector/text/image films and a local render
without Node. Use **custom Studio source** for material simulation, outline
morphing, procedural art and bespoke effects. Use a **Remotion project** for the
full React library, UI choreography, 3D, camera moves and browser typography.
`create_motion_project(engine="remotion")` scaffolds the whole library plus
Reel Kit's language adapter without a separate plugin install. Install that
project's dependencies once; source authoring/rendering requires a coding agent.
The data-only MCP renderer remains intentionally separate from source execution.

## Browse and pick

Every animation and style has a moving preview in the
[style gallery](../../docs/gallery/CATALOG.md). Search it with
`cli.py browse [query] --group NAME` or MCP `browse_styles`, and pass chosen ids
with `make --pick ID` or `start_motion_film(prompt, picks=[...])`. The
`recipes/atlas` components (type, ticket/checkout scenes, 3D stack and ring,
transitions and the `TicketDrop` film) are copied into full Remotion projects and
listed in `atlas_catalog.json`. `recipes/signals` works the same way through
`signals_catalog.json`: `ShaderOrb`, an assistant orb with timed states and an
optional voice level, and `SankeyFlow`, a data-driven flow chart with Kurdish
and right-to-left support. Both are adapted from MIT projects; keep their
`LICENSES.txt` with the source.

## Selection and quality

Included does not mean every legacy example should become a default. Studio v3
direction takes precedence over older house-style rules. Avoid mechanical
“always moving” decoration, unnecessary spectacle, arbitrary cards, and copying
an example's script, palette or cut order. Choose a device because of its role in
the story, then verify it in the actual frame and aspect ratio.

Character splitting, scrambled letters, wide tracking, coordinate labels,
glitches and stepped motion are specialist treatments. In joined scripts, do
not apply per-character effects unchanged. Preserve the shaped run and move a
word, line or mask. Static source inspection flags suspicious components in the
catalog; it is not a certificate that every other component is Kurdish-safe.
All 192 entries now have sampled English/Sorani fixture renders (384 cases),
with 24 sampled moments per language and contained portrait DOM checks. All 22
Studio techniques were exercised through their relevant text, geometry, audio or
review paths. This is sampled compatibility evidence, not certification of every
prop, third-party font or creative result. See VALIDATION.md for exact limits.
Reel Kit adds searchable ActiveScene, SceneFrame, CinematicSequence and ContentMotionReview helpers
for evolving content inside live nested scenes.

Treatments are a starting point, not finished templates. A short moving proof,
visible reading windows, meaningful handoffs, a separate polish pass and decoded
export checks remain part of producing a good film from a simple prompt.

Brand-independent prompt jobs include an internal brand/subject/transformation
plan, renderer choices for physical/digital/graphic/footage work, and MorphSurface
for changing 3D geometry with fresh normals and visibility bounds. The assistant
authors each brand's artwork and actions; there is no coffee template or finite
brand allowlist. Future quality still requires original direction and review.
