# Can you reproduce the six-frame difference?

Start with [cruise](cruise.txt) and [backfill](backfill.txt). Each is one sloperinaGZ script. The table and [observations](observed.csv) come from full Longshot Gym replays on a custom straight course. The scripts reproduce the input schedules in [inputs.csv](inputs.csv). They still need testing on Lichii and hardware.

| Script | Movement | Pass 27.80 m | Grounded in 27.80–29.80 m |
| --- | --- | ---: | ---: |
| [sprint](sprint.txt) | Hold A from the start | 327 | 327 |
| [rolls](rolls.txt) | Tap A on 2, 31, 60, then every 29 frames | 306 | 306 |
| [cruise](cruise.txt) | Six 13-frame rolls between seven hops | 282 | 289 |
| [backfill](backfill.txt) | Rolls of 20, 20, 20, 20 and 21 frames between six hops | 283 | 283 |
| [rollout](rollout.txt) | Optional control. Skip the seventh hop and keep holding forward + ZL | 289 | 289 |

## Run the check

1. Use child Link in version 1.1.1. Find at least 30 m of level, dry ground with no obstacles, targets, transitions or camera changes. Let Link settle at rest with the camera behind him, facing along the lane. Start with neutral controls. Restore that same start before each trial. The Gym used a custom deck at (0, 160, 30) facing −Z. Those coordinates describe the test setup and could be out of bounds in an ordinary map.
2. Enable remote control in sloperinaGZ. With gameplay running and the controller untouched, send the entire file in one go using [remote.py](https://github.com/PracticeROM/sloperina/blob/master/tools/remote.py). From the sloperina checkout, substituting the path to your copy of the file, run

   ```sh
   python3 tools/remote.py --timeout 120 < cruise.txt > cruise.log
   ```

   The [harness notes](https://github.com/SokolskyNikita/oot26-on-mac/blob/main/tools/harness/README.md#input) explain the game clock. Each script requests a trace, waits four frames with the controller untouched, plays the listed inputs, releases the controls and waits two more frames. The initial wait gives the log a stationary reference. Input 1 in the CSV is the first pad command after that wait. Sending the steps separately can introduce gaps.
3. Measure distance each game frame by projecting horizontal displacement from the start onto the initial forward direction. For −Z this is simply `z_start − z`. Score the first read at or beyond 27.80 m, then the first grounded read in the 2 m strip. Use a contact flag if available. Height alone can be misleading. The sixth backfill landing registers while Link's reported height is still about 1.47 cm above the starting height.

## Check a log with Python

From this folder, give the checker the output of each full script.

```sh
python compare.py cruise cruise.log
python compare.py backfill backfill.log
python compare.py rollout rollout.log
```

The optional rollout check needs its own run. For these three hop scripts the checker aligns **once**, on the first airborne frame. It reports the raw game clock too. For a straight path, the length of the horizontal displacement equals the distance along the lane. The checker flags deviations from the straight line, rejects missing frames and compares only through each Gym recording's last read. The sprint and rolls-only controls have no airborne event, so compare those manually.

The [trace formatter](https://github.com/PracticeROM/sloperina/blob/f16dcd01bc5930340210f8204548d7957ef13210/src/app/remote_game.cpp) reads the drawn position and prints three decimal places in metres. It also reports a ground flag. Two rounded X/Z points can introduce up to about 1.42 mm of distance error. The checker reports an ambiguous finish if that precision changes the answer. A different sampling point for displayed position and ground contact can also affect timing. The parser was checked with simulated log lines made from the Gym observations. An actual Lichii log is still needed.

## Compare clocks and positions

- **Inputs** are one-based. Each CSV row holds the listed buttons and stick values for `frames` ticks starting at `first_input`. A dash releases the buttons. Both hop runs hold forward and ZL, tap X on input 1 and tap A on input 31. The next X is on 44 for cruise or 51 for backfill.
- **Observations** are one-based too. Gym read 1 still shows the preceding neutral state. Read 2 shows the first action. The first airborne read is 3 and the first landing is 31, about 2.987 m from the start. Check for a fixed sampling offset against these early events and use the same offset throughout. Keep the raw frame numbers. The CSV gives distance and height relative to the start, a grounded flag (1 means grounded) and a simplified movement label.
- **The deciding frames** are 282 and 283. On 282 cruise is airborne at 27.88277 m while backfill has landed at 27.72631 m. On 283 backfill is rolling at 27.83297 m. Cruise lands on 289.
- **The optional control** reached 27.799447775 m on read 288, only 0.55 mm short. A rounded display of 27.80 m cannot settle this one. Keep full precision if possible. Starting coordinates, surface and rounding can shift a borderline result.

The most useful result is the raw trace with the game and plugin versions, starting pose, first takeoff and landing, and both finish reads. If ground contact is unavailable, the per-frame position and speed trace alone still helps test the movement model.
