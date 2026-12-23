import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from camera import convert_h264_to_mp4


class EventRecorder:
    def __init__(self, camera, video_dir, fps, min_seconds,
                 post_motion_seconds, max_seconds, max_archive_gb):
        self.camera = camera
        self.video_dir = Path(video_dir)
        self.video_dir.mkdir(parents=True, exist_ok=True)
        self.fps = fps
        self.min_seconds = min_seconds
        self.post_motion_seconds = post_motion_seconds
        self.max_seconds = max_seconds
        self.max_archive_bytes = max_archive_gb * 1024**3
        self.active = False
        self.started_at = 0.0
        self.last_motion_at = 0.0
        self.current_raw = None
        self.last_saved = None

    def trigger(self, now):
        if not self.active:
            stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            self.current_raw = self.video_dir / f"{stamp}.h264"
            self.camera.begin_clip(self.current_raw)
            self.started_at = now
            self.active = True
        self.last_motion_at = now

    def update(self, now, motion):
        if motion:
            self.trigger(now)
        if not self.active:
            return

        elapsed = now - self.started_at
        quiet = now - self.last_motion_at
        should_stop = (
            elapsed >= self.max_seconds or
            (elapsed >= self.min_seconds and quiet >= self.post_motion_seconds)
        )
        if should_stop:
            self.finish()

    def finish(self):
        if not self.active:
            return
        raw = self.current_raw
        self.camera.end_clip()
        mp4 = raw.with_suffix(".mp4")
        try:
            convert_h264_to_mp4(raw, mp4, self.fps)
            self.last_saved = str(mp4)
        except (subprocess.CalledProcessError, FileNotFoundError):
            # Zachowujemy surowy plik H.264, jeśli konwersja się nie powiedzie.
            self.last_saved = str(raw)
        self.active = False
        self.current_raw = None
        self.cleanup_archive()

    def cleanup_archive(self):
        files = sorted(
            [p for p in self.video_dir.iterdir() if p.is_file()
             and p.suffix.lower() in (".mp4", ".h264")],
            key=lambda p: p.stat().st_mtime
        )
        total = sum(p.stat().st_size for p in files)
        for path in files:
            if total <= self.max_archive_bytes:
                break
            size = path.stat().st_size
            try:
                path.unlink()
                total -= size
            except OSError:
                pass
