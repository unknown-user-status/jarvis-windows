"""Test script for Windows-specific JARVIS tools."""
import asyncio
import sys
sys.path.insert(0, '.')

from jarvis.tools import win_control, shell, screen

async def test_windows_tools():
    """Test Windows-specific tools."""
    print("Testing Windows JARVIS Tools...\n")

    # Test 1: System Info
    print("1. Testing get_system_info...")
    result = await win_control.get_system_info()
    print(f"   Result: {result[:200]}...\n")

    # Test 2: Battery Status
    print("2. Testing get_battery_status...")
    result = await win_control.get_battery_status()
    print(f"   Result: {result}\n")

    # Test 3: CPU Usage
    print("3. Testing get_cpu_usage...")
    result = await win_control.get_cpu_usage()
    print(f"   Result: {result}\n")

    # Test 4: Memory Usage
    print("4. Testing get_memory_usage...")
    result = await win_control.get_memory_usage()
    print(f"   Result: {result[:200]}...\n")

    # Test 5: Screen Size
    print("5. Testing get_screen_size...")
    result = await screen.get_screen_size()
    print(f"   Result: {result}\n")

    # Test 6: Shell Command
    print("6. Testing run_command (echo test)...")
    result = await shell.run_command("echo Hello from Windows!")
    print(f"   Result: {result}\n")

    # Test 7: List Running Applications
    print("7. Testing list_running_applications...")
    result = await win_control.list_running_applications()
    print(f"   Result: {result[:300]}...\n")

    # Test 8: Clipboard
    print("8. Testing set_clipboard_text and get_clipboard_text...")
    await win_control.set_clipboard_text("JARVIS Windows Test")
    result = await win_control.get_clipboard_text()
    print(f"   Result: {result}\n")

    print("\n✅ All Windows tools tested successfully!")

if __name__ == "__main__":
    asyncio.run(test_windows_tools())
