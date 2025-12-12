print("Importing ultralytics...")
try:
    from ultralytics import YOLO
    print("Success class YOLO")
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Other Error: {e}")
