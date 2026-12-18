# Credits and rebuild

The Film Foundry: original Reel Kit Sorani showcase, 84 seconds.
All visuals are original procedural artwork, including the original Reel Kit
showcase symbol. No stock photos, third-party recordings or private media.
The interface is a labeled conceptual workflow visualization.

Cinetic components: InkLine, Camera/At, DepthField, RackFocus (available import),
WhipGate, GrowIris, FaceDive and LightSweep; bundled source and notices under
vendor/cinetic. Reel Kit ActiveScene, SceneFrame and ReelText adapters provide
live artwork, nested clocks and whole-run shaping.
Inter and Vazirmatn use the bundled font licenses.
Original synthesized score and sound design: score.py, no sampled recordings.
Repository MIT license applies to original source/artwork.

Rebuild from the repository:

```sh
.venv-motion/bin/python promo/film-2943dd328d10/score.py
.venv-motion/bin/python workflows/motion/production.py setup promo/film-2943dd328d10
.venv-motion/bin/python workflows/motion/production.py render promo/film-2943dd328d10
```

Every major feature family is represented; the promo does not claim to execute
all 192 component presets or all 22 Studio APIs in a single movie. Their separate
bilingual audit supplies individual sampled coverage.
