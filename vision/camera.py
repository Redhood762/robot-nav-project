import cv2
from config import CAMERA_INDEX


class Camera:
    def __init__(self, source=CAMERA_INDEX):
        self.cap = cv2.VideoCapture(source)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open the selected camera or video file.")

    def read(self):
        return self.cap.read()

    def release(self):
        self.cap.release()
