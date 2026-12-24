import requests

from config import settings as cfg


class Client:
    def __init__(self, backend, temperature, max_tokens):
        self.backend, self.temperature, self.limit = backend, temperature, max_tokens

    def invoke(self, prompt):
        if self.backend == "groq":
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": "Bearer " + cfg.GROQ_API_KEY}
            payload = dict(
                model=cfg.GROQ_MODEL,
                messages=[dict(role="user", content=prompt)],
                temperature=self.temperature,
                max_tokens=self.limit,
            )
            path = ["choices", 0, "message", "content"]
        elif self.backend == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{cfg.GEMINI_MODEL}:generateContent"
            headers = {"x-goog-api-key": cfg.GEMINI_API_KEY}
            payload = dict(
                contents=[dict(parts=[dict(text=prompt)])],
                generationConfig=dict(
                    temperature=self.temperature, maxOutputTokens=self.limit
                ),
            )
            path = ["candidates", 0, "content", "parts", 0, "text"]
        else:
            raise ValueError("Unsupported engine")
        response = requests.post(
            url, headers=headers, json=payload, timeout=25, allow_redirects=False
        )
        response.raise_for_status()
        value = response.json()
        for key in path:
            if isinstance(key, int) and isinstance(value, list) and value:
                value = value[key]
            elif isinstance(value, dict) and key in value:
                value = value[key]
            else:
                raise ValueError("Invalid response")
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Empty answer")
        return value.strip()


def get_llm(temperature=0.15, max_new_tokens=900, backend=cfg.LLM_BACKEND):
    return Client(backend, temperature, max_new_tokens)
