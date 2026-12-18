# Credits / reproducible source

هەناسە (HENASE, Breath) is an original concept coffee-brand treatment created
for this promo, not a claim about an existing business. All beans, cup, saucer,
liquid, crema, steam, mark and motion are authored procedural geometry. No stock
photography, product captures, private material or external recordings.

Three.js / React Three Fiber / Remotion ThreeCanvas: installed project packages
under their distributed licenses. Reel Kit CinematicSequence uses Cinetic
WhipGate and GrowIris (bundled MIT notices retained). ReelText preserves the
whole Sorani runs; bundled Vazirmatn/Inter use the SIL Open Font License.
Original visuals/source and synthesized score use the repository MIT license.

Rebuild from repository root:

```sh
.venv-motion/bin/python promo/coffee-copper-ckb/score.py
.venv-motion/bin/python workflows/motion/production.py setup promo/coffee-copper-ckb
.venv-motion/bin/python workflows/motion/production.py render promo/coffee-copper-ckb
```

Editable scenes: src/films/main/{Film,CoffeeWorld}.tsx. The renderer uses the
matched local Chrome Headless Shell with ANGLE and serial frames. Soundtrack
is original synthesis; audio format/levels are measured in the final review.
