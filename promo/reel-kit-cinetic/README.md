# Reel Kit vertical promo

21.6 seconds · 1080 × 1920 · 60 fps · H.264 / Rec.709 · stereo AAC.

Finished movie: `output/reel-kit-promo.mp4`.

The film follows Cinetic Studio's direction, launch and effects guides. It uses
Cinetic's `fx.bands` compositor for the scene handoffs and its `tempo.py` and
`review.py` tools for pacing and export inspection. The downloaded Studio skill
is preserved under `vendor/cinetic-studio`, separate from the promo source.

## Creative direction

One visual rule: frames become an edit. Three rendered frames converge into a
portrait, then horizontal image bands carry the same material into captions,
motion, themes and the final editable deliverable. Dark ink and lime tie the
film to the existing Night demo. A light interlude makes the theme change clear.

Opening treatments considered: open on the finished reel; interrupt a timeline;
assemble three clips. The third gives the clearest input-to-output story.

| Time | Copy / evidence |
| --- | --- |
| 0–3.6 | Your footage. Made into a reel. Three real rendered samples assemble. |
| 3.6–7.2 | Make words land. Caption treatment over the rendered sample. |
| 7.2–10.8 | Give ideas motion. Orbit, Diagram and Kinetic visual beats. |
| 10.8–14.4 | Change the feeling. Existing Flow, Night and Punch demos. |
| 14.4–18 | Local. Open source. An editorial illustration of editable files. |
| 18–21.6 | Reel Kit. Project link and a still ending. |

This is a promotional motion design film, not a screen recording of a graphical
editing app. The file cards are editorial illustrations. The visual-beat frames
are captured from this checkout's actual graphics engine, with an original
illustrated landscape. Flow/Night GIFs and the Punch image are existing repository
demos; their resolution is lower than the newly rendered frames. The play icon
is original promotional artwork, not an assertion of an official project logo.

## Rebuild

From the repository root, with Python 3.10+, FFmpeg, Node dependencies in
`graphics/node_modules`, and Chrome or an adjusted executable path in `prepare.py`:

```sh
python3 -m venv promo/reel-kit-cinetic/.venv
promo/reel-kit-cinetic/.venv/bin/pip install pillow numpy opencv-python playwright
promo/reel-kit-cinetic/.venv/bin/python promo/reel-kit-cinetic/prepare.py
promo/reel-kit-cinetic/.venv/bin/python promo/reel-kit-cinetic/render.py --stills
promo/reel-kit-cinetic/.venv/bin/python promo/reel-kit-cinetic/render.py
sh promo/reel-kit-cinetic/finish.sh
```

`render.py --proof` renders the opening and first handoff at half resolution.
Every frame is calculated from absolute time; no source checkout files are edited.
The captured assets and original music recording are included locally.

## Credits for the video description

'Resonance' by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au

Music source: https://www.scottbuckley.com.au/library/resonance/

License: https://creativecommons.org/licenses/by/4.0/

Changes: excerpt beginning at 1.323028 seconds, trimmed to 21.6 seconds, mixed
with original synthesized contact effects, faded and loudness normalized.
Include the music credit, source, license and changes when publishing the film.

Reel Kit artwork and demo renders: this repository (MIT).
Cinetic Studio: Leonxlnx, MIT; license preserved in `vendor/cinetic-studio/LICENSE.txt`.
Source: https://github.com/Leonxlnx/cinetic/tree/main/skills/cinetic-studio
Inter: Rasmus Andersson, SIL Open Font License; included in `fonts/OFL.txt`.

## Review

The rough-cut tempo check flags the opening result hold and the caption read.
These pauses are retained for reading; the middle motion and theme scenes change
examples every 1.2 seconds. The final mark deliberately settles and holds.
See `output/review` and `output/pace.json` for decoded-export measurements.
Audio is verified by decoded loudness and peak analysis. Direct perceptual audio
listening was unavailable in this session, so speaker/device listening remains
a human review item. No publication or upload was performed.
