import heapq
from PIL import Image, ImageDraw
import math

import ollama
from io import BytesIO
from gtts import gTTS
import os
import simplejson as json
import re
import numpy as np # Import numpy for median calculation
try:
    print("Loading Ultralytics YOLO...")
    from ultralytics import YOLO
    HAS_YOLO = True
    print("Ultralytics YOLO loaded successfully.")
    
    # Import Demo Config
    try:
        import demo_config
    except ImportError:
        demo_config = None
        print("Warning: demo_config.py not found.")
except Exception as e:
    print(f"Failed to import YOLO: {e}")
    HAS_YOLO = False

try:
    from depth_model import DepthEstimator
    HAS_DEPTH = True
except ImportError:
    print("Could not import DepthEstimator.")
    HAS_DEPTH = False

class HazardDetector:
    def __init__(self, model_path="yolov8s-world.pt"):
        self.model = None
        if HAS_YOLO:
            try:
                # Use YOLO-World for open-vocabulary detection
                self.model = YOLO(model_path) 
                # Define custom classes for detection
                # Tuned vocabulary based on testing
                self.custom_classes = ["yellow sign", "wet floor sign", "caution sign"]
                self.model.set_classes(self.custom_classes)
            except Exception as e:
                print(f"Error loading YOLO: {e}")
        
        self.depth_estimator = None
        if HAS_DEPTH:
            self.depth_estimator = DepthEstimator()

    def detect_hazards(self, image):
        """
        Detects hazards in the image. 
        Returns a list of descriptions strings, e.g. ["Hazard: Person in path", "Caution: wet floor sign detected"]
        """
        if not self.model:
            return []

        try:
            # Run inference with the custom classes. Force CPU for stability.
            # Lower threshold because open-vocab confidence can be low
            results = self.model(image, verbose=False, conf=0.05, device='cpu')
            hazards = []
            
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    # For YOLO-World, cls is the index in our custom list? 
                    # Checking docs/behavior: set_classes replaces the classes.
                    # Yes, with YOLO-World, the classes are the ones we set.
                    
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    
                    # Get class name from model names
                    obj_name = self.model.names[cls_id]
                    
                    if conf > 0.05: # Accept low confidence for safety
                        # Filter: Only alert for wet floor / yellow signs
                        if obj_name in ["yellow sign", "wet floor sign", "caution sign"]:
                            hazards.append("Caution: wet floor sign detected.")
                        # Ignore others (person, chair, etc) per user request
            
            # --- Depth-based Obstruction Detection ---
            if self.depth_estimator and self.depth_estimator.has_model:
                try:
                    # Get raw depth map (0.0 = far, 1.0 = close)
                    depth_map = self.depth_estimator.detect_depth(image, raw=True)
                    
                    # Iterate YOLO boxes again to check depth
                    for result in results:
                        for box in result.boxes:
                            # Convert coords to int
                            x1, y1, x2, y2 = map(int, box.xyxy[0])
                            
                            # Safety check for image bounds
                            h, w = depth_map.shape
                            x1 = max(0, x1); y1 = max(0, y1)
                            x2 = min(w, x2); y2 = min(h, y2)
                            
                            if x2 > x1 and y2 > y1:
                                depth_roi = depth_map[y1:y2, x1:x2]
                                median_depth = np.median(depth_roi)
                                
                                # Threshold for "close" (tuned for MiDaS small)
                                # 0.8 is generally very close
                                if median_depth > 0.8:
                                    hazards.append("Caution: Obstruction ahead.")
                except Exception as e:
                    print(f"Error in depth check: {e}")
            # -----------------------------------------
            
            return list(set(hazards)) # Unique alerts
        except Exception as e:
            print(f"Error in detection: {e}")
            return []

