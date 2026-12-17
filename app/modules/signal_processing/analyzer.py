
from pathlib import Path

import librosa
import numpy as np


class AudioAnalyzer:
    def __init__(self, file_path):
        self.file_path = Path(file_path)

        if not self.file_path.is_file():
            raise FileNotFoundError(
                f"Audio file not found: {self.file_path}"
            )

        supported_formats = {
            ".wav",
            ".mp3",
            ".flac",
            ".ogg",
            ".m4a",
        }

        if self.file_path.suffix.lower() not in supported_formats:
            raise ValueError("Unsupported audio format.")

    def load_audio(self):
        audio, sample_rate = librosa.load(
            str(self.file_path),
            sr=None,
            mono=False,
        )

        if audio.size == 0:
            raise ValueError("The audio file is empty.")

        return audio, sample_rate

    def analyze(self):
        audio, sample_rate = self.load_audio()

        if audio.ndim == 1:
            channels = 1
            mono_audio = audio
        else:
            channels = audio.shape[0]
            mono_audio = np.mean(audio, axis=0)

        duration = len(mono_audio) / sample_rate

        rms = librosa.feature.rms(
            y=mono_audio
        )[0]

        spectral_centroid = librosa.feature.spectral_centroid(
            y=mono_audio,
            sr=sample_rate,
        )[0]

        zero_crossing_rate = librosa.feature.zero_crossing_rate(
            y=mono_audio
        )[0]

        spectral_bandwidth = librosa.feature.spectral_bandwidth(
            y=mono_audio,
            sr=sample_rate,
        )[0]

        spectral_rolloff = librosa.feature.spectral_rolloff(
            y=mono_audio,
            sr=sample_rate,
        )[0]

        mfcc = librosa.feature.mfcc(
            y=mono_audio,
            sr=sample_rate,
            n_mfcc=13,
        )

        return {
            "file": self.file_path.name,
            "duration_seconds": float(duration),
            "sample_rate": int(sample_rate),
            "channels": int(channels),
            "total_samples": int(len(mono_audio)),
            "rms_mean": float(np.mean(rms)),
            "spectral_centroid_mean": float(
                np.mean(spectral_centroid)
            ),
            "zero_crossing_rate_mean": float(
                np.mean(zero_crossing_rate)
            ),
            "spectral_bandwidth_mean": float(
                np.mean(spectral_bandwidth)
            ),
            "spectral_rolloff_mean": float(
                np.mean(spectral_rolloff)
            ),
            "mfcc_mean": [
                float(np.mean(coefficient))
                for coefficient in mfcc
            ],
        }
