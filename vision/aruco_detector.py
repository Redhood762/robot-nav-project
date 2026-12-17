import cv2


class ArucoDetector:

    def __init__(self):
        self.dictionary = cv2.aruco.getPredefinedDictionary(
            cv2.aruco.DICT_4X4_50
        )

        self.parameters = cv2.aruco.DetectorParameters()

        self.detector = cv2.aruco.ArucoDetector(
            self.dictionary,
            self.parameters
        )

    def detect(self, frame):
        corners, ids, rejected = self.detector.detectMarkers(frame)

        return corners, ids

    def draw(self, frame, corners, ids):
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(
                frame,
                corners,
                ids
            )

        return frame
