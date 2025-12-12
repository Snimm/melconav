from ultralytics import YOLO
from PIL import Image

def test():
    model = YOLO("yolov8s-world.pt")
    path = "/data/mitsubishi-3/scratch/image_assests/Hazard.png"
    img = Image.open(path).convert("RGB")
    
    # Try different vocabularies
    vocabs = [
        ["wet floor sign"],
        ["yellow sign"],
        ["sign"],
        ["floor sign"],
        ["caution sign"],
        ["wet floor sign", "person", "door"]
    ]
    
    for vocab in vocabs:
        print(f"\nScanning with vocab: {vocab}")
        model.set_classes(vocab)
        # Low conf to see anything, force CPU
        results = model(img, conf=0.05, verbose=False, device='cpu') 
        for r in results:
            if len(r.boxes) == 0:
                print("  No detections.")
            for box in r.boxes:
                cls_id = int(box.cls[0])
                name = model.names[cls_id]
                conf = float(box.conf[0])
                print(f"  Detected: {name} (conf={conf:.2f})")

if __name__ == "__main__":
    test()
