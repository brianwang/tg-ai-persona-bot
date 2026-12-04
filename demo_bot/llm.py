import httpx


class LLMClient:
    """Minimal OpenAI-compatible chat client.

    Works with Ollama's /v1 endpoint, OpenAI, OpenRouter, or any compatible
    gateway. Keeping the interface this small makes it easy to swap providers
    without touching handlers.
    """

    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    async def chat(self, messages: list[dict], temperature: float = 0.8) -> str:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                },
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
