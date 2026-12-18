<div align="center">

# Reel Kit

### Your footage. Your ideas. Your edit.

Turn prompts, clips and conversations into films with motion, captions and sound, directed by your AI assistant.

[Get started](#get-started) · [See what you can make](#make-it-move) · [Connect an AI assistant](#connect-an-ai-assistant) · [Explore the workflows](#choose-your-workflow)

<p>
  <img src="docs/flow_sorani.gif" width="240" alt="Animated Sorani captions and drawn graphics demo">
  <img src="docs/night_english.gif" width="240" alt="Animated English captions and motion graphics demo">
</p>

</div>

Reel Kit is an open-source, code-driven toolkit for Reels, Shorts, and other vertical videos. Start with an idea for an original animated film, a collection of clips, a talking-head recording, or a mix of them. Your coding assistant can direct an original motion sequence with the built-in Cinetic Studio tools, or assemble footage and layer in motion that fits the story.

**Work locally.** The MCP server runs on your computer and does not upload your video files. Your assistant may share the conversation, filenames, or metadata with its provider depending on its settings. [Read the privacy details.](mcp_server/README.md#privacy)

## Make it move

Pick a look for the footage. Choose a caption treatment. Then add visual moments where they matter:

| Create | What it does |
|---|---|
| **A film from a prompt** | Give your coding assistant a brief. It authors the script, original scenes and sound, using the bundled Cinetic Studio tools, then renders an editable film. No footage is required. |
| **A complete reel** | Combine clips, trim them, frame them vertically, mix music, and export a 1080 × 1920 video. |
| **A visual look** | Choose from 10 reel looks, including cinematic, travel, noir, scrapbook, product, and broadcast-inspired news. |
| **A motion sequence** | Add kinetic type, orbiting graphics, drawn diagrams, paper notes, a terminal, comic bursts, spotlights, and more. |
| **Captions** | Apply one of 12 SRT caption styles, or use the word-timed animated caption workflow. |
| **A cleaner conversation** | Use the talking-head tools to select takes, shorten pauses, polish voice audio, and add graphics. |

The visual beats are timed overlays you can combine throughout a video. The general reel looks change color, framing, accents, and clip-boundary fades. They don't automatically choose shots or cut to music. The MCP workflow accepts an existing SRT file; it doesn't transcribe speech for you.

## The design library

Mix a **reel look** for the footage with an **animated visual beat**, an **overlay theme**, and a **caption style**. Each category controls a different part of the edit.

### 10 reel looks

These change the footage treatment and add a matching default caption style. Select one with `--look` or ask your assistant to use it.

![Preview of all ten reel looks on an illustrated landscape](docs/design-preview-reel-looks.png)

| Look | Visual direction |
|---|---|
| `cinematic` | Warm, muted color, grain, cinema bars, and fades |
| `travel` | Bright, warm footage in an airy cream frame |
| `energetic` | Vivid contrast, colored edges, and flash cuts |
| `documentary` | Muted color, vignette, and a fine frame |
| `retro` | Faded warmth, grain, an inset frame, and flashes |
| `noir` | High-contrast monochrome with cinema bars |
| `neon` | Cool color with cyan and magenta framing |
| `scrapbook` | Soft warmth, a paper mat, and tape accents |
| `product` | Bright footage in a clean, neutral frame |
| `news` | Cool broadcast-inspired bars and graphic rules |

### 10 animated visual beats

These are different timed compositions—not just color changes. Combine them at different moments in the same video. The MCP server can render them over your footage.

![Animated preview of all ten visual beats on an illustrated landscape](docs/design-preview-visual-beats.gif)

| Beat | Visuals and motion |
|---|---|
| `kinetic` | Oversized typography slams in from the side |
| `orbit` | Elliptical tracks and an orbiting dot reveal a title |
| `diagram` | A curved path draws itself between nodes |
| `editorial` | A chapter number and serif title wipe on |
| `broadcast` | A live tag and lower-third bars wipe into view |
| `scrapbook` | A tilted paper note, tape, and star drop in |
| `terminal` | A console reveals text with a blinking cursor |
| `comic` | A burst and outlined lettering slam across the frame |
| `spotlight` | A circular mask reveals a focused area and title |
| `stack` | Colored cards drop into a layered stack |

### 15 overlay themes

Themes restyle supported panels, callouts, and captions. They can be used with footage of any kind in the graphics workflow.

![Preview of all fifteen overlay themes on an illustrated landscape](docs/design-preview-overlay-themes.jpg)

| Theme | Character |
|---|---|
| `flow` | Soft paper and drawn lines |
| `night` | Dark cards and neon glow |
| `punch` | Heavy type and highlighter accents |
| `editorial` | Serif typography and warm editorial accents |
| `broadcast` | Bold news-inspired blocks |
| `creator` | Bright, bold creator-style callouts |
| `cyber` | Glowing sci-fi outlines |
| `terminal` | Monospace text and console-inspired graphics |
| `scrapbook` | Warm paper-inspired cards and dotted textures |
| `luxury` | Refined serif typography and gold accents |
| `sport` | High-contrast, italic, energetic type |
| `education` | Rounded cards and clear instructional colors |
| `wellness` | Gentle greens and soft rounded cards |
| `comic` | Dotted textures and bold, bright emphasis |
| `monochrome` | Restrained black-and-white treatment |

### 12 caption styles

![Preview of all twelve caption styles](docs/design-preview-captions.png)

`clean` · `karaoke` · `bold` · `minimal` · `neon` · `editorial` · `typewriter` · `boxed` · `pop` · `documentary` · `headline` · `pastel`

These are SRT caption treatments. `karaoke` is a yellow look, not word-by-word animation; the separate word-timed workflow can animate transcript-based captions.

## Choose your workflow

- **[Prompt to motion →](workflows/motion/README.md)** Direct original films with built-in Cinetic Studio and the complete 192-entry Remotion library: typography, transitions, camera moves, objects, UI, backgrounds and designs. Includes tested Kurdish/English text paths, scene plans through MCP and custom animation source through coding agents. Describe what you want in Kurdish or English: new prompt jobs include cinematic handoffs, continuous live-scene timelines and internal subject motion, with explicit style requests preserved. [Bilingual audit](examples/motion/exports/full-audit/audit/index.html) · [motion proof](examples/motion/exports/living-scenes/exports/film-4e43b3ae0735.mp4).
- **[General reels →](workflows/general/README.md)** Combine footage for a product launch, trip, event, screen recording, or anything else.
- **[Talking-head videos →](workflows/talking-head/README.md)** Clean up speech and build a word-timed edit around a speaker.
- **[Animated overlays →](workflows/overlay-themes.md)** Explore themes, visual beats, components, and Instagram placement guidance.
- **[Local MCP server →](mcp_server/README.md)** Give a compatible AI assistant tools to inspect clips and render a reel.

The tools can be used together: assemble a reel first, then add visual beats or build a custom graphics timeline over the result.

### Start with an idea

From this checkout, just ask your connected coding assistant:

> Make a cinematic 15-second promo for my app in Kurdish.

> پرۆمۆیەکی سینەمایی ١٥ چرکەیی بۆ ئەپەکەم بە کوردی دروست بکە.

The new `start_motion_film` entry point carries the request through an original script, Cinetic camera/depth/transitions, a moving proof, sound, rendering and review. It chooses fonts and text direction from the requested output language. The production runner uses Remotion’s matching headless browser, masters composed audio and checks the decoded export. The assistant finishes the video; a project scaffold is not delivery.

The assistant interprets the brief, chooses a treatment and creates the film; the local toolkit does not run its own language model. Studio and the full Remotion kit are bundled in `vendor/cinetic`, so no separate plugin is needed. Install the optional [motion dependencies](workflows/motion/README.md#setup) first. The MCP server exposes brief direction, library search, project creation, visual previews and film rendering. Full Remotion and custom-source authoring use a coding agent with file and terminal access. See the [capability review](workflows/motion/CAPABILITIES.md) and [Kurdish verification guide](workflows/motion/KURDISH.md).

## Get started

You'll need **Python 3.10+**, **FFmpeg and FFprobe**, **Node.js/npm**, and an MCP-compatible assistant if you want to use the server. FFmpeg needs the `ass` filter for SRT captions. From a terminal:

```sh
git clone https://github.com/Hevarh1/reel-kit.git
cd reel-kit
python3 -m venv .venv
.venv/bin/python -m pip install -r mcp_server/requirements.txt
.venv/bin/python -m playwright install chromium
(cd graphics && npm install)
```

On Windows, use `.venv\Scripts\python.exe` in place of `.venv/bin/python`. For the talking-head tools, install the additional dependencies listed in [Requirements](#requirements).

### Connect an AI assistant

Create a folder **outside the repository** for your footage and output. Add this local server to your assistant's MCP configuration, replacing the paths with absolute paths on your computer:

```json
{
  "mcpServers": {
    "reel-kit": {
      "command": "/absolute/path/to/reel-kit/.venv/bin/python",
      "args": ["/absolute/path/to/reel-kit/mcp_server/server.py"],
      "env": {
        "REEL_KIT_WORKSPACE": "/absolute/path/to/my-reel-files"
      }
    }
  }
}
```

Restart the assistant if needed, then try:

> Inspect my two clips, combine them into a vertical reel, use the travel look and my captions.srt file, and add an orbit title from 1 to 4 seconds.

The server confines its file paths to the configured workspace and won't overwrite an existing output. Setup details, supported formats, and privacy boundaries are in the [MCP guide](mcp_server/README.md).

### Prefer the command line?

Create a JSON edit file from [the example](workflows/general/example.json), point it at your clips, and run:

```sh
python3 workflows/general/render.py /path/to/edit.json --look cinematic --out /path/to/reel.mp4
```

Paths inside the edit file are relative to that file. The command-line renderer overwrites its output path; captions and music are optional. See the [general reel guide](workflows/general/README.md) for the full format.

## Languages and placement

The graphics engine supports left-to-right and right-to-left layouts, with demos for English and Kurdish Sorani. Fonts, transcript corrections, and text direction can be configured for your language. Always review captions and placement against your footage.

New MCP visual beats and SRT captions target a conservative Instagram-safe area, but app controls vary. Check the finished video for collisions with profile information, captions, and side buttons. [See the placement guide.](workflows/overlay-themes.md#instagram-safe-areas)

## Built in the open

Reel Kit's footage implementation draws inspiration from projects such as [tscaps](https://github.com/francozanardi/tscaps), [CapCut Agentic](https://github.com/adnanemed/capcut-agentic), [Kerf](https://github.com/kamalivaturi/kerf), and [OpenCut](https://github.com/kuntokinte/opencut). Its motion workflow bundles [Cinetic Studio](https://github.com/Leonxlnx/cinetic) and the Jump example under their MIT license; see [upstream details and credits](vendor/cinetic/UPSTREAM.md). Thanks to the creators building open tools for video.

---

## The talking-head toolkit

The following reference covers the original speech-editing and graphics pipeline. The same graphics tools can also be used over general footage.

## Requirements

- ffmpeg 4.4 or newer
- Python 3.10+ with `numpy`, `scipy`, `opencv-python`, `playwright` (`pip install numpy scipy opencv-python playwright && playwright install chromium`, or set `CHROME=/path/to/chrome`)
- Node/npm (installs the fonts, and `three` for the optional 3D scenes: `cd graphics && npm install`)
- A word-level transcript. The scripts read the JSON export of ElevenLabs Speech to Text (which supports Central Kurdish); any `{text, start_time, end_time}` word list works.

## Try the demo (no video needed)

```
cd graphics
npm install
python3 ../subs/chunks.py example/ckb/transcript.json work --fixes ../subs/fixes.ckb.example.json --sizes 3,2,2,3,2,2,3,1,2
python3 shot.py sheet.jpg 0.1 2 4 5.5 7.9 10.2 11.4
```
`sheet.jpg` shows the graphics at those seconds over a grey background.

English demo: copy `example/en/config.js` and `example/en/timeline.js` over the ones in `graphics/`, then
```
python3 ../subs/chunks.py example/en/transcript.json work --fixes ../subs/fixes.en.example.json
python3 shot.py sheet_en.jpg 2 5.5 9 11.4
```
(`example/ckb/` holds the Sorani originals to copy back.)

## Designs

Pick a theme with one line in `graphics/config.js`; the panels, captions, and supported components restyle themselves. In addition to the three original themes below, 12 more are listed in the [overlay guide](workflows/overlay-themes.md).

| `THEME` | Look |
|---|---|
| `'flow'` | Soft paper panels, hand-drawn lines, text straight on the wall, no boxes. Calm, editorial. |
| `'night'` | Dark panels, neon accents with glow, notes and markers on dark cards. Tech, product, coding. |
| `'punch'` | White panels, heavy type, a highlighter box behind key subtitle words. Loud, fast, opinionated. |

**flow** (Sorani demo)
![flow design](docs/flow_sorani.jpg)

**night** (English showcase demo)
![night design](docs/night_english.jpg)

**punch** (English demo)
![punch design](docs/punch_english.jpg)

`PALETTE` overrides any colour of the chosen design (for example your brand's two accent tones).

Components (all work in every design and in both text directions):

| Component | What it does |
|---|---|
| `ribbon` | flowing line across the frame |
| `note`, `word` | icon/label or a single emphasised word beside the head |
| `stepMarker` | numbered marker above the head |
| `bigWord` | huge word in front of the speaker, `kind:'yes'` / `'no'` for verdicts |
| `lowerThird` | two-part title with a small line on the chest area |
| `image`, `logoCard` | your own image or logo, on a glow or on a card with a label |
| split screen: `steps`, `panelHeadline`, `slide` | content in the panel that covers the top while the speaker shifts down |
| takeover: `codeWall`, or anything added to `TKC[i]` | full-screen scene, e.g. code typing itself |
| 3D: `shape3d`, `scene3d`, `solid3d`, `lights3d` | a lit cube, icosahedron, torus, knot... beside the head, or your own three.js scene; see [3D scenes](#3d-scenes) |

`example/showcase/` demonstrates the ones the basic demos don't use: copy its `config.js` and `timeline.js` into `graphics/`, build the words from its `transcript.json`, and try each `THEME`.

## 3D scenes

Real 3D (three.js) inside the same deterministic page, in every design and text direction. Run `npm install` in `graphics/` once.

```js
shape3d('knot', 0.5, 3.0, {side:'R'});            // kind: cube | ico | octa | sphere | torus | knot
scene3d({a:3.1, b:4.8, x:270, y:430, w:460, h:460,   // your own scene
  setup:(T,scene,cam,rand)=>{ const grp=solid3d(T,new T.TorusGeometry(1,.4,28,80)); scene.add(grp); lights3d(T,scene); return {grp}; },
  update:(t,p,s)=>{ s.grp.rotation.set(.5,p*.9,0); }});   // set everything from t / p alone
```
`solid3d` gives the shape the look of the chosen design (night: dark glass with neon edges, punch: flat colour with ink edges, flow: soft matte). A scene can also live inside a takeover: `scene3d({..., parent:TKC[0], always:true})`. `example/3d/` shows all three uses: copy its `config.js` and `timeline.js` into `graphics/` and build the words from `example/showcase/transcript.json`. Every 3D scene is a pure function of time, so parts render in parallel in any order (tested: a frame rendered first or last is identical). Use it sparingly and beside the head, like every other graphic.

## Language setup

In `graphics/config.js`:
```js
const TEXT={dir:'rtl', font:"'Vazirmatn','Space Grotesk'"};   // Kurdish, Arabic, Persian
const TEXT={dir:'ltr', font:"'Inter'"};                        // English and other left-to-right languages
```
`dir` sets the reading direction of subtitles and every text component, and mirrors the step path so it runs the way people read. For another typeface, install it (`npm install @fontsource/<name>`), link its CSS in `scene.html`, and name it in `font`. Mixed text is handled: Latin loanwords inside RTL lines keep their place and lose stray punctuation.

## The full workflow

All times are seconds; cuts are stored as **frame numbers of the source**. Replace `30000/1001` with your frame rate (check with ffprobe).

### 1. Clean cut (`cut/`)
```
ffmpeg -i source.mov -vn -ac 1 -ar 16000 -c:a pcm_s16le a16.wav
ffmpeg -i source.mov -vn -ar 48000 -c:a pcm_s16le a48.wav
ffmpeg -i source.mov -an -vf scale=540:-2 -c:v libx264 -crf 28 -preset veryfast proxy.mp4

python3 cut/envelope.py a16.wav env.json
python3 cut/segments.py env.json -48 0.25          # list the speech stretches
python3 cut/repeats.py a16.wav segments.json        # optional: find repeated takes by sound
```
Write the stretches you keep to `clips.json` (`[[start,end], ...]`, rough seconds are fine), then:
```
python3 cut/bounds.py env.json clips.json cuts.json        # exact cuts, word endings protected
python3 cut/preview.py proxy.mp4 a48.wav cuts.json preview.mp4   # numbered preview + table
python3 cut/export_clips.py source.mov cuts.json clips_out       # full quality, resumable
ffmpeg -f concat -safe 0 -i clips_out/list.txt -c copy clean_video.mp4
python3 cut/cut_audio.py a48.wav cuts.json clean_audio.wav
```
**The word-ending rule.** Many speakers let the last word of a sentence fade out. `bounds.py` treats the sound as finished only when the level stays under -72 dB for 100 ms, then adds 0.22 s after it and 0.12 s before the next onset. Cutting on a simple loudness threshold clips those endings.

When a line was said several times, keep the last clean take. If the transcript is not available yet, `repeats.py` finds stretches that contain the same audio.

### 2. Subtitles (`subs/`)
Transcribe the **clean** audio (so times match the video you animate), export the word-level JSON, then:
```
python3 subs/chunks.py transcript.json graphics/work --fixes subs/fixes.json
```
Proof-read `graphics/work/subs.txt`. Speech-to-text repeats the same mistakes, especially for Sorani; put your corrections in a fixes file (`subs/fixes.ckb.example.json` and `subs/fixes.en.example.json` show the format: character normalisation such as Arabic ي/ك to Kurdish ی/ک, whole-word replacements, context fixes, highlighted and "hero" words). For the best rhythm pass `--sizes` with hand-picked words per line: 1 to 4 words, break at commas and breaths, keep a noun with its adjective.

### 3. Graphics (`graphics/`)
The page is deterministic: `renderAt(t)` sets every element from the time alone, so any frame can be rendered in any order.

- `config.js`: design (`THEME`), text direction and font, optional palette override, split-screen intervals (`HALF`), full-screen takeovers (`TK`), slow zooms (`ZOOMS`), jump-cut times (`CUTS`), subtitle heights.
- `timeline.js`: what appears when. Components from `lib.js` (see Designs above), plus the low-level `add(html, css, fn)` for anything custom.
- `finish.js`: subtitles and the driver.

```
python3 shot.py sheet.jpg 1 5 9 --video ../proxy_of_clean.mp4   # check stills first, every scene
python3 render.py 0 900 g0 &                                     # then render, in parallel parts
python3 render.py 900 1800 g1
```
Add `--blur 4` to either command for motion blur (4 sub-frames averaged over a 180-degree shutter; about 4 times slower; use the same setting for every part). Off by default.
`render.py` writes `work/<tag>_rgb.mp4` (colour) and `work/<tag>_a.mp4` (alpha). `shot.py` also writes `work/xform.json` (zoom and shift of the speaker video) and `work/sfx_events.json`.

Bring your own images and logos (`image('path.png', start, end)`); none are included.

### 4. Composite (`compose/`)
```
python3 compose/comp.py --video clean_video.mp4 --rgb graphics/work/g0_rgb.mp4 --alpha graphics/work/g0_a.mp4 \
        --xform graphics/work/xform.json --f0 0 --f1 900 --out e0.mp4
python3 compose/comp.py ... --rgb g1_rgb.mp4 --alpha g1_a.mp4 --f0 900 --f1 1800 --out e1.mp4
printf "file 'e0.mp4'\nfile 'e1.mp4'\n" > list.txt && ffmpeg -f concat -safe 0 -i list.txt -c copy video_only.mp4
```

### 5. Sound (`sound/`)
```
sh sound/voice.sh clean_audio.wav voice_pro.wav
python3 sound/sfx.py graphics/work/sfx_events.json sfx.wav <duration>
sh sound/voice.sh mix video_only.mp4 voice_pro.wav sfx.wav final_reel.mp4 <duration>
```
The result lands around -14 LUFS. All effects are synthesized, so there is nothing to license.

### 6. Check (`qa/`)
```
python3 qa/check.py final_reel.mp4 --frames <frames of the clean cut> --clean clean_video.mp4 --sheet safe.jpg
```
PASS / WARN / FAIL for size, frame rate, codec, frame count, audio format, loudness, true peak, silences, black or frozen picture, and whether frame 0 already has the graphics. `safe.jpg` shades the parts of the frame the app covers. Exit code 1 if anything fails. Needs only ffmpeg and Python.

### Extras
- `python3 subs/outline.py transcript.json`: numbered outline of the talk with hints (lists, numbers, pauses, hook, call to action) for planning which line gets which graphic.
- `python3 cut/export_timeline.py source.mov cuts.json cut.edl`: the cut as an EDL for Resolve, Premiere or Final Cut (not yet tested in an editor).
- `sh tools/fetch_clip.sh <url>`: download a clip you may use, with yt-dlp.
- [`extras/`](extras/README.md): the other tools from the "Turn Claude into a Video Editor" list, what each adds, and what was and was not taken.

## Design notes

- **Safe zones (1080×1920):** aim important content inside x 100–840 and y 270–1248 for a conservative Instagram layout. The original graphics timeline can use other positions; check your captions and overlays against your actual footage and the current app interface. See the [placement guide](workflows/overlay-themes.md#instagram-safe-areas).
- **Leave the speaker alone.** Background removal on phone footage frays around hands and hair; putting graphics "behind" the person looks cheap. Put graphics beside the head, on the chest area, or in a split panel.
- **Flow over pop.** Lines that draw on, masks that reveal, slow drifts and gentle push-ins read as edited by a person. Boxes, pills and neon glows on everything read as a template.
- **Split screens** suit lists and explanations; full-screen takeovers work once or twice per video.
- **First frame:** the first subtitle is visible from frame 0 so the cover frame has text.
- **Sound effects** should be barely noticed: one per large movement, none on ordinary subtitle changes.

## Pitfalls already solved here

- Seeking (`-ss`) a concat-demuxer input in ffmpeg can drop the first second of an overlay. `comp.py` takes each layer part as a plain input.
- `scale`/`crop`/`overlay` with integer positions make slow zooms shimmer. `comp.py` zooms with the `perspective` filter at sub-pixel precision.
- Web fonts load lazily per script subset, so the first frames can render without text. `render.py` plays the whole timeline once before capturing.
- Premultiplied alpha brightens edges after YUV conversion. Layers are stored as straight colour plus a separate alpha video.

## Licence

MIT, see `LICENSE`. Fonts are installed from npm under their own licences (Vazirmatn, Inter, Space Grotesk and JetBrains Mono: SIL Open Font License).
