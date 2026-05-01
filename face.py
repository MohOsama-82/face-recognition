# import cv2

# cap = cv2.VideoCapture(0)  # no backend forcing

# if not cap.isOpened():
#     print("❌ Camera not opened")
#     exit()

# print("✅ Camera opened")

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     cv2.imshow("Camera", frame)

#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()

##############################################################################

# from ultralytics import YOLO
# import cv2

# # Load YOLOv8 face model
# model = YOLO("face_ncnn_model")  # or your custom face model

# cap = cv2.VideoCapture(0)  # camera index that works for you

# if not cap.isOpened():
#     print("❌ Camera not opened")
#     exit()

# print("✅ Camera opened")

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     # YOLOv8 inference
#     results = model(frame, conf=0.5)

#     # Draw results
#     annotated_frame = results[0].plot()

#     cv2.imshow("YOLOv8 Face Detection", annotated_frame)

#     if cv2.waitKey(1) & 0xFF == 27:  # ESC
#         break

# cap.release()
# cv2.destroyAllWindows()


#######################################################################

# from ultralytics import YOLO
# import cv2

# # Load YOLOv8 face NCNN model (suppress warning with task="detect")
# model = YOLO("face_ncnn_model")  # Full folder path if needed

# cap = cv2.VideoCapture(0)

# # Option 2: If using DroidCam PC client as virtual webcam (comment out URL above)
# # cap = cv2.VideoCapture(1)  # Try 0, 1, 2, etc.

# if not cap.isOpened():
#     print("❌ Camera not opened - Check IP/port, connection, or try virtual webcam index")
#     exit()

# print("✅ Camera opened")

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         print("Failed to grab frame")
#         break

#     # YOLOv8 inference
#     results = model(frame, conf=0.5)  # Adjust conf as needed

#     # Draw results
#     annotated_frame = results[0].plot()

#     cv2.imshow("YOLOv8 Face Detection", annotated_frame)

#     if cv2.waitKey(1) == 27:  # ESC to quit
#         break

# cap.release()
# cv2.destroyAllWindows()

###########################################################################

# import cv2
# import numpy as np
# from ultralytics import YOLO
# import ncnn
# import os
# from numpy.linalg import norm

# # ---------------- CONFIG ----------------
# YOLO_MODEL = "face.pt"   # your YOLOv8 face model
# NCNN_PARAM = r"C:\Users\Admin\miniconda3\envs\mobilefacenet.param"
# NCNN_BIN = r"C:\Users\Admin\miniconda3\envs\mobilefacenet.bin"
# KNOWN_DIR = r"C:\Users\Admin\miniconda3\envs\known_faces"
# FACE_SIZE = 112
# THRESHOLD = 0.45  # cosine similarity

# # ---------------- LOAD YOLOv8 ----------------
# yolo = YOLO(YOLO_MODEL)

# # ---------------- LOAD NCNN ----------------
# net = ncnn.Net()
# net.load_param(NCNN_PARAM)
# net.load_model(NCNN_BIN)

# # ---------------- HELPER FUNCTIONS ----------------
# def preprocess_face(face):
#     face = cv2.resize(face, (FACE_SIZE, FACE_SIZE))
#     face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
#     return face

# def get_embedding(face_img):
#     mat = ncnn.Mat.from_pixels(
#         face_img,
#         ncnn.Mat.PixelType.PIXEL_RGB,
#         FACE_SIZE,
#         FACE_SIZE
#     )
#     ex = net.create_extractor()

#     # ✅ CORRECT layer names
#     ex.input("data", mat)
#     _, out = ex.extract("fc1")

#     emb = np.array(out)
#     emb = emb / norm(emb)
#     return emb


# def cosine_sim(a, b):
#     return np.dot(a, b)

# # ---------------- LOAD KNOWN FACES ----------------
# known_embeddings = []
# known_names = []

# for file in os.listdir(KNOWN_DIR):
#     img = cv2.imread(os.path.join(KNOWN_DIR, file))
#     if img is None:
#         continue

