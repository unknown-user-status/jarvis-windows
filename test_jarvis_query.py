"""Test JARVIS with a simple query."""
import asyncio
import sys
sys.path.insert(0, r'C:\Users\USER\Jarvis')

from jarvis.core.brain import JarvisBrain

async def test_query():
    brain = JarvisBrain()
    brain_ok = await brain.initialize()
    
    if not brain_ok:
        print("Brain failed to initialize")
        return
    
    print("Testing query: 'hello'")
    response = await brain.process("hello")
    print(f"Response: {response}")
    
    await brain.shutdown()

if __name__ == "__main__":
    asyncio.run(test_query())
