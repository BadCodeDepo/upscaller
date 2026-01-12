"""
Compatibility patch for torchvision.transforms.functional_tensor
This module was removed in newer versions of torchvision, but basicsr still needs it.
"""
import torchvision.transforms.functional as F
import torch

# Create a mock functional_tensor module with the needed functions
class FunctionalTensor:
    """Compatibility layer for functional_tensor"""
    
    @staticmethod
    def rgb_to_grayscale(img, num_output_channels=1):
        """Convert RGB image to grayscale"""
        if isinstance(img, torch.Tensor):
            # If it's already a tensor, use the functional version
            return F.rgb_to_grayscale(img, num_output_channels=num_output_channels)
        else:
            # Convert PIL to tensor, process, convert back
            from PIL import Image
            if isinstance(img, Image.Image):
                import torchvision.transforms as transforms
                to_tensor = transforms.ToTensor()
                to_pil = transforms.ToPILImage()
                tensor = to_tensor(img)
                gray_tensor = F.rgb_to_grayscale(tensor, num_output_channels=num_output_channels)
                return to_pil(gray_tensor)
            return img

# Monkey-patch torchvision.transforms to include functional_tensor
import torchvision.transforms as transforms_module
transforms_module.functional_tensor = FunctionalTensor()

# Also patch it directly in case basicsr imports it differently
import sys
from types import ModuleType

functional_tensor_module = ModuleType('torchvision.transforms.functional_tensor')
functional_tensor_module.rgb_to_grayscale = FunctionalTensor.rgb_to_grayscale
sys.modules['torchvision.transforms.functional_tensor'] = functional_tensor_module

