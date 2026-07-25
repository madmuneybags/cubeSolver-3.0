from services.calibration import load_calibration
calibration = None
def classify_color(hsv_pixel):
    global calibration
    if not calibration:
        calibration = load_calibration()
    h, s, v = float(hsv_pixel[0]), float(hsv_pixel[1]), float(hsv_pixel[2])
    best_name = None
    best_dist = float("inf")
    for name, ref in calibration.items():
        rh, rs, rv = float(ref[0]), float(ref[1]), float(ref[2])
        dh = min(abs(h - rh), 180 - abs(h - rh))
        dist = (dh * 2) ** 2 + (s - rs) ** 2 + (v - rv) ** 2
        if dist < best_dist:
            best_dist = dist
            best_name = name
    if best_dist > 80000:
        return None
    return best_name
