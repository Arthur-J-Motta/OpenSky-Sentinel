
import numpy as np
import soundfile as sf
import pytest

from app.modules.signal_processing.analyzer import AudioAnalyzer


def create_test_audio(file_path, duration=2.0, sample_rate=22050):
    samples = int(duration * sample_rate)

    time = np.linspace(
        0,
        duration,
        samples,
        endpoint=False,
    )

    audio = 0.5 * np.sin(2 * np.pi * 440 * time)

    sf.write(file_path, audio, sample_rate)

    return audio, sample_rate


def test_audio_loading(tmp_path):
    audio_file = tmp_path / "sample.wav"

    create_test_audio(audio_file)

    analyzer = AudioAnalyzer(audio_file)
    audio, sample_rate = analyzer.load_audio()

    assert sample_rate == 22050
    assert len(audio) > 0


def test_audio_duration(tmp_path):
    audio_file = tmp_path / "sample.wav"

    create_test_audio(audio_file, duration=2.0)

    analyzer = AudioAnalyzer(audio_file)
    report = analyzer.analyze()

    assert report["duration_seconds"] == pytest.approx(2.0)


def test_audio_sample_rate(tmp_path):
    audio_file = tmp_path / "sample.wav"

    create_test_audio(audio_file, sample_rate=44100)

    analyzer = AudioAnalyzer(audio_file)
    report = analyzer.analyze()

    assert report["sample_rate"] == 44100


def test_audio_channels(tmp_path):
    audio_file = tmp_path / "sample.wav"

    audio, sample_rate = create_test_audio(audio_file)

    stereo_audio = np.column_stack((audio, audio))

    sf.write(audio_file, stereo_audio, sample_rate)

    analyzer = AudioAnalyzer(audio_file)
    report = analyzer.analyze()

    assert report["channels"] == 2


def test_audio_signal_features(tmp_path):
    audio_file = tmp_path / "sample.wav"

    create_test_audio(audio_file)

    analyzer = AudioAnalyzer(audio_file)
    report = analyzer.analyze()

    assert report["rms_mean"] > 0
    assert report["spectral_centroid_mean"] > 0
    assert report["zero_crossing_rate_mean"] > 0


def test_audio_spectral_features(tmp_path):
    audio_file = tmp_path / "sample.wav"

    create_test_audio(audio_file)

    analyzer = AudioAnalyzer(audio_file)
    report = analyzer.analyze()

    assert report["spectral_bandwidth_mean"] > 0
    assert report["spectral_rolloff_mean"] > 0


def test_audio_mfcc_features(tmp_path):
    audio_file = tmp_path / "sample.wav"

    create_test_audio(audio_file)

    analyzer = AudioAnalyzer(audio_file)
    report = analyzer.analyze()

    assert "mfcc_mean" in report
    assert len(report["mfcc_mean"]) == 13

    assert all(
        isinstance(value, float)
        for value in report["mfcc_mean"]
    )


def test_audio_mfcc_values_are_finite(tmp_path):
    audio_file = tmp_path / "sample.wav"

    create_test_audio(audio_file)

    analyzer = AudioAnalyzer(audio_file)
    report = analyzer.analyze()

    assert all(
        np.isfinite(value)
        for value in report["mfcc_mean"]
    )


def test_audio_file_not_found():
    with pytest.raises(FileNotFoundError):
        AudioAnalyzer("nonexistent.wav")


def test_unsupported_audio_format(tmp_path):
    audio_file = tmp_path / "sample.txt"
    audio_file.write_text("invalid audio")

    with pytest.raises(ValueError):
        AudioAnalyzer(audio_file)


def test_corrupted_audio_file(tmp_path):
    audio_file = tmp_path / "corrupted.wav"
    audio_file.write_text("invalid audio")

    analyzer = AudioAnalyzer(audio_file)

    with pytest.raises(Exception):
        analyzer.analyze()
