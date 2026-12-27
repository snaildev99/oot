# When should Link delay a forward hop?

**An experiment by Snail ([snaildev99](https://github.com/snaildev99)) · Ocarina of Time (2026) · Child Link**

At 27.80 m, taking every forward hop as early as possible crosses a vertical plane **one frame sooner**. Require Link to touch the ground in the finish area and the same sequence finishes **six frames later**. The difference is where the next hop puts his feet.

| Straight-line movement | Cross the plane | Grounded on the plate |
| --- | ---: | ---: |
| Hold forward and A | 327 | 327 |
| Repeat rolls at the first opportunity | 306 | 306 |
| Cruise with six 13-frame rolls | **282** | 289 |
| Backfill with 20, 20, 20, 20, 21 | 283 | **283** |

These are one-based game observations at 60 Hz from Station 01, a custom flat course in the Longshot PC recompilation. The Gym replays controller inputs and records Link's movement. A faster simulator let us test many schedules from the same start. The four rows above were replayed in the full PC game. **An independent emulator or console check is still open.** The [verification kit](verification/) includes input scripts, measurements and a guide to comparing clocks.

**Want to test this on Lichii?** Start with [cruise](verification/cruise.txt) and [backfill](verification/backfill.txt). The [log checker](verification/compare.py) compares a sloperinaGZ trace against the recorded movement. This repository contains measurements and independent analysis tools only. You can reproduce the graphs' numerical results without the game or the Gym.

[Interactive graphs](https://snaildev99.github.io/oot/backfill/) · [All movement notes](../)

## What happened on the last hop?

We scored the same motion two ways. The plane counts the first sample at or beyond distance $d$, even in midair. The plate counts the first grounded sample in the two-metre strip $[d,d+2]$. Both rules refer to the position recorded by the Gym. Individual cutscene and loading triggers may use different conditions.

* **Cruise** takes a seventh hop. On frame 282 Link is already 8.28 cm past the near edge, still airborne. He lands on 289.
* **Backfill** spreads 36 extra frames over the five rolls before hop six. Link lands 7.37 cm short on 282. One grounded step carries him over the edge on 283. Another split, 20/20/20/21/21, ties by landing on 283.
* **Skipping hop seven** is a useful control. After five short rolls and six hops, continuing forward on the ground reaches 27.7994478 m on 288. That's about **0.55 mm short**. It also finishes on 289.

## Reproduce the calculation

Run from this directory with Python 3.9 or later. Everything needed to score the recorded samples is here.

```sh
python reproduce.py 27.80
python reproduce.py 26.20
python reproduce.py --steps > finish-intervals.csv
```

The first two commands report both finish rules, a winning split and how the two example runs fare at that distance. The last writes the exact step intervals for goals from 3 to 29.2 m. Each row covers `after_m < d <= through_m`. The first row for each rule also includes 3 m.

The [sweep](sweep.csv) contains 300 observations per schedule. Each row records the number of planned rolls between hops (`n`), total extra frames (`extra`), one-based observation, forward displacement in metres and ground eligibility. A longer plan can still be in progress at frame 300. The [speed samples](roll_speed.csv) describe the immediate post-landing roll and its transition. The script also checks the allocation below against dynamic programming for every budget with one through six rolls.

## How much does backfill save at distance $d$?

The **fixed** family uses 13 frames per roll between hops. It can stop hopping and roll out. The **flexible** family includes every fixed plan and the tested delayed schedules. Both start from rest, hold forward and ZL, tap X on input 1 and tap A on landing. We tested 270 schedules covering zero through six rolls between hops. For each tested roll count and delay, we used one split selected by the rule below.



For either finish rule, let $M_i(t)$ be the furthest eligible distance seen **through** frame $t$ in family $i$, with 0 for fixed and 1 for flexible. The first arrival and frames saved are

$$
T_i(d)=\min\{t:M_i(t)\ge d\}
$$

$$
S(d)=T_0(d)-T_1(d)
=\sum_{t=1}^{299}\mathbf{1}\{M_0(t)<d\le M_1(t)\}.
$$

Each term counts one frame when a flexible run has finished and no fixed run has. For the plate, a grounded observation at $x$ covers goals in $[x-2,x]$. The script checks that the successive records cover the tested range without gaps. A single run can jump clear over the plate, so the two example runs are scored directly.

At 27.80 m the grounded sum counts frames 283–288. The plane sum is zero because the flexible family can choose cruise. Comparing just the two example runs gives the one-frame plane win for cruise in the opening table. At 26.20 m both rules improve from 267 to 266. The best observed savings across the sweep are two frames for the plane and six for the plate.

## How to distribute a fixed delay

A 13-frame roll gives a 43-frame hop cycle here. A longer roll can shift the next landing. For $n$ rolls and $E$ extra frames, the last planned landing is on frame $31+43n+E$ when the chain completes. To arrive as far forward as possible on that frame, we measured the extra distance each extension gives.



The grounded transition after a roll of length $r$ uses speed sample $v_{r+1}$. A 13-frame roll already includes sample 14 through that transition. Extending it once therefore adds **sample 15**. In millimetres the $j$th gain is $m_j=1000v_{14+j}/60$.

| Extension | Speed sample | Gain in mm |
| --- | ---: | ---: |
| $a$, from 13 to 14 | 15 | 93.63222122 |
| $b$, from 14 to 15 | 16 | 93.63257090 |
| $c$, from 15 to 16 | 17 | 93.63234838 |

The large time save comes from timing the landing. These much smaller speed differences rank splits that cost the **same** time. For $k$ extra frames on one roll, write $G(k)=\sum_{j=1}^k m_j$. The additive model maximizes

$$
B_n(E)=\max_{\substack{\sum_i k_i=E\\0\le k_i\le15}}\sum_{i=1}^n G(k_i).
$$

On this curve $b>c>a$, $a+b>2c$, and the gains decrease after $c$. That gives a short exchange argument.

1. **Avoid singles when $E\ge2$.** Two singles improve as one pair because $b>a$. A single and a pair improve as one triple because $c>a$. With a single and a longer extension, moving the latter's last frame to the single earns $b$ and costs at most $c$.
2. **Fill pairs first.** While a roll has zero extras, any two frames above existing pairs cost at most $2c$ to move. A fresh pair earns $a+b$. For $2\le E<2n$, make $\lfloor E/2\rfloor$ pairs and turn one into a triple when $E$ is odd. For $E=1$, use a single.
3. **Then balance.** Once every roll has a pair, the declining gains favor moving a frame from a longer extension to a shorter one whenever their lengths differ by at least two. For $E=nq+r$ with $0\le r<n$, assign $q$ extras to $n-r$ rolls and $q+1$ to the other $r$ rolls.

We place tied extensions at the end. With five rolls, three extras give 13/13/13/13/16, four give 13/13/13/15/15, and 36 give **20/20/20/20/21**. Recompute the split for each budget. The model assumes the same additive speed profile on every roll. Coordinate rounding can erase tiny gains, so the finish calculation uses measured positions.

## Scope and prior work

These results describe the tested straight-line schedules on level ground. Steering, slopes, different starting speeds, alternate inputs and other trigger rules could change the result. The allocation proof applies to the measured model. The sweep establishes the fastest observed schedules within the sample.

[Nozzly's movement comparison](https://www.youtube.com/watch?v=EuzY58MJ0sk) and the [community movement notes](https://github.com/SokolskyNikita/oot26-on-mac/blob/main/OOT-GLITCHES.md#movement-findings-that-are-not-glitches) cover the advantage of roll hops for child Link. [A loading-zone experiment](https://youtu.be/4SPsDvbOQM8) shows why the final approach matters. [Nikita's game-frame scripting](https://github.com/SokolskyNikita/oot26-on-mac/blob/main/tools/harness/README.md#input) offers a way to test these timings independently.
