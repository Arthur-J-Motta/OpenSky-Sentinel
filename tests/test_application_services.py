
import pytest
import numpy as np
import soundfile as sf
import cv2

from app.application_services import ApplicationServices
from app.core.system_state import SystemState, ModuleStatus


class FakeJuliaBridge:
    def analyze_columns(self, columns):
        return {
            name: {
                "count": len(values),
                "mean": sum(values) / len(values),
            }
            for name, values in columns.items()
        }


class FailingJuliaBridge:
    def analyze_columns(self, columns):
        raise RuntimeError("Julia execution failed.")


class FakeOllamaService:
    def __init__(self, response="AI interpretation completed."):
        self.response = response
        self.last_prompt = None
        self.last_system_prompt = None

    def generate_response(self, prompt, system_prompt=None):
        self.last_prompt = prompt
        self.last_system_prompt = system_prompt
        return self.response


class FailingOllamaService:
    def generate_response(self, prompt, system_prompt=None):
        raise ConnectionError("Ollama unavailable.")


def test_analyze_dataset_success(tmp_path):
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "altitude,speed\n100,40\n200,50\n",
        encoding="utf-8",
    )

    system_state = SystemState()
    services = ApplicationServices(system_state)
    services.julia_bridge = FakeJuliaBridge()

    report = services.analyze_dataset(csv_file)

    assert report["total_rows"] == 2
    assert report["total_columns"] == 2
    assert "numerical_analysis" in report
    assert report["numerical_analysis"]["altitude"]["mean"] == 150
    assert report["numerical_analysis"]["speed"]["mean"] == 45


def test_analyze_dataset_records_running_status(tmp_path):
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "altitude\n100\n200\n",
        encoding="utf-8",
    )

    system_state = SystemState()
    services = ApplicationServices(system_state)
    services.julia_bridge = FakeJuliaBridge()

    services.analyze_dataset(csv_file)

    events = system_state.get_events()

    assert any(
        event.message == "Dataset analysis started."
        for event in events
    )


def test_analyze_dataset_failure(tmp_path):
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "altitude\n100\n200\n",
        encoding="utf-8",
    )

    system_state = SystemState()
    services = ApplicationServices(system_state)
    services.julia_bridge = FailingJuliaBridge()

    with pytest.raises(RuntimeError):
        services.analyze_dataset(csv_file)

    assert (
        system_state.get_module_status("data_analysis")
        == ModuleStatus.ERROR
    )


def test_analyze_dataset_invalid_file():
    system_state = SystemState()
    services = ApplicationServices(system_state)

    with pytest.raises(FileNotFoundError):
        services.analyze_dataset("nonexistent.csv")

    assert (
        system_state.get_module_status("data_analysis")
        == ModuleStatus.ERROR
    )


def test_analyze_image_success(tmp_path):
    image_file = tmp_path / "sample.png"
    image = np.zeros((100, 200, 3), dtype=np.uint8)
    assert cv2.imwrite(str(image_file), image)

    system_state = SystemState()
    services = ApplicationServices(system_state)

    report = services.analyze_image(image_file)

    assert report["width"] == 200
    assert report["height"] == 100
    assert report["channels"] == 3


def test_analyze_image_records_ready_status(tmp_path):
    image_file = tmp_path / "sample.png"
    image = np.zeros((50, 50, 3), dtype=np.uint8)
    assert cv2.imwrite(str(image_file), image)

    system_state = SystemState()
    services = ApplicationServices(system_state)

    services.analyze_image(image_file)

    assert (
        system_state.get_module_status("computer_vision")
        == ModuleStatus.READY
    )


def test_analyze_image_failure(tmp_path):
    image_file = tmp_path / "invalid.png"
    image_file.write_text("invalid image", encoding="utf-8")

    system_state = SystemState()
    services = ApplicationServices(system_state)

    with pytest.raises(ValueError):
        services.analyze_image(image_file)

    assert (
        system_state.get_module_status("computer_vision")
        == ModuleStatus.ERROR
    )