#     results = yolo(img)
#     if len(results[0].boxes) == 0:
#         continue

#     x1, y1, x2, y2 = map(int, results[0].boxes.xyxy[0])
#     face = img[y1:y2, x1:x2]
#     face = preprocess_face(face)

#     emb = get_embedding(face)
#     known_embeddings.append(emb)
#     known_names.append(os.path.splitext(file)[0])

# print(f"[INFO] Loaded {len(known_names)} known faces")

# # ---------------- CAMERA ----------------
# cap = cv2.VideoCapture(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     results = yolo(frame, conf=0.5)

#     for box in results[0].boxes.xyxy:
#         x1, y1, x2, y2 = map(int, box)
#         face = frame[y1:y2, x1:x2]

#         if face.size == 0:
#             continue

#         face = preprocess_face(face)
#         emb = get_embedding(face)

#         name = "Unknown"
#         if known_embeddings:
#             sims = [cosine_sim(emb, k) for k in known_embeddings]
#             best = np.argmax(sims)

#             if sims[best] > THRESHOLD:
#                 name = known_names[best]

#         cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
#         cv2.putText(frame, name, (x1, y1-10),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)

#     cv2.imshow("YOLOv8 + NCNN Face Recognition", frame)
#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()
########################################################################################


# import cv2
# import numpy as np
# from ultralytics import YOLO
# import ncnn
# import os
# from numpy.linalg import norm

# # ---------------- CONFIG ----------------
# YOLO_MODEL = "face.pt"
# NCNN_PARAM = r"C:\Users\Admin\miniconda3\envs\mobilefacenet.param"
# NCNN_BIN = r"C:\Users\Admin\miniconda3\envs\mobilefacenet.bin"  
# KNOWN_DIR = "known_faces"
# FACE_SIZE = 112
# THRESHOLD = 0.45

# # ---------------- LOAD YOLO ----------------
# yolo = YOLO(YOLO_MODEL)

# # ---------------- LOAD NCNN ----------------
# net = ncnn.Net()
# net.load_param(NCNN_PARAM)
# net.load_model(NCNN_BIN)

# # ---------------- FUNCTIONS ----------------
# def preprocess_face(face):
#     face = cv2.resize(face, (FACE_SIZE, FACE_SIZE))
#     face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
#     return face

# def get_embedding(face_img):
#     mat = ncnn.Mat.from_pixels(
#         face_img,
#         ncnn.Mat.PixelType.PIXEL_RGB,
#         FACE_SIZE,
#         FACE_SIZE
#     )
#     ex = net.create_extractor()
#     ex.input("data", mat)        # ✅ FIXED
#     _, out = ex.extract("fc1")   # ✅ FIXED

#     emb = np.array(out, dtype=np.float32)
#     emb = emb / norm(emb)
#     return emb

# def cosine_sim(a, b):
#     return float(np.dot(a, b))

# # ---------------- LOAD KNOWN FACES ----------------
# known_embeddings = []
# known_names = []

# for file in os.listdir(KNOWN_DIR):
#     img = cv2.imread(os.path.join(KNOWN_DIR, file))
#     if img is None:
#         continue

#     results = yolo(img)
#     if len(results[0].boxes) == 0:
#         continue

#     x1, y1, x2, y2 = map(int, results[0].boxes.xyxy[0])
#     face = img[y1:y2, x1:x2]
#     face = preprocess_face(face)

#     emb = get_embedding(face)
#     known_embeddings.append(emb)
#     known_names.append(os.path.splitext(file)[0])

# print(f"[INFO] Loaded {len(known_names)} known faces")

# # ---------------- CAMERA ----------------
# cap = cv2.VideoCapture(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     results = yolo(frame, conf=0.5)

#     for box in results[0].boxes.xyxy:
#         x1, y1, x2, y2 = map(int, box)
#         face = frame[y1:y2, x1:x2]
#         if face.size == 0:
#             continue

#         face = preprocess_face(face)
#         emb = get_embedding(face)

