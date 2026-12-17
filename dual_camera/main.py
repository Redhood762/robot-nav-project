import argparse

import cv2


def source(value):
    return int(value) if value.isdecimal() else value


def main():
    parser = argparse.ArgumentParser(description="Display the phone and marker cameras side by side.")
    parser.add_argument("phone", type=source, help="Camera index, video file, or stream URL")
    parser.add_argument("marker", type=source, help="Camera index, video file, or stream URL")
    args = parser.parse_args()
    phone = cv2.VideoCapture(args.phone)
    marker = cv2.VideoCapture(args.marker)
    try:
        while True:
            ok_phone, left = phone.read()
            ok_marker, right = marker.read()
            if not (ok_phone and ok_marker):
                break
            frames = [cv2.resize(frame, (640, 480)) for frame in (left, right)]
            cv2.imshow("LaundryBot dual camera", cv2.hconcat(frames))
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        phone.release()
        marker.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
