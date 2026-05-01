import cv2
import ncnn
import numpy as np
import json
import os
from numpy.linalg import norm

# ================= CONFIG =================
DETECT_PARAM = r"C:\Users\Admin\miniconda3\envs\face_ncnn_model\model.ncnn.param"
DETECT_BIN   = r"C:\Users\Admin\miniconda3\envs\face_ncnn_model\model.ncnn.bin"

REC_PARAM = r"mobilefacenet.param"
REC_BIN   = r"mobilefacenet.bin"

DB_JSON = "faces_db.json"
FACE_SIZE = 112
THRESHOLD = 0.45

# ================= CHECK FILES =================
print("[INFO] Working dir:", os.getcwd())

for f in [DETECT_PARAM, DETECT_BIN, REC_PARAM, REC_BIN]:
    if not os.path.exists(f):
        raise FileNotFoundError(f"[ERROR] File not found: {f}")

# ================= LOAD DETECTION MODEL =================
det_net = ncnn.Net()
det_net.load_param(DETECT_PARAM)
det_net.load_model(DETECT_BIN)
print("[OK] Detection model loaded")

# ================= LOAD RECOGNITION MODEL =================
rec_net = ncnn.Net()
rec_net.load_param(REC_PARAM)
rec_net.load_model(REC_BIN)
print("[OK] Recognition model loaded")

# ================= LOAD DATABASE =================
if os.path.exists(DB_JSON):
    with open(DB_JSON, "r") as f:
        db = json.load(f)
else:
    db = {}

def save_db():
    with open(DB_JSON, "w") as f:
        json.dump(db, f, indent=2)

# ================= HELPERS =================
def normalize(v):
    return v / norm(v)

def preprocess_face(face):
    face = cv2.resize(face, (FACE_SIZE, FACE_SIZE))
    face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
    return face

def get_embedding(face):
    mat = ncnn.Mat.from_pixels(
        face,
        ncnn.Mat.PixelType.PIXEL_RGB,
        FACE_SIZE,
        FACE_SIZE
    )

    ex = rec_net.create_extractor()
    ex.input("data", mat)
    _, out = ex.extract("fc1")

    emb = np.array(out)
    return normalize(emb)

def cosine(a, b):
    return float(np.dot(a, b))

# ================= CAMERA =================
cap = cv2.VideoCapture(0)
pending_face = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w = frame.shape[:2]

    # ---------- FACE DETECTION ----------
    mat = ncnn.Mat.from_pixels_resize(
        frame,
        ncnn.Mat.PixelType.PIXEL_BGR,
        w, h,
        320, 320
    )

    ex = det_net.create_extractor()

    # 🔥 CORRECT BLOB NAMES (FROM YOUR MODEL)
    ex.input("in0", mat)
    _, out = ex.extract("out0")

    detections = np.array(out).reshape(-1, 6)

    for det in detections:
        conf = det[1]
        if conf < 0.6:
            continue

        x1 = int(det[2] * w)
        y1 = int(det[3] * h)
        x2 = int(det[4] * w)
        y2 = int(det[5] * h)

        face = frame[y1:y2, x1:x2]
        if face.size == 0:
            continue

        face = preprocess_face(face)
        emb = get_embedding(face)

        name = "Unknown"
        best_score = 0.0

        for person, embs in db.items():
            for e in embs:
                score = cosine(emb, np.array(e))
                if score > best_score:
                    best_score = score
                    name = person

        if best_score < THRESHOLD:
            name = "Unknown"
            pending_face = emb
        else:
            pending_face = None

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            frame,
            f"{name} {best_score:.2f}",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    cv2.imshow("NCNN Face Recognition", frame)

    key = cv2.waitKey(1) & 0xFF

    # ---------- SAVE UNKNOWN ----------
    if key == ord("r") and pending_face is not None:
        person = input("Enter name: ")
        db.setdefault(person, []).append(pending_face.tolist())
        save_db()
        print(f"[INFO] Saved {person}")
        pending_face = None

    if key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

