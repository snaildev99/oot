# Boomerang cancel timing

[Quick guide](https://snaildev99.github.io/oot/bhop/) · [Boomerang inputs](bhop.txt) · [Roll-hop inputs](roll-hops.txt)

Child Link, forward held, sword equipped, Boomerang assigned to ZR and hands empty. In the flat-ground PC test on 1.1.1, hop on 1, ZR on 28, Y on 29, then begin the next hop on 30. The 29-frame period counts from one takeoff input to the next.

The working explanation is a sequence of two cancellations. Drawing the sword interrupts the forward hop with a jump attack. Putting away the Boomerang interrupts that attack. That leaves Link falling with no ordinary landing recovery. ZR alone retained the ordinary recovery. Y alone led to the long jump-attack recovery. Substituting the Slingshot failed.

## Timing controls in the Gym

| Input change | Observation |
|---|---|
| Y on the same frame as ZR, or 2 or 3 frames later | Failed cancel |
| Y one frame after ZR | Successful cancel |
| ZR held for 1–28 frames or Y for 1–20 | Same successful chain when the next press was fresh |
| ZR on 26 instead of 28 | 6.20 m/s in the tested chain |
| ZR on 18 | 5.97 m/s |

With ZR on 28 and Y on 29, moving the next hop to 30, 31, 32 or 33 gave 6.40, 6.19, 5.99 and 5.82 m/s respectively. Missing the swap altogether costs much more than delaying the next hop. In the recovery test, Y two, three or five frames after ZR led to a normal slash and an 11–12 frame loss.

## Independent replay

Lichii with sloperinaGZ 0.0.19, game 1.1.1, level castle hallway. The prepared save supplied the Boomerang. Both input scripts include the trace commands.

| Run | Period | Speed on this course | First frame past 26.2 m, PC | Emulator |
|---|---:|---:|---:|---:|
| Boomerang | 29 | 6.400 m/s | 249 | 249 |
| Roll hops | 43 | 5.957 m/s | 267 | 267 |

Two cold starts reproduced the Boomerang trace. Its distance agreed with the PC trace to within 0.5 mm across 264 frames. The 18-frame margin is 0.30 seconds. The separate flat station measured 5.963 m/s over a complete roll-hop cycle. Neither figure estimates a whole route with turns. The replay did not cover slopes, backhops or grounded finishes.
