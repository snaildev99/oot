# Research notebook

[OoT Movement Guide](https://snaildev99.github.io/oot/) has the short versions. These notes preserve the measurements, the controls and the limits of each claim.

| Question | Evidence |
|---|---|
| [When should I lengthen a roll?](roll-hop/) | Flat course, 270 simulated schedules, full-game checks and [controller inputs](roll-hop/verification/) |
| [Does the 13-frame rule change uphill?](slopes.md) | 392 isolated taps in the PC game |
| [Can I join rolls with a slash?](rolls.md) | Child and adult comparisons in the PC game |
| [Can I skip the roll entirely?](bhop/) | PC tests and an emulator replay over 26.2 m |
| [How fast can I repeat a jump slash?](jsc.md) | Menu timings, wall and ivy comparisons, emulator replay in Kokiri Forest |
| [What launches Link off a chest?](actor-jump.md) | Full-game surface tests and controlled changes to the physics setup |

## Reading the measurements

**Gym** means the PC game running scripted inputs from controlled starting conditions. **Simulator** means a faster movement model used to compare candidates. **Emulator** indicates a separate replay of the specific inputs stated in the note. No result here establishes console timing.

An input frame is one sample at 60 Hz unless the experiment says otherwise. Menu time counts even while movement is frozen. An impulse interval measures one cycle, while a finish frame includes whatever approach and recovery the experiment specifies. Average speed is distance divided by elapsed time. A single velocity sample can differ greatly from that average.

For controlled comparisons, start with matching equipment, pose, facing, camera, surface and finish rule. On slopes, measure along the lane. At a boundary, report the first qualifying sample and the preceding one. Millimetre-rounded positions sometimes leave the order unresolved.

Community context and prior work for roll hops appear in the [backfill references](roll-hop/#scope-and-prior-work). A measured example here makes no claim of priority or global optimality.
