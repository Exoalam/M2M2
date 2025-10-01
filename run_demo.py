"""
Main entry point for running M2M2 system demos
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from demo.demo_scenarios import main as run_demo

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║              M2M2 Object Tracking System Demo                ║
    ║                                                              ║
    ║  A dual-program system for tracking objects, properties,     ║
    ║  and relationships in dynamic environments                   ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝

    This demo will showcase:
    1. Basic object detection and property extraction
    2. Updating existing objects at the same location
    3. Multiple objects with complex relationships
    4. Object relocation detection with 90% similarity matching
    5. State changes and dynamic property updates

    Prerequisites:
    - MongoDB running on localhost:27017
    - OpenAI API key configured in .env file

    Press Ctrl+C at any time to exit.
    """)

    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user. Exiting...")
    except Exception as e:
        print(f"\n\nError running demo: {e}")
        print("\nPlease ensure:")
        print("1. MongoDB is running: mongod")
        print("2. .env file exists with OPENAI_API_KEY set")
        print("3. Required packages are installed: pip install -r requirements.txt")
