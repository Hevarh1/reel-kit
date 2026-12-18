# Kurdish Sorani and English motion text

Simple-prompt jobs choose the **output** language before authoring. An English
request such as “make a cinematic promo in Kurdish” selects `ckb`, Vazirmatn
and RTL; “پرۆمۆیەک بە ئینگلیزی دروست بکە” selects English, Inter and LTR.
An explicit language argument overrides inference. This routes the production
defaults; the connected assistant writes/translates the actual visible copy.

Reel Kit bundles **Vazirmatn** for Sorani/Arabic-script text and **Inter** for
Latin text. Their original Open Font Licenses are in `fonts/`. An Arabic-script
line selects Vazirmatn automatically; `font="vazirmatn"` or `font="inter"`
chooses explicitly. A local TTF/OTF remains supported.

## Studio outlines

`motion_text.shape` resolves bidirectional levels with python-bidi, shapes each
logical directional run using HarfBuzz and then places the runs in visual order.
It never reverses a Kurdish string or reshapes individually separated letters.
Spaces retain their advance and glyph association across Skia versions. Mixed
Latin names and numbers retain their own reading direction.

Scene plans accept top-level `language` and `direction` and per-text overrides.
Use `language="ckb", direction="rtl"` for a Sorani-first film. `auto` direction
uses the first strong character; a line starting with an English name may need
an explicit RTL override. Reveals default to right-to-left on RTL lines.

```json
{"type":"text", "text":"ئەمە Reel Kit 2026 ـە", "x":540, "y":900,
 "size":86, "font":"vazirmatn", "language":"ckb", "direction":"rtl"}
```

Animate the whole shaped path, or select an already-shaped whole word. This
preserves joining, dots and marks. Ink transfer, light, masks, focus and camera
motion can operate on that silhouette without splitting the script.
Pass these placed runs to Studio's `kinetic.Phrase` or `kinetic.SharedText`
when using word arrivals or shared-word changes. Their Kurdish use is covered
by regression tests. For joined or mixed text, prefer this explicit shaping path
over older convenience recipes that call upstream single-direction shaping.

This outline path handles a **single line**, with one chosen font covering that
line. It is not a full multiline paragraph engine. Explicit Unicode isolate
controls U+2066–U+2069 are rejected with an actionable browser fallback. For
complex paragraphs, multiple fallback fonts or isolates, use browser `ReelText`.
Do not silently strip controls or modify the user's Kurdish spelling.

## Remotion/browser text

New Reel Kit Remotion projects include `src/reel-kit/ReelText.tsx`, the two local
fonts and their licenses. It waits for the fonts, retains the complete text run,
sets language/direction and lets Chromium handle bidi, joining, line wrapping
and punctuation. Whole-run focus, scale, rise and directional reveal are built
in. Keep `letterSpacing: 0` for joined scripts.

```tsx
<ReelText text="بیرۆکەکانت بجووڵێنە" language="ckb" direction="rtl"
  size={96} motion="focus" />
```

Upstream components that use `Array.from(text)`, per-letter positions or sliced
strings can break contextual forms. `motion_library(language="ckb")` attaches
these source-audit cautions. Use the underlying motion on a fully shaped word
or `ReelText`, rather than sending Kurdish into a Latin letter effect unchanged.
The same rule applies to Arabic, Persian and joined-script fonts supplied later.

## Verification

`tests/test_motion_kurdish.py` checks Sorani-specific letters, contextual joining,
RTL word positions, English/numeric order inside an RTL sentence, directional
reveal and deterministic animation. `tests/render_motion_text_reference.py`
renders English, Sorani, mixed names/numbers, parentheses and ZWNJ through both
the outline renderer and an independent Chromium reference, saving the actual
pixels and silhouette measurements. These checks do not replace proofreading
the actual film's copy and font at phone size.

The seven comparison cases passed with no more than one pixel of width
difference and complete silhouette coverage within the one-pixel comparison
tolerance: English, Sorani, Sorani-specific letters, mixed scripts, English-first
RTL, parentheses/digits and ZWNJ. A browser paragraph-ordering issue was also
fixed: explicit RTL uses bidi isolation, not plaintext's automatic paragraph
direction. These are results for the bundled fonts and the tested strings.

Generated evidence lives in `examples/motion/exports/kurdish/`. The Remotion
bilingual proof exercises the browser adapter with actual Cinetic library
objects, a lens handoff and a whole-run sheen. See the test report for which
cases passed; do not generalize those results to every font or library effect.

## Full-library compatibility overlays

New Remotion projects automatically apply adapter copies outside vendor source.
Character-based effects use joined word units; insertion/chip and caret effects
have shaped-word variants. Native word choreography retains its measured bounds
with RTL-aware placement; raster effects paint complete shaped runs. Code and
numeric displays use explicit LTR direction. Local fonts load before measurement.
Inter/Vazirmatn are the tested pair; arbitrary other Kurdish fonts need their own
measure/render review. The full sampled audit and limits are in VALIDATION.md.
