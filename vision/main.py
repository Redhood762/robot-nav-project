import argparse

import cv2
from camera import Camera
from config import CAMERA_INDEX, WINDOW_NAME
from detector import Detector
from obstacle import ObstacleDetector
from visualizer import Visualizer


def main():
    parser = argparse.ArgumentParser(description="Display person detections on video.")
    parser.add_argument("--source", default=str(CAMERA_INDEX), help="Camera index, stream URL or video file")
    args = parser.parse_args()
    detector = Detector()
    obstacle_detector = ObstacleDetector()
    visualizer = Visualizer()
    camera = Camera(int(args.source) if args.source.isdecimal() else args.source)
    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                break
            obstacles = obstacle_detector.get_obstacles(detector.detect(frame))
            cv2.imshow(WINDOW_NAME, visualizer.draw(frame, obstacles))
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
