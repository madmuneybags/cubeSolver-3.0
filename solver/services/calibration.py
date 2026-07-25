import cv2
import json
import numpy as np
import os

from services.camera import draw_calibration_overlay, get_calibration_overlay_rectangle, read_frame

CALIB_FILE = "calibration.json"
COLOR_NAMES = ["white", "yellow", "red", "orange", "blue", "green"]

def load_calibration():
    if os.path.exists(CALIB_FILE):
        with open(CALIB_FILE) as f:
            data = json.load(f)
        return {name: np.array(v) for name, v in data.items()}
    return False

def save_calibration(calibration):
    data = {name: hsv.tolist() for name, hsv in calibration.items()}
    with open(CALIB_FILE, "w") as f:
        json.dump(data, f, indent=2)

def calibrate():
    calibration = {}
    overlay_rectangle = get_calibration_overlay_rectangle()
    for color_name in COLOR_NAMES:
        while True:
            frame = read_frame()
            draw_calibration_overlay(frame)
            cv2.putText(frame, f"Calibrate: {color_name}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv2.putText(frame, "SPACE: capture | ESC: abort calibration", (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            cv2.namedWindow("Cube Scanner", cv2.WINDOW_AUTOSIZE)
            cv2.imshow("Cube Scanner", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 32:  # Space
                x, y, w, h = overlay_rectangle
                roi = frame[y:y + h, x:x + w].copy()
                hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                cell_h, cell_w = h // 3, w // 3
                cy1, cy2 = cell_h + cell_h // 4, cell_h + 3 * cell_h // 4
                cx1, cx2 = cell_w + cell_w // 4, cell_w + 3 * cell_w // 4
                cell = hsv_roi[cy1:cy2, cx1:cx2]
                median = np.median(cell.reshape(-1, 3), axis=0)
                h_val, s_val, v_val = int(median[0]), int(median[1]), int(median[2])
                print(f"  Captured: H={h_val:3d} S={s_val:3d} V={v_val:3d}")
                calibration[color_name] = np.array([h_val, s_val, v_val])
                break
            elif key == 27:  # ESC, abort
                return False

    save_calibration(calibration)
    return True
