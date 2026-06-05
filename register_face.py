"""
Register your face for Jarvis login.
Run once: python register_face.py
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

from engine.auth.face_utils import (
    CASCADE_PATH,
    detect_faces,
    face_for_predict,
    open_camera,
    set_window_topmost,
)

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
AUTH_DIR = os.path.join(PROJECT_ROOT, "engine", "auth")
SAMPLES_DIR = os.path.join(AUTH_DIR, "samples")
TRAINER_DIR = os.path.join(AUTH_DIR, "trainer")
TRAINER_FILE = os.path.join(TRAINER_DIR, "trainer.yml")

FACE_ID = 1
SAMPLE_COUNT = 80
WINDOW_NAME = "Register Face - Look Here"


def capture_samples():
    os.makedirs(SAMPLES_DIR, exist_ok=True)

    for old in os.listdir(SAMPLES_DIR):
        if old.lower().endswith(".jpg"):
            os.remove(os.path.join(SAMPLES_DIR, old))

    cam = open_camera()
    if cam is None:
        print("Webcam not available.")
        sys.exit(1)

    detector = cv2.CascadeClassifier(CASCADE_PATH)
    count = 0

    print("Look at the camera. Capturing face samples...")
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, 720, 540)
    set_window_topmost(WINDOW_NAME)

    while count < SAMPLE_COUNT:
        ret, img = cam.read()
        if not ret or img is None:
            continue

        gray_raw = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = detect_faces(gray_raw, detector)

        for (x, y, w, h) in faces:
            count += 1
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
            path = os.path.join(SAMPLES_DIR, f"face.{FACE_ID}.{count}.jpg")
            cv2.imwrite(path, face_for_predict(gray_raw, x, y, w, h))

        cv2.putText(
            img,
            f"Samples: {count}/{SAMPLE_COUNT}  (ESC to cancel)",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )
        cv2.imshow(WINDOW_NAME, img)
        set_window_topmost(WINDOW_NAME)

        if cv2.waitKey(100) & 0xFF == 27:
            break

    cam.release()
    cv2.destroyAllWindows()
    print(f"Captured {count} samples.")
    return count


def train_model():
    recognizer = cv2.face.LBPHFaceRecognizer_create()

    image_paths = [
        os.path.join(SAMPLES_DIR, f)
        for f in os.listdir(SAMPLES_DIR)
        if f.lower().endswith(".jpg")
    ]
    if not image_paths:
        print("No samples found.")
        return False

    face_samples = []
    ids = []
    for image_path in image_paths:
        img_arr = np.array(Image.open(image_path).convert("L"), "uint8")
        face_id = int(os.path.split(image_path)[-1].split(".")[1])
        face_samples.append(img_arr)
        ids.append(face_id)

    if not face_samples:
        print("Could not detect faces in samples.")
        return False

    os.makedirs(TRAINER_DIR, exist_ok=True)
    recognizer.train(face_samples, np.array(ids))
    recognizer.write(TRAINER_FILE)
    print("Face model saved:", TRAINER_FILE)
    return True


if __name__ == "__main__":
    captured = capture_samples()
    if captured < 20:
        print("Need at least 20 face samples. Try again with good lighting.")
        sys.exit(1)
    if train_model():
        print("Done! Now run: python run.py")
    else:
        sys.exit(1)
