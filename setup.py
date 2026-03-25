#!/usr/bin/env python3
"""Setup script for Deep Research Clone."""

import os
import subprocess
import sys


def create_env_file():
    """Create .env file if it doesn't exist."""
    if not os.path.exists('.env'):
        print("Creating .env file...")
        with open('.env', 'w') as f:
            f.write("# OpenAI API Configuration\n")
            f.write("OPENAI_API_KEY=your_openai_api_key_here\n\n")
            f.write("# Optional: Set organization if you have one\n")
            f.write("# OPENAI_ORGANIZATION=your_org_id_here\n")
        print("✅ .env file created. Please add your OpenAI API key.")
    else:
        print("✅ .env file already exists.")


def install_requirements():
    """Install requirements from requirements.txt."""
    try:
        print("Installing requirements...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        sys.exit(1)


def main():
    """Main setup function."""
    print("🔍 Setting up Deep Research Clone...")
    
    # Check if we're in a virtual environment
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: You're not in a virtual environment.")
        print("   It's recommended to create and activate a virtual environment first:")
        print("   python -m venv venv")
        print("   venv\\Scripts\\activate  # On Windows")
        print("   source venv/bin/activate  # On macOS/Linux")
        
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
    
    install_requirements()
    create_env_file()
    
    print("\n🎉 Setup complete!")
    print("Next steps:")
    print("1. Add your OpenAI API key to the .env file")
    print("2. Run: streamlit run streamlit_app.py")


if __name__ == "__main__":
    main()
