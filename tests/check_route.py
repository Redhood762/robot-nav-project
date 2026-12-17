import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile


def verify_run(root, folder, outbound, return_home):
    trace = folder / "run.csv"
    command = [sys.executable, root / "demo/simulate.py", "--csv", trace]
    if not return_home:
        command.append("--one-way")
    subprocess.run(command, check=True)
    with trace.open() as stream:
        rows = list(csv.DictReader(stream))
    plan = outbound + outbound[-2::-1] if return_home else outbound
    poses = iter(rows)
    for target in plan:
        if not any(math.hypot(float(row["x"]) - target["x"], float(row["y"]) - target["y"]) <= 0.15
                   for row in poses):
            raise AssertionError(f"Missed waypoint {target}")
    holds = [r for r in rows if r["state"] == "PAUSED"]
    assert len(holds) == 60 and len({(r["x"], r["y"]) for r in holds}) == 1
    assert all(float(r["linear"]) == float(r["angular"]) == 0 for r in holds)
    if return_home:
        turnaround = next(r for r in rows if r["leg"] == "return")
        assert turnaround["state"] == "TURN" and float(turnaround["linear"]) == 0
        assert math.hypot(float(turnaround["x"]) - outbound[-1]["x"],
                          float(turnaround["y"]) - outbound[-1]["y"]) <= 0.12
    else:
        assert all(r["leg"] == "outbound" for r in rows)
    end = rows[-1]
    assert end["state"] == "FINISHED" and float(end["linear"]) == float(end["angular"]) == 0
    assert math.hypot(float(end["x"]) - plan[-1]["x"], float(end["y"]) - plan[-1]["y"]) <= 0.15
    assert abs(math.remainder(float(end["theta"]) - plan[-1]["theta"], 2*math.pi)) <= 0.05236


def main():
    root = Path(__file__).resolve().parents[1]
    outbound = json.loads((root / "ros/laundrybot_ws/test_route.json").read_text())["waypoints"]
    with tempfile.TemporaryDirectory() as folder:
        for return_home in (True, False):
            verify_run(root, Path(folder), outbound, return_home)
    print("Verified both modes, waypoint order, simulated crossing and final pose.")


if __name__ == "__main__":
    main()
