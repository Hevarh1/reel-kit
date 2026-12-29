<div align="center">

# Reel Kit

### Describe the idea. Direct the motion. Keep the source.

Create original animated films, brand promos and vertical reels with a coding assistant—or use the editing tools directly.

**Kurdish Sorani + English · Cinematic motion · Footage editing · Local rendering**

[Quick start](#quick-start) · [**Browse every style**](#choose-your-style) · [See it in motion](#see-it-in-motion) · [Example prompts](#describe-what-you-want) · [MCP setup](#connect-an-assistant-with-mcp) · [Documentation](#documentation)

</div>

Reel Kit brings together creative direction, animation, footage editing, typography, sound and export review. Start with a description, supplied clips, a talking-head recording, or a mixture of them. A connected coding assistant can author an original film, render it locally, inspect the result and return the video with editable source.

The motion workflow includes **Cinetic Studio, the complete 192-entry Cinetic Remotion library, 22 Studio tools and techniques**, and Reel Kit's bilingual text, live-scene and geometry helpers. You do not need to know their API names to describe a video.

**How the AI part works:** your connected coding assistant interprets the brief and writes the film. Reel Kit provides the tools and production workflow. It is a code-driven toolkit—not a hosted video generator, an embedded language model or a standalone chat editor. Full custom films require an assistant with file and terminal access; developers can author the source themselves.

## See it in motion

<table>
<tr>
<th>Coffee beans → ceramic cup</th>
<th>Different brands, different transformations</th>
</tr>
<tr>
<td align="center"><img src="docs/coffee-transformation.gif" width="230" alt="Moving coffee beans converge and transform into the surface of a ceramic cup, with joined Kurdish text above"></td>
<td align="center"><img src="docs/brand-transformations.gif" width="460" alt="A skincare ribbon becomes a serum bottle beside sound rings transforming into headphones; English and Kurdish text accompany the distinct examples"></td>
</tr>
</table>

These previews come from locally rendered, editable source. The coffee sequence is an excerpt from a 28-second original concept promo; the skincare and audio examples are short, silent integration proofs. Their subjects change shape inside the scene—the camera is not just moving over a still image. The brand treatments are original concepts, not captures of real products.

Explore the [coffee project's source and credits](promo/coffee-copper-ckb/CREDITS.md), the [long Reel Kit showcase source](promo/film-2943dd328d10/src/films/main/Film.tsx), or the [verification record](workflows/motion/VALIDATION.md). Generated full-resolution movies, dependencies and detailed review captures stay local and are excluded from Git.

## Choose your style

You don't need to know any effect names. **Look first, then pick.**

### ▶ [Open the live gallery](https://hevarh1.github.io/reel-kit/)

299 choices, 293 with moving previews. Search, filter, play, pick, then copy a ready-made prompt.

<a href="https://hevarh1.github.io/reel-kit/"><img src="docs/gallery/showcase/picker.jpg" alt="The gallery: preview cards with two styles picked and a prompt box at the bottom"></a>

1. **Watch** — hover to play, click to enlarge.
2. **Pick** — press **Add to picks** on anything you like.
3. **Create** — type your idea, press **Copy prompt** and paste it into your coding assistant.

### A full film made from these pieces

<p align="center"><img src="docs/gallery/showcase/ticket-drop.webp" width="720" alt="TicketDrop film: kinetic headline, spinning ticket, checkout, payment ripple, stadium seats filling and a sold-out burst"></p>

### A taste of each category

**[Text & type](docs/gallery/CATALOG.md#text--type)** — `PriceRoll` · `Odometer` · `DropWord` · `FaceCycle`

![Animated text previews](docs/gallery/showcase/text.webp)

**[Transitions](docs/gallery/CATALOG.md#transitions)** — `BandWipe` · `CapsuleBurst` · `GrowIris` · `PixelStair`

![Transition previews](docs/gallery/showcase/transitions.webp)

**[Effects](docs/gallery/CATALOG.md#effects)** — `SoldOutBurst` · `SeatSweep` · `ShimmerText` · `PenMarks`

![Effect previews](docs/gallery/showcase/effects.webp)

**[Camera moves](docs/gallery/CATALOG.md#camera)** — `DepthField` · `FloorTilt` · `RackFocus` · `TiltScroll`

![Camera move previews](docs/gallery/showcase/camera.webp)

**[UI & product](docs/gallery/CATALOG.md#ui--product)** — `Checkout` · `PhoneDrop` · `BentoFly` · `ChatThread`

![UI and product previews](docs/gallery/showcase/ui.webp)

**[Objects & 3D](docs/gallery/CATALOG.md#objects--3d)** — `TicketFan` · `FoilKnot` · `OrbitRing` · `SquareTunnel`

![3D object previews](docs/gallery/showcase/objects.webp)

**[Backgrounds](docs/gallery/CATALOG.md#backgrounds)** — `HalftoneField` · `OrbitLines` · `IsoFloor` · `CinematicWorld`

![Background previews](docs/gallery/showcase/backgrounds.webp)

**[Design layouts](docs/gallery/CATALOG.md#design-layouts)** — `Drafting` · `Ember` · `Cream` · `Frost`

![Design layout previews](docs/gallery/showcase/design.webp)

The same choices work from the terminal and MCP:

```sh
.venv/bin/python workflows/motion/cli.py browse ripple
.venv/bin/python workflows/motion/cli.py browse --group "Text & type" --limit 60

.venv/bin/python workflows/motion/cli.py make "A launch film for my coffee brand" \
  --workspace ../reel-kit-projects --project coffee \
  --pick RippleHandoff --pick KineticWords
```

Over MCP, call `browse_styles` and pass the chosen ids as `picks` to `start_motion_film`. Picks guide the direction; the assistant still authors a film around your idea. Offline, open `docs/gallery/index.html` from your clone.

### The Atlas collection

Fifteen components in [`workflows/motion/recipes/atlas`](workflows/motion/recipes/atlas), rebuilt for Remotion from the Atlas Stripe motion study: kinetic words, price and number rolls, a wordmark reveal, a 3D ticket stack and ring, checkout card, ripple check, seat sweep, "sold out" slam, particle burst, three transitions and the complete 12.5-second `TicketDrop` film. Pass your own copy and colors. The untouched original is in [`vendor/atlas`](vendor/atlas/NOTICE.md).

### Signals

Two components in [`workflows/motion/recipes/signals`](workflows/motion/recipes/signals) for AI and data stories. `ShaderOrb` is a glowing assistant orb that listens, thinks, searches, creates and speaks on cue, and can follow a voice recording's level. `SankeyFlow` turns your nodes and links into a chart whose bars and totals fill as the flow reaches them, with Kurdish and right-to-left labels. They are adapted from [OrbUI](https://github.com/designeraashish/orbui) and [beUI](https://github.com/starc007/ui-components), both MIT.

To rebuild the previews after changing a component, run [`build.py`](workflows/motion/gallery/build.py), then [`showcase.py`](workflows/motion/gallery/showcase.py) for the images above.

## What you can make

| Start with | Build | Where to begin |
| --- | --- | --- |
| An idea or brand description | An original promo, explainer, launch film or motion sequence with a script, changing subjects, transitions and sound | [Prompt-to-motion workflow](workflows/motion/README.md) |
| Product or brand assets | A film around the actual identity, materials, interface or useful transformation | [Brand direction](workflows/motion/recipes/brand-direction.md) |
| Several video clips | A vertical montage with trim points, framing, a visual look, music and supplied SRT captions | [General reels](workflows/general/README.md) |
| A person speaking to camera | A clean speech edit, word-timed captions, callouts, diagrams and supporting graphics | [Talking-head workflow](workflows/talking-head/README.md) |
| An existing edit | Animated visual beats, titles, panels, diagrams, 3D objects and other overlays | [Overlay themes and components](workflows/overlay-themes.md) |

The workflows can be combined. For example, assemble supplied footage, insert an original product transformation, then add captions and a scored closing shot.

## Describe what you want

From this checkout, ask your coding assistant to use Reel Kit. Short descriptions work; detailed direction is welcome too.

> Make a cinematic Kurdish promo for my coffee brand. Have the beans tumble, gather and transform into a cup. Choose the style and sound, and deliver the finished vertical video.

> پرۆمۆیەکی سینەمایی بۆ براندی قاوەکەم بە کوردی دروست بکە. دانەکانی قاوە بجووڵێنە و بیانگۆڕە بۆ کوپێک. شێواز و دەنگەکە خۆت هەڵبژێرە.

> Create a skincare launch film where liquid ribbons become a serum bottle. Use my logo, a pale lavender palette and English copy. Keep it under 20 seconds.

> Show sound waves becoming headphones, with a close-up of the finished product. Use Kurdish typography and strong transitions, but leave time to read.

> Explain my app by turning scattered tasks into a finished project. Use the supplied screenshots and show real state changes inside the interface.

> Combine these travel clips into a vertical reel. Use a warm look, my music and captions.srt, with a simple title at the opening.

For an exact product or existing brand, include the name, logo, packaging, screenshots, footage or other assets that matter. State any required copy, duration, aspect ratio, colors or restrictions. When the direction is open, the assistant chooses a treatment and creates original concept artwork, recording reconstructions in the credits.

**The coffee promo is an example, not a template.** New briefs get subject-specific objects, actions, materials, copy, pacing and sound. Physical products, digital services, graphic stories and footage can use different construction methods. Explicit style requests take priority over the default cinematic direction.

## Quick start

### 1. Install the tools

| Requirement | Purpose |
| --- | --- |
| Python 3.10+ | Editing scripts, MCP server and Studio tools; motion dependencies need compatible platform wheels |
| FFmpeg + FFprobe | Media processing, encoding, audio measurement and export checks |
| Node.js + npm | Browser graphics and full Remotion projects; use Node 22+ for the motion workflow |
| A browser runtime | Playwright Chromium for footage graphics; the production runner installs Remotion's matching Headless Shell |
| A coding assistant with file/terminal access | Interpreting descriptions and authoring full original films; optional if you write the source yourself |

The motion integration was tested with Python 3.14 and Node 26 on macOS. Other systems need compatible dependency wheels and browser support. FFmpeg must include the `ass` filter for SRT captions.

```sh
git clone https://github.com/Hevarh1/reel-kit.git
cd reel-kit

python3 -m venv .venv
.venv/bin/python -m pip install -r mcp_server/requirements.txt -r workflows/motion/requirements.txt
.venv/bin/python -m playwright install chromium

(cd graphics && npm install)
```

Install FFmpeg/FFprobe separately with your operating system's package manager. On Windows, replace `.venv/bin/python` with `.venv\Scripts\python.exe`; adjust shell syntax as needed. For a footage-only setup or dependency details, see the [MCP installation guide](mcp_server/README.md#install) and [motion setup](workflows/motion/README.md#setup).

### 2. Choose your entry point

**With a coding assistant:** open this repository and ask it to use Reel Kit with your brief. [AGENTS.md](AGENTS.md) and the [motion skill](skill/motion.md) describe the end-to-end workflow. Keep personal media and finished films in a separate project directory.

**With MCP:** configure the [local server](#connect-an-assistant-with-mcp) so your assistant can discover Reel Kit's tools. Full custom source still uses the coding assistant's file and terminal tools.

**From the CLI:** create a motion job for your assistant—or for yourself to author:

```sh
mkdir -p ../reel-kit-projects

.venv/bin/python workflows/motion/cli.py make \
  "Make a cinematic promo for my skincare brand in Kurdish" \
  --workspace ../reel-kit-projects --project my-brand
```

`make` creates a production job and returns its commands. It does not generate a finished movie by itself. The assistant fills the brand/beat plan, authors the film, makes a moving proof, adds sound, renders and reviews the result.

### 3. Produce and review the film

A typical full-source job follows this sequence:

```sh
# Install this project's Node dependencies and matching browser once.
.venv/bin/python workflows/motion/production.py setup ../reel-kit-projects/my-brand

# The assistant authors brand-plan.json, BEATS.md and src/films/main/Film.tsx.
# Render a moving proof after that source exists.
.venv/bin/python workflows/motion/production.py render ../reel-kit-projects/my-brand --proof

# After inspecting the proof, render and review the complete film.
.venv/bin/python workflows/motion/production.py render ../reel-kit-projects/my-brand
```

The production runner type-checks the project, renders with the matching browser, masters composed audio and runs decoded export checks. It rejects the untouched starter. Visual and sound judgment remain part of the job: an empty error list is not a guarantee of good direction. The assistant should deliver the **playable MP4, editable source and asset/music credits**, not stop at a scaffold.

Motion projects default to portrait **1080 × 1920 at 60 fps**. The format, story and length should follow your brief. See the [production guide](workflows/motion/README.md) for proof ranges, custom scenes and rebuilding.

## Connect an assistant with MCP

Create a media/project folder outside the repository. Add this local stdio server to your MCP-compatible client, replacing the absolute paths:

```json
{
  "mcpServers": {
    "reel-kit": {
      "command": "/absolute/path/to/reel-kit/.venv/bin/python",
      "args": ["/absolute/path/to/reel-kit/mcp_server/server.py"],
      "env": {
        "REEL_KIT_WORKSPACE": "/absolute/path/to/reel-kit-projects"
      }
    }
  }
}
```

Install dependencies into the same Python environment that runs the server. Restart the connection after installation or an update. The exact configuration location depends on your client.

| Tool | Use it for |
| --- | --- |
| `start_motion_film` | Start a complete description-to-film job, including brand direction and the production handoff |
| `browse_styles` | Search every animation and style, with preview files, and collect ids to pass as `picks` |
| `direct_motion_brief` | Get language, treatment, subject and production guidance without creating a project |
| `motion_library` / `motion_guidance` | Find building blocks and read the bundled direction, language and rendering guides |
| `create_motion_project` | Scaffold a Studio plan or full Remotion project |
| `preview_motion_film` / `render_motion_film` | Preview or render concrete Studio data plans |
| `review_motion_film` / `review_content_motion` | Inspect exports and changing content in selected fixed scene regions |
| `inspect_video` / `list_styles` / `render_reel` | Inspect footage, discover looks and render a montage with captions or visual beats |

The `make_video` MCP prompt exposes the same original-film workflow in clients that support prompt templates. A data-only MCP client can render Studio plans, but cannot execute the full Remotion/custom-source workflow by itself. See [MCP setup, tools and boundaries](mcp_server/README.md).

## Motion that develops inside the scene

A camera move or an animated frame can support a shot, but the subject should do something meaningful: assemble, deform, pour, reveal information, change state or produce a result. Each new project includes guides and reusable helpers for that construction.

| Helper | What it provides |
| --- | --- |
| `ReelText` | Whole shaped Sorani/English text runs, local fonts and explicit reading direction |
| `SceneFrame` | A live nested canvas with its own dimensions and local time |
| `CinematicSequence` | Native iris, polygon and whip handoffs with continuous shot-local clocks |
| `MorphSurface` | Subject-independent parametric 3D geometry, with fresh normals and visibility bounds |
| `ActiveScene` | Optional original assembly, flow, terrain and network artwork for suitable scenes |
| `review_content_motion` | Pixel-change evidence inside selected fixed regions of a camera-locked proof |

The geometry helper does not contain a coffee cup or a fixed product model. The assistant authors the starting form, intermediate action and result for each subject. Pixel measurements help locate static passages; they do not judge meaning or creative quality.

The bundled Cinetic library covers **typography, transitions, effects, camera moves, UI, host surfaces, objects, backgrounds and design presets**. [Browse the capabilities](workflows/motion/CAPABILITIES.md), [search from the CLI](workflows/motion/README.md#cli), or read the [living-cinema](workflows/motion/recipes/living-cinema.md) and [brand-direction](workflows/motion/recipes/brand-direction.md) guides.

## Footage, captions and visual styles

The footage tools work independently of original motion films. Mix the layers that fit your edit:

| Layer | Choices | What it controls |
| --- | --- | --- |
| Reel looks | 10 | Footage grade, framing, accents and short clip-boundary fades/flash treatments |
| Animated visual beats | 10 | Timed kinetic type, orbit graphics, diagrams, editorial titles, broadcast, scrapbook, terminal, comic, spotlight and stack compositions |
| Overlay themes | 15 | The appearance of supported captions, panels and callouts |
| SRT caption styles | 12 | Subtitle typography and placement; word-timed animation uses the separate transcript workflow |

**Reel looks** — `cinematic` · `travel` · `retro` · `noir` · `neon` · `scrapbook` ([all 10](docs/gallery/CATALOG.md#footage-looks))

![Animated footage look previews](docs/gallery/showcase/looks.webp)

**Visual beats** — `kinetic` · `orbit` · `diagram` · `broadcast` · `terminal` · `comic` ([all 10](docs/gallery/CATALOG.md#visual-beats))

![Animated visual beat previews](docs/gallery/showcase/beats.webp)

**Overlay themes** — `flow` · `punch` · `cyber` · `luxury` · `comic` · `scrapbook` ([all 15](docs/gallery/CATALOG.md#overlay-themes))

![Animated overlay theme previews](docs/gallery/showcase/themes.webp)

**Caption styles** — `clean` · `karaoke` · `neon` · `boxed` ([all 12](docs/gallery/CATALOG.md#caption-styles))

![Caption style previews](docs/gallery/showcase/captions.webp)

Looks do not automatically select the best shots or cut to a musical beat. Visual beats are overlays, not overlapping transitions between source clips. SRT does not contain word timings: `karaoke` is a caption look, not word-by-word highlighting. Transcription is supplied separately.

### Assemble a reel from clips

Copy [the edit manifest](workflows/general/example.json) to your project folder, set its clip paths/trim times and optionally add music or captions. Paths inside the manifest are relative to that file.

```sh
.venv/bin/python workflows/general/render.py /path/to/edit.json \
  --look cinematic --out /path/to/finished-reel.mp4
```

The CLI overwrites its output path; the MCP tool refuses an existing output. The montage workflow defaults to 30 fps unless configured otherwise. Read the [manifest format and limitations](workflows/general/README.md) before a longer edit.

<a id="the-full-workflow"></a>
<a id="3d-scenes"></a>

### Edit a talking-head video

Clean the speech edit, transcribe the **clean audio**, proofread the transcript, build word-timed chunks, author the graphics timeline, composite and polish the soundtrack. The footage workflow includes cuts, pause/word-ending handling, caption corrections, RGB/alpha rendering, overlays and export checks.

The detailed commands, 3D examples and configuration reference are in the [talking-head and graphics reference](docs/talking-head-reference.md). The [skill](skill/SKILL.md) explains the staged review workflow for speaker edits.

<p align="center">
<img src="docs/flow_sorani.gif" width="260" alt="Sorani talking-head captions with paper and drawn graphics">
<img src="docs/night_english.gif" width="260" alt="English captions with dark motion graphics">
</p>

### Try the Sorani graphics demo without footage

On a fresh checkout, load the included demo configuration and generate a contact sheet:

```sh
cp graphics/example/ckb/config.js graphics/config.js
cp graphics/example/ckb/timeline.js graphics/timeline.js

.venv/bin/python subs/chunks.py graphics/example/ckb/transcript.json graphics/work \
  --fixes subs/fixes.ckb.example.json --sizes 3,2,2,3,2,2,3,1,2

(cd graphics && ../.venv/bin/python shot.py work/demo-sheet.jpg 0.1 2 4 5.5 7.9 10.2 11.4)
```

English examples, configurable palettes, true 3D overlays and custom timelines are documented in the [graphics reference](docs/talking-head-reference.md).

## Kurdish Sorani and English

Motion jobs infer the requested **output language**, so an English prompt can request a Kurdish film and a Kurdish prompt can request English. Sorani uses the bundled **Vazirmatn** face with RTL layout; English uses **Inter** with LTR layout. Mixed brand names and numbers keep their intended direction.

Joined Kurdish text must remain shaped as words/runs. Reel Kit adapts legacy character-based treatments, measurement, raster text and caret placement instead of separating Arabic-script letters into disconnected spans. Footage caption corrections and text direction are configurable too.

The tested pair is Inter/Vazirmatn. Other fonts and scripts need their own render review. Proofread actual copy, inspect the exported text and check your platform's overlays. The [Kurdish guide](workflows/motion/KURDISH.md) explains the language paths and tested limits; the [placement guide](workflows/overlay-themes.md#instagram-safe-areas) covers conservative safe areas.

## Review, privacy and practical limits

**Review before sharing.** Inspect intermediate transformations, reading windows and scene handoffs, not only the final still. Use the export reports for size, cadence, color and audio, and watch/listen to the completed movie. Keep important copy away from platform UI; safe areas are approximate.

**Render locally.** The Reel Kit MCP server processes files on your machine and does not upload media. Your assistant, its provider and other tools have their own data handling. Initial package/browser installation needs network access; optional external assets retain their own terms. Workspace path checks are guardrails, not an operating-system sandbox. [Privacy details](mcp_server/README.md#privacy).

**Plan for rendering time.** 3D, effects, motion blur and high-resolution films take longer and need temporary disk space. Remotion setup uses a matching browser; the production workflow uses one graphics worker because arbitrary system-browser rendering produced artifacts during verification.

**Use the right expectations.** This is a toolkit with an assistant-directed source workflow. It does not bundle speech-to-text, a model subscription, automatic footage selection or a guarantee of equal creative quality for every prompt. Actual product fidelity depends on the assets and direction provided. Original-film and talking-head workflows have different review stages.

## Documentation

| Guide | Contents |
| --- | --- |
| [Style gallery](docs/gallery/CATALOG.md) | A moving preview and id for each animation, look, theme and caption style |
| [Motion production](workflows/motion/README.md) | Setup, prompt jobs, Studio plans, custom Remotion source, CLI and rendering |
| [Capabilities](workflows/motion/CAPABILITIES.md) | Both Cinetic toolchains, categories and authoring paths |
| [Brand direction](workflows/motion/recipes/brand-direction.md) | Identity, subject action, transformation and renderer choices |
| [Living cinema](workflows/motion/recipes/living-cinema.md) | Evolving content, live scenes and continuous clocks |
| [Kurdish typography](workflows/motion/KURDISH.md) | Shaping, fonts, bidi and compatibility adaptations |
| [MCP server](mcp_server/README.md) | Tools, client configuration, workspace behavior and privacy |
| [General reels](workflows/general/README.md) | Footage manifest, trimming, framing, music and SRT captions |
| [Talking-head reference](docs/talking-head-reference.md) | Detailed speech-editing, graphics, sound and 3D commands |
| [Overlay design library](workflows/overlay-themes.md) | Themes, components, visual beats and placement |
| [Verification record](workflows/motion/VALIDATION.md) | Tests, render evidence and the limits of sampled coverage |

### Repository map

```text
workflows/motion/    Direction, library, adapters, project creation and production
vendor/cinetic/     Bundled upstream source, references and license notices
vendor/atlas/       Original Atlas motion study (not covered by MIT)
docs/gallery/       Preview clips, offline picker and catalog
mcp_server/         Local assistant tools
workflows/general/  Footage montage renderer
cut/  subs/         Speech editing and word-timed captions
graphics/ compose/  Browser graphics, 3D and compositing
sound/ qa/          Voice/music processing and export inspection
examples/ promo/    Example source and editable promo projects
docs/               Public previews and guides
```

Generated movies and detailed audit captures are not included in a fresh clone. The tracked source and build instructions are the starting point for rebuilding examples.

## Verification and contributing

The [verification record](workflows/motion/VALIDATION.md) documents all **192 Cinetic entries in 384 sampled English/Sorani cases**, execution checks for **22 Studio techniques**, brand-independent proof renders and geometry/clock regressions. This is sampled compatibility evidence, not certification of every prop combination, font or future film.

Run the motion/MCP regression suite from the repository root:

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_motion*.py'
```

For graphics changes, also run the browser render-order check:

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_split_render.py'
```

For the footage tools (machine sizing, render parts, composite, delivery check):

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_footage_tools.py'
```

Contributions are welcome. Keep Cinetic's vendored source unchanged; put integration changes in `workflows/motion/`. Include a focused regression or rendered example for behavior changes, retain asset/license credits and explain what was visually checked. Please keep personal media, browser downloads, environments, dependencies and generated render folders out of Git.

Found a problem or have an example to share? [Open an issue](https://github.com/Hevarh1/reel-kit/issues) with the command or prompt, platform/runtime versions and a small reproduction. Avoid including private footage or credentials.

## Credits and license

Reel Kit is released under the [MIT license](LICENSE), **except [`vendor/atlas`](vendor/atlas/NOTICE.md)**. That folder is the Atlas motion study, included with permission; it is not MIT-licensed. It contains the Stripe wordmark, which belongs to Stripe, Inc.; Reel Kit is not affiliated with or endorsed by Stripe, so don't use the wordmark in your own films.

Reel Kit also bundles [Cinetic by Leonxlnx](https://github.com/Leonxlnx/cinetic) under its included MIT notices; see [upstream provenance](vendor/cinetic/UPSTREAM.md) and [motion credits](workflows/motion/CREDITS.md).

Dependencies and assets retain their own licenses. In particular, full Remotion projects are subject to [Remotion's license and terms](https://www.remotion.dev/docs/license); Reel Kit's MIT license does not replace those terms. Bundled Inter/Vazirmatn and the credited example fonts retain their Open Font Licenses. Music catalogs link to recordings with individual licenses; original synthesized scores are credited with their projects.

The footage tools draw inspiration from [tscaps](https://github.com/francozanardi/tscaps), [CapCut Agentic](https://github.com/adnanemed/capcut-agentic), [Kerf](https://github.com/kamalivaturi/kerf) and [OpenCut](https://github.com/kuntokinte/opencut). Thanks to the creators building open video tools.
