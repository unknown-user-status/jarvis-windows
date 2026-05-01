"""Test script to verify Ollama is working."""
import asyncio
import sys
sys.path.insert(0, '.')

from jarvis.config import settings
from jarvis.core.llm import JarvisLLM

async def test_ollama():
    """Test Ollama connection."""
    print("Testing Ollama...\n")

    # Check Ollama configuration
    print(f"OLLAMA_BASE_URL: {settings.OLLAMA_BASE_URL}")
    print(f"OLLAMA_MODEL: {settings.OLLAMA_MODEL}")
    print(f"PREFER_CLAUDE: {settings.PREFER_CLAUDE}\n")

    # Initialize LLM
    print("Initializing JARVIS LLM...")
    llm = JarvisLLM()

    # Check health
    print("Checking Ollama health...")
    is_healthy = await llm.check_health()

    if is_healthy:
        print("✅ Ollama connection successful!")
        print(f"   Active backend: {llm.active_backend}\n")

        # Test a simple chat
        print("Testing simple chat message...")
        try:
            response = await llm.chat(
                user_message="Hello JARVIS, this is a test. Respond with just 'Ollama working!'",
                tier="brain"
            )
            print(f"✅ Chat test successful!")
            print(f"   Response: {response}\n")
            return True
        except Exception as e:
            print(f"❌ Chat test failed: {e}")
            return False
    else:
        print("❌ Ollama connection failed!")
        print("   Possible issues:")
        print("   - Ollama not running (start with: ollama serve)")
        print("   - Model not downloaded (run: ollama pull moondream:latest)")
        print("   - Wrong model name in .env")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_ollama())
    sys.exit(0 if result else 1)
