import cv2
import numpy as np


class MotionDetector:
    """Detekcja zmian obrazu z MOG2; można ograniczyć ją do ROI."""

    def __init__(self, pixel_threshold=1800, min_contour_area=450, roi=None):
        self.subtractor = cv2.createBackgroundSubtractorMOG2(
            history=400, varThreshold=28, detectShadows=False
        )
        self.pixel_threshold = pixel_threshold
        self.min_contour_area = min_contour_area
        self.roi = roi
        self.confirm_frames = 0
        self.warmup_frames = 45

    def detect(self, frame):
        # frame jest w formacie BGR.
        blurred = cv2.GaussianBlur(frame, (5, 5), 0)
        mask = self.subtractor.apply(blurred)
        if self.warmup_frames > 0:
            self.warmup_frames -= 1
            return False
        mask = cv2.medianBlur(mask, 5)
        _, mask = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)

        if self.roi:
            x, y, w, h = self.roi
            roi_mask = np.zeros_like(mask)
            roi_mask[y:y+h, x:x+w] = 255
            mask = cv2.bitwise_and(mask, roi_mask)

        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        moving_area = sum(cv2.contourArea(c) for c in contours
                          if cv2.contourArea(c) >= self.min_contour_area)

        detected = moving_area >= self.pixel_threshold
        self.confirm_frames = self.confirm_frames + 1 if detected else 0
        return self.confirm_frames >= 3
