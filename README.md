<div align="center">

# Reel Kit

### Your footage. Your ideas. Your edit.

Turn clips and conversations into vertical videos with captions, motion graphics, and a local AI assistant.

[Get started](#get-started) · [See what you can make](#make-it-move) · [Connect an AI assistant](#connect-an-ai-assistant) · [Explore the workflows](#choose-your-workflow)

<p>
  <img src="docs/flow_sorani.gif" width="240" alt="Animated Sorani captions and drawn graphics demo">
  <img src="docs/night_english.gif" width="240" alt="Animated English captions and motion graphics demo">
</p>

</div>

Reel Kit is an open-source, code-driven toolkit for Reels, Shorts, and other vertical videos. Bring a collection of clips, a talking-head recording, or a mix of both. Assemble your footage, add a visual treatment, and layer in motion that fits the story.

**Work locally.** The MCP server runs on your computer and does not upload your video files. Your assistant may share the conversation, filenames, or metadata with its provider depending on its settings. [Read the privacy details.](mcp_server/README.md#privacy)

## Make it move

Pick a look for the footage. Choose a caption treatment. Then add visual moments where they matter:

| Create | What it does |
|---|---|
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

- **[General reels →](workflows/general/README.md)** Combine footage for a product launch, trip, event, screen recording, or anything else.
- **[Talking-head videos →](workflows/talking-head/README.md)** Clean up speech and build a word-timed edit around a speaker.
- **[Animated overlays →](workflows/overlay-themes.md)** Explore themes, visual beats, components, and Instagram placement guidance.
- **[Local MCP server →](mcp_server/README.md)** Give a compatible AI assistant tools to inspect clips and render a reel.

The tools can be used together: assemble a reel first, then add visual beats or build a custom graphics timeline over the result.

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

Reel Kit's independent implementation draws inspiration from projects such as [tscaps](https://github.com/francozanardi/tscaps), [CapCut Agentic](https://github.com/adnanemed/capcut-agentic), [Kerf](https://github.com/kamalivaturi/kerf), and [OpenCut](https://github.com/kuntokinte/opencut). Thanks to the creators building open tools for video.

---

## The talking-head toolkit

The following reference covers the original speech-editing and graphics pipeline. The same graphics tools can also be used over general footage.

## Requirements

- ffmpeg 4.4 or newer
- Python 3.10+ with `numpy`, `scipy`, `opencv-python`, `playwright` (`pip install numpy scipy opencv-python playwright && playwright install chromium`, or set `CHROME=/path/to/chrome`)
- Node/npm (only to install the fonts)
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

`example/showcase/` demonstrates the ones the basic demos don't use: copy its `config.js` and `timeline.js` into `graphics/`, build the words from its `transcript.json`, and try each `THEME`.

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
