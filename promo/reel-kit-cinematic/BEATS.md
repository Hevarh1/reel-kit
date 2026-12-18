# Obsidian / light architecture

The connected object is an illuminated film portal. The film moves from one idea, into a moving world, through several film interpretations, and finally back to Reel Kit.

| Frames / seconds | Shot and readable copy | Handoff |
|---|---|---|
| 0–239 / 0–4 | Macro pullback and orbit. بیرۆکەت بنووسە — write your idea. Whole shaped line arrives at 1.33s. | Hexagonal face reveals the next world, then the camera dives through it. |
| 240–515 / 4–8.6 | Illuminated architecture, reflective floor and camera arc. بیرۆکەت زیندوو بکەوە — bring your idea to life. | Accelerating left whip, same obsidian ground, stereo air follows. |
| 516–831 / 8.6–13.87 | Film frames at six depths. بە زمانی خۆت — in your language. بە کوردی. بە شێوازی خۆت. — in Kurdish, in your own style. | Foreground layers pass camera; the central film grows into the next shot. |
| 832–1319 / 13.87–22 | Pullback and orbit reveal glass film surface; a broad light sweep crosses it. بیرۆکەت بکە بە ڤیدیۆ — turn your idea into video. Reel Kit resolves; کەمتر بنووسە. زیاتر داهێنە. — write less, create more. | Restrained living drift and final reading hold. |

Palette: near-black #060b12, silvery white #f1f6f5, mint #a4ffe0, violet atmospheric light. Original procedural architecture and glass frames; no fabricated interface. Full Sorani runs use local Vazirmatn, direction RTL. Cinetic components act on whole scenes and physical objects, not individual Kurdish letters.

Music: Machina, Scott Buckley, 48–70s excerpt. Original synthesized air, contact and glass effects attached to the transitions. No narration.

## Render findings

The first depth-field proof exposed panels crossing the headline. Headline and footer now have an explicit foreground layer. The face preview begins after the opening camera settles, preserving the connection to the glass object. Procedural grain is rasterized once and reused; unnecessary per-portal blur layers were removed for reliable full-resolution rendering.

The native GPU backend produced intermittent black patches and tiled image corruption visible only in the decoded transition strips. That export was rejected; the final uses the software backend after a serial transition proof.

The matching Chrome Headless Shell passed the same full-resolution transition test with one worker. The final uses this matching browser, avoiding the incompatible system Chrome backend.

Final review: matching-browser delivery has no isolated spikes or repeated-cadence frames. Its decoded opening, face dive, whip, and film expansion are clean. The two local motion flags occur at the departing depth layer and the moving sheen; no image corruption is visible in the corrected handoffs.
