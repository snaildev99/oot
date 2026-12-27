# Roll hops on sloped ground

[Quick guide](https://snaildev99.github.io/oot/slopes/)

Hold full forward and ZL. Start with X on input 1 and tap A on the first grounded landing L. Restore that landing, then try just one X tap on L + k. A successful immediate cancel enters grounded SideStep on L + k + 1 and leaves the ground one frame later.

The PC Gym tested k = 1 through 28 at 14 settings. These comprised level ground, pitches and banks of ±5°, ±15° and ±30°, and a +22.5° bank. All 392 trials agreed on the boundary. Delays 1–12 failed, 13–28 worked. Delaying A changes the experiment.

| Pitch | First landing | Shortest cycle | Distance per cycle | Mean speed |
|---|---:|---:|---:|---:|
| −30° | 52 | 64 | 7.107796 m | 6.664 m/s |
| −15° | 41 | 53 | 5.499726 m | 6.226 m/s |
| −5° | 34 | 46 | 4.610388 m | 6.014 m/s |
| Flat | 31 | 43 | 4.273794 m | 5.963 m/s |
| +5° | 27 | 39 | 3.856153 m | 5.933 m/s |
| +15° | 21 | 33 | 3.261930 m | 5.931 m/s |
| +30° | 17 | 29 | 2.832560 m | 5.860 m/s |

Distances are projected along the lane. The measured shortest period equals first landing frame plus 12 in these tests. On a new constant incline measure the first landing, cycle distance and post-landing progress before applying the [roll allocation rule](roll-hop/). The ordering of marginal roll gains survived these slopes. On +30° the first post-landing step covered 91.23 mm compared with about 93.63 mm from a typical extra roll frame. Those can reverse order on level ground.

A hill that changes curvature during flight requires a new contact calculation. A constant-pitch cycle table cannot predict the next landing across a crest.
