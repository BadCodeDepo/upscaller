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

# Import RealESRGAN
try:
    from realesrgan import RealESRGANer
    from basicsr.archs.rrdbnet_arch import RRDBNet
except ImportError as e:
    st.error(f"Import error: {e}. Please install all requirements.")
    st.stop()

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

def main():
    # Header
    st.markdown('<h1 class="main-header">🖼️ AI Image Upscaler</h1>', unsafe_allow_html=True)
    st.markdown("### Powered by RealESRGAN, BSRGAN, SwinIR & NVIDIA RTX 4090")
    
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
    
    # Main interface
    st.header("📤 Upload Image")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Drag and drop your image here",
        type=['png', 'jpg', 'jpeg', 'webp'],
        help="Supported formats: PNG, JPG, JPEG, WEBP"
    )
    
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
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666;'>"
        "Built with ❤️ using RealESRGAN, Streamlit, and PyTorch"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()

