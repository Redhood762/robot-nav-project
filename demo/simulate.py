#!/usr/bin/env python3
import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from contextlib import ExitStack

ROOT = Path(__file__).resolve().parents[1]
WS = ROOT / "ros/laundrybot_ws"
NAV = WS / "src/laundrybot_navigation"
PID = WS / "src/pid_controller"
sys.path.insert(0, str(WS / "src/laundrybot_localization"))
from laundrybot_localization.crossing import SimulatedCrossing
from laundrybot_localization.drive import EncoderModel, WheelGeometry, WheelOdometry


def run(route_file, output, crossing_enabled, replay_file, return_home=True):
    data = json.loads(route_file.read_text())
    rows = [[float(w[k]) for k in ("x", "y", "theta", "distance")] for w in data["waypoints"]]
    if not rows or not all(math.isfinite(n) for row in rows for n in row):
        raise ValueError("Expected a nonempty list of finite waypoints")
    frames = []
    geometry = WheelGeometry()
    encoder = EncoderModel(geometry)
    pose = WheelOdometry(geometry)
    pose.update(0, 0)
    crossing = SimulatedCrossing()
    dt = 0.05
    with ExitStack() as stack:
        folder = stack.enter_context(tempfile.TemporaryDirectory())
        binary = Path(folder) / "navigation"
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O2",
                        "-I", NAV / "include", "-I", PID / "include",
                        ROOT / "demo/simulate.cpp", NAV / "src/route.cpp",
                        NAV / "src/navigation_manager.cpp", NAV / "src/motion_planner.cpp",
                        PID / "src/pid.cpp", "-o", binary], check=True)
        writer = None
        if output:
            writer = csv.writer(stack.enter_context(output.open("w", newline="")))
            writer.writerow(("time", "x", "y", "theta", "state", "target_x", "target_y", "linear", "angular", "leg"))
        proc = stack.enter_context(subprocess.Popen([binary], stdin=subprocess.PIPE,
                                                    stdout=subprocess.PIPE, text=True))
        stack.callback(proc.stdin.close)
        print(data.get("route_name") or route_file.stem, flush=True)
        print(len(rows), "recorded waypoints |", "out and back" if return_home else "one way",
              "| 20 Hz | simulated encoders")
        proc.stdin.write(f"{len(rows)} {int(return_home)}\n")
        for row in rows:
            print(*row, file=proc.stdin)
        previous = None
        max_seconds = 600 if return_home else 300
        for step in range(round(max_seconds / dt) + 1):
            print(pose.x, pose.y, pose.theta, dt, file=proc.stdin, flush=True)
            reply = proc.stdout.readline().split()
            if len(reply) != 6:
                raise RuntimeError("Controller exited without returning a command")
            state, tx, ty, v, w, leg = reply
            if crossing_enabled and state != "FINISHED" and crossing.blocked(pose.x, pose.y, step*dt):
                v, w, state = "0", "0", "PAUSED"
            if writer:
                writer.writerow((round(step*dt, 2), pose.x, pose.y, pose.theta, state, tx, ty, v, w, leg))
            if replay_file and (step % 4 == 0 or previous != (state, tx, ty, leg)):
                frames.append([round(step*dt, 2), round(pose.x, 3), round(pose.y, 3), round(pose.theta, 3),
                               state, float(tx), float(ty), leg])
            if previous != (state, tx, ty, leg):
                print(f"{step*dt:6.2f} s  {leg:8} {state:16} target ({float(tx):.2f}, {float(ty):.2f})")
            previous = state, tx, ty, leg
            if state == "FINISHED":
                if replay_file:
                    replay = {"route": [[x, y] for x, y, _, _ in rows], "frames": frames}
                    replay_file.write_text(json.dumps(replay, separators=(",", ":")) + "\n")
                print(f"Stopped at ({pose.x:.3f}, {pose.y:.3f}) m.")
                return
            pose.update(*encoder.advance(float(v), float(w), dt))
        raise RuntimeError(f"Route did not finish within {max_seconds} simulated seconds")


def main():
    parser = argparse.ArgumentParser(description="Run the LaundryBot controller without ROS or hardware.")
    parser.add_argument("--route", type=Path, default=WS / "test_route.json")
    parser.add_argument("--csv", type=Path, help="Write timestamped poses and commands")
    parser.add_argument("--no-crossing", action="store_true", help="Disable the scripted obstacle")
    parser.add_argument("--replay", type=Path, help="Write a JSON replay for the Flask dashboard")
    parser.add_argument("--one-way", action="store_true", help="Finish at the destination instead of returning home")
    args = parser.parse_args()
    try:
        run(args.route, args.csv, not args.no_crossing, args.replay, not args.one_way)
    except (OSError, KeyError, ValueError, TypeError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Simulation failed: {error}\n")


if __name__ == "__main__":
    main()
