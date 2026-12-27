"""Check the roll allocation and score observed movement. Python 3.9+, standard library."""

import argparse
from bisect import bisect_left
import csv
from decimal import Decimal
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
MIN_M, MAX_M = 3.0, 29.2
READS = 300


def rolls(n, extra):
    """Return the ordered roll lengths, putting tied extensions at the end."""
    if n < 0 or not 0 <= extra <= 15 * n:
        raise ValueError("Expected n >= 0 and 0 <= extra <= 15*n")
    if n == 0:
        return []
    if extra < 2 * n:
        pairs, odd = divmod(extra, 2)
        result = [13] * (n - pairs) + [15] * pairs
        result[-1] += odd
        return result
    q, r = divmod(extra, n)
    return [13 + q] * (n - r) + [14 + q] * r


def check_curve():
    """Compare the formula with exact dynamic programming on the published speeds."""
    with (HERE / "roll_speed.csv").open(newline="") as f:
        v = {int(i): Decimal(speed) for i, speed in list(csv.reader(f))[1:]}
    # Both sides have the same 1/60 factor. Keep the sums in speed units until the end.
    gain = [sum(v[i] for i in range(15, 15 + k)) for k in range(16)]
    best = [0]
    for n in range(1, 7):
        previous = best
        best = []
        for e in range(15 * n + 1):
            optimum = max(previous[e-k] + gain[k] for k in range(16)
                          if 0 <= e-k < len(previous))
            split = rolls(n, e)
            if sum(split) != 13*n + e or sum(gain[r-13] for r in split) != optimum:
                raise ValueError(f"Split failed for n={n}, extra={e}")
            best.append(optimum)
    return [v[i] * 1000 / 60 for i in (15, 16, 17)]


def load_frames():
    """Group per-schedule observations by one-based frame."""
    frames = [[] for _ in range(READS)]
    counts = {}
    with (HERE / "sweep.csv").open(newline="") as f:
        reader = csv.reader(f)
        next(reader)
        for n, e, t, metres, grounded in reader:
            key = int(n), int(e)
            t = int(t)
            if counts.get(key, 0) + 1 != t or grounded not in ("0", "1"):
                raise ValueError(f"Invalid observation at {key}, frame {t}")
            counts[key] = t
            frames[t-1].append((float(metres), grounded == "1", *key))
    if len(counts) != 270 or set(counts.values()) != {READS}:
        raise ValueError("Incomplete sweep")
    return frames


def maxima(frames, plate, flexible):
    """M(t). On the plate, check that each new record leaves no coverage gap."""
    result = []
    record = 0.0
    for row in frames:
        for x, ground, n, e in row:
            if (plate and not ground) or (e and not flexible) or x <= record:
                continue
            if plate and record < MAX_M and x > max(record, MIN_M) + 2:
                raise ValueError("Gap in grounded coverage")
            record = x
        result.append(record)
    if record < MAX_M:
        raise ValueError("Sweep ended before the last goal")
    return result


def steps(reference, flexible):
    """Emit each constant-time interval, keeping the right endpoint inclusive."""
    left = MIN_M
    for right in sorted({x for x in reference + flexible if MIN_M < x < MAX_M} | {MAX_M}):
        fixed = bisect_left(reference, right) + 1
        best = bisect_left(flexible, right) + 1
        yield left, right, fixed, best, fixed - best
        left = right


def finish(frames, plan, d, plate):
    """Score one recorded schedule. A hop may carry it over the entire plate."""
    for t, row in enumerate(frames, 1):
        for x, ground, n, e in row:
            if (n, e) == plan and x >= d and (not plate or (ground and x <= d + 2)):
                return t
    return "no hit"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distance", type=float, nargs="?", default=27.8, help="goal in metres")
    parser.add_argument("--steps", action="store_true", help="output all finish intervals as CSV")
    args = parser.parse_args()
    d = args.distance
    if not MIN_M <= d <= MAX_M:
        parser.error("Distance must be between 3 and 29.2 metres")
    gains = check_curve()
    frames = load_frames()
    if args.steps:
        table = csv.writer(sys.stdout, lineterminator="\n")
        table.writerow(["goal", "after_m", "through_m", "fixed", "best", "saved"])
    else:
        print("a, b, c (mm) =", ", ".join(f"{x:.8f}" for x in gains))
        print(f"Goal at {d} m. Times in frames.")
    for goal in ("plane", "grounded"):
        plate = goal == "grounded"
        ref = maxima(frames, plate, False)
        flex = maxima(frames, plate, True)
        if args.steps:
            table.writerows((goal, *row) for row in steps(ref, flex))
            continue
        t0, t1 = bisect_left(ref, d) + 1, bisect_left(flex, d) + 1
        saved = sum(a < d <= b for a, b in zip(ref, flex))
        if saved != t0 - t1:
            raise ValueError("Step sum and finish times disagree")
        # Break ties by preferring zero delay, then fewer rolls and less delay.
        _, n, e = min((e != 0, n, e) for x, ground, n, e in frames[t1 - 1]
                      if x >= d and (not plate or (ground and x <= d + 2)))
        print(f"{goal:8} fixed {t0}, best {t1}, saved {saved}")
        print(f"         one winning split = {rolls(n, e)}")
        cruise = finish(frames, (6, 0), d, plate)
        backfill = finish(frames, (5, 36), d, plate)
        print(f"         example runs at this distance | six 13s {cruise}, 20/20/20/20/21 {backfill}")


if __name__ == "__main__":
    main()
