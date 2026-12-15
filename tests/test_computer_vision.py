
import cv2
import numpy as np
import pytest

from app.modules.computer_vision.analyzer import ImageAnalyzer


def create_test_image(tmp_path, filename="test_image.png"):
    image = np.zeros((100, 200, 3), dtype=np.uint8)

    file_path = tmp_path / filename

    success = cv2.imwrite(str(file_path), image)

    assert success is True

    return file_path


def test_load_valid_image(tmp_path):
    file_path = create_test_image(tmp_path)

    analyzer = ImageAnalyzer(file_path)
    image = analyzer.load_image()

    assert image is not None
    assert image.shape == (100, 200, 3)


def test_analyze_image_dimensions(tmp_path):
    file_path = create_test_image(tmp_path)

    analyzer = ImageAnalyzer(file_path)
    report = analyzer.analyze()

    assert report["width"] == 200
    assert report["height"] == 100
    assert report["channels"] == 3
    assert report["total_pixels"] == 20000


def test_analyze_black_image_brightness(tmp_path):
    file_path = create_test_image(tmp_path)

    analyzer = ImageAnalyzer(file_path)
    report = analyzer.analyze()

    assert report["mean_brightness"] == 0.0
    assert report["brightness_std"] == 0.0


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        ImageAnalyzer("nonexistent_image.png")


def test_reject_corrupted_image(tmp_path):
    file_path = tmp_path / "corrupted.png"
    file_path.write_text("This is not a valid image", encoding="utf-8")

    analyzer = ImageAnalyzer(file_path)

    with pytest.raises(ValueError, match="Unable to load image"):
        analyzer.analyze()
