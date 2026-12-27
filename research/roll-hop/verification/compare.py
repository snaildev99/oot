"""Read sloperinaGZ remote.py logs. The two hop tapes are the timing anchors."""
import argparse
import csv
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
# Two horizontal coordinates, each rounded to 0.001 m at both ends.
MARGIN = math.sqrt(2) * 0.001 + 1e-9


def rows(path):
    text = path.read_bytes()
    log = text.decode("utf-16" if text.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
    out = []
    for line in log.splitlines():
        if not re.search(r"\bt\s+y=", line):
            continue
        fields = dict(re.findall(r"(\w+)=([^\s]+)", line))
        frame = int(line.split()[0])
        if out and frame != out[-1][0] + 1:
            raise ValueError(f"Trace gap or duplicate at game frame {frame}")
        if int(fields.get("paused", 0)):
            raise ValueError(f"Paused at game frame {frame}")
        ground = int(fields["ground"])
        x, z = float(fields["x"]), float(fields["z"])
        if ground not in (0, 1) or not all(map(math.isfinite, (x, z))):
            raise ValueError(f"Invalid ground or position at game frame {frame}")
        out.append((frame, x, z, ground))
    if len(out) < 10:
        raise ValueError("No usable trace. Supply remote.py output with frame numbers, x, z and ground.")
    return out


def score(log, run):
    with (HERE / "observed.csv").open(newline="") as f:
        ref = [r for r in csv.DictReader(f) if r["run"] == run]
    # Align once on the first airborne sample. No later resynchronization.
    air = next((i for i, r in enumerate(log) if not r[3]), None)
    if air is None or not (2 <= air <= 10) or len(log) < air + len(ref) - 2:
        raise ValueError("Expected a short neutral lead, one immediate hop and a complete trace.")
    start = air - 2
    if any(math.hypot(x-log[0][1], z-log[0][2]) > MARGIN for _, x, z, _ in log[:air]):
        raise ValueError("Movement before the first hop. Check the starting state.")
    print(f"First airborne game frame {log[air][0]} aligned to Gym read 3.")
    data = log[start:start+len(ref)]
    # A straight line has the same length for every horizontal heading.
    # Flag any transverse motion, since it invalidates the distance comparison.
    x0, z0 = log[0][1:3]
    dx, dz = data[-1][1] - x0, data[-1][2] - z0
    length = math.hypot(dx, dz)
    if length < 1:
        raise ValueError("Less than a metre of travel.")
    lateral = max(abs((x-x0)*dz - (z-z0)*dx)/length for _, x, z, _ in data)
    print(f"Maximum lateral departure from the endpoint line {lateral*1000:.2f} mm.")
    if lateral > 0.005:
        raise ValueError("Trace departs from a straight line by over 5 mm. Inspect the starting pose and camera.")
    observed = [(i, frame, math.hypot(x-x0, z-z0), g)
                for i, (frame, x, z, g) in enumerate(data, 1)]
    land = next((i for i, _, _, g in observed if i > 3 and g), None)
    print(f"First landing on read {land}. Gym reference 31.")
    mismatch = [i for i, _, _, g in observed if g != int(ref[i-1]["grounded"])]
    errors = [abs(d-float(ref[i-1]["distance_m"])) for i, _, d, _ in observed]
    print("Ground flag differences", len(mismatch), "  First five", mismatch[:5])
    print(f"Largest horizontal distance difference {max(errors)*1000:.3f} mm on read {errors.index(max(errors))+1}.")
    for plate in (False, True):
        name = "Plate" if plate else "Plane"
        eligible = [(i, f, d) for i, f, d, g in observed if not plate or g]
        def first(margin):
            return next(((i, f) for i, f, d in eligible if d >= 27.8 + margin
                         and (not plate or d <= 29.8 - margin)), None)
        maybe, certain = first(-MARGIN), first(MARGIN)
        goal = next(int(r["read"]) for r in ref if float(r["distance_m"]) >= 27.8
                    and (not plate or (int(r["grounded"]) and float(r["distance_m"]) <= 29.8)))
        if maybe != certain:
            print(name, "ambiguous after rounding. First possible and first certain (read, raw frame)",
                  maybe, certain, "  Gym", goal)
        elif certain is None:
            print(name, "not reached in the comparison window. Gym", goal)
        else:
            print(f"{name} read {certain[0]}, raw game frame {certain[1]}. Gym {goal}.")
    print("Compare the raw trace before interpreting a mismatch. Position and contact can use different clocks.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run", choices=("cruise", "backfill", "rollout"))
    cli.add_argument("log", type=Path)
    opt = cli.parse_args()
    try:
        score(rows(opt.log), opt.run)
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"Trace check failed. {e}")
