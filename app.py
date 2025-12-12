import io
import threading
import time
import base64
from flask import Flask, render_template, Response, request, jsonify
from vlm_guide import GobotSimulator, VLMWrapper, TTSWrapper, BlindGuide, HazardDetector
from depth_model import DepthEstimator

app = Flask(__name__)

# --- Global State & Initialization ---
# Initialize the components once
sim = GobotSimulator()
# Using a smaller model or the same as in script if possible, or just default.
# The original script used "qwen3-vl" (or similiar, check vlm_guide.py).
# We'll use the one from the file or let it default.
vlm = VLMWrapper() 
tts = TTSWrapper(output_file="static/output.mp3") 

detector = HazardDetector() # Initialize YOLO detector
depth_estimator = DepthEstimator() # Initialize Depth model

guide = BlindGuide(sim, vlm, tts)

# Store the latest LLM response globally to show in UI if needed separately
latest_response = ""
chat_history = [] # List of {"sender": "user"|"guide", "text": "..."}
abort_flag = threading.Event()


def get_camera_frame_bytes():
    """Helper to get bytes from the simulator's PIL image."""
    img = sim.get_camera_frame()
    # If img is None or failed, we might handle it, but simulator returns a fallback image.
    b = io.BytesIO()
    
    # Ensure image is in RGB mode for JPEG
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
        
    img.save(b, format='JPEG')
    return b.getvalue()

def generate_video_stream():
    """Generator for MJPEG stream."""
    while True:
        frame_bytes = get_camera_frame_bytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.1) # 10 FPS

