"""Test path resolution for .env file."""
from pathlib import Path
import os

# Simulate what settings.py does
JARVIS_HOME = Path(__file__).parent
print(f"JARVIS_HOME: {JARVIS_HOME}")
print(f"JARVIS_HOME absolute: {JARVIS_HOME.absolute()}")
print(f"JARVIS_HOME resolved: {JARVIS_HOME.resolve()}")

_dotenv_path = JARVIS_HOME / ".env"
print(f"\n_dotenv_path: {_dotenv_path}")
print(f"_dotenv_path absolute: {_dotenv_path.absolute()}")
print(f"_dotenv_path resolved: {_dotenv_path.resolve()}")
print(f"_dotenv_path exists: {_dotenv_path.exists()}")

print(f"\nCurrent working directory: {os.getcwd()}")
print(f"__file__: {__file__}")

# Try loading dotenv
try:
    from dotenv import load_dotenv
    print(f"\nAttempting to load dotenv from: {_dotenv_path}")
    result = load_dotenv(_dotenv_path)
    print(f"load_dotenv result: {result}")
    
    # Check if OLLAMA_MODEL is loaded
    ollama_model = os.getenv("OLLAMA_MODEL")
    print(f"OLLAMA_MODEL after load_dotenv: {ollama_model}")
except ImportError:
    print("dotenv not installed")
