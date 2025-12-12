import os
import math

class MappingVerifier:
    def __init__(self):
        self.map_data = {
    "nodes": {
        (0, 0): "Workspace",
        (20, 0): "Entrance",
        (-15, 0): "Dining",
        (13, 5): "Breakroom Entrance A",
        (11, 14): "Breakroom Entrance B",
        (15, 7): "Vending Machine",
        (0, 20): "Laboratory"
    }
}
        self.image_dir = "/data/mitsubishi-3/scratch/image_assests"
        
    def verify(self):
        if not os.path.exists(self.image_dir):
            print(f"Error: {self.image_dir} does not exist.")
            return

        raw_files = [f for f in os.listdir(self.image_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        
        name_fix = {
            "worksapce": "Workspace",
            "entrance": "Entrance",
            "breakroom": "Breakroom",
            "breakrooma": "Breakroom Entrance A",
            "breakroomb": "Breakroom Entrance B", 
            "vending": "Vending Machine",
        }

        name_to_coord = {}
        for coord, name in self.map_data["nodes"].items():
            name_to_coord[name.lower()] = coord
        
        if "breakroom" in name_to_coord:
            name_to_coord["breakrooma"] = name_to_coord["breakroom"]

        print(f"{'FILENAME':<60} | {'LOCATION':<15} | {'FACING':<15} | {'COORD':<10} | {'FACE COORD':<10}")
        print("-" * 130)

        # Sort for clearer output
        raw_files.sort()

        for f in raw_files:
            basename = f
            parts = basename.split('_')
            
            loc_name = "Unknown"
            face_name = "Unknown"
            
            if "location" in parts:
                try:
                    loc_idx = parts.index('location')
                    loc_name_raw = parts[loc_idx + 1]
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

            coord = name_to_coord.get(loc_name.lower(), "None")
            face_coord = name_to_coord.get(face_name.lower(), "None")

            print(f"{basename:<60} | {loc_name:<15} | {face_name:<15} | {str(coord):<10} | {str(face_coord):<10}")

if __name__ == "__main__":
    verifier = MappingVerifier()
    verifier.verify()
