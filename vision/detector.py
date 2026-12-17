from ultralytics import YOLO
from config import MODEL_NAME

class Detector:

    def __init__(self):
        print("Loading YOLO...")
        self.model = YOLO(MODEL_NAME)
        print("YOLO loaded.")

    def detect(self, frame):
        return self.model(frame, verbose=False)
