import argparse
from pathlib import Path

import cv2
from aruco_detector import ArucoDetector
from camera import Camera
from config import CAMERA_INDEX


def main():
    parser = argparse.ArgumentParser(description="Read ArUco IDs from an image or camera.")
    parser.add_argument("--image", type=Path, help="Detect a marker in a still image and print its ID")
    args = parser.parse_args()
    aruco = ArucoDetector()
    if args.image:
        frame = cv2.imread(str(args.image))
        if frame is None:
            parser.exit(1, "Could not read image\n")
        frame = cv2.copyMakeBorder(frame, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        _, ids = aruco.detect(frame)
        if ids is None:
            parser.exit(1, "No markers found\n")
        print("Detected:", *ids.flatten())
        return
    camera = Camera(CAMERA_INDEX)
    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                break
            corners, ids = aruco.detect(frame)
            cv2.imshow("ArUco test", aruco.draw(frame, corners, ids))
            if ids is not None:
                print("Detected:", *ids.flatten())
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
