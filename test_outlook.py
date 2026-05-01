"""Test script for Outlook integration."""
import asyncio
import sys
sys.path.insert(0, '.')

from jarvis.tools import outlook_integration

async def test_outlook():
    """Test Outlook integration."""
    print("Testing Outlook Integration...\n")

    outlook = outlook_integration.get_outlook()

    # Test 1: Get unread count
    print("1. Testing get_unread_count...")
    result = await outlook.get_unread_count()
    print(f"   Result: {result}\n")

    # Test 2: Get recent emails
    print("2. Testing get_recent_emails...")
    result = await outlook.get_recent_emails(count=5)
    print(f"   Result: {result[:300]}...\n")

    # Test 3: Get upcoming events
    print("3. Testing get_upcoming_events...")
    result = await outlook.get_upcoming_events(days=7)
    print(f"   Result: {result[:300]}...\n")

    print("\n✅ Outlook integration tested!")
    print("\nNote: If Outlook is not installed or not configured, you'll see error messages.")
    print("To use Outlook features, ensure Microsoft Outlook is installed and configured.")

if __name__ == "__main__":
    asyncio.run(test_outlook())
