import json
from pathlib import Path
from typing import Any, Dict, Optional

from groq import Groq


class GroqService:
    def __init__(self, api_key: str = "", model: str = "llama-3.3-70b-versatile", timeout: float = 30):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self._client = Groq(api_key=api_key, timeout=timeout) if api_key else None

    def configured(self) -> bool:
        return self._client is not None

    def complete_json(self, prompt_name: str, variables: Dict[str, Any], retries: int = 1) -> Dict[str, Any]:
        if not self.configured():
            raise RuntimeError(
                "GROQ_API_KEY is missing. Add it to a local .env file to enable AI features."
            )

        prompt_path = Path(__file__).resolve().parents[1] / "prompts" / prompt_name
        template = prompt_path.read_text(encoding="utf-8")
        prompt = template.format(**variables)

        last_error: Optional[Exception] = None
        for _ in range(retries + 1):
            try:
                response = self._client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "Return only valid JSON. Do not include markdown fences."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                    response_format={"type": "json_object"},
                )
                content = response.choices[0].message.content
                return json.loads(content)
            except json.JSONDecodeError as exc:
                last_error = exc
            except Exception as exc:
                raise RuntimeError(f"Groq request failed: {exc}") from exc
        raise RuntimeError(f"The AI returned invalid JSON after retrying: {last_error}")
