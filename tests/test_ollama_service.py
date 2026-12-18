
import json
from unittest.mock import MagicMock, patch
from urllib.error import URLError

import pytest

from app.services.ollama_service import OllamaService


def test_initialization():
    service = OllamaService()

    assert service.model == "gemma4:e2b"
    assert service.base_url == "http://localhost:11434"
    assert service.timeout == 120


def test_custom_configuration():
    service = OllamaService(
        model="qwen3.5:4b",
        base_url="http://localhost:11435/",
        timeout=60,
    )

    assert service.model == "qwen3.5:4b"
    assert service.base_url == "http://localhost:11435"
    assert service.timeout == 60


@patch("app.services.ollama_service.urlopen")
def test_is_available(mock_urlopen):
    response = MagicMock()
    response.status = 200

    mock_urlopen.return_value.__enter__.return_value = response

    service = OllamaService()

    assert service.is_available() is True


@patch("app.services.ollama_service.urlopen")
def test_is_not_available(mock_urlopen):
    mock_urlopen.side_effect = URLError("Connection failed")

    service = OllamaService()

    assert service.is_available() is False


@patch("app.services.ollama_service.urlopen")
def test_generate_response(mock_urlopen):
    expected_response = {
        "message": {
            "content": "Analysis completed successfully."
        }
    }

    response = MagicMock()
    response.read.return_value = json.dumps(
        expected_response
    ).encode("utf-8")

    mock_urlopen.return_value.__enter__.return_value = response

    service = OllamaService()

    result = service.generate_response(
        "Analyze this dataset."
    )

    assert result == "Analysis completed successfully."


@patch("app.services.ollama_service.urlopen")
def test_generate_response_with_system_prompt(mock_urlopen):
    expected_response = {
        "message": {
            "content": "The data contains five records."
        }
    }

    response = MagicMock()
    response.read.return_value = json.dumps(
        expected_response
    ).encode("utf-8")

    mock_urlopen.return_value.__enter__.return_value = response

    service = OllamaService()

    result = service.generate_response(
        "Summarize the dataset.",
        system_prompt="You are a data analysis assistant.",
    )

    assert result == "The data contains five records."

    request = mock_urlopen.call_args[0][0]
    payload = json.loads(request.data.decode("utf-8"))

    assert payload["messages"][0]["role"] == "system"
    assert payload["messages"][1]["role"] == "user"


def test_empty_prompt():
    service = OllamaService()

    with pytest.raises(ValueError):
        service.generate_response("")


@patch("app.services.ollama_service.urlopen")
def test_connection_error(mock_urlopen):
    mock_urlopen.side_effect = URLError("Connection failed")

    service = OllamaService()

    with pytest.raises(ConnectionError):
        service.generate_response("Test prompt.")


@patch("app.services.ollama_service.urlopen")
def test_invalid_response(mock_urlopen):
    response = MagicMock()
    response.read.return_value = json.dumps(
        {"unexpected": "response"}
    ).encode("utf-8")

    mock_urlopen.return_value.__enter__.return_value = response

    service = OllamaService()

    with pytest.raises(RuntimeError):
        service.generate_response("Test prompt.")
