import cv2
from PIL import Image
import numpy as np
from vlm_guide import HazardDetector

def test_hazard_detection():
    print("Initializing HazardDetector...")
    detector = HazardDetector()
    
    # Create a dummy image (random noise)
    # Ideally we'd use a real image, but we just want to verify code paths don't crash
    # and that it *tries* to run detection.
    print("Creating dummy image...")
    dummy_img_array = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    dummy_image = Image.fromarray(dummy_img_array)
    
    print("Running detection logic...")
    hazards = detector.detect_hazards(dummy_image)
    print(f"Hazards detected: {hazards}")
    
    # To test positive case without a real object close by is hard without mocking key components.
    # But we can check if depth estimator is loaded.
    if detector.depth_estimator and detector.depth_estimator.has_model:
        print("Depth Estimator is loaded and active.")
    else:
        print("Depth Estimator NOT loaded.")

if __name__ == "__main__":
    test_hazard_detection()
