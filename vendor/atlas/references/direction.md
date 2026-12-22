# Directing a remix

The example uses a 1920 × 1080 design grid. Compose against that grid even for a smaller preview. Preserve subframe sampling for fast moves. The times below are in seconds.

| Time | What the audience sees | Edit here |
| --- | --- | --- |
| 0–2.21 | Macro foil folds, pull back, three tickets fan out, On sale. | ticketMap, rosette, ticket, renderFirst, wiggle |
| 2.21–4.76 | The same pass moves into checkout, then the buyer adds a second ticket and pays. | checkout, point, ticket |
| 4.76–6.25 | A payment ripple expands into a check, which shrinks into a seat. | checkout, arena, tick |
| 6.25–8.8 | Seat colours sweep in order as the count climbs to 500. | seats, odometer, arena |
| 8.8–10.55 | A capsule opens into Sold out. Paper stubs bend through the frame. | burst, stubdata, smallTickets |
| 10.55–12.5 | Diagonal colour bands reveal the final wordmark. | finish, stripe |

## Match the movement to the product

A coffee launch might follow a bag through checkout. Turn the check into a cup lid viewed from above, then pull back to a tray of completed orders. Replace the foil with a moving bean or a print designed for the roaster. Update the currency glyphs, receipt, burst and headline. For SaaS, let a clicked toggle become the first completed step in a project, then show a finished deliverable. Keep each scene readable without sound.

Use one shared position, scale and velocity at each handoff. The ticket and the checkout share the same camera. The expanding button and the seating plan share a center. Otherwise the viewer sees a jump. Test frames before and after the handoff. Bring the CTA to rest before the pointer touches it. Leave the last wordmark readable for at least three quarters of a second.

For custom logos use the supplied vector or image with its original aspect ratio and safe spacing. Inspect small labels on the hero and the flying stubs. Measure long text with the final font loaded. The checkout digit wheel assumes a symbol, two digits, a decimal point and two zeros. For wider prices rewrite the wheel to measure prefix widths, resize the button and derive all totals from the same amount. Seat counts and fill order must agree. Keep simulated data clearly identified in the handoff.

The score is 125 BPM. The main touches are 3.41 and 4.35, the chime starts at 4.80 and the last flourish starts at 11.04. Use assets/score.py to retime the music. Keep the scene length, HTML playback limits and MP4 frame count in sync if you change the duration.