"""
Main entry point for the Task Manager application
"""
import os
import sys

# Add src directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import TaskManagerApp

def main():
    """Main entry point"""
    try:
        app = TaskManagerApp()
        app.run()
    except Exception as e:
        print(f"Application error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()