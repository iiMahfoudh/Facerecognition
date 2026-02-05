import os
import time
from typing import List, Tuple

import cv2
import face_recognition
import serial

ESP32_STREAM_URL = "http://192.168.1.100:80/stream"
SERIAL_PORT = "/dev/ttyUSB0"
SERIAL_BAUDRATE = 115200
KNOWN_FACES_DIR = "known_faces"
FACE_MATCH_THRESHOLD = 0.5
MOTION_COOLDOWN_SECONDS = 3


def load_known_faces(known_faces_dir: str) -> Tuple[List[str], List[List[float]]]:
    names: List[str] = []
    encodings: List[List[float]] = []

    if not os.path.isdir(known_faces_dir):
        print(f"Known faces directory not found: {known_faces_dir}")
        return names, encodings

    for filename in os.listdir(known_faces_dir):
        if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        path = os.path.join(known_faces_dir, filename)
        image = face_recognition.load_image_file(path)
        face_encodings = face_recognition.face_encodings(image)
        if not face_encodings:
            print(f"No face found in {filename}, skipping.")
            continue
        names.append(os.path.splitext(filename)[0])
        encodings.append(face_encodings[0])
        print(f"Loaded face: {filename}")

    return names, encodings


def capture_frame(stream_url: str):
    cap = cv2.VideoCapture(stream_url)
    if not cap.isOpened():
        print("Could not open ESP32 stream.")
        cap.release()
        return None

    ret, frame = cap.read()
    cap.release()
    if not ret:
        print("Failed to capture frame from ESP32 stream.")
        return None
    return frame


def recognize_face(frame, known_names: List[str], known_encodings: List[List[float]]) -> str:
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    locations = face_recognition.face_locations(rgb_frame)
    if not locations:
        return "UNKNOWN"

    encodings = face_recognition.face_encodings(rgb_frame, locations)
    for encoding in encodings:
        distances = face_recognition.face_distance(known_encodings, encoding)
        if len(distances) == 0:
            continue
        best_match_index = distances.argmin()
        if distances[best_match_index] <= FACE_MATCH_THRESHOLD:
            return known_names[best_match_index]

    return "UNKNOWN"


def main():
    known_names, known_encodings = load_known_faces(KNOWN_FACES_DIR)

    if not known_encodings:
        print("No known faces loaded. Add images to the known_faces directory.")

    ser = serial.Serial(SERIAL_PORT, SERIAL_BAUDRATE, timeout=1)
    print("Listening for motion events...")

    last_motion_time = 0.0

    while True:
        line = ser.readline().decode("utf-8", errors="ignore").strip()
        if line == "MOTION":
            now = time.time()
            if now - last_motion_time < MOTION_COOLDOWN_SECONDS:
                continue
            last_motion_time = now
            print("Motion detected. Capturing frame...")

            frame = capture_frame(ESP32_STREAM_URL)
            if frame is None:
                ser.write(b"ALERT\n")
                continue

            result = recognize_face(frame, known_names, known_encodings)
            if result == "UNKNOWN":
                print("Unknown face detected. Triggering alert.")
                ser.write(b"ALERT\n")
            else:
                print(f"Recognized: {result}. Allowing access.")
                ser.write(b"ALLOW\n")

        time.sleep(0.1)


if __name__ == "__main__":
    main()
