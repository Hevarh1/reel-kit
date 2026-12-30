# Integration verification

## Render concurrency — 2026-12-30

MacBook Air M4 (10 cores, no fan, 24 GB), mains power, macOS Low Power Mode on,
Remotion 4.0.545 with its matched headless browser and `--gl=angle`. Renders ran
one at a time from a prebuilt bundle, 180 frames each, in rising then falling
order. Seconds are wall time; CPU is processor time summed over the render's
processes, and memory is their peak.

| Film | Frames at once | Seconds | CPU s | Memory GB |
| --- | --- | --- | --- | --- |
| 2D, 1080×1920 (`film-2943dd328d10`, 2150–2329) | 1 | 12.4 / 11.9 | 30 | 1.6 |
| | **2** | 9.7 / 28.1 / 8.8 / 8.9 | 38 | 1.8 |
| | 3 | 8.7 / 9.0 | 41 | 2.2 |
| | 4 | 9.2 / 9.0 | 44 | 2.5 |
| Three.js, 1080×1920 (`coffee-copper-ckb`, 560–739) | 1 | 18.1 / 17.1 | 31 | 1.7 |
| | **2** | 11.5 / 12.1 | 43 | 2.1 |
| | 3 | 11.2 / 12.0 | 52 | 2.5 |
| | 4 | 11.4 / 11.9 | 55 | 2.9 |
| Gallery, 480×270 (`library-fx`, 300–479) | 1 | 13.9 / 11.2 | 8 | 0.9 |
| | 2 | 6.9 / 6.9 | 8 | 1.2 |
| | **3** | 5.3 / 5.3 | 9 | 1.4 |
| | 5 (previous) | 4.9 / 5.0 | 13 | 2.0 |

- The 28.1 s run is an unexplained stall: its CPU time was normal and two repeats
  took 8.8 and 8.9 s.
- Films use 2 and gallery previews use 3. `REEL_CONCURRENCY` overrides both, up to
  the available cores.
- One worker had been chosen together with the matched browser to stop corruption
  seen in system Chrome 159, so pictures were compared with the concurrency 1
  result. Repeats at 1 were identical. The 2D film at 2 was identical in all 180
  frames. Lossless frames of the Three.js film at 2 differed by at most 1 of 255
  levels in under 0.001% of a frame's pixels; the encoder amplifies that a little
  in the MP4. At 3 and 4 the 2D film drew thin lines in one tilted layer slightly
  differently, which is not visible at normal size.
- `frames.mjs` settings on the 2D film at concurrency 2: 16.1 / 16.0 s without
  `--gl`, against about 9 s with `--gl=angle`. `production.py frames` sets it.
- The complete 28-second, 1,680-frame Three.js film rendered through
  `production.py` without a crash or export error. Browser memory rose from about
  1.0 to 1.4 GB during the render. Against the earlier one-worker master, no
  32-pixel block of any frame differed by more than 3.5 levels on average, so there
  were no missing or corrupt tiles. Films longer than this were not tested here.
- A second render started during that film waited and then completed.
- The lock is tested on macOS. Its Windows branch is covered by a simulated test
  only, and Linux uses the same system call as macOS. Temperature was not measured.

## Simple-prompt production — 2026-12-18

- 22 Python/MCP tests pass, including real stdio discovery/calls of
  `start_motion_film`, `make_video` prompt discovery, automatic output-language
  overrides, cinematic catalog routing, complete project handoff, untouched
  starter rejection, and workspace/symlink escape rejection.
- A fresh job from “Make a cinematic promo in Kurdish” was authored as a
  two-second bilingual production fixture and rendered through `production.py`
  setup/render. The fixture uses Camera, RackFocus, LightSweep, the reusable
  CinematicWorld and ReelText with actual Sorani, mixed Latin/digits and English.
- Full project TypeScript check passed. The final is 1080×1920, 120 frames at
  true 60fps, progressive Rec.709 H.264, stereo AAC 48kHz, zero audio offset,
  −14.5 LUFS and −9.3 dBTP (a deliberately restrained test chord). Decoded
  review has no errors, irregular timestamps, doubled frames, local flashes
  or isolated spikes. Actual text/artwork frames were inspected.
- A separate `--proof --frames 30-45` run passed at 540×960/60fps and saved
  `proof_needs_visual_review` plus the proof path in the job. Sub-second ranges
  are deliberately muted because gated loudness measurement requires a longer
  sample; the complete film retains mastered audio.
- Production used matching Chrome Headless Shell 158.0.8127.2 with one graphics
  worker (since raised to two, see above), avoiding the intermittent corruption found with system Chrome 159.
  This matching path also rendered the 22-second Obsidian promo cleanly.
- Fixture: `examples/motion/PromptProductionFilm.tsx`. Generated evidence:
  `examples/motion/exports/prompt-production/exports/film-e5f2a44215a9-master.mp4`
  and the adjacent master-review folder. Dependencies were reused from the
  installed bilingual test project; the matched-browser setup command was run.
  A clean Node dependency installation was not repeated during this verification.