def test_analyze_image_records_events(tmp_path):
    image_file = tmp_path / "sample.png"
    image = np.zeros((50, 50, 3), dtype=np.uint8)
    assert cv2.imwrite(str(image_file), image)

    system_state = SystemState()
    services = ApplicationServices(system_state)

    services.analyze_image(image_file)

    events = system_state.get_events()

    assert any(
        event.message == "Image analysis started."
        for event in events
    )

    assert any(
        event.message == "Image analysis completed successfully."
        for event in events
    )


def test_analyze_audio_success(tmp_path):
    audio_file = tmp_path / "sample.wav"
    sample_rate = 22050

    time = np.linspace(
        0,
        2.0,
        sample_rate * 2,
        endpoint=False,
    )

    audio = 0.5 * np.sin(2 * np.pi * 440 * time)
    sf.write(audio_file, audio, sample_rate)

    system_state = SystemState()
    services = ApplicationServices(system_state)

    report = services.analyze_audio(audio_file)

    assert report["file"] == "sample.wav"
    assert report["sample_rate"] == sample_rate
    assert report["duration_seconds"] == pytest.approx(2.0)


def test_analyze_audio_records_ready_status(tmp_path):
    audio_file = tmp_path / "sample.wav"

    sf.write(
        audio_file,
        np.zeros(22050),
        22050,
    )

    system_state = SystemState()
    services = ApplicationServices(system_state)

    services.analyze_audio(audio_file)

    assert (
        system_state.get_module_status("signal_processing")
        == ModuleStatus.READY
    )


def test_analyze_audio_failure(tmp_path):
    audio_file = tmp_path / "corrupted.wav"
    audio_file.write_text("invalid audio", encoding="utf-8")

    system_state = SystemState()
    services = ApplicationServices(system_state)

    with pytest.raises(Exception):
        services.analyze_audio(audio_file)

    assert (
        system_state.get_module_status("signal_processing")
        == ModuleStatus.ERROR
    )


def test_analyze_audio_records_events(tmp_path):
    audio_file = tmp_path / "sample.wav"

    sf.write(
        audio_file,
        np.zeros(22050),
        22050,
    )

    system_state = SystemState()
    services = ApplicationServices(system_state)

    services.analyze_audio(audio_file)

    events = system_state.get_events()

    assert any(
        event.message == "Audio analysis started."
        for event in events
    )

    assert any(
        event.message == "Audio analysis completed successfully."
        for event in events
    )


def test_generate_ai_insights_success():
    system_state = SystemState()
    services = ApplicationServices(system_state)

    fake_ollama = FakeOllamaService()
    services.ollama_service = fake_ollama

    report = {
        "source_type": "dataset",
        "total_rows": 5,
        "total_columns": 2,
    }

    result = services.generate_ai_insights(report)

    assert result == "AI interpretation completed."
    assert "total_rows" in fake_ollama.last_prompt
    assert fake_ollama.last_system_prompt is not None

    events = system_state.get_events()

    assert any(
        event.message == "AI interpretation completed successfully."
        for event in events
    )


def test_generate_ai_insights_invalid_report():
    system_state = SystemState()
    services = ApplicationServices(system_state)

    with pytest.raises(TypeError):
        services.generate_ai_insights("invalid report")


def test_generate_ai_insights_unsupported_type():
    system_state = SystemState()
    services = ApplicationServices(system_state)

    report = {
        "source_type": "unknown",
    }

    with pytest.raises(ValueError):
        services.generate_ai_insights(report)


def test_generate_ai_insights_connection_failure():
    system_state = SystemState()
    services = ApplicationServices(system_state)
    services.ollama_service = FailingOllamaService()

    report = {
        "source_type": "image",
        "width": 640,
        "height": 480,
    }

    with pytest.raises(ConnectionError):
        services.generate_ai_insights(report)

    events = system_state.get_events()

    assert any(
        event.level.value == "WARNING"
        and "AI interpretation failed" in event.message
        for event in events
    )
