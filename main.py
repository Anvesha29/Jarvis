import shutil
import subprocess
import threading
import time

import eel

from engine.features import *
from engine.command import *
from engine.helper import open_jarvis_ui
from engine.auth import recoganize

# Set by run_face_login() before browser opens
STARTUP_AUTH = {"flag": 0}


def setup_android_device():
    """Connect phone via ADB only when adb is installed."""
    if not shutil.which("adb"):
        print("ADB not installed — skipping phone setup (face login still works).")
        return
    try:
        subprocess.run(
            "device.bat",
            shell=True,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as exc:
        print("Device setup skipped:", exc)


def run_face_login(max_attempts=3):
    """Run face auth BEFORE browser opens so camera window stays visible."""
    setup_android_device()
    print("\n=== Face Authentication ===")
    print("Camera window khulegi — face us window mein dikhao.\n")

    for attempt in range(1, max_attempts + 1):
        print(f"Attempt {attempt}/{max_attempts}...")
        flag = recoganize.AuthenticateFace()
        if flag == 1:
            STARTUP_AUTH["flag"] = 1
            return True
        print("Face not matched. Trying again...")

    STARTUP_AUTH["flag"] = 0
    return False


def start():
    eel.init("www")

    @eel.expose
    def init():
        eel.hideLoader()

        if STARTUP_AUTH["flag"] == 1:
            eel.hideFaceAuth()
            speak("Face Authentication Successful")
            eel.hideFaceAuthSuccess()
            speak("Hello, Welcome Sir, How can i Help You")
            eel.hideStart()
            playAssistantSound()
            return

        speak("Face Authentication Failed")
        speak(
            "Please run register face dot py to register your face, then restart Jarvis."
        )

    def run_eel_server():
        eel.start("index.html", mode=None, host="localhost", block=True)

    server = threading.Thread(target=run_eel_server, daemon=True)
    server.start()
    time.sleep(1.5)

    # Face login pehle — browser baad mein (warna camera window peeche chup jati hai)
    run_face_login()

    playAssistantSound()
    open_jarvis_ui()

    server.join()
