"""
Setup script for AI Image Upscaler
Helps verify CUDA installation and install dependencies
"""

import subprocess
import sys
import os

def check_python_version():
    """Check if Python version is 3.10 or higher"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10 or higher is required!")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True

def check_cuda_available():
    """Check if CUDA is available in PyTorch"""
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ CUDA is available!")
            print(f"   GPU: {torch.cuda.get_device_name(0)}")
            print(f"   CUDA Version: {torch.version.cuda}")
            return True
        else:
            print("⚠️  CUDA is not available in PyTorch")
            print("   Please install PyTorch with CUDA support:")
            print("   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
            return False
    except ImportError:
        print("⚠️  PyTorch is not installed")
        print("   Please install PyTorch with CUDA support first")
        return False

def install_requirements():
    """Install requirements from requirements.txt"""
    print("\n📦 Installing dependencies from requirements.txt...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def main():
    print("=" * 60)
    print("AI Image Upscaler - Setup Script")
    print("=" * 60)
    print()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    print()
    
    # Check if PyTorch is installed
    try:
        import torch
        cuda_available = check_cuda_available()
    except ImportError:
        cuda_available = False
        print("⚠️  PyTorch not found. Will install with requirements.")
    
    print()
    
    # Ask user if they want to install requirements
    if not cuda_available:
        print("⚠️  Note: You may need to install PyTorch with CUDA separately.")
        print("   Visit: https://pytorch.org/get-started/locally/")
        print()
    
    response = input("Install all dependencies from requirements.txt? (y/n): ").strip().lower()
    if response == 'y':
        if install_requirements():
            print()
            print("=" * 60)
            print("Setup complete!")
            print("=" * 60)
            print()
            print("To start the application, run:")
            print("  streamlit run app.py")
            print()
            
            # Check CUDA again after installation
            try:
                import torch
                if torch.cuda.is_available():
                    print("✅ CUDA is now available!")
                else:
                    print("⚠️  CUDA is still not available.")
                    print("   You may need to install PyTorch with CUDA manually.")
            except ImportError:
                pass
        else:
            sys.exit(1)
    else:
        print("Skipping dependency installation.")
        print("You can install them manually with: pip install -r requirements.txt")

if __name__ == "__main__":
    main()

