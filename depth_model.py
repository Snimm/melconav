
import torch
import cv2
import numpy as np
from PIL import Image

class DepthEstimator:
    def __init__(self):
        print("Loading MiDaS Small for depth estimation...")
        self.device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
        
        try:
            # Load MiDaS Small model
            self.model = torch.hub.load("intel-isl/MiDaS", "MiDaS_small")
            self.model.to(self.device)
            self.model.eval()

            # Load transform
            midas_transforms = torch.hub.load("intel-isl/MiDaS", "transforms")
            self.transform = midas_transforms.small_transform
            print("Depth model loaded successfully.")
            self.has_model = True
        except Exception as e:
            print(f"Error loading depth model: {e}")
            self.has_model = False

    def detect_depth(self, pil_image, raw=False):
        """
        Takes a PIL Image, returns a colorized depth map (PIL Image).
        """
        if not self.has_model:
            return pil_image # Return original if no model
            
        try:
            img = np.array(pil_image)
            
            # Simple check if image is grayscale, convert to RGB
            if len(img.shape) == 2:
                img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
            elif img.shape[2] == 4:
                img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
                
            input_batch = self.transform(img).to(self.device)

            with torch.no_grad():
                prediction = self.model(input_batch)

                # Resize to original resolution
                prediction = torch.nn.functional.interpolate(
                    prediction.unsqueeze(1),
                    size=img.shape[:2],
                    mode="bicubic",
                    align_corners=False,
                ).squeeze()

            depth_map = prediction.cpu().numpy()

            # Normalize to 0-255
            depth_min = depth_map.min()
            depth_max = depth_map.max()
            depth_norm = (depth_map - depth_min) / (depth_max - depth_min + 1e-8)
            
            if raw:
                # Return normalized float map (0.0 far - 1.0 close)
                return depth_norm

            depth_uint8 = (depth_norm * 255).astype(np.uint8)

            # Apply colormap
            depth_colormap = cv2.applyColorMap(depth_uint8, cv2.COLORMAP_MAGMA)
            
            # Convert back to PIL (Opencv is BGR)
            return Image.fromarray(cv2.cvtColor(depth_colormap, cv2.COLOR_BGR2RGB))
            
        except Exception as e:
            print(f"Error in depth estimation: {e}")
            return pil_image
