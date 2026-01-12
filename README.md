# AI Image & Video Upscaler 🖼️🎬

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-orange.svg)](https://pytorch.org/)

A powerful desktop web application for upscaling and cleaning up images and videos using RealESRGAN, BSRGAN, and SwinIR with your NVIDIA GPU. This application provides 4x upscaling for both images and videos with multiple model options optimized for different use cases, especially clothing and fabric photography.

**Perfect for:** E-commerce product photos, clothing photography, video enhancement, texture preservation, and general image/video enhancement.

## Features

### Image Upscaling
- 🚀 **4x Image Upscaling** - Multiple models (RealESRGAN, BSRGAN, SwinIR) for high-quality upscaling
- 🎨 **GPU Acceleration** - Fully utilizes NVIDIA RTX 4090 with CUDA support
- 👤 **Face Enhancement** - Optional GFPGAN integration for better face restoration
- 🔄 **Before/After Comparison** - Interactive slider to compare original and upscaled images
- ⚙️ **Customizable Settings** - Adjustable tile size for VRAM optimization
- ⏱️ **Performance Tracking** - Real-time processing time display
- 📥 **Easy Download** - One-click download of upscaled images

### Video Upscaling (NEW!)
- 🎬 **4x Video Upscaling** - Frame-by-frame processing with GPU acceleration
- 🎞️ **Temporal Consistency** - Optional BasicVSR++ integration for better video quality
- 📊 **Progress Tracking** - Real-time progress bar showing frame processing
- 🎥 **Multiple Formats** - Supports MP4, AVI, MOV, MKV, WEBM
- ⚡ **GPU Optimized** - Efficient batch processing using your RTX 4090
- 💾 **High Quality Output** - Maintains original FPS and quality settings
- 🔧 **Multiple Models** - Use RealESRGAN, BSRGAN, SwinIR, or BasicVSR++ for videos
- ✨ **Temporal Smoothing** - Frame buffering reduces flickering between frames

## Requirements

### Hardware
- NVIDIA GPU with CUDA support (RTX 4090 recommended)
- CUDA-capable GPU with at least 8GB VRAM

### Software
- Python 3.10 or higher
- CUDA Toolkit 11.8 or higher
- cuDNN (included with PyTorch CUDA installation)

## Installation

### Step 1: Install CUDA-enabled PyTorch

First, install PyTorch with CUDA support. Visit [PyTorch's official website](https://pytorch.org/get-started/locally/) to get the correct installation command for your system, or use:

```bash
# For CUDA 11.8 (recommended for RTX 4090)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### Step 2: Install Project Dependencies

Navigate to the project directory and install all required packages:

```bash
cd upscaller
pip install -r requirements.txt
```

**Note:** The installation may take several minutes as it downloads:
- PyTorch with CUDA support
- RealESRGAN models and dependencies
- GFPGAN models (if face enhancement is used)

### Step 3: Verify GPU Detection

Test that your GPU is properly detected:

```bash
python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"None\"}')"
```

You should see:
```
CUDA Available: True
GPU: NVIDIA GeForce RTX 4090
```

## Usage

### Starting the Application

Run the Streamlit application:

```bash
streamlit run app.py
```

The application will automatically open in your default web browser at `http://localhost:8501`.

### Using the Application

#### Image Upscaling

1. **Select "🖼️ Image Upscaling" mode** (default)
2. **Upload an Image**
   - Drag and drop an image file (PNG, JPG, JPEG, WEBP) into the uploader
   - Or click to browse and select a file

3. **Configure Settings** (in the sidebar)
   - **Tile Size**: Adjust based on your VRAM (default: 400)
     - Lower values (200-400): Use less VRAM, slower processing
     - Higher values (600-800): Use more VRAM, faster processing
     - RTX 4090 can handle 600-800 comfortably
   - **Face Enhancement**: Enable for better face restoration (optional)
   - **Model**: Choose from 4 models:
     - **RealESRGAN_x4plus_anime** (default): Best for clothing/fabric textures
     - **RealESRGAN_x4plus**: General purpose
     - **BSRGAN**: Best for product photos with compression artifacts
     - **SwinIR**: Maximum detail preservation

4. **Process the Image**
   - Click the "🚀 Process Image" button
   - Wait for processing to complete (time depends on image size)

5. **View Results**
   - Use the interactive slider to compare before/after
   - View processing time and image dimensions
   - Download the upscaled image

#### Video Upscaling

1. **Select "🎬 Video Upscaling" mode**
2. **Upload a Video**
   - Drag and drop a video file (MP4, AVI, MOV, MKV, WEBM)
   - Or click to browse and select a file

3. **Configure Settings** (same as image mode)
   - Adjust tile size and model selection in the sidebar

4. **Process the Video**
   - Click the "🚀 Process Video" button
   - Watch the progress bar as frames are processed
   - Processing time: ~1-5 minutes per minute of video (depends on resolution)

5. **View and Download**
   - Preview the upscaled video
   - View processing statistics
   - Download the high-resolution video

**Note:** Video processing is computationally intensive. For best results:
- Start with shorter clips to test settings
- Use RealESRGAN_x4plus_anime for best texture preservation
- Reduce tile size if you encounter VRAM issues

## Project Structure

```
upscaller/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── setup.py                 # Setup and verification script
├── verify_setup.py          # Environment verification script
├── torchvision_patch.py     # Compatibility patch for torchvision
├── README.md                 # This file
├── LICENSE                   # MIT License
├── CONTRIBUTING.md           # Contribution guidelines
├── .gitignore                # Git ignore rules
└── .github/
    └── workflows/
        └── python-app.yml     # CI/CD workflow
```

## For Developers

### Architecture

- **Frontend**: Streamlit web interface
- **Backend**: Python with PyTorch for GPU acceleration
- **Models**: RealESRGAN, BSRGAN, SwinIR (via basicsr library)
- **Image Processing**: OpenCV, PIL/Pillow

### Key Components

- `app.py`: Main application logic, model initialization, image processing
- `torchvision_patch.py`: Compatibility layer for newer torchvision versions
- `initialize_upscaler()`: Cached model loader with GPU detection
- `process_image()`: Core upscaling pipeline

### Extending the Project

- **Add New Models**: Extend the `initialize_upscaler()` function in `app.py`
- **Custom Processing**: Modify `process_image()` function
- **UI Enhancements**: Update Streamlit components in `main()`

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed contribution guidelines.

## Technical Details

### Models Used
- **RealESRGAN_x4plus_anime**: Best for clothing, fabrics, and textures (default, recommended for shirt photos)
- **RealESRGAN_x4plus**: General purpose photo restoration
- **BSRGAN**: Excellent for product photos with compression artifacts
- **SwinIR**: Transformer-based model for maximum detail preservation
- **GFPGAN v1.3**: Downloaded when face enhancement is enabled

All models are automatically downloaded on first use.

### Model Recommendations for Clothing/Shirt Photos
- **RealESRGAN_x4plus_anime** (Recommended): Best for preserving fabric textures, patterns, and fine details. Excellent for clothing photography.
- **BSRGAN**: Great for product photos with compression artifacts or JPEG artifacts. Handles real-world degradations well.
- **SwinIR**: Maximum detail preservation, best for high-quality results when you need the finest details.
- **RealESRGAN_x4plus**: General purpose, works well for most photos.

### Performance

#### Image Processing
- Processing time varies based on:
  - Image resolution (larger images take longer)
  - Tile size setting
  - Model selected (SwinIR is typically slower but higher quality)
  - Whether face enhancement is enabled
- Typical processing times:
  - 1080p image: 5-15 seconds (RealESRGAN/BSRGAN), 10-25 seconds (SwinIR)
  - 4K image: 20-60 seconds (RealESRGAN/BSRGAN), 40-90 seconds (SwinIR)
  - With face enhancement: +10-30 seconds

#### Video Processing
- Processing time varies based on:
  - Video resolution and frame rate
  - Video length
  - Tile size setting
  - Model selected
  - Whether temporal consistency is enabled
- Typical processing speeds (RTX 4090):
  - 720p video: ~1-3 minutes per minute of footage
  - 1080p video: ~2-5 minutes per minute of footage
  - 4K video: ~5-15 minutes per minute of footage
- Frame processing rate: ~0.5-2 frames/second (depends on resolution)
- **Temporal Consistency**: Adds ~10-20% processing time but significantly improves quality

### VRAM Usage
- Image upscaling: ~2-4 GB VRAM
- Video upscaling: ~3-6 GB VRAM (slightly higher due to frame buffering)
- Video with temporal consistency: ~4-7 GB VRAM (uses frame buffer)
- With face enhancement: ~4-6 GB VRAM (images), ~5-8 GB VRAM (videos)
- Adjust tile size if you encounter out-of-memory errors

### Video-Specific Features
- **Temporal Smoothing**: Frame buffering reduces flickering (enabled via checkbox)
- **BasicVSR++ Support**: Framework ready for full BasicVSR++ integration
- **See**: `BASICVSR_SETUP.md` for details on BasicVSR++ setup

## Troubleshooting

### CUDA Not Available
If you see "CUDA is not available":
1. Verify PyTorch CUDA installation: `python -c "import torch; print(torch.cuda.is_available())"`
2. Check CUDA drivers: `nvidia-smi`
3. Reinstall PyTorch with correct CUDA version

### Out of Memory Errors
- Reduce tile size in sidebar (try 200-300)
- Close other GPU-intensive applications
- Process smaller images first

### Import Errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Use Python 3.10 or higher
- Create a virtual environment to avoid conflicts
- If you see `ModuleNotFoundError: No module named 'torchvision.transforms.functional_tensor'`:
  - This is handled automatically by `torchvision_patch.py` which is imported at the start of `app.py`
  - The patch provides compatibility with newer torchvision versions

### Model Download Issues
- Models are downloaded automatically on first use
- Ensure stable internet connection
- Models are cached locally after first download

## Dependencies

- `torch` - PyTorch with CUDA support
- `torchvision` - Computer vision utilities
- `streamlit` - Web application framework
- `streamlit-image-comparison` - Before/after comparison widget
- `basicsr` - BasicSR library for super-resolution
- `realesrgan` - RealESRGAN implementation
- `gfpgan` - GFPGAN for face enhancement
- `facexlib` - Face processing library
- `opencv-python` - Image and video processing
- `numpy` - Numerical operations
- `Pillow` - Image handling
- `imageio` - Video file I/O
- `imageio-ffmpeg` - FFmpeg backend for video encoding/decoding
- `tqdm` - Progress bars for video processing

## License

This project uses:
- RealESRGAN (BSD 3-Clause License)
- GFPGAN (Apache License 2.0)
- Streamlit (Apache License 2.0)

## Credits

- RealESRGAN by [Xintao Wang et al.](https://github.com/xinntao/Real-ESRGAN)
- GFPGAN by [Tencent ARC Lab](https://github.com/TencentARC/GFPGAN)
- Built with Streamlit

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

### Quick Start for Contributors

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Support

For issues related to:
- **RealESRGAN**: Check [RealESRGAN GitHub](https://github.com/xinntao/Real-ESRGAN)
- **PyTorch/CUDA**: Check [PyTorch Documentation](https://pytorch.org/docs/)
- **Streamlit**: Check [Streamlit Documentation](https://docs.streamlit.io/)

## Issues & Bug Reports

Found a bug or have a feature request? Please open an issue on GitHub with:
- Description of the problem/feature
- Steps to reproduce (for bugs)
- System information (OS, Python version, GPU model)
- Error messages or logs

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Enjoy upscaling your images! 🚀**

