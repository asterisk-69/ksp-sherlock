import sys
import os

# Add current directory to python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database.init_db import init_db

if __name__ == "__main__":
    print("Starting KSP Insight Copilot database initialization...")
    try:
        init_db()
        print("Database setup and seeding completed successfully!")
    except Exception as e:
        print(f"FAILED: Database setup encountered an error: {e}", file=sys.stderr)
        sys.exit(1)
