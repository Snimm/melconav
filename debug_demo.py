
import os
import demo_config

filename = "06_steps_6_location_BreakroomA_facing_BreakroomA.png"

print(f"Checking for key: '{filename}'")

if filename in demo_config.DEMO_SCENARIOS:
    print("Key FOUND in DEMO_SCENARIOS.")
    scenario = demo_config.DEMO_SCENARIOS[filename]
    print(f"Keys in scenario: {list(scenario.keys())}")
    
    query = "describe"
    found = False
    for k in scenario:
        if k in query:
            print(f"Match found for query keyword: {k}")
            found = True
            break
    if not found:
        print("No match for query 'describe'")
else:
    print("Key NOT FOUND in DEMO_SCENARIOS.")
    # Print close matches?
    print("Available keys:")
    for k in demo_config.DEMO_SCENARIOS:
        if "06_steps_6" in k:
            print(f"  '{k}'")
