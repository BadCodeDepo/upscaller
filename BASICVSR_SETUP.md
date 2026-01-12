# BasicVSR++ Setup Guide

## Overview

BasicVSR++ is a state-of-the-art video super-resolution model that uses temporal information from multiple frames to produce higher quality, more consistent video upscaling results compared to frame-by-frame processing.

## Benefits of BasicVSR++

- **Temporal Consistency**: Uses information from multiple frames to reduce flickering
- **Better Quality**: Produces smoother, more natural-looking videos
- **Reduced Artifacts**: Better handling of motion and scene changes
- **Professional Results**: Comparable to commercial video upscaling software

## Current Implementation

The application currently includes:

1. **Temporal Smoothing** (Available Now)
   - Frame buffering with weighted averaging
   - Reduces flickering between frames
   - Works with all existing models
   - Enabled via "Use Temporal Consistency" checkbox

2. **BasicVSR++ Framework** (Ready for Full Implementation)
   - Code structure in place
   - Requires BasicVSR++ model weights
   - Will automatically use when weights are available

## Installing BasicVSR++ (Optional)

For full BasicVSR++ support, you can install it separately:

### Option 1: Install BasicVSR++ Repository

```bash
# Clone the repository
git clone https://github.com/ckkelvinchan/BasicVSR_PlusPlus.git
cd BasicVSR_PlusPlus

# Install in development mode
pip install -v -e .

# Download model weights
# Visit: https://github.com/ckkelvinchan/BasicVSR_PlusPlus#pretrained-models
```

### Option 2: Use Temporal Smoothing (Current Default)

The application currently uses **temporal smoothing** which:
- Works immediately without additional setup
- Provides better results than pure frame-by-frame
- Uses a sliding window of frames for smoothing
- Compatible with all existing models

## How Temporal Smoothing Works

1. **Frame Buffering**: Maintains a window of recent frames (default: 3 frames)
2. **Weighted Averaging**: Applies weighted average to reduce flickering
3. **Center Frame Priority**: Current frame gets highest weight
4. **Smooth Transitions**: Neighboring frames contribute to smoothness

## Performance Comparison

| Method | Quality | Speed | Flickering | Setup Required |
|--------|---------|-------|------------|----------------|
| Frame-by-Frame | Good | Fast | Some | None |
| Temporal Smoothing | Better | Fast | Minimal | None (current) |
| BasicVSR++ | Best | Medium | None | Model weights |

## Recommendations

- **For Most Users**: Use "Temporal Consistency" checkbox (temporal smoothing)
- **For Best Quality**: Install BasicVSR++ and download model weights
- **For Speed**: Disable temporal consistency for fastest processing

## Future Enhancements

The codebase is prepared for:
- Full BasicVSR++ integration when model weights are available
- Additional video-specific models
- Batch processing optimizations
- Custom temporal window sizes

## Technical Notes

- Temporal smoothing uses a 3-frame window by default
- BasicVSR++ would use a 5-7 frame window
- Both methods maintain original video FPS
- GPU acceleration works with both approaches
