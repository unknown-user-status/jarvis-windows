"""Test dotenv loading in detail."""
from pathlib import Path
from dotenv import load_dotenv
import os

JARVIS_HOME = Path(__file__).parent
_dotenv_path = JARVIS_HOME / ".env"

print(f"Loading .env from: {_dotenv_path}")
result = load_dotenv(_dotenv_path)
print(f"load_dotenv result: {result}")

# Print all environment variables that start with OLLAMA
print("\nOLLAMA-related environment variables:")
for key, value in os.environ.items():
    if key.startswith("OLLAMA"):
        print(f"  {key}={value}")

# Also check other variables
print("\nOther environment variables from .env:")
for key in ["ANTHROPIC_API_KEY", "CLAUDE_FAST_MODEL", "OLLAMA_BASE_URL"]:
    value = os.getenv(key)
    print(f"  {key}={value}")
