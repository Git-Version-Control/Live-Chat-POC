#!/usr/bin/env python3
"""
Live Chat Support System Startup Script
"""
import asyncio
import sys
import subprocess
import os
from pathlib import Path

def check_redis():
    """Check if Redis is running"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("Redis is running")
        return True
    except Exception as e:
        print(f"Redis is not running: {e}")
        print("Please start Redis server:")
        print("   Windows: Download and run Redis from https://redis.io/download")
        print("   Mac: brew install redis && brew services start redis")
        print("   Linux: sudo systemctl start redis")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Failed to install dependencies: {e}")
        return False

def main():
    """Main startup function"""
    print("Starting Live Chat Support System...")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("requirements.txt").exists():
        print("requirements.txt not found. Please run this script from the project root directory.")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Check Redis
    if not check_redis():
        print("\nWarning: Redis is not running. The application will fail to start.")
        response = input("Do you want to continue anyway? (y/N): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    print("\nStarting the application...")
    print("Access the application at:")
    print("   API Documentation: http://localhost:8000/docs")
    print("   User Chat: http://localhost:8000/templates/user_chat.html")
    print("   Agent Dashboard: http://localhost:8000/templates/agent_dashboard.html")
    print("\nSystem Features:")
    print("   Real-time chat with Socket.IO")
    print("   Queue management with Redis")
    print("   Event tracking and metrics")
    print("   Working hours validation")
    print("   Timeout handling")
    print("   Mock data for testing")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Start the application
    try:
        import uvicorn
        uvicorn.run(
            "main:socket_app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nShutting down Live Chat Support System...")
    except Exception as e:
        print(f"Failed to start application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()