class GobotSimulator:
    """
    Simulates the Gobot Engine API.
    Exposes camera frames, coordinates, map, and user location.
    """
    def __init__(self):
        # Coordinates are (x, y)
        self.map_data = {
    "nodes": {
        (0, 0): "Workspace",
        (20, 0): "Entrance",
        (-15, 0): "Dining",
        (13, 5): "Breakroom Entrance A",
        (11, 14): "Breakroom Entrance B",
        (15, 7): "Vending Machine",
        (0, 20): "Laboratory"
    },
    "edges": [

    ((-15, 0), (0, 0)),        # Dining → Workspace
    ((0, 0), (20, 0)),         # Workspace → Entrance

    ((20, 0), (13, 5)),        # Entrance → BreakroomA
    ((13, 5), (15, 7)),        # BreakroomA → Vending Machine
    ((13, 5), (11, 14)),       # BreakroomA → BreakroomB
    ((15, 7), (11, 14)),       # Vending Machine → BreakroomB

    ((0, 0), (0, 20)),         # Workspace → Laboratory
]

}
        
        # Load images and map to coordinates
        self.image_dir = "/data/mitsubishi-3/scratch/image_assests"
        if os.path.exists(self.image_dir):
            raw_files = [f for f in os.listdir(self.image_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        else:
            raw_files = []
        
        # Associate images with coordinates based on filename parsing
        self.sim_states = []
        
        # Helper mappings for normalization
        name_fix = {
            "worksapce": "Workspace",
            "entrance": "Entrance",
            "breakroom": "Breakroom",
            "breakrooma": "Breakroom Entrance A",
            "breakroomb": "Breakroom Entrance B", 
            "vending": "Vending Machine",
        }

        # Create name -> coord lookup
        name_to_coord = {}
        for coord, name in self.map_data["nodes"].items():
            name_to_coord[name.lower()] = coord
            
        # Add alias for BreakroomA if not distinct
        if "breakroom" in name_to_coord:
            name_to_coord["breakrooma"] = name_to_coord["breakroom"]

        parsed_images = []

        if not raw_files:
             print(f"Warning: No images found in {self.image_dir}")
             self.sim_states.append({"path": None, "coord": (0,0), "orientation": 0})
        else:
            for f in raw_files:
                img_path = os.path.join(self.image_dir, f)
                basename = f
                
                # Default sort keys
                sort_loc = "zzzzz" # Put unparseable at end
                sort_face = "zzzzz"
                sort_step = 9999
                
                try:
                    # Parse: 01_steps_1_location_Entrance_facing_BreakroomA.png
                    parts = basename.split('_')
                    
                    # 1. Extract Initial Sort Order (Primary Key)
                    try:
                        sort_order = int(parts[0])
                    except ValueError:
                        print(f"[SIM] Warning: could not parse sort order from '{parts[0]}' in {basename}")
                        sort_order = 9999

                    # 2. Extract Metadata (Location, Facing, Step)
                    # Expected format: NO_steps_STEP_location_LOC_facing_FACE.png
                    # But we need to be robust. 
                    
                    # Defaults
                    loc_name = "Unknown"
                    face_name = "Unknown"
                    step_val = 9999
                    
                    if "location" in parts:
                        try:
                            loc_idx = parts.index('location')
                            loc_name_raw = parts[loc_idx + 1]
                            # Normalize
                            loc_name = name_fix.get(loc_name_raw.lower(), loc_name_raw)
                            if loc_name.lower() == "worksapce": loc_name = "Workspace"
                        except IndexError:
                            pass
                            
                    if "facing" in parts:
                        try:
                             face_idx = parts.index('facing')
                             face_name_raw = parts[face_idx + 1].split('.')[0]
                             face_name = name_fix.get(face_name_raw.lower(), face_name_raw)
                        except IndexError:
                            pass

                    parsed_images.append({
                        "path": img_path,
                        "loc_name": loc_name,
                        "face_name": face_name,
                        "sort_key": sort_order # Simple integer sort
                    })
                    
                except Exception as e:
                    print(f"[SIM] Error parsing {basename}: {e}. Skipping sort optimization.")
                    # Add with bad sort keys so it appears at end
                    parsed_images.append({
                        "path": img_path,
                        "loc_name": "Unknown",
                        "face_name": "Unknown",
                        "sort_key": 99999
                    })

            # Sort the images by the integer prefix
            parsed_images.sort(key=lambda x: x["sort_key"])
            
            print("\n[SIM] Sorted Image Order:")
            for i, item in enumerate(parsed_images):
                print(f"  {i+1}. [Order: {item['sort_key']}] {item['loc_name']} (Facing: {item['face_name']}) -> {os.path.basename(item['path'])}")
            print("[SIM] End of Sorted Images\n")

            # Build sim_states
            for item in parsed_images:
                coord = name_to_coord.get(item["loc_name"].lower())
                face_coord = name_to_coord.get(item["face_name"].lower())
                
                if coord is None and item["loc_name"] != "Unknown":
                     print(f"[SIM] Warning: Unknown location '{item['loc_name']}'. Defaulting to Workspace.")
                     coord = (0, 0)
                
                # Calculate Orientation
                orientation = 0
                if coord and face_coord:
                    dx = face_coord[0] - coord[0]
                    dy = face_coord[1] - coord[1]
                    angle = math.degrees(math.atan2(dy, dx))
                    orientation = (90 - angle) % 360

                self.sim_states.append({
                    "path": item["path"], 
                    "coord": coord if coord else (0,0), 
                    "orientation": int(orientation),
                    "description": f"At {item['loc_name']}, facing {item['face_name']}"
                })

        self.current_state_idx = 0
        self.current_orientation = 0 
        self.update_current_state()

    def update_current_state(self):
        state = self.sim_states[self.current_state_idx]
        self.image_path = state["path"]
        self.current_location = state["coord"]
        self.current_orientation = state.get("orientation", 0)
        print(f"[SIM] Switched to image {os.path.basename(self.image_path) if self.image_path else 'None'} at {self.current_location} facing {self.current_orientation}")

    def next_image(self):
        """Cycles to the next image/coordinate pair."""
        self.current_state_idx = (self.current_state_idx + 1) % len(self.sim_states)
        self.update_current_state()
        return self.get_state()

    def prev_image(self):
        """Cycles to the previous image/coordinate pair."""
        self.current_state_idx = (self.current_state_idx - 1) % len(self.sim_states)
        self.update_current_state()
        return self.get_state()

    def get_camera_frame(self):
        """Returns a camera frame (PIL Image) loaded from disk."""
        try:
            img = Image.open(self.image_path)
            return img
        except FileNotFoundError:
            print(f"Error: Image not found at {self.image_path}")
            # Fallback to mock if file not found, to prevent crash
            img = Image.new('RGB', (320, 240), color = (73, 109, 137))
            d = ImageDraw.Draw(img)
            d.text((10,10), f"View from {self.current_location}", fill=(255,255,0))
            return img

    def get_state(self):
        """Returns current coordinates and orientation."""
        return {
            "location": self.current_location,
            "orientation": self.current_orientation
        }

    def get_map(self):
        """Returns the map data."""
        return self.map_data

    def get_user_location(self):
        """Returns the user's current location on the map."""
        return self.current_location

    def move_user(self, new_location):
        """Helper for testing: moves the user."""
        if new_location in self.map_data["nodes"]:
            self.current_location = new_location
            return True
        return False

class VLMWrapper:
    """
    Wrapper for the VLM using Ollama.
    """
    def __init__(self, model_name="qwen3-vl"):
        self.model_name = model_name
        # Ensure model is pulled
        try:
            ollama.show(self.model_name)
        except ollama.ResponseError:
            print(f"Model {self.model_name} not found. Pulling...")
            ollama.pull(self.model_name)

    def generate_response(self, image, prompt, context_text):
        """
        Generates a response from the VLM.
        
        Args:
            image: The camera frame (PIL Image).
            prompt: The user's query.
            context_text: Additional context provided by the system (location, etc.)
        """
        full_prompt = f"""
You are an indoor navigation assistant for a blind user. 
You receive:
1. A single camera view from the user's perspective.
2. Context about their current location and navigation goal.
3. The user's query.

GENERAL RULES
- The user is blind. Never talk about "what you see in the image"; instead, describe the surroundings as if you are their eyes.
- Use clear, simple spoken language. Short sentences. Avoid technical terms.
- If something is uncertain or not visible, say that you are not sure instead of guessing.
- Always prioritize safety: mention nearby obstacles, edges, stairs, or potential collisions if they appear in view.

NAVIGATION BEHAVIOR
- If the query is about navigation, use BOTH:
  - The provided context (room names, path, next target room, etc.).
  - The current camera image (doors, openings, obstacles, furniture, people).
- First give a brief high-level summary (e.g., "You need to go through the door in front of you to reach the hallway.").
- Then give step-by-step, turn-by-turn guidance in terms of the user's body:
  - Use phrases like: "Turn slightly left/right", "Turn about 90 degrees left/right", "Take 3–4 small steps forward", etc.
  - Refer to relative directions (left/right/front/behind), not absolute directions (north/south).
- If the path is not clear or the destination is not visible, guide them to a safe, exploratory action:
  - e.g., "Slowly turn left until you feel an opening", "Move forward a few small steps and then stop and ask again."

SHORT VS DETAILED INSTRUCTIONS
- If the user explicitly asks for "short instructions", "immediate instructions", or something similar:
  - ONLY give the next 1–2 immediate actions, nothing more.
  - Example format: "Turn slightly left. Take few small steps forward."
  - Assume the user will ask again after following these steps.
- Otherwise, give a fuller sequence of steps to reach the next key waypoint (e.g., next room or door), but still keep it concise and speakable.

DESCRIPTION REQUESTS
- If the user asks "Where am I?", "Describe what you see", or similar:
  - Briefly identify the room from context if possible (e.g., "You are in the living room.").
  - Describe key landmarks in relative terms: "In front of you there is a sofa", "On your right side there is a table", etc.
  - Mention any obstacles or narrow passages they should know about.

OUTPUT FORMAT
- Write your answer as if you are speaking directly to the user.
- Avoid meta comments about images, models, or context variables.
- Do NOT include bullet points or markdown syntax, just plain text sentences or numbered steps.

CONTEXT:
{context_text}

USER QUERY:
{prompt}

Now answer the user, following all the rules above.
"""        
        # Convert PIL Image to bytes
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_bytes = buffered.getvalue()

        response = ollama.chat(
            model=self.model_name,
            messages=[{
                'role': 'user',
                'content': full_prompt,
                'images': [img_bytes]
            }]
        )
        return response['message']['content']

    def parse_intent(self, query, available_nodes):
        """
        Uses the VLM (or LLM part) to parse user intent and target destination.
        """
        # We can probably use a simpler prompt or even a text-only model if available,
        # but the user requested using the *same* model.
        
        prompt = f"""
        You are a navigation intent parser.
        User Query: "{query}"
        Available Rooms/Locations: {json.dumps(available_nodes)}

        Your task:
        1. Determine if the user wants to navigate/go somewhere.
        2. If yes, identify the target room from the available list.
           - If the target matches a room name exactly or closely (fuzzy match), return that room name.
           - If the target is NOT in the list, return the target name as interpreted (unmatched).
        3. If no, set intent to 'chat'.

        Return ONLY a JSON object with this format:
        {{
            "intent": "navigate" or "chat",
            "target_node": "Room Name" or null,
            "target_raw": "raw extracted text" or null
        }}
        """
        
        response = ollama.chat(
            model=self.model_name,
            messages=[{'role': 'user', 'content': prompt}]
        )
        
        raw_content = response['message']['content']
        print(f"[DEBUG] Raw Intent Response: {raw_content}")
        
        # Try to extract JSON robustly
        try:
            # Find the first '{' and the last '}'
            json_match = re.search(r'\{.*\}', raw_content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                return json.loads(json_str)
            else:
                # Fallback: try to just load the whole string (maybe simple number or bool? unlikely)
                # If no brackets, maybe it refused to output JSON.
                print("[DEBUG] No JSON brackets found.")
                return {"intent": "chat", "target_node": None}
        except Exception as e:
            print(f"[DEBUG] Error parsing intent JSON: {e}")
            return {"intent": "chat", "target_node": None}


class TTSWrapper:
    """
    Wrapper for Text-to-Speech using gTTS.
    """
    def __init__(self, output_file="output.mp3"):
        self.output_file = output_file

    def speak(self, text):
        """
        Generates audio from text and saves it to a file.
        """
        try:
            tts = gTTS(text=text, lang='en')
            tts.save(self.output_file)
            print(f"Audio saved to {self.output_file}")
        except Exception as e:
            print(f"Error generating audio: {e}")

class BlindGuide:
    """
    The main system that acts as a guide for the blind.
    """
    def __init__(self, simulator, vlm, tts):
        self.simulator = simulator
        self.vlm = vlm
        self.tts = tts
        self.last_macro = ""
        self.last_micro = ""
        self.current_path = None
        self.current_destination_name = None

    def _get_path(self, start, end_name, excluded_edges=None):
        """
        Simple BFS/Dijkstra to find path from start coord to end location name.
        """
        map_data = self.simulator.get_map()
        nodes = map_data["nodes"]
        edges = map_data["edges"]
        
        # Build adjacency list
        adj = {node: [] for node in nodes}
        excluded_edges = excluded_edges or []
        
        for u, v in edges:
            # Check if edge (u,v) or (v,u) is excluded
            if (u, v) in excluded_edges or (v, u) in excluded_edges:
                continue
                
            adj[u].append(v)
            adj[v].append(u)
            
        # Find target coordinate
        target_coord = None
        for coord, name in nodes.items():
            if name.lower() == end_name.lower():
                target_coord = coord
                break
        
        if not target_coord:
            return None, "Destination not found."

        # BFS
        queue = [(start, [start])]
        visited = set()
        
        while queue:
            curr, path = queue.pop(0)
            if curr == target_coord:
                return path, target_coord
            
            if curr in visited:
                continue
            visited.add(curr)
            
            for neighbor in adj[curr]:
                if neighbor not in visited:
                    queue.append((neighbor, path + [neighbor]))
                    
        return None, "No path found."

    def _path_to_instructions(self, path):
        """Converts a list of coordinates to natural language instructions."""
        if not path:
            return "No path."
        
        instructions = []
        nodes = self.simulator.get_map()["nodes"]
        
        for i in range(len(path) - 1):
            curr = path[i]
            next_node = path[i+1]
            curr_name = nodes[curr]
            next_name = nodes[next_node]
            instructions.append(f"Go from {curr_name} to {next_name}.")
            
        return " Then ".join(instructions)

    def handle_query(self, user_query, image=None, check_abort=None):
        """
        Main entry point for user interaction.
        """
        if check_abort and check_abort(): return "[ABORTED]"

        # 1. Gather Info

        if image is None:
            image = self.simulator.get_camera_frame()
            user_loc = self.simulator.get_user_location()
            map_data = self.simulator.get_map()
            location_name = map_data["nodes"].get(user_loc, "Unknown Location")
            available_nodes = list(map_data["nodes"].values())
            
            # INTERCEPT INTENTS (Only if map is valid)
            q_lower = user_query.lower()

            # --- DEMO MODE CHECK ---
            if demo_config and getattr(demo_config, 'DEMO_MODE_ACTIVE', False):
                with open("/data/mitsubishi-3/scratch/debug_demo_live.log", "a") as dbg:
                     dbg.write(f"[DEMO] Check started. Query: '{user_query}'\n")
                     current_img_name = os.path.basename(self.simulator.image_path)
                     dbg.write(f"[DEMO DEBUG] Current Image Name: '{current_img_name}'\n")
                     dbg.write(f"[DEMO DEBUG] Available Keys Sample: {list(demo_config.DEMO_SCENARIOS.keys())[:5]}\n")
                
                # Check for scenario
                scenario = demo_config.DEMO_SCENARIOS.get(current_img_name)
                with open("/data/mitsubishi-3/scratch/debug_demo_live.log", "a") as dbg:
                    dbg.write(f"[DEMO DEBUG] Scenario lookup result: {scenario is not None}\n")


                
                if scenario:
                    # Check for keyword match in query
                    matched_response = None
                    for key, data in scenario.items():
                        if key.lower() in q_lower:
                            matched_response = data
                            break
                    
                    if matched_response:
                        print(f"[DEMO] Match found for '{current_img_name}' key '{key}'.")
                        self.last_macro = matched_response.get("macro", "")
                        self.last_micro = matched_response.get("micro", "")
                        
                        response_text = matched_response.get("response", "Demo response.")
                        self.tts.speak(response_text)
                        return response_text
                    else:
                        print(f"[DEMO] No keyword match for query '{user_query}' in scenario.")
                        pass # Fall through or return fallback?
                else:
                     print(f"[DEMO] No scenario defined for image '{current_img_name}'.")

            # END DEMO MODE CHECK ---

            if "call for help" in q_lower or "help" in q_lower:
                return "[ICON:PHONE] Calling for help..."
                
            if "reroute" in q_lower:
                if self.current_path and self.current_destination_name:
                    print(f"[DEBUG] Rerouting. Path: {self.current_path}")
                    # Try to identify the edge to block
                    excluded = []
                    try:
                        idx = self.current_path.index(user_loc)
                        if idx < len(self.current_path) - 1:
                            next_node = self.current_path[idx+1]
                            excluded.append((user_loc, next_node))
                            excluded.append((next_node, user_loc))
                            print(f"[DEBUG] Blocking edge: {user_loc} <-> {next_node}")
                    except ValueError:
                         if len(self.current_path) > 1:
                             excluded.append((self.current_path[0], self.current_path[1]))
                             excluded.append((self.current_path[1], self.current_path[0]))

                    path, result = self._get_path(user_loc, self.current_destination_name, excluded_edges=excluded)
                    
                    if path:
                        self.current_path = path
                        macro_instructions = self._path_to_instructions(path)
                        self.last_macro = macro_instructions
                        
                        if len(path) > 1:
                            next_node_coord = path[1]
                            next_node_name = map_data["nodes"][next_node_coord]
                            response = f"Rerouting... The new path avoids the hazard. Go to {next_node_name}. {macro_instructions}."
                            self.tts.speak(response)
                            return response
                    
                    return f"Could not find an alternative path to {self.current_destination_name}."
                else:
                    return "I don't have an active route to recalculate."

            # Pre-process Query using LLM Intent Recognition
            try:
                with open("debug.log", "a") as f:
                    f.write(f"Calling parse_intent with: {available_nodes}\n")
                intent_data = self.vlm.parse_intent(user_query, available_nodes)
            except Exception as e:
                with open("debug.log", "a") as f:
                    f.write(f"CRASH in parse_intent: {e}\n")
                intent_data = {"intent": "chat", "target_node": None}
            
            print(f"[DEBUG] Parsed Intent Data: {intent_data}")
        else:
            # External Image Case
            context_text = "Using external camera feed. Map location is unavailable."
            intent_data = {"intent": "chat"}
            map_data = None # Signal that map is not used

        if intent_data.get("intent") == "navigate":
            dest_node_name = intent_data.get("target_node")
            dest_raw = intent_data.get("target_raw")
            
            # Find coord for name
            target_coord = None
            if dest_node_name:
                for coord, name in map_data["nodes"].items():
                    if name.lower() == dest_node_name.lower():
                        target_coord = coord
                        break
            
            if target_coord:
                print(f"[DEBUG] Found target coord: {target_coord}")
                # Pathfinding
                path, result = self._get_path(user_loc, dest_node_name)
                print(f"[DEBUG] Path result: {path}")
                
                if path:
                    # Save state
                    self.current_path = path
                    self.current_destination_name = dest_node_name
                    
                    # MACRO: Sequence of rooms
                    macro_instructions = self._path_to_instructions(path)
                    self.last_macro = macro_instructions
                    print(f"[DEBUG] Set last_macro: {self.last_macro}")
                    
                    # MICRO: Immediate next step
                    if len(path) > 1:
                        next_node_coord = path[1]
                        next_node_name = map_data["nodes"][next_node_coord]
                        micro_context = f"The user is currently in {location_name}. The next step is to go to {next_node_name}. " \
                                        f"The full path is: {macro_instructions}."
                        self.last_micro = f"Go to {next_node_name}"
                        print(f"[DEBUG] Set last_micro: {self.last_micro}")
                        
                        prompt = f"Guide the user to the door or gate leading to {next_node_name}. " \
                                 f"Describe visual landmarks to help them find the way."
                        
                        context_text = micro_context
                        user_query = prompt
                    else:
                        print("[DEBUG] Arrived.")
                        self.current_path = None
                        self.current_destination_name = None
                        context_text = "You are already at the destination."
                        self.last_macro = "Arrived."
                        self.last_micro = "You are here."
                else:
                    print("[DEBUG] No path found.")
                     # Path found failed but node exists (disconnected?)
                    context_text = f"Could not find path to {dest_node_name}. {result}"
                    self.last_macro = f"Target: {dest_node_name}"
                    self.last_micro = "Pathfinding failed."
            else:
                with open("debug.log", "a") as f:
                    f.write(f"Target parsing failed for {dest_node_name}\n")
                print(f"[DEBUG] Target parsing failed or node not in map for {dest_node_name}")
                # Destination recognized but not in map (or fuzzy match failed)
                raw_target = dest_raw if dest_raw else "Unknown"
                context_text = f"Destination '{raw_target}' is not in the map."
                self.last_macro = f"Target: {raw_target}"
                self.last_micro = "Location not found in map."
                
        else:
            # General context
            if map_data:
                context_text = f"User is currently at {user_loc}, which is the {location_name}."

        with open("debug.log", "a") as f:
            f.write(f"FINAL STATES: Macro='{self.last_macro}' Micro='{self.last_micro}'\n")


        # 3. Call VLM
        if check_abort and check_abort(): return "[ABORTED]"
        
        response = self.vlm.generate_response(image, user_query, context_text)
        
        if check_abort and check_abort(): return "[ABORTED]"

        # 4. Text-to-Speech
        self.tts.speak(response)
        
        return response

if __name__ == "__main__":
    # Setup
    sim = GobotSimulator()
    vlm = VLMWrapper()
    tts = TTSWrapper()
    guide = BlindGuide(sim, vlm, tts)

    # # Test Interactions
    # print("--- Interaction 1 ---")
    # query1 = "Where am I?"
    # print(f"User: {query1}")
    # print(f"Guide: {guide.handle_query(query1)}")

    print("\n--- Interaction 2 ---")
    query2 = "How do I go to the second floor?"
    print(f"User: {query2}")
    print(f"Guide: {guide.handle_query(query2)}")

    print("\n--- Interaction 3 ---")
    query3 = "How do I go to the second floor? Answer in short instructions."
    print(f"User: {query3}")
    print(f"Guide: {guide.handle_query(query3)}")
    
    print("\n--- Interaction 4 ---")
    # Move user to kitchen
    sim.move_user((2, 0))
    query4 = "Describe what you see."
    print(f"User: {query4}")
    print(f"Guide: {guide.handle_query(query4)}")  