#         name = "Unknown"
#         if known_embeddings:
#             sims = [cosine_sim(emb, k) for k in known_embeddings]
#             best = np.argmax(sims)
#             if sims[best] > THRESHOLD:
#                 name = known_names[best]
#             else:
#                 name = "Unknown"


#         cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
#         cv2.putText(frame, name, (x1, y1-10),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)

#     cv2.imshow("YOLOv8 + NCNN Face Recognition", frame)
#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()


#####################################################################################

import cv2
import json
import os
import numpy as np
from ultralytics import YOLO
import ncnn
from numpy.linalg import norm

# ---------------- CONFIG ----------------
YOLO_MODEL = "face.pt"
NCNN_PARAM = "mobilefacenet.param"
NCNN_BIN   = "mobilefacenet.bin"

JSON_DB = "faces.json"
UNKNOWN_DIR = "unknown_faces"
FACE_SIZE = 112
THRESHOLD = 0.45

os.makedirs(UNKNOWN_DIR, exist_ok=True)

POSES = ["center", "left", "right", "up", "down"]

# ---------------- LOAD YOLO ----------------
yolo = YOLO(YOLO_MODEL)

# ---------------- LOAD NCNN ----------------
net = ncnn.Net()
net.load_param(NCNN_PARAM)
net.load_model(NCNN_BIN)

# ---------------- LOAD DATABASE ----------------
if os.path.exists(JSON_DB):
    with open(JSON_DB, "r") as f:
        db = json.load(f)
else:
    db = {}

# ---------------- HELPERS ----------------
def preprocess(face):
    face = cv2.resize(face, (FACE_SIZE, FACE_SIZE))
    face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
    return face

def get_embedding(face):
    mat = ncnn.Mat.from_pixels(face, ncnn.Mat.PixelType.PIXEL_RGB, FACE_SIZE, FACE_SIZE)
    ex = net.create_extractor()
    ex.input("data", mat)
    _, out = ex.extract("fc1")
    emb = np.array(out)
    emb = emb / norm(emb)
    return emb.tolist()

def cosine(a, b):
    return np.dot(a, b)

# ---------------- CAMERA ----------------
cap = cv2.VideoCapture(0)

print("[INFO] Press 'r' to register unknown person")
print("[INFO] Press 'q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = yolo(frame, conf=0.5)

    if len(results[0].boxes) == 0:
        cv2.imshow("Face Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
        continue

    for box in results[0].boxes.xyxy:
        x1, y1, x2, y2 = map(int, box)
        face = frame[y1:y2, x1:x2]
        if face.size == 0:
            continue

        face_p = preprocess(face)
        emb = get_embedding(face_p)

        name = "Unknown"
        best_score = 0

        for person, poses in db.items():
            for pose_emb in poses.values():
                score = cosine(emb, pose_emb)
                if score > best_score:
                    best_score = score
                    if score > THRESHOLD:
                        name = person

        # DRAW
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
        cv2.putText(frame, f"{name} {best_score:.2f}",
                    (x1, y1-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

        key = cv2.waitKey(1) & 0xFF

        # ---------------- REGISTER UNKNOWN ----------------
        if name == "Unknown" and key == ord("r"):
            person_name = input("Enter person name: ")

            print("[INFO] Capture poses: center, left, right, up, down")
            person_data = {}

            for pose in POSES:
                print(f"Look {pose} and press SPACE")
                while True:
                    ret2, f2 = cap.read()
                    cv2.imshow("Register", f2)
                    k2 = cv2.waitKey(1) & 0xFF
                    if k2 == 32:  # SPACE
                        r2 = yolo(f2)
                        if len(r2[0].boxes) > 0:
                            bx = r2[0].boxes.xyxy[0]
                            fx1, fy1, fx2, fy2 = map(int, bx)
                            fface = f2[fy1:fy2, fx1:fx2]
                            fface = preprocess(fface)
                            person_data[pose] = get_embedding(fface)
                            break

            db[person_name] = person_data

            with open(JSON_DB, "w") as f:
                json.dump(db, f, indent=2)

            print(f"[SAVED] {person_name} with multi-pose embeddings")

    cv2.imshow("Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

