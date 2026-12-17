import os

source = os.environ.get("LAUNDRYBOT_CAMERA", "1")
CAMERA_INDEX = int(source) if source.isdecimal() else source
MODEL_NAME = "yolov8n.pt"
WINDOW_NAME = "LaundryBot vision"
