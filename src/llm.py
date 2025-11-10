import openai
import ollama
import os

from config import APP_CONFIG


class LLMClient:
    def __init__(self, type="openai"):
        self.type = type
        self.client = self._initialize_client()

    def _initialize_client(self):
        match self.type:
            case "openai":
                value = APP_CONFIG["openai"]["api_key"]
                if value == "missing-openai-key":
                    raise ValueError(
                        "OpenAI API key is missing. Please set the OPENAI_API_KEY environment variable."
                    )
                openai.api_key = value
                return openai
            case "ollama":
                ollama.Client(host=APP_CONFIG["ollama"]["host"])
                return ollama
            case "gcp-vertex":
                raise NotImplementedError("GCP Vertex AI client not implemented yet.")
            case "bedrock":
                raise NotImplementedError("AWS Bedrock client not implemented yet.")

            case _:
                raise ValueError(f"Unsupported LLM type: {self.type}")

    def _completion_request(self, prompt: str) -> str:
        match self.type:
            case "openai":
                response = self.client.chat.completions.create(
                    model=APP_CONFIG["openai"]["model"],
                    messages=[
                        {"role": "user", "content": prompt},
                    ],
                    # max_tokens=500,
                    # n=1,
                    # stop=None,
                    temperature=0.7,
                )
                return response.choices[0].message.content
            case "ollama":
                response = self.client.chat(
                    model=APP_CONFIG["ollama"]["model"],
                    messages=[
                        {"role": "user", "content": prompt},
                    ],
                    stream=False,
                )
                return response.message.content
            case "gcp-vertex":
                raise NotImplementedError(
                    "GCP Vertex AI completion not implemented yet."
                )
            case "bedrock":
                raise NotImplementedError("AWS Bedrock completion not implemented yet.")
            case _:
                raise ValueError(f"Unsupported LLM type: {self.type}")

    def generate_completion(self, prompt: str) -> str:
        return self._completion_request(prompt)
