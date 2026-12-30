# Prompt to motion, inside Reel Kit

In a connected coding assistant, just type:

> Make a cinematic 15-second promo for my app in Kurdish.

> پرۆمۆیەکی سینەمایی ١٥ چرکەیی بۆ ئەپەکەم بە کوردی دروست بکە.

Reel Kit's assistant chooses the script, visual style, type, camera, transitions
and sound. `start_motion_film` creates the full production job; the assistant
continues through original source, a moving proof, rendering and decoded review
and delivers the MP4 plus editable source. The `make_video` MCP prompt exposes
the same workflow in clients that support prompt templates. No technical prompt
or component names are required. Output-language requests override the prompt's
script, with Inter/LTR for English and Vazirmatn/RTL for Sorani.

The cinematic recipe includes the depth, camera, focus and connected handoffs
used in the Obsidian film. It is a creative construction guide, not the same
promo regenerated for every idea. All 192 Cinetic entries remain available.

For coding agents, the handoff is also available from the CLI:

```sh
.venv-motion/bin/python workflows/motion/cli.py make \
  'Make a cinematic promo in Kurdish' --workspace /path/to/my-films
```

The returned job contains setup, proof and final commands. Author the film
before rendering; the runner rejects the untouched starter. `production.py`
uses the matching Chrome Headless Shell, runs the TypeScript check, masters
composed audio around −14.5 LUFS and checks the exported frames/color/audio.
It returns explicit visual/sound review status, and marks a silent picture as
needing a score unless silence was requested. First setup installs the project's
Node dependencies and matching browser. Later renders reuse them.

