from vlm_guide import HazardDetector
import os
from PIL import Image

def test():
    print("Initializing Detector...")
    detector = HazardDetector()
    
    path = "/data/mitsubishi-3/scratch/image_assests/Hazard.png"
    print(f"Testing on {path}")
    if not os.path.exists(path):
        print("File not found.")
        return

    img = Image.open(path)
    if img.mode != "RGB":
        img = img.convert("RGB")

    alerts = detector.detect_hazards(img)
    print(f"Alerts: {alerts}")
    
    # Also verify what classes were detected (debug)
    # Note: detector.detect_hazards returns strings. 
    # If we want raw results, we'd need to modify class. 
    # But strings are enough proof.

if __name__ == "__main__":
    test()
