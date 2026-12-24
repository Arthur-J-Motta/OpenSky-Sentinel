
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OllamaService:
    def __init__(
        self,
        model="gemma4:e2b",
        base_url="http://localhost:11434",
        timeout=120,
        keep_alive="10m",
        num_predict=450,
        num_ctx=4096,
        temperature=0.2,
        think=False,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.keep_alive = keep_alive
        self.think = think

        self.options = {
            "num_predict": num_predict,
            "num_ctx": num_ctx,
            "temperature": temperature,
        }

    def is_available(self):
        try:
            request = Request(
                f"{self.base_url}/api/tags",
                method="GET",
            )

            with urlopen(request, timeout=5) as response:
                return response.status == 200

        except (HTTPError, URLError, TimeoutError, OSError):
            return False

    def generate_response(self, prompt, system_prompt=None):
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": self.think,
            "keep_alive": self.keep_alive,
            "options": self.options,
        }

        request = Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

        except HTTPError as error:
            details = error.read().decode(
                "utf-8",
                errors="replace",
            )

            raise RuntimeError(
                f"Ollama API error ({error.code}): {details}"
            ) from error

        except URLError as error:
            raise ConnectionError(
                "Unable to connect to the Ollama service."
            ) from error

        except TimeoutError as error:
            raise TimeoutError(
                "Ollama request timed out."
            ) from error

        message = result.get("message", {})
        content = message.get("content")

        if not isinstance(content, str):
            raise RuntimeError(
                "Ollama returned an invalid response."
            )

        return content.strip()
