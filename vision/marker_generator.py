from pathlib import Path

import cv2


def main():
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    directory = Path(__file__).resolve().parents[1] / "markers"
    directory.mkdir(exist_ok=True)
    for marker_id in range(10):
        image = cv2.aruco.generateImageMarker(dictionary, marker_id, 1000)
        output = directory / f"marker_{marker_id}.png"
        if not cv2.imwrite(str(output), image):
            raise OSError(f"Could not write {output}")
        print(output)


if __name__ == "__main__":
    main()
