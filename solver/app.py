import argparse
import json
import cv2
import numpy as np
import socket
import subprocess

from discovery import find_address
from services.calibration import calibrate
from services.camera import open_camera, close_camera, read_frame, draw_overlay, get_overlay_rectangle
from services.color import classify_color

FACE_ORDER = ["U", "R", "F", "D", "L", "B"]

COLOR_MAP = {
    "white": "U",
    "yellow": "D",
    "blue": "R",
    "red": "F",
    "orange": "B",
    "green": "L",
}
cube = {
    "U1": "?",
    "U2": "?",
    "U3": "?",
    "U4": "?",
    "U5": "U",
    "U6": "?",
    "U7": "?",
    "U8": "?",
    "U9": "?",
    "R1": "?",
    "R2": "?",
    "R3": "?",
    "R4": "?",
    "R5": "R",
    "R6": "?",
    "R7": "?",
    "R8": "?",
    "R9": "?",
    "F1": "?",
    "F2": "?",
    "F3": "?",
    "F4": "?",
    "F5": "F",
    "F6": "?",
    "F7": "?",
    "F8": "?",
    "F9": "?",
    "D1": "?",
    "D2": "?",
    "D3": "?",
    "D4": "?",
    "D5": "D",
    "D6": "?",
    "D7": "?",
    "D8": "?",
    "D9": "?",
    "L1": "?",
    "L2": "?",
    "L3": "?",
    "L4": "?",
    "L5": "L",
    "L6": "?",
    "L7": "?",
    "L8": "?",
    "L9": "?",
    "B1": "?",
    "B2": "?",
    "B3": "?",
    "B4": "?",
    "B5": "B",
    "B6": "?",
    "B7": "?",
    "B8": "?",
    "B9": "?"
}

def sample_face_colors(roi):
    h, w = roi.shape[:2]
    cell_h, cell_w = h // 3, w // 3
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    colors = []
    hsv_vals = []
    for row in range(3):
        for col in range(3):
            y1 = row * cell_h + cell_h // 4
            y2 = row * cell_h + 3 * cell_h // 4
            x1 = col * cell_w + cell_w // 4
            x2 = col * cell_w + 3 * cell_w // 4
            cell = hsv[y1:y2, x1:x2]
            flat = cell.reshape(-1, 3)
            median = np.median(flat, axis=0)
            hsv_vals.append(median.copy())
            color = classify_color(median)
            colors.append(color)
    return colors

def colors_to_letters(colors, color_map):
    return [color_map.get(c, "?") for c in colors]


def print_facelet_string(face_data):
    s = ""
    for face in FACE_ORDER:
        letters = face_data.get(face, ["?"] * 9)
        s += "".join(letters)
    return s


def reverse_moves(moves):
    inverted = []
    for move in reversed(moves):
        if move.endswith("'"):
            inverted.append(move[:-1])
        elif move.endswith("2"):
            inverted.append(move)
        else:
            inverted.append(move + "'")
    return inverted


def send_to_esp32(sock, cmd, data):
    message = f"{cmd}:{data}\n"
    print(message)
    sock.sendall(message.encode())
    buffer = ""
    while True:
        chunk = sock.recv(1024).decode()
        if not chunk:
            break
        buffer += chunk
        if "done" in buffer:
            break
    return buffer


def connect_to_esp32():
    ip = find_address()
    if not ip:
        print("ESP32 not found")
        return None
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((ip, 5000))
    print(f"Connected to ESP32 at {ip}")
    return sock


def scan_cube(sock):
    with open("scan_moves.json") as f:
        positions = json.load(f)

    for i, pos in enumerate(positions):
        moves = pos.get("moves", [])
        face_map = pos.get("map", {})

        if moves:
            moves_str = " ".join(moves)
            print(f"Position {i}: executing {moves_str}")
            send_to_esp32(sock, "SCAN", moves_str)
        else:
            print(f"Position {i}: no moves (initial state)")

        x, y, w, h = get_overlay_rectangle()
        frame = read_frame()
        roi = frame[y:y + h, x:x + w].copy()
        colors = sample_face_colors(roi)

        for cell_idx, facelet in face_map.items():
            color_name = colors[int(cell_idx)]
            if color_name and color_name in COLOR_MAP:
                cube[facelet] = COLOR_MAP[color_name]

        if moves:
            undo = reverse_moves(moves)
            undo_str = " ".join(undo)
            print(f"Position {i}: undoing {undo_str}")
            send_to_esp32(sock, "SCAN", undo_str)

    print("Scan complete")


def build_facelet_string():
    s = ""
    for face in FACE_ORDER:
        for i in range(1, 10):
            s += cube[f"{face}{i}"]
    return s


def main():
    parser = argparse.ArgumentParser(description="Rubik's Cube Face Scanner")
    parser.add_argument("--camera", "-c", type=int, default=0, help="Camera index (default: 0)")
    args = parser.parse_args()


    esp32_sock = connect_to_esp32()

    open_camera(args.camera)

    while True:
        frame = read_frame()
        draw_overlay(frame)

        cv2.putText(frame, "SPACE: capture | C: calibrate | Q: quit", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (150, 150, 150), 1)

        cv2.namedWindow("Cube Scanner", cv2.WINDOW_AUTOSIZE)
        cv2.imshow("Cube Scanner", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q') or key == 27:
            break

        if key == ord('c'):
            calibrate()
            continue

        if key == 32:  # Space
            if not esp32_sock:
                print("ESP32 not connected")
                continue

            scan_cube(esp32_sock)

            facelet_str = build_facelet_string()
            print(f"\nFacelet string:\n  {facelet_str}")
            print(f"\n  Length: {len(facelet_str)}\n")

            close_camera()

            result = subprocess.run(
                ["node", "services/solver/index.js", facelet_str],
                capture_output=True, text=True
            )
            solution = result.stdout.strip()
            print(f"\nSolution: {solution}")

            if solution and solution != "Already solved":
                response = send_to_esp32(esp32_sock, "SOLVE", solution)
                print(response)

            open_camera(args.camera)

    close_camera()


if __name__ == "__main__":
    main()
