"""Test script to verify Claude API key is working."""
import asyncio
import sys
sys.path.insert(0, '.')

from jarvis.config import settings
from jarvis.core.llm import JarvisLLM

async def test_claude_api():
    """Test Claude API connection."""
    print("Testing Claude API Key...\n")

    # Check if API key is set
    if not settings.ANTHROPIC_API_KEY:
        print("❌ ERROR: ANTHROPIC_API_KEY is not set in .env")
        return False

    print(f"✅ API Key is set: {settings.ANTHROPIC_API_KEY[:20]}...{settings.ANTHROPIC_API_KEY[-10:]}")
    print(f"   PREFER_CLAUDE: {settings.PREFER_CLAUDE}")
    print(f"   Default Tier: {settings.CLAUDE_DEFAULT_TIER}\n")

    # Initialize LLM
    print("Initializing JARVIS LLM...")
    llm = JarvisLLM()

    # Check health
    print("Checking Claude API health...")
    is_healthy = await llm.check_health()

    if is_healthy:
        print("✅ Claude API connection successful!")
        print(f"   Active backend: {llm.active_backend}\n")

        # Test a simple chat
        print("Testing simple chat message...")
        try:
            response = await llm.chat(
                user_message="Hello JARVIS, this is a test. Respond with just 'API working!'",
                tier="fast"
            )
            print(f"✅ Chat test successful!")
            print(f"   Response: {response}\n")
            return True
        except Exception as e:
            print(f"❌ Chat test failed: {e}")
            return False
    else:
        print("❌ Claude API connection failed!")
        print("   Possible issues:")
        print("   - Invalid API key")
        print("   - No internet connection")
        print("   - API key expired or revoked")
        print("   - Anthropic API service down")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_claude_api())
    sys.exit(0 if result else 1)
