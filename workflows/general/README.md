# General reels: montage workflow

Combine any video clips into a 1080×1920 reel, with optional music and SRT captions. This workflow works for travel, products, events, screen recordings and other footage, as well as talking heads. It needs Python 3, FFmpeg and FFprobe; FFmpeg must have the `ass` filter for captions.

1. Copy `example.json` into your project folder and change its paths and trim times. Paths are relative to the manifest. Remove `captions` or `music` if not needed.
2. Put captions in a UTF-8 SRT file, timed against the **finished sequence**, not individual source clips. Caption transcription is not automatic.
3. Run from the repository root:

   ```sh
   python3 workflows/general/render.py projects/my-reel/edit.json --out projects/my-reel/reel.mp4 --style editorial
   ```

Each clip has `src`, optional `start` and `end` in seconds, and `fit`: `cover` crops to fill the frame; `contain` keeps the whole picture with black bars. Clips play in order with hard cuts. Source audio is retained; clips without audio get silence. Optional music loops to the sequence length and mixes with the source audio at `volume` (default 0.2). Adjust the mix to suit your footage. Output is H.264/AAC at the manifest's integer `fps` (default 30).

Caption styles: `clean`, `karaoke`, `bold`, `minimal`, `neon`, `editorial`, `typewriter`, `boxed`, `pop`, `documentary`, `headline`, and `pastel`. These are twelve distinct typography and layout presets. `karaoke` is a yellow caption look; SRT does not contain word timings, so it does not animate individual words. Fonts depend on those installed locally; libass substitutes missing fonts. For animated word-timed captions and graphics, use the shared `subs/`, `graphics/`, and `compose/` tools described in the main README, with the assembled reel as the clean video.

The renderer overwrites the output path. It uses temporary intermediate files and re-encodes each clip for consistent dimensions and frame rate. Without a look, clips use hard cuts. It does not yet provide overlapping transitions, beat detection, or automatic reframing.

## Full reel looks

![Preview of the ten reel looks](../../docs/design-preview-reel-looks.png)

The preview uses a simple illustrated sample background.

Use `--look cinematic` (or set `"look": "cinematic"` in the manifest) to apply a treatment to every clip. The look changes the footage's color and framing, adds graphic accents and short fades or flash cuts, and chooses a matching caption style. Use `--style` or the manifest's `style` to override the caption choice. Without a look the original behavior is unchanged.

| Look | Treatment |
|---|---|
| `cinematic` | Warm, muted, grain and cinema bars |
| `travel` | Bright, warm with a cream mat |
| `energetic` | Vivid high contrast, colored edges and flash cuts |
| `documentary` | Muted, vignette and fine frame |
| `retro` | Faded warm color, grain and an inset frame |
| `noir` | High-contrast monochrome and cinema bars |
| `neon` | Cool grade and cyan/magenta frame |
| `scrapbook` | Warm soft color, paper mat and tape accents |
| `product` | Bright clean image in a neutral mat |
| `news` | Cool broadcast treatment with header and ticker panels |

The short fades are applied independently to each clip; they don't overlap clips or change the length. These are automatic visual treatments, not automatic editorial decisions: they do not rearrange footage, add titles, detect beats, or create a story. Some frames or captions can obscure important content, so preview and adjust your footage. All looks retain original source audio and work without captions.

## Animated overlays

The shared `graphics/` renderer can add animated captions, callouts, quotes, statistics, messages, progress bars, split panels and other overlays over the assembled reel. It provides 15 themes and works with any footage. See [overlay themes and components](../overlay-themes.md) for setup and examples. The MCP `render_reel` tool can also composite timed animated visual beats over the finished reel.
