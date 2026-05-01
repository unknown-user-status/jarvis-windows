"""Test screen capture on Windows."""
import asyncio
import sys
sys.path.insert(0, r'C:\Users\USER\Jarvis')

from jarvis.tools.screen import capture_screen, get_screen_size

async def test_screen():
    print("Testing Screen Capture on Windows...")
    print()

    print("1. Testing get_screen_size...")
    size = await get_screen_size()
    print(f"   Result: {size}")
    print()

    print("2. Testing capture_screen...")
    try:
        screenshot_path = await capture_screen()
        if screenshot_path and not screenshot_path.startswith("Error"):
            print(f"   Result: Screenshot captured successfully")
            print(f"   Path: {screenshot_path}")
            # Load the image to verify
            from PIL import Image
            img = Image.open(screenshot_path)
            print(f"   Size: {img.size}")
            print(f"   Mode: {img.mode}")
            # Copy to a known location
            import shutil
            dest_path = r'C:\Users\USER\Jarvis\test_screenshot.png'
            shutil.copy(screenshot_path, dest_path)
            print(f"   Copied to: {dest_path}")
        else:
            print(f"   Result: Failed to capture screenshot - {screenshot_path}")
    except Exception as e:
        print(f"   Error: {e}")

    print()
    print("✅ Screen capture test complete!")

if __name__ == "__main__":
    asyncio.run(test_screen())
