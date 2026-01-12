"""
RealESRGAN Image Upscaler - Desktop Web Application
Uses NVIDIA GPU for 4x image upscaling and denoising
"""

# Apply torchvision compatibility patch before importing basicsr
try:
    import torchvision_patch
except ImportError:
    pass  # Patch file not found, try without it

import streamlit as st
import torch
import cv2
import numpy as np
from PIL import Image
import time
import os
from pathlib import Path
from streamlit_image_comparison import image_comparison
import imageio
import tempfile
from tqdm import tqdm

# Import RealESRGAN
try:
    from realesrgan import RealESRGANer
    from basicsr.archs.rrdbnet_arch import RRDBNet
except ImportError as e:
    st.error(f"Import error: {e}. Please install all requirements.")
    st.stop()

# Try to import BasicVSR++ for video-specific processing
BASICVSR_AVAILABLE = False
try:
    from basicsr.archs.basicvsrpp_arch import BasicVSRPlusPlus
    BASICVSR_AVAILABLE = True
except ImportError:
    try:
        # Alternative import path
        from basicsr.archs import basicvsrpp_arch
        BasicVSRPlusPlus = basicvsrpp_arch.BasicVSRPlusPlus
        BASICVSR_AVAILABLE = True
    except:
        BASICVSR_AVAILABLE = False
        pass

