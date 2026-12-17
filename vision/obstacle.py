class ObstacleDetector:
    def get_obstacles(self, results):
        result = results[0]
        detections = []
        width = result.orig_shape[1]
        for box in result.boxes:
            label = result.names[int(box.cls[0])]
            if label != "person":
                continue
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            cx, cy = int((x1+x2)/2), int((y1+y2)/2)
            height = y2 - y1
            if height < 150:
                distance = "FAR"
            elif height < 300:
                distance = "MEDIUM"
            else:
                distance = "NEAR"
            if cx < width // 3:
                direction = "LEFT"
            elif cx < 2 * width // 3:
                direction = "CENTER"
            else:
                direction = "RIGHT"
            detections.append({
                "type": label, "confidence": float(box.conf[0]),
                "direction": direction, "distance": distance, "center": (cx, cy),
                "bbox": (int(x1), int(y1), int(x2), int(y2)),
            })
        return detections
