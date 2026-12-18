# Animated overlay themes

These themes work on any footage: talking-head, product, travel, screen recordings or mixed clips. The three original themes (`flow`, `night`, `punch`) remain available. The twelve additional themes are `editorial`, `broadcast`, `creator`, `cyber`, `terminal`, `scrapbook`, `luxury`, `sport`, `education`, `wellness`, `comic`, and `monochrome`.

![Overlay theme examples](../docs/design-preview-overlay-themes.jpg)

The preview uses a simple illustrated sample background. Each panel shows a callout, progress bar and caption in the selected theme; the three original themes and the new themes use the same component timeline. Theme choices change colors, panel backgrounds, selected text emphasis, card treatments and caption typography. They do not automatically place graphics or edit footage.

In `graphics/config.js`, choose a theme and remove or adjust `PALETTE` if it overrides the theme's colors:

```js
const THEME='cyber';
const PALETTE=null;
```

The existing timed components in `graphics/lib.js` work as before. New helpers, available in `graphics/timeline.js`, add:

```js
overlayCard({a:1, b:4, x:80, y:300, width:600,
  eyebrow:'Tip', title:'Start here', body:'One step at a time'});
quoteCard({a:4, b:7, title:'Make it simple'});
statCard({a:7, b:10, value:'72%', label:'of viewers watched'});
chatCard({a:10, b:13, name:'Alex', message:'What happens next?'});
progressBar({a:13, b:16, label:'In progress'});
```

Times are in seconds relative to the assembled video. Positions use the 1080×1920 canvas. Text passed to these helpers is treated as HTML, like the existing graphics functions; use trusted content. Check your overlay placement and readability against the actual footage and platform safe zones.

To combine with general footage, render the clips first using `workflows/general/render.py`; use the assembled reel as the `--video` for `graphics/shot.py` and as `--video` for `compose/comp.py`. Create `graphics/work/words.js` from a word-timed transcript using `subs/chunks.py`, set the timeline and config for your video, render graphics with `graphics/render.py`, then composite them as described in [the full workflow](../docs/talking-head-reference.md#the-full-workflow). The MCP server can composite the ten `visualBeat` scenes through `render_reel`; the other components still require a custom graphics timeline.

Design references: [tscaps](https://github.com/francozanardi/tscaps) for editable caption and graphic templates, [CapCut Agentic](https://github.com/adnanemed/capcut-agentic) for word boxes and neon caption treatments, and [OpenCut](https://github.com/kuntokinte/opencut) for titles, lower thirds and overlays. These are original implementations, not imported templates.

## Distinct animated visual beats

`graphics/visual-beats.js` includes ten different motion compositions, rather than recolors of the same card. Use `visualBeat` in `graphics/timeline.js` and combine different beats with captions, split panels and existing components:

```js
visualBeat({kind:'kinetic', a:0.5, b:3.0, title:'START HERE', subtitle:'An opening hook'});
visualBeat({kind:'diagram', a:4.0, b:7.0, title:'THE PATH', subtitle:'Three steps'});
visualBeat({kind:'scrapbook', a:8.0, b:11.0, title:'A SMALL NOTE', subtitle:'Remember this'});
```

| Kind | Visual structure and movement |
|---|---|
| `kinetic` | Oversized type slams in from the side |
| `orbit` | Elliptical tracks, an orbiting dot and a center title reveal through an iris |
| `diagram` | A curved path draws between nodes |
| `editorial` | A large chapter number and serif title wipe on |
| `broadcast` | A live tag, lower-third bars and ticker wipe on |
| `scrapbook` | A tilted paper note, tape and star drop into view |
| `terminal` | A console window reveals text with a blinking cursor |
| `comic` | A burst and outlined type slam across the frame |
| `spotlight` | A circular mask and title reveal through an iris |
| `stack` | Layered colored cards drop into a stack |

The `a` and `b` values define each beat's entrance and exit; text and accent colors can be supplied as shown above and with `accent` and `accent2`. They are overlay transitions and do not yet choose shots, transition the underlying footage, or automatically plan the edit. Avoid placing these at the same time if their compositions overlap. Preview with `graphics/shot.py` against your footage. Long titles may need shortening to fit. The `render_reel` MCP tool accepts a `visual_beats` list to construct these scenes automatically.

## Instagram safe areas

For a 1080×1920 frame, the default caption and visual-beat layouts target a conservative central area, approximately x=100–840 and y=270–1248. Keep essential text, logos, faces and calls to action there. Instagram can place navigation at the top, profile, caption and audio information near the bottom, and like/comment/share buttons along the right. Some ads add more controls. Background footage and decorative graphics can extend into these areas.

A [Meta creative overview](https://assets.ctfassets.net/bx4f6dhogdf5/7J9WenrxnnuLZltLc5pwkj/b13ff0bc6027d5783dc24a6c2a0f6216/KPM_META_Guidelines_Final_3.24.25.pdf) gives ad-oriented edge guidance; [Quelta's Reels guide](https://quelta.ai/tools/safe-zones/instagram-reels/) describes a more conservative bottom area and approximate button column. Organic and ad layouts differ, and measurements vary by device and app version. This is a precaution, not a guarantee: long text can overflow, animations can pass through edge areas, and existing footage or custom overlays aren't automatically checked. Review the finished reel in Instagram before posting.
