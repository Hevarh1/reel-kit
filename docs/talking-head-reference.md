# Talking-head and graphics reference

[Back to Reel Kit](../README.md) · [Talking-head overview](../workflows/talking-head/README.md) · [Overlay guide](../workflows/overlay-themes.md)

Run commands from the repository root unless a step explicitly changes directories. Use the Python environment you installed for Reel Kit in place of bare `python3` where needed.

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

Pick a theme with one line in `graphics/config.js`; the panels, captions, and supported components restyle themselves. In addition to the three original themes below, 12 more are listed in the [overlay guide](../workflows/overlay-themes.md).

| `THEME` | Look |
|---|---|
| `'flow'` | Soft paper panels, hand-drawn lines, text straight on the wall, no boxes. Calm, editorial. |
| `'night'` | Dark panels, neon accents with glow, notes and markers on dark cards. Tech, product, coding. |
| `'punch'` | White panels, heavy type, a highlighter box behind key subtitle words. Loud, fast, opinionated. |

**flow** (Sorani demo)
![flow design](flow_sorani.jpg)

**night** (English showcase demo)
![night design](night_english.jpg)

**punch** (English demo)
![punch design](punch_english.jpg)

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
`export_clips.py` encodes with x264 `medium` at crf 15. The clips are a working copy that `comp.py` encodes again, and on test footage `medium` gave the same file size and the same final picture as `slow` for about 30% less processor time (`--preset slow` brings the old setting back).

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
python3 parts.py 0 1800                                          # then render: 900-frame parts g0, g1, sized to this machine
```
`parts.py` runs `render.py F0 F1 tag` once per part (`render.py 0 900 g0`, `render.py 900 1800 g1`) and decides how many run at the same time from the machine: fast cores, free memory (a part needs about 2 GB), a laptop without a fan (at most 2) and low power mode (1). The number never changes where a part starts or ends, only how many run together; on a hot or busy laptop the parts simply run one after another. `python3 _machine.py` shows the number, `--jobs N` or `REEL_JOBS=N` sets it, `--plan` lists the parts without rendering, and `python3 parts.py 0 1800 --only g1` re-renders one part after a change.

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
PASS / WARN / FAIL for size, frame rate, codec, frame count, audio format, loudness, true peak, silences, black or frozen picture, and whether frame 0 already has the graphics. All of these come from one read of the file. `safe.jpg` shades the parts of the frame the app covers. Exit code 1 if anything fails. Needs only ffmpeg and Python.

### Extras
- `python3 subs/outline.py transcript.json`: numbered outline of the talk with hints (lists, numbers, pauses, hook, call to action) for planning which line gets which graphic.
- `python3 cut/export_timeline.py source.mov cuts.json cut.edl`: the cut as an EDL for Resolve, Premiere or Final Cut (not yet tested in an editor).
- `sh tools/fetch_clip.sh <url>`: download a clip you may use, with yt-dlp.
- [`extras/`](../extras/README.md): the other tools from the "Turn Claude into a Video Editor" list, what each adds, and what was and was not taken.

## Design notes

- **Safe zones (1080×1920):** aim important content inside x 100–840 and y 270–1248 for a conservative Instagram layout. The original graphics timeline can use other positions; check your captions and overlays against your actual footage and the current app interface. See the [placement guide](../workflows/overlay-themes.md#instagram-safe-areas).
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
- A few edge pixels are not perfectly repeatable, whichever capture is used: Chrome's drawing of a scaled element depends on the frames before it. With Playwright's own screenshots, 1 of 3 repeats of the showcase demo and 1 of 4 repeats of a Sorani part starting at frame 200 came out with a different file; redrawing one moment moved 7 of 2 million pixels. The differences are far below visible.
- `render.py` captures through DevTools with Chrome's quick lossless PNG setting, without waiting for a 60 Hz screen refresh, and unpacks frames on a second thread. Three details keep the result the same as Playwright's screenshots, up to that variation: the background is switched around every shot, `renderAt` runs inside an animation frame, and the refresh limit is off. Leaving out the animation frame made the output vary more often (2 of 3 repeats under load, against 0 of 9 with it). Finished files matched the earlier capture byte for byte in the Sorani, English, showcase, 3D and motion-blur demos.
- `comp.py` runs the `perspective` filter only while the picture is zooming or sliding. Still frames, including a split screen that has finished opening, are passed through or shifted with a crop instead: byte-identical. `--warp-all` runs it on every frame for comparison, and an ffmpeg that cannot switch the filter by frame falls back to that.

## Licence

MIT, see [LICENSE](../LICENSE). Fonts are installed from npm under their own licences (Vazirmatn, Inter, Space Grotesk and JetBrains Mono: SIL Open Font License).
