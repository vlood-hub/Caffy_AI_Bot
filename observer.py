import os
from pathlib import Path
from dotenv import load_dotenv

def setup_tracing():
    env_path = Path(__file__).parent / ".venv" / ".env"
    load_dotenv(env_path)

    LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
    LLM_API_KEY = os.getenv("OPENAI_API_KEY")

    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_ENDPOINT"] = "https://eu.api.smith.langchain.com"
    os.environ["LANGSMITH_API_KEY"] = LANGSMITH_API_KEY
    os.environ["LANGSMITH_PROJECT"] = "caffy-bot"
    os.environ["OPENAI_API_KEY"] = LLM_API_KEY

    print("✅ Tracing konfiguriert.")
