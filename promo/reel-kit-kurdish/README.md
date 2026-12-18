# Reel Kit — بیرۆکەت بکە بە ڤیدیۆ

Finished film: `exports/reel-kit-kurdish-master.mp4`.

20 seconds · portrait 1080×1920 · true 60 fps · H.264 Rec.709 · stereo AAC.
Kurdish Sorani typography, music and original contact sound design. No narration.

## Direction

Warm paper, cobalt ink and coral contacts. The actual shaped word **بیرۆکە**
(idea) breaks into printed ink and reforms as **جووڵە** (motion). A seam opens
into an original moving canvas, the canvas fills the screen, and three color
interpretations converge into a play mark. The final line is **بیرۆکەت بکە بە
ڤیدیۆ** — turn your idea into video.

All artwork is original to this film. No stock demo footage, generated product
interface or copied Jump animation is used. The illustrated canvases demonstrate
the motion artwork created by this source. The play mark is promotional art,
not a claim to be an official project logo.

## New Reel Kit tools used

- `direct_motion_brief`/project scaffolding and the searchable motion catalog
  informed the direction and choice of the shaped-ink transformation.
- `motion_text.shape` supplies full Sorani outlines using Vazirmatn, with bidi,
  joining, spaces and marks preserved.
- Cinetic `fx.Transfer`, `fx.split`, `fx.bands`, `stage.render`, `stage.audition`,
  `stage.Cue`, `stage.finish`, `rhythm.py`, `tempo.py` and `review.py` provide the
  actual particle exchange, handoffs, subframe rendering, sound alignment,
  mastering and export inspection.
- `film.py` supplies original ribbon artwork, the complete timeline and the
  physical poses. `sound.py` creates deterministic original brush/tick/ink
  effects and masters the selected licensed music with Cinetic's two-pass tools.

The `plan.json` here describes this custom-source project; it is not a data-scene
manifest for `render_motion_film`. Rebuild with the Python source below.

## Rebuild

From the Reel Kit root, using `.venv-motion` with the motion requirements:

```sh
.venv-motion/bin/python promo/reel-kit-kurdish/film.py --stills
.venv-motion/bin/python promo/reel-kit-kurdish/film.py --out picture-new.mp4
.venv-motion/bin/python promo/reel-kit-kurdish/sound.py \
  --picture picture-new.mp4 --out reel-kit-kurdish-new.mp4 --cues cues-new.json
```

Use fresh output names; Cinetic keeps existing films. `--proof` renders a
half-resolution iteration. `BEATS.md` contains the timed script. Font files
and licenses are in `workflows/motion/fonts`. Paths assume this project remains
under the repository's `promo` directory.

## Credits for posting

'Origami' by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au

Source: https://www.scottbuckley.com.au/library/origami/

License: https://creativecommons.org/licenses/by/4.0/

Changes: 20-second excerpt starting at 15.184766 seconds, trimmed to picture,
faded, lightly ducked at the ink landing, mixed with original effects and
loudness normalized. Include this credit, source, license and edit description
when publishing. The soundtrack's recorded source is kept locally in `audio/`.
The unused audition candidate is *Electric Dreams*, also Scott Buckley, CC BY
4.0: https://www.scottbuckley.com.au/library/electric-dreams/

Vazirmatn and Inter: SIL Open Font License, included with the repository fonts.
Cinetic Studio: Leonxlnx, MIT, retained in `vendor/cinetic`.
Reel Kit and this original artwork/source: repository license.

## Review

The actual exported frames were inspected for Sorani joining, reading order,
clipping, safe placement and the ink/seam/mark handoffs. The title-change
boundary is latched as a cut for shutter sampling, and the three film gates
retain their poses while converging into the final mark. The opening read and
final mark deliberately have quieter holds.

Decoded measurements and frame strips are in `exports/master-review`.
The source music candidates were compared structurally at matched levels, and
the selected grid informed the visual timing. Direct perceptual audio listening
was unavailable in this session; the exported soundtrack was checked by decoded
loudness, true peak, format and synchronization measurements.
Nothing has been published or uploaded.
