import os
from dotenv import load_dotenv

load_dotenv()

APP_CONFIG = {
    "openai": {
        "api_key": os.environ.get("OPENAI_API_KEY", "missing-openai-key"),
        "model": os.environ.get("OPENAI_MODEL", "gpt-4"),
        # Killed in favor of using chromadb for the sake of time
        "embedding_model": os.environ.get(
            "OPENAI_EMBEDDING_MODEL", "text-embedding-ada-002"
        ),
    },
    "ollama": {
        "model": os.environ.get("OLLAMA_MODEL", "llama3.2:3b"),
        "host": os.environ.get("OLLAMA_HOST", "http://localhost:11434"),
        # Killed in favor of using chromadb for the sake of time
        "embedding_model": os.environ.get("OLLAMA_EMBEDDING_MODEL", "llama3.2:3b"),
    },
    "retry": {
        "max_attempts": int(os.environ.get("MAX_RETRY_ATTEMPTS", 3)),
        "initial_delay_seconds": float(
            os.environ.get("INITIAL_RETRY_DELAY_SECONDS", 1.0)
        ),
        "backoff_factor": float(os.environ.get("RETRY_BACKOFF_FACTOR", 2.0)),
    },
}