This verifies the assistant-to-production handoff, not an embedded LLM: the
connected coding assistant must still author and visually review each film.
It does not certify every future prompt's creative quality. The later full-library audit below expands sampled coverage.

## Original integration — 2026-12-17

Verified with Python 3.14, Node 26, installed Chrome, FFmpeg and the isolated
`.venv-motion` environment in this checkout.

- **18 Python/MCP tests passed:** project creation, source/output boundaries,
  image/path/text layers, deterministic seeking, all eight Studio effects,
  original Jump, catalog/source coverage, full-library scaffolding, actual stdio
  MCP calls, Sorani joining, mixed bidi, reveal direction, Studio word motion
  and shared-word outlines.
- **192 Remotion entries indexed** across nine upstream categories; another
  22 Studio tools/techniques are searchable. All catalog source paths resolve.
- **Full generated Remotion project type-check passed**, including the bundled
  library and the `ReelText` adapter.
- **Seven independent rendered text comparisons passed:** English, Sorani,
  Sorani-specific characters, mixed names/numbers, English-first RTL,
  parentheses/digits and ZWNJ. Outline/browser widths differed by at most one
  pixel; all silhouettes had full coverage within the one-pixel tolerance.
- **Actual six-second bilingual Remotion proof rendered** at half-size
  540×960, 60 fps. It uses `ReelText`, `BlobMerge`, `LensIris` and `GlyphSheen`.
  Cinetic's web/export checks passed, with 360 decoded frames, Rec.709 tags and
  no irregular timestamps. This is intentionally a silent compatibility proof.
- **413 upstream source/example files preserved without edits** across Studio,
  Remotion, Jump, Loop and Launch. Adapters are outside vendored source.

Commands:

```sh
.venv-motion/bin/python -m unittest discover -s tests -p 'test_motion*.py' -v
.venv-motion/bin/python tests/render_motion_text_reference.py examples/motion/exports/kurdish
node workflows/motion/build_catalog.mjs
```

The generated Remotion test project is
`examples/motion/exports/remotion-bilingual`. Its `npm run check` verifies the
TypeScript source; `out/bilingual.mp4` and `out/review` contain the proof and
decoded-export inspection. The source fixture is
`examples/motion/BilingualFilm.tsx`. Reference pixels and measurements are in
`examples/motion/exports/kurdish/text-reference.{png,json}`.

This verification covers the bundled Inter/Vazirmatn fonts and listed cases.
It does not visually certify every one of the 192 components, all typography
effects or arbitrary third-party fonts. Per-letter treatments remain flagged
for adaptation with joined scripts. New films still require actual-copy
proofreading, aspect-ratio review, motion review and soundtrack listening.

## Full bilingual audit and live interiors — 2026-12-18

- All **192 Remotion entries** exercised in **384 English/Sorani cases**, with
  **9,216 sampled motion frames**: 24 moments per language spread across the
  original fixture duration. Six small helpers use their documented parent demos.
  Native 1920×1080/30fps scenes render as 480×270 compatibility proxies.
- **768 portrait DOM observations** exercise live native canvases contained in
  fixed portrait frames; no fragmented Arabic character-parent candidates were
  detected. This verifies containment, not automatic portrait recomposition.
  Contact sheets were inspected for joining, missing content and layout errors.
- **All 22 Studio techniques passed** their relevant execution checks: eight
  compositor operations with English/Sorani ink, shared/word/raster/contour and
  imprint paths, camera anchor registration, actual PCM pressure/music cuts,
  actual study/listen/tempo/review commands on a bilingual master, and two
  changing RecordLoop poses. Geometry/audio-only operations are language-neutral.
  Listening-room generation was checked; perceptual soundtrack listening was
  not performed in this audit. RecordLoop's native outlined artwork stays Latin.
- Fixed isolated Arabic glyphs, wrong shaped-word bounds, caret/camera following,
  insertion slots, raster shaping, font-loading measurement races, numeric order,
  code-token spacing and disappearing editor contents. Generated project copies
  receive overlays; upstream vendor files remain unchanged. Missing demo stock
  assets are replaced with six original offline vector illustrations.
- **26 Python/MCP tests pass**, including adapter idempotence, vendor preservation,
  mixed-script units and a negative motion test: outside movement cannot make a
  selected static interior pass. Full generated-project TypeScript checks pass.
- A **six-second 1080×1920/60fps silent proof** holds both panels and the camera
  fixed while facets assemble/rotate and waves deform inside them. Interior-only
  regions show motion in 97.1% and 100% of sampled frame pairs. Pixel evolution
  supports the visual review; it does not establish narrative or artistic quality.

Evidence:

- [Searchable bilingual gallery](../../examples/motion/exports/full-audit/audit/index.html),
  per-entry report, nine category movies, 28 decoded contact sheets and dom.json.
- [Studio execution report](../../examples/motion/exports/full-audit/studio-audit/report.json).
- [Live-interior proof](../../examples/motion/exports/living-scenes/exports/film-4e43b3ae0735.mp4)
  and adjacent inside-motion.json. Source: examples/motion/LivingScenesFilm.tsx.