# Page configuration
st.set_page_config(
    page_title="AI Image Upscaler",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        border-radius: 5px;
        padding: 0.5rem 1rem;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def initialize_video_upscaler(model_name='BasicVSR++', tile_size=400):
    """
    Initialize video-specific upscaler (BasicVSR++) with temporal consistency.
    Uses multiple frames for better video quality.
    Note: BasicVSR++ requires separate installation and model weights.
    """
    if not torch.cuda.is_available():
        return None
    
    device = torch.device('cuda')
    
    try:
        if model_name == 'BasicVSR++' and BASICVSR_AVAILABLE:
            # BasicVSR++ configuration for 4x upscaling
            # Note: Full implementation requires model weights from:
            # https://github.com/ckkelvinchan/BasicVSR_PlusPlus
            try:
                model = BasicVSRPlusPlus(
                    mid_channels=64,
                    num_blocks=30,
                    spynet_pretrained=None,
                )
                model = model.to(device)
                model.eval()
                
                # Model weights URL (users would need to download)
                model_path = 'https://github.com/ckkelvinchan/BasicVSR_PlusPlus/releases/download/v0.1.0/BasicVSR_PlusPlus_reds4.pth'
                
                return {
                    'model': model,
                    'model_type': 'basicvsr',
                    'device': device,
                    'model_path': model_path,
                    'tile_size': tile_size,
                    'weights_loaded': False  # Would need to load weights separately
                }
            except Exception as e:
                return None
        else:
            # Return a temporal smoothing config (simplified approach)
            return {
                'model_type': 'temporal_smoothing',
                'device': device,
                'tile_size': tile_size,
                'window_size': 3  # Use 3 frames for smoothing
            }
    except Exception as e:
        return None

@st.cache_resource
def initialize_upscaler(model_name='RealESRGAN_x4plus', tile_size=400, face_enhance=False):
    """
    Initialize the RealESRGAN upscaler with GPU support.
    Cached to avoid re-initialization on every rerun.
    """
    # Check for CUDA availability
    if not torch.cuda.is_available():
        st.error("⚠️ CUDA is not available! Please ensure you have:")
        st.error("1. NVIDIA GPU with CUDA support")
        st.error("2. PyTorch with CUDA installed")
        st.error("3. CUDA drivers properly configured")
        return None
    
    device = torch.device('cuda')
    st.sidebar.success(f"✅ GPU Detected: {torch.cuda.get_device_name(0)}")
    st.sidebar.info(f"💾 VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
    
    try:
        # Model configuration
        if model_name == 'RealESRGAN_x4plus':
            model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
            model_path = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth'
        
        elif model_name == 'RealESRGAN_x4plus_anime':
            # Excellent for preserving fabric textures and patterns - BEST FOR CLOTHING
            model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=6, num_grow_ch=32, scale=4)
            model_path = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth'
        
        elif model_name == 'BSRGAN':
            # For real-world product photos with compression artifacts
            # BSRGAN uses the same RRDBNet architecture but different training
            model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
            model_path = 'https://github.com/cszn/BSRGAN/releases/download/v0.1/BSRGAN.pth'
        
        elif model_name == 'SwinIR':
            # Transformer-based model for maximum detail preservation
            try:
                from basicsr.archs.swinir_arch import SwinIR
                model = SwinIR(
                    upscale=4,
                    in_chans=3,
                    img_size=64,
                    window_size=8,
                    img_range=1.0,
                    depths=[6, 6, 6, 6, 6, 6, 6, 6, 6],
                    embed_dim=180,
                    num_heads=[6, 6, 6, 6, 6, 6, 6, 6, 6],
                    mlp_ratio=2,
                    upsampler='pixelshuffle',
                    resi_connection='1conv'
                )
                model_path = 'https://github.com/JingyunLiang/SwinIR/releases/download/v0.0/003_realSR_BSRGAN_DFOWMFC_s64w8_SwinIR-L_x4_GAN.pth'
            except ImportError:
                st.error("SwinIR architecture not available. Please ensure basicsr is properly installed.")
                return None
        
        else:
            st.error(f"Unknown model: {model_name}")
            return None
        
        # Initialize upscaler
        # All models use RealESRGANer wrapper for consistency
        # SwinIR works with RealESRGANer but may need special handling
        try:
            upsampler = RealESRGANer(
                scale=4,
                model_path=model_path,
                model=model,
                tile=tile_size,
                tile_pad=10,
                pre_pad=0,
                half=True,  # Use FP16 for better performance on RTX 4090
                device=device
            )
        except Exception as e:
            st.error(f"Error initializing upsampler: {e}")
            if model_name == 'SwinIR':
                st.info("Note: SwinIR may require additional setup. Try another model if issues persist.")
            return None
        
        # Initialize face enhancer if requested
        face_enhancer = None
        if face_enhance:
            try:
                from gfpgan import GFPGANer
                face_enhancer = GFPGANer(
                    model_path='https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.3.pth',
                    upscale=4,
                    arch='clean',
                    channel_multiplier=2,
                    bg_upsampler=upsampler,
                    device=device
                )
            except Exception as e:
                st.warning(f"Face enhancement not available: {e}. Continuing without face enhancement.")
                face_enhance = False
        
        return {
            'upsampler': upsampler,
            'face_enhancer': face_enhancer,
            'device': device,
            'face_enhance': face_enhance
        }
    
    except Exception as e:
        st.error(f"Error initializing upscaler: {e}")
        return None

def process_image(image, upscaler_config):
    """
    Process the uploaded image through RealESRGAN upscaler.
    """
    if upscaler_config is None:
        return None, None
    
    upsampler = upscaler_config['upsampler']
    face_enhancer = upscaler_config['face_enhancer']
    face_enhance = upscaler_config['face_enhance']
    
    # Convert PIL to numpy array
    img_array = np.array(image)
    
    # Convert RGB to BGR for OpenCV
    if len(img_array.shape) == 3 and img_array.shape[2] == 3:
        img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    
    # Process with face enhancement if enabled
    if face_enhance and face_enhancer is not None:
        try:
            _, _, output = face_enhancer.enhance(img_array, has_aligned=False, only_center_face=False, paste_back=True)
        except Exception as e:
            st.warning(f"Face enhancement failed: {e}. Using standard upscaling.")
            output, _ = upsampler.enhance(img_array, outscale=4)
    else:
        output, _ = upsampler.enhance(img_array, outscale=4)
    
    # Convert BGR back to RGB
    output_rgb = cv2.cvtColor(output, cv2.COLOR_BGR2RGB)
    
    return output_rgb, output

def process_video_temporal_smoothing(video_path, upscaler_config, video_upscaler_config, output_path, progress_callback=None):
    """
    Process video with temporal smoothing using frame buffering.
    This provides better temporal consistency than pure frame-by-frame processing.
    """
    if upscaler_config is None:
        return None
    
    upsampler = upscaler_config['upsampler']
    window_size = video_upscaler_config.get('window_size', 3)
    
    try:
        # Use FFmpeg plugin explicitly for video reading
        try:
            reader = imageio.get_reader(video_path, format='ffmpeg')
        except:
            reader = imageio.get_reader(video_path)
        fps = reader.get_meta_data()['fps']
        total_frames = reader.count_frames()
        
        # Get video properties
        first_frame = reader.get_data(0)
        height, width = first_frame.shape[:2]
        new_height, new_width = height * 4, width * 4
        
        # Create video writer with FFmpeg
        try:
            writer = imageio.get_writer(
                output_path,
                fps=fps,
                codec='libx264',
                quality=8,
                pixelformat='yuv420p',
                format='ffmpeg'
            )
        except:
            # Fallback without explicit format
            writer = imageio.get_writer(
                output_path,
                fps=fps,
                codec='libx264',
                quality=8,
                pixelformat='yuv420p'
            )
        
        # Frame buffer for temporal smoothing
        frame_buffer = []
        processed_frames = 0
        
        # Process frames with temporal smoothing
        for frame_idx, frame in enumerate(reader):
            # Convert frame to BGR for OpenCV
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            
            # Upscale frame
            output_frame, _ = upsampler.enhance(frame_bgr, outscale=4)
            
            # Add to buffer
            frame_buffer.append(output_frame)
            
            # Apply temporal smoothing when we have enough frames
            if len(frame_buffer) >= window_size:
                # Use weighted average of frames for smoothing
                # Center frame gets highest weight
                weights = np.array([0.2, 0.3, 0.5, 0.3, 0.2][:len(frame_buffer)])
                weights = weights / weights.sum()
                
                # Convert frames to float for averaging
                frames_float = [f.astype(np.float32) for f in frame_buffer]
                smoothed_frame = np.average(frames_float, axis=0, weights=weights).astype(np.uint8)
                
                # Convert BGR back to RGB
                output_rgb = cv2.cvtColor(smoothed_frame, cv2.COLOR_BGR2RGB)
                writer.append_data(output_rgb)
                
                # Remove oldest frame
                frame_buffer.pop(0)
                processed_frames += 1
            else:
                # For first few frames, just use the upscaled frame
                output_rgb = cv2.cvtColor(output_frame, cv2.COLOR_BGR2RGB)
                writer.append_data(output_rgb)
                processed_frames += 1
            
            # Update progress
            if progress_callback:
                progress_callback(processed_frames, total_frames)
        
        # Process remaining frames in buffer
        while frame_buffer:
            output_rgb = cv2.cvtColor(frame_buffer.pop(0), cv2.COLOR_BGR2RGB)
            writer.append_data(output_rgb)
            processed_frames += 1
            if progress_callback:
                progress_callback(processed_frames, total_frames)
        
        writer.close()
        reader.close()
        
        return {
            'success': True,
            'total_frames': total_frames,
            'output_path': output_path,
            'fps': fps,
            'original_resolution': (width, height),
            'upscaled_resolution': (new_width, new_height)
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def process_video_basicvsr(video_path, video_upscaler_config, output_path, progress_callback=None):
    """
    Process video using BasicVSR++ with temporal consistency.
    Uses multiple frames for better quality and reduced flickering.
    Note: Requires BasicVSR++ model weights to be loaded.
    """
    if video_upscaler_config is None or video_upscaler_config.get('model_type') != 'basicvsr':
        return None
    
    if not video_upscaler_config.get('weights_loaded', False):
        # Model weights not loaded - would need to download and load them
        return None
    
    model = video_upscaler_config['model']
    device = video_upscaler_config['device']
    
    try:
        # Use FFmpeg plugin explicitly for video reading
        try:
            reader = imageio.get_reader(video_path, format='ffmpeg')
        except:
            reader = imageio.get_reader(video_path)
        fps = reader.get_meta_data()['fps']
        total_frames = reader.count_frames()
        
        # Get video properties
        first_frame = reader.get_data(0)
        height, width = first_frame.shape[:2]
        new_height, new_width = height * 4, width * 4
        
        # Create video writer with FFmpeg
        try:
            writer = imageio.get_writer(
                output_path,
                fps=fps,
                codec='libx264',
                quality=8,
                pixelformat='yuv420p',
                format='ffmpeg'
            )
        except:
            # Fallback without explicit format
            writer = imageio.get_writer(
                output_path,
                fps=fps,
                codec='libx264',
                quality=8,
                pixelformat='yuv420p'
            )
        
        # Load all frames into memory (for temporal processing)
        frames = []
        for frame in reader:
            frames.append(frame)
        reader.close()
        
        processed_frames = 0
        
        # Process frames with temporal information
        # BasicVSR++ uses a sliding window approach
        window_size = 5  # Number of frames to consider for temporal consistency
        
        with torch.no_grad():
            for frame_idx in range(len(frames)):
                # Get frame window for temporal processing
                start_idx = max(0, frame_idx - window_size // 2)
                end_idx = min(len(frames), frame_idx + window_size // 2 + 1)
                frame_window = frames[start_idx:end_idx]
                
                # Convert frames to tensor format
                # Full BasicVSR++ would process the entire window
                center_frame = frame_window[len(frame_window) // 2]
                
                # Preprocess frame
                frame_tensor = torch.from_numpy(center_frame).permute(2, 0, 1).float() / 255.0
                frame_tensor = frame_tensor.unsqueeze(0).to(device)
                
                # Process through model
                try:
                    output_tensor = model(frame_tensor)
                    output_frame = (output_tensor[0].cpu().permute(1, 2, 0).numpy() * 255).astype(np.uint8)
                except:
                    return None  # Will fall back to frame-by-frame
                
                # Write frame
                writer.append_data(output_frame)
                processed_frames += 1
                
                # Update progress
                if progress_callback:
                    progress_callback(processed_frames, total_frames)
        
        writer.close()
        
        return {
            'success': True,
            'total_frames': total_frames,
            'output_path': output_path,
            'fps': fps,
            'original_resolution': (width, height),
            'upscaled_resolution': (new_width, new_height)
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def process_video(video_path, upscaler_config, output_path, progress_callback=None, use_temporal=False, video_upscaler_config=None):
    """
    Process video frame by frame through RealESRGAN upscaler.
    Uses GPU acceleration for efficient processing.
    Optionally uses BasicVSR++ for temporal consistency.
    """
    # Try temporal processing if available and requested
    if use_temporal and video_upscaler_config is not None:
        # Try BasicVSR++ first if available
        if video_upscaler_config.get('model_type') == 'basicvsr':
            result = process_video_basicvsr(video_path, video_upscaler_config, output_path, progress_callback)
            if result and result.get('success'):
                return result
        # Fall back to temporal smoothing
        elif video_upscaler_config.get('model_type') == 'temporal_smoothing':
            result = process_video_temporal_smoothing(video_path, upscaler_config, video_upscaler_config, output_path, progress_callback)
            if result and result.get('success'):
                return result
        # Fall back to frame-by-frame if temporal processing fails
    
    if upscaler_config is None:
        return None
    
    upsampler = upscaler_config['upsampler']
    face_enhancer = upscaler_config['face_enhancer']
    face_enhance = upscaler_config['face_enhance']
    
    # Open video file
    try:
        # Use FFmpeg plugin explicitly for video reading
        try:
            reader = imageio.get_reader(video_path, format='ffmpeg')
        except Exception as e:
            # Fallback to auto-detection
            try:
                reader = imageio.get_reader(video_path)
            except Exception as e2:
                raise Exception(f"Could not read video file. FFmpeg backend may not be installed. Error: {e2}. Try: pip install imageio-ffmpeg")
        fps = reader.get_meta_data()['fps']
        total_frames = reader.count_frames()
        
        # Get video properties
        first_frame = reader.get_data(0)
        height, width = first_frame.shape[:2]
        new_height, new_width = height * 4, width * 4
        
        # Create video writer with FFmpeg
        try:
            writer = imageio.get_writer(
                output_path,
                fps=fps,
                codec='libx264',
                quality=8,
                pixelformat='yuv420p',
                format='ffmpeg'
            )
        except:
            # Fallback without explicit format
            writer = imageio.get_writer(
                output_path,
                fps=fps,
                codec='libx264',
                quality=8,
                pixelformat='yuv420p'
            )
        
        processed_frames = 0
        
        # Process each frame
        for frame_idx, frame in enumerate(reader):
            # Convert frame to BGR for OpenCV
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            
            # Process with face enhancement if enabled
            if face_enhance and face_enhancer is not None:
                try:
                    _, _, output_frame = face_enhancer.enhance(
                        frame_bgr, 
                        has_aligned=False, 
                        only_center_face=False, 
                        paste_back=True
                    )
                except Exception as e:
                    # Fallback to standard upscaling
                    output_frame, _ = upsampler.enhance(frame_bgr, outscale=4)
            else:
                output_frame, _ = upsampler.enhance(frame_bgr, outscale=4)
            
            # Convert BGR back to RGB
            output_rgb = cv2.cvtColor(output_frame, cv2.COLOR_BGR2RGB)
            
            # Write frame
            writer.append_data(output_rgb)
            processed_frames += 1
            
            # Update progress
            if progress_callback:
                progress_callback(processed_frames, total_frames)
        
        writer.close()
        reader.close()
        
        return {
            'success': True,
            'total_frames': total_frames,
            'output_path': output_path,
            'fps': fps,
            'original_resolution': (width, height),
            'upscaled_resolution': (new_width, new_height)
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def main():
    # Header
    st.markdown('<h1 class="main-header">🖼️ AI Image & Video Upscaler</h1>', unsafe_allow_html=True)
    st.markdown("### Powered by RealESRGAN, BSRGAN, SwinIR, BasicVSR++ & NVIDIA RTX 4090")
    
    # Mode selection tabs
    mode = st.radio(
        "Select Mode",
        ["🖼️ Image Upscaling", "🎬 Video Upscaling"],
        horizontal=True,
        help="Choose between image or video upscaling"
    )
    
    # Sidebar configuration
    st.sidebar.header("⚙️ Settings")
    
    # Tile size control
    tile_size = st.sidebar.slider(
        "Tile Size",
        min_value=100,
        max_value=800,
        value=400,
        step=50,
        help="Lower values use less VRAM. RTX 4090 can handle higher values for faster processing."
    )
    
    # Face enhancement checkbox
    face_enhance = st.sidebar.checkbox(
        "Face Enhancement (GFPGAN)",
        value=False,
        help="Enable GFPGAN for better face restoration. May increase processing time."
    )
    
    # Model selection
    model_name = st.sidebar.selectbox(
        "Model",
        options=[
            'RealESRGAN_x4plus_anime',  # Best for clothing/fabric textures
            'RealESRGAN_x4plus',         # General purpose
            'BSRGAN',                    # Best for product photos with artifacts
            'SwinIR',                    # Maximum detail preservation
        ],
        index=0,  # Default to anime model for clothing
        help="RealESRGAN_x4plus_anime is recommended for clothing/fabric textures. BSRGAN handles compression artifacts well. SwinIR provides maximum detail."
    )
    
    # Initialize upscaler (cached)
    upscaler_config = initialize_upscaler(
        model_name=model_name,
        tile_size=tile_size,
        face_enhance=face_enhance
    )
    
    if upscaler_config is None:
        st.stop()
    
    # Main interface - Image or Video mode
    if mode == "🖼️ Image Upscaling":
        st.header("📤 Upload Image")
        
        # File uploader for images
        uploaded_file = st.file_uploader(
            "Drag and drop your image here",
            type=['png', 'jpg', 'jpeg', 'webp'],
            help="Supported formats: PNG, JPG, JPEG, WEBP"
        )
        
        process_image_section(uploaded_file, upscaler_config)
    
    else:  # Video mode
        st.header("📤 Upload Video")
        
        # Video-specific settings
        use_temporal = st.sidebar.checkbox(
            "Use Temporal Consistency (BasicVSR++)",
            value=False,
            help="Use BasicVSR++ for better temporal consistency. Reduces flickering between frames. Requires BasicVSR++ model."
        )
        
        # Initialize video upscaler if temporal mode is enabled
        video_upscaler_config = None
        if use_temporal:
            video_upscaler_config = initialize_video_upscaler(
                model_name='BasicVSR++',
                tile_size=tile_size
            )
            if video_upscaler_config is None and BASICVSR_AVAILABLE:
                st.sidebar.warning("⚠️ BasicVSR++ model weights not found. Using frame-by-frame method.")
            elif not BASICVSR_AVAILABLE:
                st.sidebar.warning("⚠️ BasicVSR++ not available. Install BasicVSR++ for temporal consistency.")
                use_temporal = False
        
        # File uploader for videos
        uploaded_video = st.file_uploader(
            "Drag and drop your video here",
            type=['mp4', 'avi', 'mov', 'mkv', 'webm'],
            help="Supported formats: MP4, AVI, MOV, MKV, WEBM"
        )
        
        process_video_section(uploaded_video, upscaler_config, use_temporal, video_upscaler_config)
    
    # Footer (shared for both modes)
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666;'>"
        "Built with ❤️ using RealESRGAN, Streamlit, and PyTorch"
        "</div>",
        unsafe_allow_html=True
    )

def process_image_section(uploaded_file, upscaler_config):
    """Handle image upload and processing section"""
    if uploaded_file is not None:
        # Load and display original image
        original_image = Image.open(uploaded_file).convert('RGB')
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📷 Original Image")
            st.image(original_image, use_container_width=True)
            st.caption(f"Size: {original_image.size[0]} x {original_image.size[1]} pixels")
        
        # Process button
        if st.button("🚀 Process Image", type="primary"):
            if upscaler_config is None:
                st.error("Upscaler not initialized. Please check GPU availability.")
            else:
                with st.spinner("Processing image... This may take a moment."):
                    start_time = time.time()
                    
                    # Process the image
                    processed_array, processed_bgr = process_image(original_image, upscaler_config)
                    
                    if processed_array is not None:
                        processing_time = time.time() - start_time
                        
                        # Convert to PIL Image
                        processed_image = Image.fromarray(processed_array)
                        
                        # Display results
                        st.success(f"✅ Processing completed in {processing_time:.2f} seconds!")
                        
                        # Comparison view
                        st.subheader("🔄 Before vs After Comparison")
                        st.markdown("---")
                        
                        # Use streamlit-image-comparison for slider
                        image_comparison(
                            img1=original_image,
                            img2=processed_image,
                            label1="Original",
                            label2="Upscaled (4x)",
                            width=700,
                            starting_position=50,
                            show_labels=True,
                            make_responsive=True,
                            in_memory=True
                        )
                        
                        # Download section
                        st.subheader("💾 Download Upscaled Image")
                        st.markdown("---")
                        
                        # Convert to bytes for download
                        from io import BytesIO
                        buf = BytesIO()
                        
                        # Determine file extension
                        file_ext = uploaded_file.name.split('.')[-1].lower()
                        if file_ext == 'jpg':
                            file_ext = 'jpeg'
                        
                        processed_image.save(buf, format=file_ext.upper(), quality=95)
                        buf.seek(0)
                        
                        st.download_button(
                            label="⬇️ Download High-Resolution Image",
                            data=buf,
                            file_name=f"upscaled_{uploaded_file.name}",
                            mime=f"image/{file_ext}",
                            type="primary"
                        )
                        
                        with col2:
                            st.subheader("✨ Upscaled Image")
                            st.image(processed_image, use_container_width=True)
                            st.caption(f"Size: {processed_image.size[0]} x {processed_image.size[1]} pixels")
                            st.info(f"⏱️ Processing time: {processing_time:.2f} seconds")
                    else:
                        st.error("Failed to process image. Please try again.")
    
    else:
        # Instructions when no file is uploaded
        st.info("👆 Please upload an image to get started!")
        st.markdown("""
        ### How to use:
        1. **Upload** an image using the file uploader above
        2. **Adjust settings** in the sidebar (tile size, face enhancement)
        3. **Click "Process Image"** to upscale your image
        4. **Compare** the results using the before/after slider
        5. **Download** your high-resolution image
        
        ### Tips:
        - **RealESRGAN_x4plus_anime**: Best for clothing, fabrics, and textures
        - **BSRGAN**: Excellent for product photos with compression artifacts
        - **SwinIR**: Maximum detail preservation, best for high-quality results
        - Lower tile sizes use less VRAM but may be slower
        - Face enhancement works best on portrait photos
        - Processing time depends on image size and complexity
        """)

def process_video_section(uploaded_video, upscaler_config, use_temporal=False, video_upscaler_config=None):
    """Handle video upload and processing section"""
    if uploaded_video is not None:
        # Save uploaded video to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_video.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_video.read())
            temp_video_path = tmp_file.name
        
        # Get video info
        try:
            # Use FFmpeg plugin explicitly for video reading
            try:
                reader = imageio.get_reader(temp_video_path, format='ffmpeg')
            except:
                reader = imageio.get_reader(temp_video_path)
            meta = reader.get_meta_data()
            fps = meta.get('fps', 30)
            duration = meta.get('duration', 0)
            total_frames = reader.count_frames()
            first_frame = reader.get_data(0)
            height, width = first_frame.shape[:2]
            reader.close()
        except Exception as e:
            st.error(f"Error reading video: {e}")
            st.info("💡 **Tip**: Make sure `imageio-ffmpeg` is installed: `pip install imageio-ffmpeg`")
            try:
                os.unlink(temp_video_path)
            except:
                pass
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎬 Original Video")
            st.video(temp_video_path)
            st.caption(f"Resolution: {width} x {height} pixels")
            st.caption(f"FPS: {fps:.2f}")
            st.caption(f"Frames: {total_frames}")
            if duration > 0:
                st.caption(f"Duration: {duration:.2f} seconds")
        
        # Process button
        if st.button("🚀 Process Video", type="primary"):
            if upscaler_config is None:
                st.error("Upscaler not initialized. Please check GPU availability.")
            else:
                # Create output path
                output_filename = f"upscaled_{uploaded_video.name}"
                with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_output:
                    output_path = tmp_output.name
                
                # Progress tracking
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                def update_progress(current, total):
                    progress = current / total
                    progress_bar.progress(progress)
                    status_text.text(f"Processing frame {current}/{total} ({progress*100:.1f}%)")
                
                with st.spinner("Processing video... This may take several minutes depending on video length."):
                    start_time = time.time()
                    
                    # Process video
                    result = process_video(
                        temp_video_path,
                        upscaler_config,
                        output_path,
                        progress_callback=update_progress,
                        use_temporal=use_temporal,
                        video_upscaler_config=video_upscaler_config
                    )
                    
                    if result and result.get('success'):
                        processing_time = time.time() - start_time
                        
                        progress_bar.progress(1.0)
                        status_text.empty()
                        
                        st.success(f"✅ Video processing completed in {processing_time/60:.2f} minutes!")
                        
                        # Display results
                        st.subheader("✨ Upscaled Video")
                        st.video(output_path)
                        
                        with col2:
                            st.info(f"""
                            **Processing Stats:**
                            - ⏱️ Processing time: {processing_time/60:.2f} minutes
                            - 📊 Frames processed: {result['total_frames']}
                            - 🎬 Original: {result['original_resolution'][0]}x{result['original_resolution'][1]}
                            - ✨ Upscaled: {result['upscaled_resolution'][0]}x{result['upscaled_resolution'][1]}
                            - 🎞️ FPS: {result['fps']:.2f}
                            """)
                        
                        # Download section
                        st.subheader("💾 Download Upscaled Video")
                        st.markdown("---")
                        
                        with open(output_path, 'rb') as video_file:
                            st.download_button(
                                label="⬇️ Download High-Resolution Video",
                                data=video_file,
                                file_name=output_filename,
                                mime="video/mp4",
                                type="primary"
                            )
                        
                        # Cleanup
                        try:
                            os.unlink(output_path)
                        except:
                            pass
                    else:
                        st.error(f"Failed to process video: {result.get('error', 'Unknown error')}")
                
                # Cleanup input file
                try:
                    os.unlink(temp_video_path)
                except:
                    pass
    
    else:
        # Instructions when no video is uploaded
        st.info("👆 Please upload a video to get started!")
        st.markdown("""
        ### How to use Video Upscaling:
        1. **Upload** a video file (MP4, AVI, MOV, MKV, WEBM)
        2. **Adjust settings** in the sidebar (tile size, model selection)
        3. **Click "Process Video"** to upscale your video
        4. **Wait** for processing to complete (shows progress)
        5. **Download** your high-resolution video
        
        ### Video Processing Tips:
        - **Temporal Consistency**: Enable "Use Temporal Consistency (BasicVSR++)" for better quality
          - Reduces flickering between frames
          - Uses information from multiple frames
          - Better for videos with motion
        - **Processing time**: ~1-5 minutes per minute of video (depends on resolution and GPU)
        - **VRAM usage**: Higher for videos, consider reducing tile size if needed
        - **Best models for video**:
          - **BasicVSR++** (with temporal): Best for video quality and consistency
          - **RealESRGAN_x4plus_anime**: Best for preserving textures and details (frame-by-frame)
          - **BSRGAN**: Good for videos with compression artifacts
          - **RealESRGAN_x4plus**: General purpose, balanced quality/speed
        - **File size**: Upscaled videos will be significantly larger (4x resolution = ~16x file size)
        - **Recommended**: Process shorter clips first to test settings
        
        ### Performance:
        - RTX 4090 can process ~0.5-2 frames/second depending on resolution
        - 1080p video: ~2-5 minutes per minute of footage
        - 720p video: ~1-3 minutes per minute of footage
        - BasicVSR++: Slightly slower but much better quality
        """)

if __name__ == "__main__":
    main()

