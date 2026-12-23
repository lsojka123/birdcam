import logging
import threading
import time
from datetime import datetime
from pathlib import Path

import cv2

import config
from camera import BirdCamera
from motion_detector import MotionDetector
from recorder import EventRecorder
from web_server import create_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
log = logging.getLogger("birdcam")


def within_day_window():
    now = datetime.now().strftime("%H:%M")
    return config.DAY_START <= now <= config.DAY_END


def main():
    # config.VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    state = {
        "lock": threading.Lock(),
        "recording": False,
        "motion": False,
        "last_saved": None,
    }
    frame_lock = threading.Lock()
    frame_holder = {"jpeg": None}

    camera = BirdCamera(
        config.VIDEO_WIDTH, config.VIDEO_HEIGHT, config.FPS,
        config.BITRATE, config.DETECTION_WIDTH, config.DETECTION_HEIGHT,
        config.PRE_RECORD_SECONDS
    )
    detector = MotionDetector(
        config.MOTION_PIXEL_THRESHOLD,
        config.MOTION_MIN_CONTOUR_AREA,
        config.DETECTION_ROI
    )
    recorder = EventRecorder(
        camera, config.VIDEO_DIR, config.FPS, config.MIN_RECORD_SECONDS,
        config.POST_MOTION_SECONDS, config.MAX_RECORD_SECONDS,
        config.MAX_ARCHIVE_GB
    )

    app = create_app(state, frame_lock, frame_holder, config.VIDEO_DIR)
    web_thread = threading.Thread(
        target=lambda: app.run(host=config.WEB_HOST, port=config.WEB_PORT,
                               threaded=True, use_reloader=False),
        daemon=True
    )
    web_thread.start()

    log.info("Uruchamianie kamery")
    camera.start()
    log.info("BirdCam działa. Panel: http://<adres-Raspberry-Pi>:%s", config.WEB_PORT)

    try:
        while True:
            frame = camera.get_detection_frame()
            ok, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
            if ok:
                with frame_lock:
                    frame_holder["jpeg"] = jpg.tobytes()

            active_hours = within_day_window()
            motion = detector.detect(frame) if active_hours else False
            now = time.monotonic()
            recorder.update(now, motion)

            with state["lock"]:
                state["recording"] = recorder.active
                state["motion"] = bool(motion)
                state["last_saved"] = recorder.last_saved

            time.sleep(0.01)

    except KeyboardInterrupt:
        log.info("Zamykanie BirdCam")
    finally:
        if recorder.active:
            recorder.finish()
        camera.close()


if __name__ == "__main__":
    main()
