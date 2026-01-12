# Contributing to AI Image Upscaler

Thank you for your interest in contributing to AI Image Upscaler! This document provides guidelines and instructions for contributing.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/upscaller.git
   cd upscaller
   ```

3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Verify setup**:
   ```bash
   python verify_setup.py
   ```

## Development Guidelines

### Code Style

- Follow PEP 8 Python style guide
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and modular

### Testing

- Test your changes with different image types
- Verify GPU detection works correctly
- Test all model options if you modify model loading
- Check that error handling works properly

### Pull Request Process

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** and commit them:
   ```bash
   git add .
   git commit -m "Description of your changes"
   ```

3. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

4. **Open a Pull Request** on GitHub with:
   - Clear description of changes
   - Screenshots if UI changes
   - Any relevant issue numbers

### Areas for Contribution

- **New Models**: Add support for additional upscaling models
- **Performance**: Optimize processing speed or VRAM usage
- **UI/UX**: Improve the Streamlit interface
- **Documentation**: Enhance README, add examples, fix typos
- **Bug Fixes**: Report and fix issues
- **Features**: Add new functionality (batch processing, different scales, etc.)

## Reporting Issues

When reporting bugs or requesting features:

1. **Check existing issues** to avoid duplicates
2. **Use clear titles** and descriptions
3. **Include system information**:
   - OS version
   - Python version
   - PyTorch version
   - GPU model
   - CUDA version
4. **Provide steps to reproduce** (for bugs)
5. **Include error messages** and logs

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect different viewpoints and experiences

## Questions?

Feel free to open an issue for questions or discussions. We're here to help!

Thank you for contributing! 🚀
