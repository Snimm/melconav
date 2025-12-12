from vlm_guide import VLMWrapper
from PIL import Image

def describe():
    vlm = VLMWrapper()
    path = "/data/mitsubishi-3/scratch/image_assests/Hazard.png"
    img = Image.open(path)
    
    resp = vlm.generate_response(img, "Describe this image in detail. What is in it?", "No context.")
    print(f"VLM Description: {resp}")

if __name__ == "__main__":
    describe()
