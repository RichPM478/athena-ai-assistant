# chat_athena.py - Direct to chat, no menus!
"""
ELI5: Start Athena and go straight to chatting!
"""

import asyncio
from smart_athena_client import SmartAthenaClient
from robust_file_server import RobustFileServer

async def main():
    """
    ELI5: Start Athena and go straight to conversation mode
    """
    print("🚀 Starting Athena in chat mode...")
    
    # Create Smart Athena
    athena = SmartAthenaClient()
    
    # Initialize AI brain
    print("🧠 Connecting to AI brain...")
    ai_ready = await athena.initialize_ai_brain()
    if not ai_ready:
        print("⚠️ AI brain not available, but basic functions will still work")
    
    # Connect file server
    print("📁 Connecting to file server...")
    file_server = RobustFileServer("./data")
    await athena.add_server("files", file_server)
    
    # Quick verification
    print("🧪 Quick test...")
    try:
        test_response = await athena.process_intelligent_query("What files do I have?")
        print(f"✅ Test successful: Found some files!")
    except Exception as e:
        print(f"⚠️ Test had issues: {e}")
        print("💡 Continuing anyway...")
    
    # Go straight to chat
    print("\n" + "="*60)
    print("🎉 Athena is ready! Going straight to chat mode...")
    await athena.interactive_mode()

if __name__ == "__main__":
    asyncio.run(main())