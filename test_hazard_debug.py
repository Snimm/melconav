from vlm_guide import HazardDetector
import os
from PIL import Image

def test():
    print("Initializing Detector...")
    detector = HazardDetector(model_path="yolov8s-world.pt")
    path = "/data/mitsubishi-3/scratch/image_assests/Hazard.png"
    img = Image.open(path).convert("RGB")
    
    # Direct model access
    # Need to set classes manually here too if we want to test THAT specific part,
    # but HazardDetector __init__ does it. 
    # Let's trust __init__ logic but we need to see RAW results.
    
    results = detector.model(img)
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            # For YOLO World, names dict might be updated.
            name = detector.model.names[cls]
            conf = float(box.conf[0])
            print(f"Detected: {name} ({conf:.2f})")

if __name__ == "__main__":
    test()
