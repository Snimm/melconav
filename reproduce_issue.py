
import os
import io
from PIL import Image
from vlm_guide import GobotSimulator, BlindGuide, VLMWrapper, TTSWrapper

# Mock helpers
class MockVLM(VLMWrapper):
    def __init__(self):
        pass # No need to init ollama
    def generate_response(self, image, prompt, context_text):
        return "MOCKED VLM RESPONSE"
    def parse_intent(self, query, nodes):
        return {"intent": "chat"}

class MockTTS(TTSWrapper):
    def __init__(self):
        pass
    def speak(self, text):
        print(f"[TTS] Speaking: {text}")

# Instantiate
print("Instantiating Simulator...")
sim = GobotSimulator()

# Find the specific image index
target_name = "06_steps_6_location_BreakroomA_facing_BreakroomA.png"
target_idx = -1
for i, state in enumerate(sim.sim_states):
    if os.path.basename(state["path"]) == target_name:
        target_idx = i
        break

if target_idx == -1:
    print(f"ERROR: Could not find image {target_name} in simulator states.")
    exit(1)

print(f"Found target image at index {target_idx}. Switching...")
sim.current_state_idx = target_idx
sim.update_current_state()

# Guide
vlm = MockVLM()
tts = MockTTS()
guide = BlindGuide(sim, vlm, tts)

print("\n--- TEST: Query Sensitivity ---")
queries = [
    "go",
    "Go",
    "GO"
]

for q in queries:
    print(f"\nQuery: '{q}'")
    guide.handle_query(q)