Films render two frames at once on the GPU (`--gl=angle`), the setting that
measured close to the fastest with the least work
([numbers](VALIDATION.md#render-concurrency--2026-12-30)). Set
`REEL_CONCURRENCY=1` for less heat and memory, or a higher number to experiment;
it is held to the cores available. Only one Remotion render started by Reel Kit
runs at a time on a computer. A second one waits, and the system frees the slot
if a render crashes. `REEL_RENDER_LOCK=0` turns the waiting off.

The AI director is the connected coding assistant with file/terminal access;
this repository does not contain a standalone model or a chat application.
MCP-only data clients retain the separate plan renderer and cannot execute
the full Remotion source through the data endpoint.

Reel Kit bundles Cinetic Studio's director, effects, lettering, sound and review
tools and the complete 192-entry Remotion library, plus editable examples.
Give a coding assistant a
brief; it writes a timed script and original scene plan or source, makes a moving
proof and renders a finished film. No footage is required.

Try in Codex from this checkout:

> Use Reel Kit to make a beautiful 15-second vertical film about my idea.
> Choose the style and motion. Use Kurdish Sorani and keep the editable source.

The assistant does the reasoning and authors the animation. This repository
does not run a language model itself. Agents discover the workflow through
`AGENTS.md` and `skill/SKILL.md`; creative direction is in `skill/motion.md`.
For a complex brief, agents can write original Python, Skia, browser or 3D scenes
using the bundled Cinetic tools. The data renderer below is a useful production
path, not a requirement to use a fixed set of visual templates.

See the [capability review](CAPABILITIES.md) for everything exposed from both
toolchains and the [Kurdish guide](KURDISH.md) for verified language behavior.

## Setup

Use Python 3.10+ with wheels available for Skia, plus FFmpeg/FFprobe with libx264.
Python 3.14 was used to verify the integration. Install in an isolated environment
or add these dependencies to your existing Reel Kit environment:

```sh
python3 -m venv .venv-motion
.venv-motion/bin/python -m pip install -r workflows/motion/requirements.txt
```

For MCP, install these dependencies **into the same Python environment that runs
the MCP server**, alongside `mcp_server/requirements.txt`, then restart that server.
The existing footage renderer remains available without Skia; motion dependencies
are loaded only when rendering motion.

## CLI

```sh
# Get a production packet and find motion by its job, not its API name.
.venv-motion/bin/python workflows/motion/cli.py brief "A beautiful Kurdish explainer" --language ckb
.venv-motion/bin/python workflows/motion/cli.py library "light focus camera" --language ckb

# Create a new project outside the repository. Its parent directory must exist.
.venv-motion/bin/python workflows/motion/cli.py new /path/to/my-film \
  --brief "Explain my idea with expressive motion" --language ckb

# The assistant authors plan.json from the brief, then checks actual frames.
.venv-motion/bin/python workflows/motion/cli.py preview /path/to/my-film/plan.json \
  --out exports/proof.png --at 0.3 1.3 3.75 4.5
.venv-motion/bin/python workflows/motion/cli.py render /path/to/my-film/plan.json \
  --out exports/film.mp4
.venv-motion/bin/python workflows/motion/cli.py check /path/to/my-film/exports/film.mp4
```

For the full React motion library, use an optional Remotion project (Node 22+):

```sh
.venv-motion/bin/python workflows/motion/cli.py new /path/to/my-react-film \
  --brief "A polished product film in Kurdish" --engine remotion --language ckb
cd /path/to/my-react-film
npm install
npm run check
```

The scaffold includes all library source, `src/reel-kit/ReelText.tsx`, local
English/Kurdish fonts, the brief and beat/credit files. The assistant authors
`src/films/main/Film.tsx` and uses the bundled `scripts/frames.mjs` to preview,
inspect joins and render. Run it through Reel Kit to get GPU drawing, the
measured concurrency and the one-at-a-time slot:
`production.py frames PROJECT render --range 0-449` (any `frames.mjs` command
works). `CINETIC_GL` and `CINETIC_CONCURRENCY` still override it; use
`CINETIC_GL=swangle` when a GPU is unstable. The header of `scripts/frames.mjs` and
`motion_guidance(topic="rendering")` explain those commands. Creation does not
install packages or execute generated film source through MCP. The complete
library was type-checked and all 192 entries had bilingual sampled renders; each new film
still needs aspect-ratio, text, motion and sound review.

For the exact upstream shot, use `--starter jump --format landscape --ink Coral`.
`--format portrait` places the complete native landscape choreography on a
portrait paper canvas; it does not recompose it. For a portrait film designed
from scratch, have the agent author original scenes.

The original project starts empty on purpose. It cannot render until the agent
authors scenes. Output paths are relative to the plan's directory; outputs never
overwrite. Asset paths must resolve within that directory. `--workspace PATH`
sets another asset/output base, useful when rebuilding a plan saved by MCP.

`examples/motion/jump.json` is a five-second reproduction of the actual bundled
reference with original contact effects. Its text is fixed outlined artwork;
`Cobalt`, `Coral` and `Lagoon` change the ink palette. `original.json` demonstrates
original typography, layer keyframes and Cinetic handoffs around that reference.
Neither example automatically becomes a different film when given a new brief.

## MCP workflow

1. `direct_motion_brief(brief="...", language="ckb")` supplies font/direction
   defaults, treatment choices, library candidates and the creative steps.
   `motion_library(query="...", language="ckb")` searches all building blocks.
   `motion_guidance(topic="overview")` explains the engines; `topic="direction"`
   supplies the built-in director workflow
   and this plan schema. Read `topic="effects"` before storyboarding. Type and
   tools references are available too, alongside `library`, `designs`, `camera`,
   `sound`, `kurdish` and `rendering`.
2. `create_motion_project(project="my-film", brief="...")` creates the editable
   brief, plan, director notes, assets and exports directories in the workspace.
3. The assistant authors a concrete plan from the brief, using its own reasoning.
4. `preview_motion_film(plan=..., output="my-film/exports/proof.png", times=[...])`
   returns a rendered contact sheet as an image for inspection.
5. `render_motion_film(plan=..., output="my-film/exports/film.mp4")` saves the MP4
   and a companion `.motion.json` plan. Paths in a plan passed to MCP are relative
   to `REEL_KIT_WORKSPACE`; the result includes this asset base for rebuilding.
6. `review_motion_film(path="my-film/exports/film.mp4", report_folder="my-film/exports/review")`
   checks the decoded export and creates review sheets. Set `silent=true` for an
   intentionally silent movie. Inspect the sheets and listen to the result too.

MCP plans are data, not executable code. Asset paths are confined to the configured
workspace, including symlinks. No remote images, generated source execution or
media uploads are performed. Custom Python/JavaScript authoring requires an agent
with file and terminal access; the MCP-only path uses the declarative renderer.

## Motion plan version 1

```json
{
  "version": 1,
  "width": 1080,
  "height": 1920,
  "fps": 60,
  "scenes": [{
    "kind": "canvas",
    "duration": 3,
    "background": "#faf9f6",
    "elements": [{
      "type": "text",
      "text": "Make it move",
      "x": 540, "y": 900, "size": 110,
      "fill": "#154cf7",
      "keyframes": [
        {"t": 0, "y": 1020, "opacity": 0},
        {"t": 0.5, "y": 900, "opacity": 1, "ease": "arrive"},
        {"t": 1.4, "scale": 1},
        {"t": 1.7, "scale": 0.85},
        {"t": 2.2, "scale": 1.1, "ease": "settle"}
      ]
    }]
  }],
  "audio": {"effects": [{"time": 1.7, "kind": "impact", "volume": 0.3}]}
}
```

Scenes are consecutive. Durations are seconds and must span whole frames at the
chosen frame rate. Omit `kind` for a canvas scene;
`kind="jump"` requires exactly five seconds and optionally `ink`. An incoming
scene can specify `transition` as `cut`, `bands`, `resolution`, `seam`, `matte`,
`ink`, `focus`, `passing` or `light`, and
`transition_seconds` (default 0.3, capped to the scene duration). Non-cut
handoffs use Cinetic's actual compositing functions.
`effect_color` sets the pigment or contact light for ink/light treatments.
Ink exchanges use the actual incoming and outgoing silhouettes. For a bespoke
material simulation or different particle behavior, author custom Studio source.

Elements paint back to front. Coordinates are in output pixels, with the origin
at top left. Each element has `x`, `y`, `scale`, `rotation` (degrees), `opacity`
and `reveal` (horizontal coverage 0–1). These are the six animatable properties.
Defaults are 0 for coordinates/rotation, 1 for scale/opacity/reveal.
Keyframes use scene-relative `t` and strictly increasing times. Properties omitted
from a key do not change their interpolation. The arrival key chooses `ease`:
`linear`, `smooth`, `arrive` or a damped `settle`. Everything is sampled at
absolute time, so seeking and rendering in a different order stay deterministic.

| Element | Data |
| --- | --- |
| `text` | One `text` line, `size`, optional `weight`, `font` (`inter`, `vazirmatn` or local TTF/OTF), `language`, `direction` and `reveal_from`. Centered by visible outlines at x/y. Bidi and HarfBuzz preserve complete runs. |
| `rect` | `width`, `height`, optional corner `radius`. Centered at x/y. |
| `ellipse` | `width`, `height`. Centered at x/y. |
| `path` | `commands`: arrays `['M',x,y]`, `['L',x,y]`, `['Q',cx,cy,x,y]`, `['C',c1x,c1y,c2x,c2y,x,y]`, `['Z']`. Coordinates are relative to the element's x/y. |
| `image` | Local `src` PNG/JPEG/WebP, `width`, `height`. Centered at x/y. |

Use six-digit hex `fill`, optional `stroke` and `stroke_width`. `fill="none"`
allows stroke-only paths. Top-level `language`/`direction` provide text defaults;
elements can override them. Arabic-script copy automatically uses bundled
Vazirmatn; Latin copy uses Inter. A reveal runs from the right on RTL text unless
`reveal_from="left"` is specified. See [Kurdish details and limits](KURDISH.md)
for mixed scripts, ZWNJ, single-line outlines and the browser paragraph fallback.

Optional `audio` contains local `music`, `start` (source seconds), `volume`
(0–2), and `effects` with film-absolute `time`, `kind` (`tick`, `whoosh`, `impact`)
and `volume` (0–1). Original effects are synthesized. Music requires a supplied
file and its own rights/credits; the Cinetic catalog does not bundle recordings.
Audio is mixed to AAC stereo 48 kHz with loudness normalization and peak headroom.
Always measure the encoded master and listen before publishing. Omit `audio`
for a silent film. There is no automatic narration or music generation.

## Full custom source

An original `film.py` can import the bundled tools without installing a plugin:

```python
from pathlib import Path
import sys
REEL_KIT = Path('/path/to/reel-kit')
sys.path.insert(0, str(REEL_KIT / 'vendor/cinetic/skills/cinetic-studio/scripts'))
sys.path.insert(0, str(REEL_KIT / 'workflows/motion'))
import stage, fx, lettering, motion_text

# Use motion_text.shape for complete bidi runs and preserved glyph association.
# motion_text.shape('.../Vazirmatn.ttf', 'سڵاو کوردستان',
#                   axes={'wght':450}, direction='rtl', language='ckb')

# scene(t, frame) returns a uint8 RGB NumPy image.
# stage.render(scene, 'film.mp4', seconds=12, width=1080, height=1920, fps=60)
```

See the bundled skill's effect and typography guides for shaped letter clusters,
ink transfer, measured handoffs, masks, listening comparisons and review. The
entire Studio folder is kept intact and its MIT license is retained. Jump's
native source is in `vendor/cinetic/examples/jump`. Upstream credits are in
`vendor/cinetic/UPSTREAM.md`; the showcase film and its third-party assets are
not included.

## Live scenes and verification

Short or detailed English/Sorani prompts reach the same authoring workflow.
The director plans subject actions and state changes inside scenes, alongside
camera moves and transitions. Generated projects include live `SceneFrame`
canvases and optional original `ActiveScene` artwork; no freezing is needed
to place a scene inside a phone, panel or camera layer. `review_content_motion`
checks fixed interior regions of a locked-camera proof. It does not judge meaning
or remove camera motion.

[Browse the bilingual audit](../../examples/motion/exports/full-audit/audit/index.html)
or [watch the silent live-interior proof](../../examples/motion/exports/living-scenes/exports/film-4e43b3ae0735.mp4).
Coverage and reproduction steps are in [VALIDATION.md](VALIDATION.md).

New prompt jobs include [the living-cinema production standard](recipes/living-cinema.md)
and `CinematicSequence.tsx`. This carries the Film Foundry promo's construction
into new projects: subject actions, stable scene clocks through cinematic
handoffs, internal-motion proofs, shaped text, score and final decoded review.
An ordinary description gets cinematic direction by default; explicit other
styles take precedence. The assistant authors a new film around the subject.
The 84-second promo is a reference for construction, not a fixed template.

> Make a promo for my coffee brand. Show the beans becoming a finished cup.

> پرۆمۆیەک بۆ براندی قاوەکەم دروست بکە؛ دانەکانی قاوە بکە بە کوپێکی ئامادە.

## Different brands, original films

Describe the brand and what should happen in Kurdish or English. New jobs include
[brand direction](recipes/brand-direction.md), an assistant-authored brand plan
and a generic `MorphSurface` helper for changing 3D geometry. Choose physical,
digital, graphic or footage construction as appropriate. Brand assets and explicit
style/timing constraints take priority. The coffee example supplies construction
lessons; it does not supply the objects or look for unrelated brands.

Examples: “Make a skincare promo where liquid ribbons become a serum bottle”,
“Show sound waves becoming headphones”, or “Explain my app by turning scattered
tasks into a finished project”. Supply the real name, assets or exact product
when those details matter. The connected assistant directs and authors each film,
then delivers editable source and the reviewed video; no embedded model or
universal creative-quality guarantee is implied.
