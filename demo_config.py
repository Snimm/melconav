# DEMO MODE CONFIGURATION
# Set to True to enable hardcoded responses and bypass VLM.
DEMO_MODE_ACTIVE = True

# Define your scenarios here.
# Structure:
# "IMAGE_FILENAME": {
#     "KEYWORD_OR_PHRASE": {
#         "response": "The spoken response to the user.",
#         "macro": "Text for the top 'Macro' navigation box.",
#         "micro": "Text for the bottom 'Micro' navigation box."
#     }
# }
#
# Logic:
# 1. The system checks if the current image filename matches a key.
# 2. It checks if any of the "KEYWORD_OR_PHRASE" strings are present in the user's query (case-insensitive).
# 3. If a match is found, it returns the defined response.
# 4. If multiple keywords match, the first one defined here is used.

DEMO_SCENARIOS = {
    "01_steps_1_location_Entrance_facing_BreakroomA.png": {
        "describe": {
            "response": (
              "You are at the Entrance area facing Breakroom A. Sunlight enters from the tall windows "
                "on your left, and the breakroom doorway is slightly ahead to your right. The open lounge "
                "space with couches and tables is visible across the floor."
                ),
            "macro": "Entrance Area",
            "micro": "Facing Breakroom A"
        },
        "go": {
            "response": "Walk straight ahead toward the doorway labeled Breakroom A.",
            "macro": "Navigate to Breakroom A and then to Vending Machine",
            "micro": "Walk Forward"
        }
    },

    "02_steps_2_location_Entrance_facing_BreakroomA.png": {
        "describe": {
            "response": (
                "You are still near the Entrance area, facing toward Breakroom A. The tall glass windows "
                "on your left continue along the length of the lounge, filling the space with natural light. "
                "The breakroom doorway remains ahead to your right, while the raised seating platforms and "
                "stairs are visible farther into the open workspace."
            ),
            "macro": "Entrance Area",
            "micro": "Facing Breakroom A"
        },

        "go": {
            "response": (
                "Turn slightly to the right—about a 2 o’clock direction—and walk forward 4 to 5 steps "
                "to approach the Breakroom A doorway."
            ),
            "macro": "Navigate to Breakroom A and then to Vending Machine",
            "micro": "Turn 2 o’clock → Walk 5 steps"
        }
    },


    "03_steps_3_location_Entrance_facing_BreakroomA.png": {
        "describe": {
            "response": (
                "You are now very close to the Breakroom A entrance. The doorway is directly to your right, "
                "and part of the breakroom interior is visible. Ahead on your left, the area opens toward the "
                "Dining section and the stairs. Sunlight from the tall windows casts long shadows across the floor."
            ),
            "macro": "Entrance Area",
            "micro": "Near Breakroom A Doorway"
        },

        "go": {
            "response": (
                "Shift slightly to the right and walk forward about 2 steps to reach the Breakroom A doorway."
            ),
            "macro": "Navigate to Breakroom A and then to Vending Machine",
            "micro": "Slight right → Walk 2 steps"
        }
    },


    "04_steps_4_location_Entrance_facing_BreakroomA.png": {
        "describe": {
            "response": (
                "You are standing right beside the Breakroom A entrance. The doorway is immediately to your right, "
                "with the counter and breakroom interior clearly visible. Ahead and slightly left, the space opens "
                "toward the Dining area and the staircase. Sunlight from the tall windows continues to illuminate "
                "the floor, creating long bright patterns."
            ),
            "macro": "Entrance Area",
            "micro": "At Breakroom A Entrance"
        },

        "go": {
            "response": (
                "Turn slightly to the right and walk forward about 1 to 2 steps to enter Breakroom A."
            ),
            "macro": "Enter Breakroom A and then to Vending Machine",
            "micro": "Slight right → Walk 1–2 steps"
        }
    },

    "06_steps_6_location_BreakroomA_facing_BreakroomA.png": {
        "describe": {
            "response": (
                "You are directly in front of the Breakroom A entrance, aligned almost perfectly with the doorway. "
                "The interior is clearly visible — the countertop runs along the left wall, and a yellow wet-floor "
                "caution sign stands just inside the entrance. Farther inside, you can see a small cabinet and a TV "
                "mounted on the wall. The bright sunlight from outside continues to illuminate the doorway area."
            ),
            "macro": "Entrance Area",
            "micro": "Centered at Breakroom A Doorway"
        },

        "go": {
            "response": (
                "There is a hazard (wet floor sign) directly in front of you. Do you want to: "
                "1) Carefully step around the wet area, "
                "2) Call a helper for assistance, or "
                "3) Reroute to another location?"
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 4–5 steps"
        },

        "reroute": {
            "response": (
                "You can choose an alternate route to avoid the wet floor. Possible reroutes include exiting back toward "
                "the main hall and approaching Breakroom B from a wider, safer path without hazards."
            ),
            "macro": "Alternative Path Selection",
            "micro": "Backtrack 2–3 steps and turn toward main hall"
        }
    },

    "09_steps_1_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are standing just in front of Breakroom A, looking toward the inside of the Breakroom. The "
                "countertop is to your right, and the yellow wet-floor sign is partially visible near your feet. "
                "Ahead of you, the room opens back into the main area, with the Dining section and workspace seating "
                "visible in the distance. Breakroom B is farther ahead along the same direction, past the open floor area."
            ),
            "macro": "Breakroom A",
            "micro": "Facing Toward Breakroom B"
        },


    },


    "10_steps_2_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are standing near the threshold of Breakroom A, partly inside and partly facing out toward "
                "the main workspace. The countertop is still to your right, while the open area with desks, "
                "the lounge steps, and the Dining section extends ahead of you. The stairs leading to the upper "
                "level are also clearly visible. Sunlight from the tall windows brightens the entire open floor."
            ),
            "macro": "Breakroom A",
            "micro": "Facing Toward Hallway"
        },

        "go": {
            "response": (
                "Walk straight ahead about 3 steps to fully exit Breakroom A and move into the open workspace area."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 3 steps"
        }
    },

    "11_steps_3_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You have just stepped out of Breakroom A and are now facing the main open workspace. The tall "
                "windows line the entire left side, lighting the area with natural sunlight. The lounge seating, "
                "small steps, and the workstation desks are directly ahead. Farther in the distance, the Dining "
                "section is clearly visible, along with the central staircase leading to the upper level."
            ),
            "macro": "Breakroom A Exit",
            "micro": "Facing Open Workspace Toward Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead for about 4 steps to move further into the open workspace area."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 4 steps"
        }
    },

    "12_steps_4_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are now a few steps away from Breakroom A, standing in the open workspace area. The long row "
                "of tall windows spans the entire left side, lighting the desks and seating area. In front of you, "
                "the pathway continues toward the Dining section, which is visible in the distance. To your right, "
                "the staircase rises to the upper level, with its steps casting clear shadows across the floor."
            ),
            "macro": "Open Workspace",
            "micro": "Facing Toward Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead for about 3 steps to move further toward the Dining area and the direction of Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 3 steps"
        }
    },

    "13_steps_5_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are further into the open workspace, walking away from Breakroom A. The tall windows on the left "
                "brightly illuminate the row of desks and chairs. Directly ahead, the pathway continues toward the Dining "
                "area, which is clearly visible in the distance. On your right, the staircase to the upper level runs upward, "
                "and nearby signage for the Laboratory can be seen on the wall. The floor remains open and spacious with clear visibility."
            ),
            "macro": "Open Workspace",
            "micro": "Moving Toward Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead about 3 steps to continue toward the Dining area and the direction of Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 3 steps"
        }
    },

    "14_steps_6_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are now deeper into the open workspace, moving steadily toward the Dining area. The long row "
                "of tall windows remains on your left, illuminating the desks and chairs along the wall. Directly "
                "ahead, the path leads straight toward the Dining section, which is clearly visible in the distance. "
                "On your right, the Laboratory entrance and nearby doors line the wall, and the staircase to the "
                "upper level rises beside them. The entire area is bright and open with clear visibility."
            ),
            "macro": "Open Workspace",
            "micro": "Approaching Dining / Toward Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead for about 3 steps and turn right to continue toward the Laboratory and the direction of Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 3 steps"
        }
    },

    "15_steps_7_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are now positioned closer to the Laboratory area on your right. The Laboratory entrance is "
                "clearly visible, with its wide doorway and a light-colored floor leading inside. In front of you, "
                "the main pathway continues toward the Dining section and the far end of the workspace. The staircase "
                "to the upper level remains to your left, and sunlight from the tall side windows casts long shadows "
                "across the floor."
            ),
            "macro": "Open Workspace",
            "micro": "Moving Toward Breakroom B / Near Laboratory"
        },

        "go": {
            "response": (
                "Walk straight ahead about 3 steps in the direction of Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 3 steps"
        }
    },

    "16_steps_8_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are now standing directly beside the Laboratory entrance on your right. The large LABORATORY "
                "sign is clearly visible above the wide doorway, and the interior hallway can be seen further inside. "
                "To your left, the open workspace extends back toward the staircase and the seating areas. Sunlight from "
                "the windows on the far side of the room casts long shadows across the floor, creating a bright, open view "
                "ahead toward the Dining section."
            ),
            "macro": "Open Workspace",
            "micro": "Beside Laboratory, Facing Toward Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead for about 2 steps to continue towards the direction of Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "17_steps_9_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are standing slightly ahead of the Laboratory entrance, with the large LABORATORY sign directly "
                "in front of you. To your right, the entrance to the Breakroom is visible, including the seating area "
                "and the vending machine. Sunlight from nearby windows brightens the floor, casting clear shadows. "
                "The open workspace extends behind you, while the hallway ahead continues toward the Dining section."
            ),
            "macro": "Open Workspace",
            "micro": "Between Laboratory and Breakroom, Facing Toward Breakroom B"
        },

        "go": {
            "response": (
                "Turn slightly right and Walk straight ahead for about 2 steps to continue moving toward  Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "18_steps_10_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are now positioned directly between the Laboratory entrance on your left and the entrance to "
                "Breakroom B on your right. The Laboratory doorway is wide and well-lit, while Breakroom B reveals "
                "a seating area and a vending machine inside. Sunlight streaming through nearby windows casts bright "
                "shadows along the floor, and the space ahead continues toward the Dining area."
            ),
            "macro": "Open Workspace",
            "micro": "Between Laboratory and Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead about 2 steps to move further along the path toward Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "19_steps_11_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are standing directly between the Laboratory entrance on your left and the Breakroom B entrance "
                "on your right. The Laboratory doorway is wide and clearly visible, while Breakroom B shows an open "
                "seating area and the vending machine inside. The bright sunlight from the windows ahead casts long "
                "shadows across the floor. The path forward continues straight toward the Dining area."
            ),
            "macro": "Open Workspace",
            "micro": "Between Laboratory and Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead for about 2 steps to continue along the path toward Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "20_steps_12_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are standing closer to Breakroom B, with its entrance clearly visible on your right. Inside, "
                "you can see the seating area and the vending machine. The Laboratory entrance is now slightly behind "
                "you to the left. Sunlight from the large windows continues to brighten the hallway and cast defined "
                "shadows on the floor. The space ahead remains open and leads further toward the Dining area."
            ),
            "macro": "Open Workspace",
            "micro": "Near Breakroom B Entrance"
        },

        "go": {
            "response": (
                "Turn to your 2'O clock and walk straight ahead about 2 steps to reach the entrance of Breakroom B."
            ),
            "macro": "Move Toward Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "21_steps_13_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are now standing directly in front of the Breakroom B entrance. The doorway is centered in "
                "your view, and inside you can see the pink seating area, a table, and the vending machine. The "
                "staircase to the upper level rises on your right, and sunlight from the windows creates bright "
                "reflections across the white walls. The path behind you leads back toward the Laboratory and "
                "Breakroom A."
            ),
            "macro": "Open Workspace",
            "micro": "At Breakroom B Entrance"
        },

        "go": {
            "response": (
                "Walk straight ahead about 2 steps to enter Breakroom B."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "22_steps_14_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are standing directly in front of the Breakroom B entrance. The doorway fills most of your view, "
                "leading into a cozy space with a pink sofa, a table, and the vending machine visible toward the back wall. "
                "Sunlight from outside casts strong reflections on the white walls around you, creating a bright entryway "
                "into the room."
            ),
            "macro": "Breakroom B Entrance",
            "micro": "Facing Inside Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead about 2 steps to enter Breakroom B."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "23_steps_15_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are standing directly at the entrance of Breakroom B. The doorway is centered in your view, "
                "leading into a cozy room with a pink sofa, a table, and the vending machine visible along the back wall. "
                "Sunlight from the hallway creates bright reflections on the walls around the entrance, making the room "
                "clearly visible from where you are standing."
            ),
            "macro": "Breakroom B Entrance",
            "micro": "Facing Inside Breakroom B"
        },

        "go": {
            "response": (
                "Walk straight ahead about 1 to 2 steps to enter Breakroom B."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 1–2 steps"
        }
    },

    "24_steps_16_location_BreakroomA_facing_BreakroomB.png": {
        "describe": {
            "response": (
                "You are just inside the doorway of Breakroom B. The pink sofa is directly ahead, with a small table "
                "slightly behind it. The vending machine stands along the left wall, and a refrigerator and counter area "
                "are visible toward the back right. Soft sunlight enters from the hallway behind you, brightening the room’s "
                "floor and walls."
            ),
            "macro": "Breakroom B Interior",
            "micro": "Entry Area"
        },

        "go": {
            "response": (
                "Walk straight ahead 2 steps to reach the pink sofa."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "25_steps_1_location_BreakroomB_facing_Vending.png": {
        "describe": {
            "response": (
                "You are inside Breakroom B, facing the vending machine along the left wall. A pink sofa sits directly "
                "in front of you, with a small round table and chairs positioned slightly behind it. Further to the right, "
                "you can see the refrigerator, a microwave countertop area, and a small rug on the floor. Sunlight enters "
                "from the right side, casting bright patterns across the room."
            ),
            "macro": "Breakroom B Interior",
            "micro": "Facing Vending Machine"
        },

        "go": {
            "response": (
                "Walk straight ahead 3 steps to reach the pink sofa."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 3 steps"
        }
    },

    "26_steps_2_location_BreakroomB_facing_Vending.png": {
        "describe": {
            "response": (
                "You are in Breakroom B facing toward the vending machine area. The pink sofa is positioned directly "
                "in front of you, with the vending machine on the wall just behind it. A round table with two chairs "
                "sits slightly to the right, lit by sunlight streaming across the floor. Further to the right, you can "
                "see the refrigerator, microwave counter, and a round pink rug on the floor."
            ),
            "macro": "Breakroom B Interior",
            "micro": "Facing Vending Machine"
        },

        "go": {
            "response": (
                "Walk straight ahead 2 steps to move closer to the pink sofa."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 steps"
        }
    },

    "27_steps_3_location_BreakroomB_facing_Vending.png": {
        "describe": {
            "response": (
                "You are still in Breakroom B, looking toward the vending machine wall. The pink sofa sits directly in "
                "front of you, and the vending machine stands just behind it. The round table with a lamp is slightly to "
                "the right, and sunlight creates bright streaks across the floor. Toward the far right, the refrigerator, "
                "countertop appliances, and pink floor rug remain visible in the kitchen corner."
            ),
            "macro": "Breakroom B Interior",
            "micro": "Facing Vending Machine"
        },

        "go": {
            "response": (
                "Walk straight ahead 2 step to position yourself right beside the sofa."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 step"
        }
    },

    "28_steps_4_location_BreakroomB_facing_Vending.png": {
        "describe": {
            "response": (
                "You are very close to the vending machine in Breakroom B. The pink sofa is directly beside you on the left, "
                "and the vending machine stands just above it with its display clearly visible. Ahead, the small round table "
                "with a lamp sits near the center of the room. To the right, the refrigerator, countertop appliances, and "
                "pink rug remain clearly in view with sunlight extending across the floor."
            ),
            "macro": "Breakroom B Interior",
            "micro": "Near Vending Machine"
        },

        "go": {
            "response": (
                "Walk straight ahead 2 step and turn slightly left ."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk Forward 2 step"
        }
    },

    "29_steps_5_location_BreakroomB_facing_Vending.png": {
        "describe": {
            "response": (
                "You are right next to the vending machine in Breakroom B. The pink sofa is immediately to your left, "
                "with its armrest very close in view. In front of you, the vending machine’s display and stock indicator "
                "are clearly visible. A small round table with a glowing lamp sits slightly ahead and to the right, casting "
                "light across the floor and toward the far wall."
            ),
            "macro": "Breakroom B Interior",
            "micro": "Right Beside Vending Machine"
        },

        "go": {
            "response": (
                " walk 1 step towards the vending machine ."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Turn slight left, walk 1 step"
        }
    },
    
    "31_steps_7_location_BreakroomB_facing_Vending.png": {
        "describe": {
            "response": (
                "You are standing very close to the vending machine in Breakroom B. The entire front panel of the machine "
                "fills most of your view — the glowing drink icon, the green button, and the 'In Stock: 3' label are all "
                "clearly visible. The pink sofa is directly to your left, and the table edge is just to your right."
            ),
            "macro": "Breakroom B Interior",
            "micro": "Directly in front of Vending Machine"
        },

        "go": {
            "response": (
                "Take one small step forward to reach the vending machine."
            ),
            "macro": "Enter Breakroom B and then to Vending Machine",
            "micro": "Walk 1 step forward"
        }
    },

    
  "32_steps_1_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You are standing in Breakroom B facing the exit that leads toward the laboratory area. "
            "The kitchen counter stretches across the right side, while the refrigerator and cabinets are on the left. "
            "At the center of your view, a yellow 'Caution: Wet Floor' sign blocks the narrow path out. "
            "Sunlight from the far window brightens the wet area, making the hazard clearly visible."
        ),
        "macro": "Breakroom B Interior",
        "micro": "Facing exit pathway toward Laboratory"
        },
        "go": {
        "response": (
            "Walk 1 step forward straight"
        ),
        "macro": "Move Towards Breakroom B and  then to Laboratory",
        "micro": "Walk 5 steps forward"
        }
    },

  "33_steps_2_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You moved closer to the exit and can now clearly see the yellow wet-floor sign directly in your path. "
            "The counter on the right and the cabinets on the left narrow the space further, making it unsafe to proceed "
            "without caution. The doorway toward the laboratory is visible beyond the hazard."
        ),
        "macro": "Breakroom B Hazard Detection",
        "micro": "Wet-floor sign blocking the path"
        },
        "go": {
        "response": (
            "Walk 1 step forward straight"
        ),
        "macro": "Move Towards Breakroom B and  then to Laboratory",
        "micro": "Suggest safe alternatives"
        }
    },

    "34_steps_3_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You moved closer to the exit and can now clearly see the yellow wet-floor sign directly in your path. "
            "The counter on the right and the cabinets on the left narrow the space further, making it unsafe to proceed "
            "without caution. The doorway toward the laboratory is visible beyond the hazard."
        ),
        "macro": "Breakroom B Hazard Detection",
        "micro": "Wet-floor sign blocking the path"
        },
        "go": {
        "response": (
            "Turn to your 2'O clock an walk 1 step forward to avoid the wet floor sign."
        ),
        "macro": "Move Towards Breakroom B and  then to Laboratory",
        "micro": "Suggest safe alternatives"
        }
    },

    
  "35_steps_4_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You are still inside Breakroom B, standing slightly to the right side of the room. "
            "The yellow wet-floor sign is ahead near the center exit, partially blocking the route toward the laboratory. "
            "On your right, another doorway opens into the main workspace area, where chairs and stairs are visible. "
            "A counter stretches across the left wall, and a TV screen is visible on the right. "
            "You now have two potential exits in view: the direct path with the wet floor sign, or the side doorway leading back toward Breakroom A and the main hall."
        ),
        "macro": "Breakroom B Interior",
        "micro": "Viewing both exits — wet floor ahead, side doorway open"
        },

        "go": {
        "response": (
            "Angle slightly right and walk 2 steps toward the side doorway that leads toward Breakroom B."
        ),
        "macro": "Move Towards Breakroom B and  then to Laboratory",
        "micro": "Turn right ~30° and walk 4 steps"
        }
    },

    "36_steps_5_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You have moved closer to the side doorway leading out of Breakroom B. However, a black chair is now clearly "
            "blocking the exit, positioned right in the middle of the doorway. The main hall is visible beyond it — the "
            "brightly lit open area with staircases and workstations can be seen through the obstruction. To your left is "
            "the kitchen counter, and to your right is the TV stand. This route toward Breakroom A is not currently passable "
            "without moving the chair."
        ),
        "macro": "Breakroom B Interior",
        "micro": "Exit doorway obstructed by chair"
        },

        "go": {
        "response": (
            "The doorway ahead is blocked by a chair. You cannot proceed forward. You now have two options: "
            "1) Carefully navigate around or move the chair if possible, or "
            "2) Call a helper for assistance."
        ),
        "macro": "Move Towards Breakroom B and  then to Laboratory",
        "micro": "Obstacle detected; cannot walk forward"
        },

        "reroute": {
            "response": (
                "You can choose an alternate route to avoid the static chair. Possible reroutes include exiting back toward "
                "the middle of room and approaching Breakroom A "
            ),
            "macro": "Alternative Path Selection",
            "micro": "Backtrack 2–3 steps and turn toward main hall" 
        }
    },

    "37_steps_6_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You are now slightly closer to the doorway leading out of Breakroom B. The black chair is still positioned "
            "directly in the center of the doorway, completely obstructing your forward path. Through the doorway you can "
            "see the bright open hall with long shadows and the staircase area. The sink counter remains to your left, and "
            "the television remains on your right. The exit remains blocked and cannot be accessed without dealing with the "
            "chair first."
        ),
        "macro": "Breakroom B Interior",
        "micro": "Doorway fully blocked by chair"
        },

        "go": {
        "response": (
            "Turn to your 10'O clock and walk 1 step to avoid the chair blocking the exit."
        ),
        "macro": "Move Towards Breakroom A and  then to Laboratory",
        "micro": "Obstacle present; cannot move ahead"
        }
    },

  "38_steps_7_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You are now slightly closer to the doorway leading out of Breakroom B. The black chair is still positioned "
            "directly in the center of the doorway, completely obstructing your forward path. Through the doorway you can "
            "see the bright open hall with long shadows and the staircase area. The sink counter remains to your left, and "
            "the television remains on your right. The exit remains blocked and cannot be accessed without dealing with the "
            "chair first."
        ),
        "macro": "Breakroom B Interior",
        "micro": "Doorway fully blocked by chair"
        },

        "go": {
        "response": (
            "Turn to your 10'O clock and walk 1 step to avoid the chair blocking the exit."
        ),
        "macro": "Move Towards Breakroom A and  then to Laboratory",
        "micro": "Obstacle present; cannot move ahead"
        }
    },

    "39_steps_8_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You are now slightly closer to the doorway leading out of Breakroom B. The black chair is still positioned "
            "directly in the center of the doorway, completely obstructing your forward path. Through the doorway you can "
            "see the bright open hall with long shadows and the staircase area. The sink counter remains to your left, and "
            "the television remains on your right. The exit remains blocked and cannot be accessed without dealing with the "
            "chair first."
        ),
        "macro": "Breakroom B Interior",
        "micro": "Doorway fully blocked by chair"
        },

        "go": {
        "response": (
            "Turn to your 10'O clock and walk 1 step to avoid the chair blocking the exit."
        ),
        "macro": "Move Towards Breakroom A and  then to Laboratory",
        "micro": "Obstacle present; cannot move ahead"
        },
    },

    
  "40_steps_9_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You have moved away from the blocked Breakroom B doorway and are now approaching the alternate route toward "
            "Breakroom A. Directly ahead in the doorway, a bright yellow 'Caution: Wet Floor' sign stands in the center of "
            "the passage. Sunlight highlights the wet area behind it, making the hazard very clear. To your right is the "
            "sink counter, and to your left is the long kitchen island. The wet floor sign indicates the path ahead may be "
            "slippery and requires careful consideration before proceeding."
        ),
        "macro": "Breakroom A Connector Space",
        "micro": "Wet floor caution sign blocking center of passage"
        },

        "go": {
        "response": (
            "Turn to your left and walk for about 3 steps to approach the wet floor sign blocking the passage."
        ),
        "macro": "Move Towards Breakroom A and  then to Laboratory",
        "micro": "Wet floor warning; proceed with caution or seek help"
        }
    },

    "41_steps_10_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You have moved away from the blocked Breakroom B doorway and are now approaching the alternate route toward "
            "Breakroom A. Directly ahead in the doorway, a bright yellow 'Caution: Wet Floor' sign stands in the center of "
            "the passage. Sunlight highlights the wet area behind it, making the hazard very clear. To your right is the "
            "sink counter, and to your left is the long kitchen island. The wet floor sign indicates the path ahead may be "
            "slippery and requires careful consideration before proceeding."
        ),
        "macro": "Breakroom A Connector Space",
        "micro": "Wet floor caution sign blocking center of passage"
        },

        "go": {
        "response": (
            "Walk for about 1 steps to approach the wet floor sign blocking the passage."
        ),
        "macro": "Move Towards Breakroom A and  then to Laboratory",
        "micro": "Wet floor warning; proceed with caution or seek help"
        }
    },

    "42_steps_11_location_Vending_facing_Laboratory.png": {
        "describe": {
        "response": (
            "You have moved away from the blocked Breakroom B doorway and are now approaching the alternate route toward "
            "Breakroom A. Directly ahead in the doorway, a bright yellow 'Caution: Wet Floor' sign stands in the center of "
            "the passage. Sunlight highlights the wet area behind it, making the hazard very clear. To your right is the "
            "sink counter, and to your left is the long kitchen island. The wet floor sign indicates the path ahead may be "
            "slippery and requires careful consideration before proceeding."
        ),
        "macro": "Breakroom A Connector Space",
        "micro": "Wet floor caution sign blocking center of passage"
        },

        "go": {
        "response": (
            "A wet floor sign is blocking the direct path ahead. You may: "
            "1) Carefully attempt to step through the wet area, or "
            "2) Call a helper for safe assistance."
        ),
        "macro": "Move Towards Breakroom A and  then to Laboratory",
        "micro": "Wet floor warning; proceed with caution or seek help"
        }
    }

}