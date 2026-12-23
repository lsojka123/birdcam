import threading
from datetime import datetime
from pathlib import Path

import cv2
from flask import Flask, Response, jsonify, render_template


def create_app(state, frame_lock, frame_holder, video_dir):
    app = Flask(__name__, template_folder="templates")
    video_dir = Path(video_dir)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/status")
    def status():
        with state["lock"]:
            payload = {
                "online": True,
                "recording": state["recording"],
                "motion": state["motion"],
                "last_saved": state["last_saved"],
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        clips = sorted(video_dir.glob("*.mp4"), key=lambda p: p.stat().st_mtime,
                       reverse=True)
        payload["clips"] = [
            {"name": p.name, "size_mb": round(p.stat().st_size / 1024**2, 1)}
            for p in clips[:30]
        ]
        return jsonify(payload)

    @app.get("/stream.mjpg")
    def stream():
        def generate():
            while True:
                with frame_lock:
                    frame = frame_holder.get("jpeg")
                if frame:
                    yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
                           + frame + b"\r\n")
                threading.Event().wait(0.12)
        return Response(generate(), mimetype="multipart/x-mixed-replace; boundary=frame")

    @app.get("/videos/<path:filename>")
    def video(filename):
        # Udostępnia tylko pliki z katalogu nagrań.
        safe_path = (video_dir / filename).resolve()
        if safe_path.parent != video_dir.resolve() or not safe_path.is_file():
            return "Not found", 404
        from flask import send_file
        return send_file(safe_path, as_attachment=True)

    return app
