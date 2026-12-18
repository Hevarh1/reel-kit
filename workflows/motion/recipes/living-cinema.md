# Describe the film; Reel Kit handles the construction

This is the production standard behind the Film Foundry showcase. Apply it to
new English or Sorani briefs through start_motion_film / CLI make. The connected
coding assistant directs and authors the source, renders it, reviews it and
returns the MP4. No component names, technical settings or extra plugin are
required from the user. Short descriptions and detailed briefs use this same
path. Honor supplied assets, duration, brand, styles and requested review stages.

## A subject that develops

In BEATS.md, plan visible words/reading windows, subject action and consequence,
internal event times, camera, handoff geometry and sound contacts. A landscape
can deform, a model can assemble and open, a UI selection must change its result,
and a diagram can grow connections or move information. Use actions appropriate
to the user's subject. A moving border, camera push or loop of particles alone
does not prove that the main content develops. Allow deliberate reading holds.

Generated projects include:

- ReelText: full-run Inter/Vazirmatn typography, including mixed brand/digits.
- SceneFrame: live local dimensions/time inside panels, phones or other frames.
- ActiveScene: optional original assembly/flow/terrain/network material. Author
  other content for other ideas; do not reuse these four visuals in every film.
- CinematicSequence: native Cinetic iris, polygon and whip handoffs with stable
  local scene clocks. Camera/DepthField/RackFocus/LightSweep remain available
  throughout the complete library. Search by purpose and inspect the source.

```tsx
import {CinematicSequence} from '../../reel-kit/CinematicSequence';
// Each scene uses useCurrentFrame locally and continues after its entrance.
<CinematicSequence shots={[
 {id:'input',start:0,scene:InputScene},
 {id:'result',start:240,scene:ResultScene,
  enter:{kind:'iris',duration:36,x:540,y:1000,radius:180,color:'#ffb342'}},
 {id:'payoff',start:510,scene:PayoffScene,
  enter:{kind:'whip',duration:30,direction:'left'}},
]}/>
```

start includes the transition, not just its landing. The same incoming scene
must retain the same Sequence origin before/after the handoff. Do not reset its
clock on landing or freeze it to fit a frame. Match the mask center/radius to
the outgoing object. Let a band mask leave the picture after crossing it; do not
park an opaque rectangle over the incoming scene. Shorten/space handoffs so they
finish before the next shot. Keep important copy clear of foreground geometry.

## Deliver the result

Solve the hardest seconds in a moving proof, then review actual decoded frames.
For held content, make a camera-locked proof with fixed frames and use
review_content_motion on interior regions excluding captions/borders. Pixel
change is evidence, not a judge of meaning; inspect the changing subject too.
Render with production.py and the matched browser. Compose/master the score and
retain its rights in CREDITS.md. Check decoded chapter and join frames, pace,
font joining, color, cadence, audio duration, offset, loudness and peaks. Explain
intentional reading holds; fix accidental waits, broken masks and frozen content.
State when perceptual listening was unavailable. Deliver playable video plus
editable source/credits, not just a project folder. Never promise equal artistic
quality for every future prompt or imply an embedded model runs in the renderer.

The 84-second Film Foundry reference demonstrates these principles, with fourteen
feature-family chapters. Its length, chapter layout, amber/blue palette and art
are choices for that brief, not defaults for new films. The separate bilingual
library audit covers sampled compatibility, not automatic creative judgment.

For different brands read BRAND-DIRECTION.md and author brand-plan.json. The
coffee film's successful workflow is now a subject-independent direction packet,
not a coffee preset. MorphSurface.ts handles dynamic parametric geometry and
visibility bounds; choose entirely different shapes or another renderer for a
new subject. Actual brand identity and supplied assets/constraints take priority.