def generate_depth_stream():
    """Generator for MJPEG depth stream (Simulator)."""
    while True:
        img = sim.get_camera_frame()
        # Ensure RGB
        if img.mode != "RGB":
            img = img.convert("RGB")
            
        depth_img = depth_estimator.detect_depth(img)
        
        b = io.BytesIO()
        depth_img.save(b, format='JPEG')
        frame_bytes = b.getvalue()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.5) # Lower FPS for depth

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_video_stream(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/depth_feed')
def depth_feed():
    return Response(generate_depth_stream(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/calculate_depth', methods=['POST'])
def calculate_depth():
    """Accepts base64 image, returns base64 depth map."""
    data = request.json
    image_data = data.get('image')
    if not image_data:
        return jsonify({"error": "No image"}), 400
        
    try:
        if "base64," in image_data:
            image_data = image_data.split("base64,")[1]
            
        image_bytes = base64.b64decode(image_data)
        pil_image = Image.open(io.BytesIO(image_bytes))
        
        depth_img = depth_estimator.detect_depth(pil_image)
        
        # Return as base64
        buff = io.BytesIO()
        depth_img.save(buff, format="JPEG")
        depth_b64 = base64.b64encode(buff.getvalue()).decode("utf-8")
        
        return jsonify({"depth_image": f"data:image/jpeg;base64,{depth_b64}"})
        
    except Exception as e:
        print(f"Error calculating depth: {e}")
        return jsonify({"error": str(e)}), 500

from PIL import Image

@app.route('/ask', methods=['POST'])
def ask():
    global latest_response
    data = request.json
    user_query = data.get('query', '')
    image_data = data.get('image')
    
    if not user_query:
        return jsonify({"error": "No query provided"}), 400

    # Log user message
    chat_history.append({"sender": "user", "text": user_query})

    # Call the guide
    try:
        pil_image = None
        if image_data:
            try:
                # Remove header if present "data:image/png;base64,"
                if "base64," in image_data:
                    image_data = image_data.split("base64,")[1]
                
                image_bytes = base64.b64decode(image_data)
                pil_image = Image.open(io.BytesIO(image_bytes))
                if pil_image.mode != "RGB":
                    pil_image = pil_image.convert("RGB")
            except Exception as img_err:
                print(f"Error decoding image: {img_err}")
        
        # Reset abort flag before processing
        abort_flag.clear()

        def check_abort():
            return abort_flag.is_set()
                
        response_text = guide.handle_query(user_query, image=pil_image, check_abort=check_abort)
        
        if response_text == "[ABORTED]":
            return jsonify({"response": "[Generation Stopped]", "aborted": True})
            
        latest_response = response_text
        chat_history.append({"sender": "guide", "text": response_text})
        return jsonify({"response": response_text, "audio_url": "/static/output.mp3?t=" + str(time.time())})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/stop', methods=['POST'])
def stop_generation():
    """Stops the current generation/navigation process."""
    print("[SERVER] Stop requested.")
    abort_flag.set()
    return jsonify({"status": "stopped"})

@app.route('/reset_chat', methods=['POST'])
def reset_chat():
    """Resets the conversation and navigation state."""
    global chat_history, latest_response
    print("[SERVER] Resetting chat.")
    chat_history = []
    latest_response = ""
    
    # Reset guide state
    guide.last_macro = ""
    guide.last_micro = ""
    guide.current_path = None
    guide.current_destination_name = None
    
    # Stop any ongoing generation
    abort_flag.set()
    
    return jsonify({"status": "reset"})

@app.route('/undo_chat', methods=['POST'])
def undo_chat():
    """Removes the last interaction (User + Guide)."""
    global chat_history
    print("[SERVER] Undoing last interaction.")
    
    # We typically remove pairs, but let's just pop until we remove a user message or run out
    # Actually simpler: just remove last user message and last guide message if they exist.
    
    # Remove trailing guide messages (could be multiples if errors/status updates)
    while chat_history and chat_history[-1]['sender'] == 'guide':
        chat_history.pop()
        
    # Remove the last user message
    if chat_history and chat_history[-1]['sender'] == 'user':
        chat_history.pop()
        
    return jsonify({"status": "undone", "history": chat_history})


@app.route('/state')
def get_state():
    """Returns the current state of the world (map, location, etc)."""
    map_data = sim.get_map()
    user_loc = sim.get_user_location()
    orientation = sim.get_state()["orientation"]
    
    print(f"[DEBUG] State Request: Macro='{guide.last_macro}' Micro='{guide.last_micro}'")
    
    # Convert map keys to strings for JSON serialization
    safe_map_data = {
        "nodes": {str(k): v for k, v in map_data["nodes"].items()},
        "edges": map_data["edges"]
    }
    
    return jsonify({
        "map": safe_map_data,
        "user_location": user_loc,
        "orientation": orientation,
        "latest_response": latest_response,
        "chat_history": chat_history,
        "nav_macro": guide.last_macro,
        "nav_micro": guide.last_micro
    })

def check_hazards_and_notify():
    """Checks for hazards and updates chat history with options."""
    try:
        img = sim.get_camera_frame()
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        alerts = detector.detect_hazards(img)
        if alerts:
            for alert in alerts:
                if "wet floor" in alert or "yellow sign" in alert:
                    # Construct options
                    options = ["ignore and continue", "call for help"]
                    
                    # Only offer reroute if we are navigating (have a destination)
                    if guide.current_destination_name:
                        options.append("reroute")
                    
                    # Format the question
                    if len(options) == 3:
                        question = f"Do you want to {options[0]}, {options[1]}, or {options[2]}?"
                    elif len(options) == 2:
                        question = f"Do you want to {options[0]} or {options[1]}?"
                    else:
                        question = "Do you want to ignore and continue?" # Fallback
                        
                    alert += f" {question}"
                    
                chat_history.append({"sender": "guide", "text": alert})
    except Exception as e:
        print(f"Hazard detection failed: {e}")

@app.route('/next_image', methods=['POST'])
def next_image():
    """Advances the simulator to the next image state."""
    sim.next_image()
    check_hazards_and_notify()
    # Return the new state immediately so UI refreshes
    return get_state()

@app.route('/prev_image', methods=['POST'])
def prev_image():
    """Moves the simulator to the previous image state."""
    sim.prev_image()
    check_hazards_and_notify()
    # Return the new state immediately so UI refreshes
    return get_state()


if __name__ == '__main__':
    # Threaded=True is important for the video stream + requests to work simultaneously
    app.run(host='0.0.0.0', port=5001, debug=True, threaded=True, ssl_context='adhoc')
