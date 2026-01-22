from ultralytics import YOLO

# Load the base YOLOv8 model
model = YOLO("yolov8n.pt")  # You can use 'yolov8s.pt' for better accuracy but slightly slower

# Train the model
model.train(
    data=r"C:\Users\jyoti\OneDrive\Desktop\traffic_voilation_detection\helmet_dataset\data.yaml",
    epochs=50,
    imgsz=640,
    batch=16
)
