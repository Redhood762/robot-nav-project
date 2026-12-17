import cv2

class Visualizer:

    def draw(self, frame, obstacles):

        height, width = frame.shape[:2]


        left = width // 3
        right = 2 * width // 3

        cv2.line(frame, (left, 0), (left, height), (255, 255, 255), 2)
        cv2.line(frame, (right, 0), (right, height), (255, 255, 255), 2)

        for obstacle in obstacles:

            x1, y1, x2, y2 = obstacle["bbox"]
            cx, cy = obstacle["center"]


            if obstacle["distance"] == "NEAR":
                color = (0, 0, 255)
            elif obstacle["distance"] == "MEDIUM":
                color = (0, 255, 255)
            else:
                color = (0, 255, 0)


            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)


            cv2.circle(frame, (cx, cy), 5, color, -1)


            text = (
                f"{obstacle['type']} | "
                f"{obstacle['direction']} | "
                f"{obstacle['distance']}"
            )

            cv2.putText(
                frame,
                text,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

        return frame
