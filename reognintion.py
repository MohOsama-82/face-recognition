import cv2
import os
import numpy as np
from ultralytics import YOLO
import ncnn
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime

# =========================
# CONFIG
# =========================
YOLO_MODEL = "face.pt"
NCNN_PARAM = "mobilefacenet.param"
NCNN_BIN = "mobilefacenet.bin"

KNOWN_DIR = "known_faces"
UNKNOWN_DIR = "unknown_faces"
os.makedirs(UNKNOWN_DIR, exist_ok=True)

FACE_SIZE = 112
THRESHOLD = 0.45   # similarity threshold

# =========================
# LOAD YOLOv8 FACE DETECTOR
# =========================
yolo = YOLO(YOLO_MODEL)

# =========================
# LOAD NCNN FACE RECOGNITION MODEL
# =========================
net = ncnn.Net()
net.load_param(NCNN_PARAM)
net.load_model(NCNN_BIN)

def get_embedding(face_img):
    """
    face_img: BGR image (cropped face)
    returns: 1D embedding vector
    """
    face = cv2.resize(face_img, (FACE_SIZE, FACE_SIZE))
    face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)

    mat = ncnn.Mat.from_pixels(
        face,
        ncnn.Mat.PixelType.PIXEL_RGB,
        FACE_SIZE,
        FACE_SIZE
    )

    ex = net.create_extractor()
    ex.input("input", mat)   # ⚠️ input name may differ

    _, out = ex.extract("output")  # ⚠️ output name may differ
    emb = np.array(out).flatten()

    # Normalize (IMPORTANT)
    emb = emb / np.linalg.norm(emb)
    return emb

# =========================
# LOAD KNOWN FACES
# =========================
known_embeddings = []
known_names = []

print("[INFO] Loading known faces...")
for file in os.listdir(KNOWN_DIR):
    img = cv2.imread(os.path.join(KNOWN_DIR, file))
    if img is None:
        continue

    results = yolo(img, conf=0.5, verbose=False)
    if len(results[0].boxes) == 0:
        continue

    x1, y1, x2, y2 = map(int, results[0].boxes.xyxy[0])
    face = img[y1:y2, x1:x2]

    emb = get_embedding(face)
    known_embeddings.append(emb)
    known_names.append(os.path.splitext(file)[0])

print(f"[INFO] Loaded {len(known_names)} known identities")

# =========================
# CAMERA
# =========================
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not opened")
    exit()

print("✅ Camera started")

# =========================
# MAIN LOOP
# =========================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = yolo(frame, conf=0.5, verbose=False)

    for box in results[0].boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        face = frame[y1:y2, x1:x2]

        if face.size == 0:
            continue

        emb = get_embedding(face)

        name = "Unknown"
        if known_embeddings:
            sims = cosine_similarity([emb], known_embeddings)[0]
            best = np.argmax(sims)

            if sims[best] > THRESHOLD:
                name = known_names[best]
            else:
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                cv2.imwrite(f"{UNKNOWN_DIR}/{ts}.jpg", face)

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, name, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow("YOLOv8 + NCNN Face Recognition", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
