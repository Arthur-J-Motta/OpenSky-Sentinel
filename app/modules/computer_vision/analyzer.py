
from pathlib import Path

import cv2
import numpy as np


class ImageAnalyzer:
    def __init__(self, file_path):
        self.file_path = Path(file_path)

        if not self.file_path.is_file():
            raise FileNotFoundError(
                f"Image not found: {self.file_path}"
            )

    def load_image(self):
        image = cv2.imread(str(self.file_path))

        if image is None:
            raise ValueError(
                "Unable to load image. The file may be invalid or corrupted."
            )

        return image

    def analyze(self):
        image = self.load_image()

        height, width = image.shape[:2]
        channels = (
            1 if image.ndim == 2 else image.shape[2]
        )

        grayscale = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY,
        )

        return {
            "file": self.file_path.name,
            "width": int(width),
            "height": int(height),
            "channels": int(channels),
            "total_pixels": int(width * height),
            "mean_brightness": float(
                np.mean(grayscale)
            ),
            "brightness_std": float(
                np.std(grayscale)
            ),
        }
