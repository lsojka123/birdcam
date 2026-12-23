import subprocess
from pathlib import Path
import cv2

from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
from picamera2.outputs import CircularOutput


class BirdCamera:
    def __init__(self, width, height, fps, bitrate, detection_width,
                 detection_height, pre_record_seconds):
        self.picam2 = Picamera2()
        config = self.picam2.create_video_configuration(
            main={"size": (width, height), "format": "YUV420"},
            lores={"size": (detection_width, detection_height), "format": "YUV420"},
            controls={"FrameDurationLimits": (int(1_000_000 / fps), int(1_000_000 / fps))}
        )
        self.picam2.configure(config)
        self.encoder = H264Encoder(bitrate=bitrate, repeat=True,
                                   iperiod=fps)
        self.circular = CircularOutput(buffersize=pre_record_seconds * fps)
        self.started = False

    def start(self):
        self.picam2.start_recording(self.encoder, self.circular)
        self.started = True

    def get_detection_frame(self):
        frame = self.picam2.capture_array("lores")
        frame = cv2.cvtColor(frame, cv2.COLOR_YUV2RGB_I420)
        return frame

    def begin_clip(self, h264_path):
        self.circular.fileoutput = str(h264_path)
        self.circular.start()

    def end_clip(self):
        self.circular.stop()
        self.circular.fileoutput = None

    def close(self):
        if self.started:
            self.picam2.stop_recording()
            self.started = False


def convert_h264_to_mp4(source: Path, destination: Path, fps: int):
    """Opakowuje H.264 do MP4 bez ponownego kodowania."""
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-r", str(fps), "-i", str(source), "-c:v", "copy",
         "-movflags", "+faststart", str(destination)],
        check=True
    )
    source.unlink(missing_ok=True)
