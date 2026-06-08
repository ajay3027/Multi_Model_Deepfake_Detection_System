#!/usr/bin/env python
"""
Startup script for Backend2
Initialize models, database, and start server
"""

import sys
import os
from pathlib import Path

# Add backend2 to path
backend2_path = Path(__file__).parent
sys.path.insert(0, str(backend2_path))

# Import setup functions
from database import init_db
from config import create_directories, get_config_summary


def startup():
    """Initialize and start backend2"""
    print("\n" + "=" * 60)
    print("BACKEND2 STARTUP")
    print("=" * 60 + "\n")

    # Add current directory to path for imports
    import sys
    backend2_path = Path(__file__).parent
    if str(backend2_path) not in sys.path:
        sys.path.insert(0, str(backend2_path))

    # 1. Create directories
    print("📁 Creating directories...")
    create_directories()
    print("✓ Directories created\n")

    # 2. Initialize database
    print("💾 Initializing database...")
    init_db()
    print("✓ Database initialized\n")

    # 3. Show configuration
    print("⚙️  Configuration Summary:")
    config = get_config_summary()
    for key, value in config.items():
        if isinstance(value, dict):
            print(f"  {key}:")
            for k, v in value.items():
                print(f"    {k}: {v}")
        else:
            print(f"  {key}: {value}")
    print()

    # 4. Start server
    print("🚀 Starting Backend2 server...")
    print("   Address: http://localhost:5001")
    print("   API Docs: http://localhost:5001/api/docs (if enabled)")
    print("\n   Press Ctrl+C to stop\n")

    try:
        # Import and run Flask app directly
        import main
        main.app.run(
            host='0.0.0.0',
            port=5001,
            debug=True,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n\n👋 Shutdown requested. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error starting server: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    startup()
