import pytest

from app.core.analysis_report import AnalysisReport


def test_create_audio_report():
    features = {
        "file": "sample.wav",
        "sample_rate": 22050,
        "duration_seconds": 2.0,
    }

    report = AnalysisReport(
        "audio",
        features,
    ).to_dict()

    assert report["source_type"] == "audio"
    assert report["file"] == "sample.wav"
    assert report["features"]["sample_rate"] == 22050
    assert report["features"]["duration_seconds"] == 2.0
    assert "timestamp" in report


def test_create_image_report():
    features = {
        "file": "sample.png",
        "width": 200,
        "height": 100,
    }

    report = AnalysisReport(
        "image",
        features,
    ).to_dict()

    assert report["source_type"] == "image"
    assert report["features"]["width"] == 200
    assert report["features"]["height"] == 100


def test_reject_unsupported_type():
    with pytest.raises(ValueError):
        AnalysisReport("video", {})


def test_reject_invalid_report():
    with pytest.raises(TypeError):
        AnalysisReport("audio", "invalid")


def test_original_features_are_preserved():
    features = {
        "file": "sample.wav",
        "mfcc_mean": [1.0, 2.0, 3.0],
    }

    report = AnalysisReport(
        "audio",
        features,
    ).to_dict()

    assert report["features"] == features


def test_original_report_is_not_modified():
    features = {
        "file": "sample.wav",
        "sample_rate": 22050,
    }

    original = features.copy()

    AnalysisReport("audio", features).to_dict()

    assert features == original


def test_features_remain_accessible_at_top_level():
    features = {
        "file": "sample.png",
        "width": 200,
        "height": 100,
    }

    report = AnalysisReport(
        "image",
        features,
    ).to_dict()

    assert report["width"] == 200
    assert report["height"] == 100
    assert report["features"]["width"] == 200
