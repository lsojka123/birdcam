from pathlib import Path

# Ustawienia BirdCam – edytuj według potrzeb.
VIDEO_DIR = Path("/home/lukasz/birdcam/videos")

# Kamera
VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080
FPS = 30
BITRATE = 8_000_000
PRE_RECORD_SECONDS = 5

# Detekcja ruchu na strumieniu pomocniczym 640x360.
DETECTION_WIDTH = 640
DETECTION_HEIGHT = 360
MOTION_PIXEL_THRESHOLD = 700
MOTION_MIN_CONTOUR_AREA = 100
MOTION_CONFIRM_FRAMES = 3

# Nagrywanie
MIN_RECORD_SECONDS = 10
POST_MOTION_SECONDS = 5
MAX_RECORD_SECONDS = 120

# Aktywne godziny lokalne – można zmienić np. na 05:00–21:00.
DAY_START = "06:00"
DAY_END = "20:00"

# Panel WWW – dostępny w lokalnej sieci Wi-Fi.
WEB_HOST = "0.0.0.0"
WEB_PORT = 8080

# Ograniczenie archiwum. Najstarsze filmy będą usuwane po przekroczeniu limitu.
MAX_ARCHIVE_GB = 20

# Opcjonalny obszar detekcji (x, y, szerokość, wysokość) w pikselach obrazu 640x360.
# None oznacza cały obraz. Ustawienie ROI ogranicza fałszywe alarmy od gałęzi.
DETECTION_ROI = None