- verification.json exposes sampled evidence through motion_library without
  removing upstream joined-script cautions. ActiveScene/SceneFrame/content review
  are separate Reel Kit helpers, keeping the upstream count at 192.

Limits: this covers the bundled Inter/Vazirmatn pair, selected fixture text,
24 sampled moments and contained portrait layout. Fixtures are compatibility
examples, not professionally localized UI translations or finished promos. It
does not test every prop, every frame, arbitrary fonts or future prompt quality.
Every authored film still needs actual-copy, composition, motion and sound review.

To reproduce, create a Remotion project with cli.py new, install its dependencies
and matching browser through production.py setup, then run:

```sh
node workflows/motion/audit_prepare.mjs /path/to/audit-project
# From the project, render audit-type, audit-turn, audit-fx, audit-camera,
# audit-ui, audit-host, audit-object, audit-ground and audit-design:
node node_modules/@remotion/cli/remotion-cli.js render src/audit.tsx audit-type audit/type.mp4 --scale=0.25 --concurrency=1 --gl=angle
# From the repository:
node workflows/motion/audit_capture.mjs /path/to/audit-project
.venv-motion/bin/python workflows/motion/audit_report.py /path/to/audit-project
.venv-motion/bin/python workflows/motion/audit_studio.py /path/to/fresh-studio-output --movie /path/to/bilingual-master.mp4
.venv-motion/bin/python -m unittest discover -s tests -p 'test_motion*.py'
```

## Description-driven live cinema — 2026-12-18

Plain English and Sorani descriptions now default to cinematic direction while
explicit other styles retain precedence. New projects and jobs include the
structured motion standard, LIVING-CINEMA.md, a timed internal-action beat table
and CinematicSequence. The helper uses the same scene origin during its native
Cinetic iris/face/whip transition and after landing, preventing clock restarts.

27 Python/MCP tests pass, including two-language fresh-job handoffs and explicit
style preservation. Fresh English/Sorani projects type-check. Their authored
four-second silent fixtures render live assembly/flow/network scenes with
joined text and cinematic handoffs. verify_live_cinema.mjs captures actual browser
clock records at entry, during the transfer and after landing, rather than only
checking source strings. Evidence is under examples/motion/exports/live-cinema-en
and live-cinema-ckb: exports/live-cinema-proof.mp4 and clock-verification.json.
The fixture validates the infrastructure; future descriptions still require the
connected assistant to author and review an original film.

Both fresh renders passed eight explicit incoming-clock checks each (308 browser
observations per language). Decoded held clips show changing assembly, flow and
network contents with fixed frames. The sparse network uses a focused central
signal region; averaging the entire mostly empty graph area fell below the
pixel threshold despite visible motion. Original signal packets now travel
along the graph's quadratic connections. All six focused subject-region checks
showed motion in every sampled pair. This measures selected regions over short
proof windows, not every future frame. Evidence:
examples/motion/exports/live-cinema-content-review.json.

## Brand-independent direction and geometry — 2026-12-18

New prompt jobs expose the original brief and brand-direction packet, copy
BRAND-DIRECTION.md and MorphSurface.ts, and create an empty internal brand plan
for the assistant to author. No coffee model, brand allowlist or fixed palette
is selected by the scaffold. The packet routes physical, digital, graphic or
footage construction according to the idea. Style matching now respects Latin
word boundaries so drink/functional do not accidentally select ink/playful.

28 Python/MCP tests pass, including six non-coffee brief cases and fresh
English/Sorani brand-project handoffs. Actual stdio MCP start_motion_film
exposes the same brand-plan/guide/helper path. Both fresh brand proofs type-check.

Two independently authored 4-second silent Remotion fixtures rendered at
540×960 / 60fps: concept skincare brand LUMA uses liquid-ribbon geometry forming
a serum bottle (English); concept audio brand Pulse uses sound rings forming
headphones and assembling ear pads (Sorani). These are short infrastructure
proofs, not finished ads or a claim of arbitrary brand quality. Decoded samples
were inspected for their distinct starting/intermediate/final shapes and joins.
Subject-region motion appears in 78.3% / 87.0% of sampled pairs; these measurements
include slight object rotation and should not be described as isolated deformation.

verify_brand_films.mjs exercises actual geometry with an offscreen-to-onscreen
position change and asserts fresh bounding spheres, separate buffers, finite
normals and rejection of invalid coordinates. MorphSurface computes geometry,
normals and bounds synchronously per frame and disposes old buffers, generalizing
the visibility fix discovered in the coffee film.

Evidence: examples/motion/exports/brand-luma-proof and brand-pulse-proof, each
with brand-plan.json, editable source, exports/brand-proof.mp4 and verification.json;
combined measurements are in examples/motion/exports/brand-proof-review.json.
Re-run the authored fixtures with:

```sh
node workflows/motion/verify_brand_films.mjs examples/motion/exports/brand-luma-proof examples/motion/exports/brand-pulse-proof
```

This verifies varied source-authoring handoffs and sampled rendering. A connected
coding assistant still has to direct, author, render and review each new film;
there is no embedded model or guarantee of equal artistic quality for every brand.
