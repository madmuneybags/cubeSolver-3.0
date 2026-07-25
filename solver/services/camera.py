import cv2

def get_overlay_rectangle():
    global overlay_rectangle
    return overlay_rectangle

def get_calibration_overlay_rectangle():
    global calibration_overlay_rectangle
    return calibration_overlay_rectangle

def draw_overlay(frame):
    x, y, w, h = get_overlay_rectangle()
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 0), -1)
    cv2.rectangle(overlay, (x, y), (x + w, y + h), (255, 255, 255), -1)
    cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    for i in range(1, 3):
        cx = x + i * w // 3
        cy = y + i * h // 3
        cv2.line(frame, (cx, y), (cx, y + h), (0, 255, 0), 1)
        cv2.line(frame, (x, cy), (x + w, cy), (0, 255, 0), 1)

def draw_calibration_overlay(frame):
    x, y, w, h = get_calibration_overlay_rectangle()
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 0), -1)
    cv2.rectangle(overlay, (x, y), (x + w, y + h), (255, 255, 255), -1)
    cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

def open_camera(camera):
    global cap
    global overlay_rectangle
    global calibration_overlay_rectangle
    cap = cv2.VideoCapture(camera)
    if not cap.isOpened():
        print("Error: Cannot open webcam")
        return
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    ret, frame = cap.read()
    if not ret:
        print("Error: Cannot read from webcam")
        cap.release()
        return
    
    fh, fw = frame.shape[:2]
    roi_size = min(fw, fh) // 3
    roi_x = (fw - roi_size) // 2
    roi_y = (fh - roi_size) // 2
    overlay_rectangle = (roi_x, roi_y, roi_size, roi_size)
    calibration_overlay_rectangle = (roi_x + roi_size // 3 , roi_y + (roi_size // 3 * 2), roi_size // 3, roi_size // 3)

def read_frame():
    global cap
    ret, frame = cap.read()
    return frame

def close_camera():
    global cap
    cv2.destroyAllWindows()
    if cap is not None:
        cap.release()
        cap = None
