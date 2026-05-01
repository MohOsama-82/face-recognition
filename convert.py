from ultralytics import YOLO

# Load your YOLOv8 model (official or custom-trained)
model = YOLO(r"C:\Users\Admin\miniconda3\envs\face.pt")  # Replace with your model, e.g., "path/to/best.pt"

# Export to NCNN
model.export(format="ncnn")  # Basic export

# Optional arguments for optimization:
# model.export(format="ncnn", half=True, imgsz=640, int8=True)  # FP16, fixed size, INT8 quantization