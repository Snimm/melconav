from vlm_guide import BlindGuide, GobotSimulator, VLMWrapper, TTSWrapper

def test():
    print("Initializing Guide...")
    sim = GobotSimulator()
    vlm = VLMWrapper() # Mock or real, real is fine
    tts = TTSWrapper()
    guide = BlindGuide(sim, vlm, tts)
    
    # 1. Test Help
    print("\n--- Test Help ---")
    resp = guide.handle_query("I need to call for help")
    print(f"Response: {resp}")
    
    # 2. Test Reroute
    print("\n--- Test Reroute ---")
    # Manually set state to simulate active navigation
    guide.current_path = [(0,0), (0,1), (0,2)]
    guide.current_destination_name = "Breakroom"
    # Ensure sim is at (0,0)
    sim.current_location = (0,0)
    
    resp = guide.handle_query("Please reroute")
    print(f"Response: {resp}")

    # Verify path changed (or at least tried)
    print(f"New Path: {guide.current_path}")

if __name__ == "__main__":
    test()
