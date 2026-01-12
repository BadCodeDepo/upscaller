"""
Quick verification script to check if everything is set up correctly
Run this before starting the Streamlit app
"""
import sys

print("=" * 60)
print("AI Image Upscaler - Setup Verification")
print("=" * 60)
print()

# Check Python version
version = sys.version_info
if version.major < 3 or (version.major == 3 and version.minor < 10):
    print(f"[ERROR] Python 3.10+ required. Found: {version.major}.{version.minor}")
    sys.exit(1)
else:
    print(f"[OK] Python version: {version.major}.{version.minor}.{version.micro}")

# Apply torchvision patch
try:
    import torchvision_patch
    print("[OK] Applied torchvision compatibility patch")
except ImportError:
    print("[WARNING] torchvision_patch.py not found")

# Check PyTorch and CUDA
try:
    import torch
    print(f"[OK] PyTorch version: {torch.__version__}")
    if torch.cuda.is_available():
        print(f"[OK] CUDA Available: True")
        print(f"     GPU: {torch.cuda.get_device_name(0)}")
        print(f"     CUDA Version: {torch.version.cuda}")
        print(f"     VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
    else:
        print("[ERROR] CUDA is not available!")
        print("        Please install PyTorch with CUDA support")
        sys.exit(1)
except ImportError:
    print("[ERROR] PyTorch not installed")
    sys.exit(1)

# Check other dependencies
dependencies = [
    ("streamlit", "Streamlit"),
    ("cv2", "OpenCV"),
    ("numpy", "NumPy"),
    ("PIL", "Pillow"),
    ("streamlit_image_comparison", "streamlit-image-comparison"),
]

print("\nChecking dependencies...")
all_ok = True
for module, name in dependencies:
    try:
        __import__(module)
        print(f"[OK] {name}")
    except ImportError:
        print(f"[ERROR] {name} not installed")
        all_ok = False

# Check RealESRGAN
print("\nChecking RealESRGAN...")
try:
    from realesrgan import RealESRGANer
    from basicsr.archs.rrdbnet_arch import RRDBNet
    print("[OK] RealESRGAN")
except ImportError as e:
    print(f"[ERROR] RealESRGAN import failed: {e}")
    all_ok = False

# Check GFPGAN (optional)
print("\nChecking optional dependencies...")
try:
    from gfpgan import GFPGANer
    print("[OK] GFPGAN (face enhancement available)")
except ImportError:
    print("[WARNING] GFPGAN not available (face enhancement will be disabled)")

print("\n" + "=" * 60)
if all_ok:
    print("[SUCCESS] All required components are installed!")
    print("=" * 60)
    print("\nYou can now start the application with:")
    print("  streamlit run app.py")
    print()
else:
    print("[ERROR] Some components are missing. Please install them:")
    print("  pip install -r requirements.txt")
    print("=" * 60)
    sys.exit(1)

