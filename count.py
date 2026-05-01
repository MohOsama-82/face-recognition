# import cv2
# import numpy as np

# # ---------------- VIDEO SOURCE ----------------
# # 0 = webcam
# # Or replace with video path
# cap = cv2.VideoCapture(r"C:\Users\Admin\Downloads\E101C0060-20250718150743.mp4")

# # ---------------- BACKGROUND SUBTRACTOR ----------------
# bg_subtractor = cv2.createBackgroundSubtractorMOG2(
#     history=500,
#     varThreshold=50,
#     detectShadows=False
# )

# # ---------------- COUNTING LINE ----------------
# line_y = 300
# count = 0
# objects = {}
# object_id = 0

# # ---------------- PARAMETERS ----------------
# min_area = 1500   # minimum contour area

# # ---------------- HELPER FUNCTION ----------------
# def get_centroid(x, y, w, h):
#     return int(x + w / 2), int(y + h / 2)

# # ---------------- MAIN LOOP ----------------
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     frame = cv2.resize(frame, (640, 480))
#     fg_mask = bg_subtractor.apply(frame)

#     # Remove noise
#     kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
#     fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)

#     contours, _ = cv2.findContours(
#         fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
#     )

#     for cnt in contours:
#         area = cv2.contourArea(cnt)
#         if area < min_area:
#             continue

#         x, y, w, h = cv2.boundingRect(cnt)
#         cx, cy = get_centroid(x, y, w, h)

#         matched = False

#         for oid, prev_cy in list(objects.items()):
#             if abs(cy - prev_cy) < 20:
#                 objects[oid] = cy
#                 matched = True

#                 # COUNT WHEN CROSSING LINE
#                 if prev_cy < line_y and cy >= line_y:
#                     count += 1
#                 break

#         if not matched:
#             objects[object_id] = cy
#             object_id += 1

#         # Draw bounding box & centroid
#         cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
#         cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

#     # Draw counting line
#     cv2.line(frame, (0, line_y), (640, line_y), (255, 0, 0), 2)

#     # Display count
#     cv2.putText(
#         frame, f"Count: {count}",
#         (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
#         1, (0, 0, 255), 2
#     )

#     cv2.imshow("Object Counter (NO AI)", frame)

#     if cv2.waitKey(30) & 0xFF == 27:  # ESC key
#         break

# cap.release()
# cv2.destroyAllWindows()

###########################################################################################################

# import cv2
# import numpy as np

# # ---------------- VIDEO SOURCE ----------------
# cap = cv2.VideoCapture(r"C:\Users\Admin\Downloads\E101C0060-20250718150743.mp4")

# # ---------------- BACKGROUND SUBTRACTOR ----------------
# bg_subtractor = cv2.createBackgroundSubtractorMOG2(
#     history=500,
#     varThreshold=50,
#     detectShadows=False
# )

# # ---------------- ROI RECTANGLE ----------------
# roi_x1, roi_y1 = 736, 297
# roi_x2, roi_y2 = 1856, 792

# # ---------------- COUNTING LINE (HORIZONTAL) ----------------
# count_line_y = 550

# # ---------------- PARAMETERS ----------------
# min_area = 1000        # vehicle size filter
# vehicle_count = 0

# # Store tracked vehicles
# vehicles = {}
# next_vehicle_id = 0

# # ---------------- HELPER FUNCTION ----------------
# def get_centroid(x, y, w, h):
#     return int(x + w / 2), int(y + h / 2)

# # ---------------- MAIN LOOP ----------------
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     # frame = cv2.resize(frame, (1920,1080))

#     # 1️⃣ Grayscale
#     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

#     # 2️⃣ Blur (noise removal)
#     blur = cv2.GaussianBlur(gray, (5, 5), 0)

#     # 3️⃣ Background subtraction
#     fg_mask = bg_subtractor.apply(blur)

#     # 4️⃣ Morphology cleaning
#     kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
#     fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)

#     # 5️⃣ ROI MASK (RECTANGLE)
#     roi_mask = np.zeros(fg_mask.shape, dtype=np.uint8)
#     cv2.rectangle(roi_mask, (roi_x1, roi_y1), (roi_x2, roi_y2), 255, -1)

#     fg_roi = cv2.bitwise_and(fg_mask, fg_mask, mask=roi_mask)

#     # 6️⃣ Find contours INSIDE ROI
#     contours, _ = cv2.findContours(
#         fg_roi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
#     )

#     for cnt in contours:
#         area = cv2.contourArea(cnt)
#         if area < min_area:
#             continue

#         x, y, w, h = cv2.boundingRect(cnt)
#         cx, cy = get_centroid(x, y, w, h)

#         matched = False

#         # 7️⃣ TRACK VEHICLES
#         for vid in list(vehicles.keys()):
#             prev_cy, counted = vehicles[vid]

#             if abs(cy - prev_cy) < 25:
#                 vehicles[vid] = (cy, counted)
#                 matched = True

#                 # 8️⃣ COUNT WHEN CROSSING LINE
#                 if not counted and prev_cy < count_line_y and cy >= count_line_y:
#                     vehicle_count += 1
#                     vehicles[vid] = (cy, True)
#                 break

#         # 9️⃣ NEW VEHICLE
#         if not matched:
#             vehicles[next_vehicle_id] = (cy, False)
#             next_vehicle_id += 1

#         # Draw bounding box & centroid
#         cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
#         cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

#     # ---------------- DRAWINGS ----------------
#     # ROI rectangle
#     cv2.rectangle(frame, (roi_x1, roi_y1), (roi_x2, roi_y2), (255, 0, 0), 2)

#     # Counting line
#     cv2.line(frame, (roi_x1, count_line_y), (roi_x2, count_line_y), (0, 0, 255), 2)

#     # Vehicle count text
#     cv2.putText(
#         frame,
#         f"Vehicle Count: {vehicle_count}",
#         (20, 40),
#         cv2.FONT_HERSHEY_SIMPLEX,
#         1,
#         (0, 0, 255),
#         2
#     )

#     cv2.imshow("Vehicle Counting (NO AI)", frame)
#     cv2.imshow("Foreground ROI", fg_roi)

#     if cv2.waitKey(30) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()


###########################################################################################

# import cv2
# import numpy as np

# # ================= CONFIG =================
# MIN_BLOB_AREA = 1200
# LINE_Y = 550   # adjust to your video
# ROI_X1, ROI_Y1 = 736, 297   # road area only
# ROI_X2, ROI_Y2 = 1856, 792
# # ================= VIDEO =================
# cap = cv2.VideoCapture(r"C:\Users\Admin\Downloads\E101C0060-20250718150743.mp4")

# if not cap.isOpened():
#     print("❌ Video not opened")
#     exit()

# # -------- BACKGROUND SUBTRACTOR --------
# bg_sub = cv2.createBackgroundSubtractorMOG2(
#     history=500,
#     varThreshold=50,
#     detectShadows=False
# )

# vehicle_count = 0
# counted_ids = set()
# next_id = 0
# tracks = {}

# # ================= MAIN LOOP =================
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     h, w = frame.shape[:2]

#     # -------- ROI (ROAD ONLY) --------
#     roi = frame[ROI_Y1:ROI_Y2,ROI_X1:ROI_X2]
#     gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
#     gray = cv2.GaussianBlur(gray, (5,5), 0)

#     # -------- FOREGROUND --------
#     fg = bg_sub.apply(gray)
#     _, fg = cv2.threshold(fg, 200, 255, cv2.THRESH_BINARY)

#     kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5,5))
#     fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, kernel, iterations=2)

#     # -------- BLOBS --------
#     num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(fg)

#     for i in range(1, num_labels):
#         area = stats[i, cv2.CC_STAT_AREA]
#         if area < MIN_BLOB_AREA:
#             continue

#         x, y, w1, h1, _ = stats[i]
#         cx, cy = centroids[i]

#         cy_global = int(cy + ROI_Y1)

#         # -------- TRACK ID --------
#         assigned = False
#         for tid, (px, py) in tracks.items():
#             if abs(px - cx) < 50 and abs(py - cy) < 50:
#                 tracks[tid] = (cx, cy)
#                 assigned = True

#                 # -------- COUNTING --------
#                 if tid not in counted_ids:
#                     if py + ROI_Y1 < LINE_Y <= cy_global:
#                         vehicle_count += 1
#                         counted_ids.add(tid)
#                 break

#         if not assigned:
#             tracks[next_id] = (cx, cy)
#             next_id += 1

#         # -------- DRAW --------
#         # cv2.rectangle(roi,
#         #               (x, y),
#         #               (x + w, y + h),
#         #               (0,255,0), 2)

#         cv2.circle(frame, (int(cx + ROI_X1), cy_global), 4, (0,0,255), -1)

#     # -------- DENSITY --------
#     moving_pixels = cv2.countNonZero(fg)
#     road_pixels = fg.shape[0] * fg.shape[1]
#     density = moving_pixels / road_pixels

#     gray_density = int(min(density * 255, 255))
#     density_img = np.full((100, 300), gray_density, dtype=np.uint8)

#     # -------- DISPLAY --------
#     cv2.rectangle(frame, (ROI_X1, ROI_Y1), (ROI_X2, ROI_Y2), (255,0,0), 2)
#     cv2.line(frame, (ROI_X1, LINE_Y), (ROI_X2, LINE_Y), (0,0,255), 2)

#     cv2.putText(frame, f"Vehicles: {vehicle_count}",
#                 (20,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,255), 2)

#     cv2.putText(frame, f"Density: {density:.2f}",
#                 (20,80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,255), 2)

#     cv2.imshow("Traffic", frame)
#     cv2.imshow("Foreground", fg)
#     cv2.imshow("ROI",roi)
#     # cv2.imshow("Density (Gray)", density_img)

#     if cv2.waitKey(500) & 0xFF == 27:
#         break
# print(f"Vehicles: {vehicle_count}")
# print(f"Density: {density:.2f}")
# cap.release()
# cv2.destroyAllWindows()


#########################################################################################

import cv2
import numpy as np

# ================= CONFIG =================
MIN_BLOB_AREA = 1200
LINE_Y = 550   # adjust to your video
ROI_X1, ROI_Y1 = 736, 297   # road area only
ROI_X2, ROI_Y2 = 1856, 792
# ================= VIDEO =================
cap = cv2.VideoCapture(r"C:\Users\Admin\Downloads\E101C0060-20250718150743.mp4")

if not cap.isOpened():
    print("❌ Video not opened")
    exit()

# -------- BACKGROUND SUBTRACTOR --------
bg_sub = cv2.createBackgroundSubtractorMOG2(
    history=500,
    varThreshold=50,
    detectShadows=False
)

vehicle_count = 0
counted_ids = set()
next_id = 0
tracks = {}

# ================= MAIN LOOP =================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w = frame.shape[:2]

    # -------- ROI (ROAD ONLY) --------
    roi = frame[ROI_Y1:ROI_Y2,ROI_X1:ROI_X2]
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5,5), 0)

    # -------- FOREGROUND --------
    fg = bg_sub.apply(gray)
    _, fg = cv2.threshold(fg, 200, 255, cv2.THRESH_BINARY)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5,5))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, kernel, iterations=2)

    # -------- BLOBS --------
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(fg)

    for i in range(1, num_labels):
        area = stats[i, cv2.CC_STAT_AREA]
        if area < MIN_BLOB_AREA:
            continue

        x, y, w1, h1, _ = stats[i]
        cx, cy = centroids[i]

        cx_global = int(cx + ROI_X1)
        cy_global = int(cy + ROI_Y1)

        # -------- TRACK ID --------
        assigned = False
        for tid, (px, py) in tracks.items():
            if abs(px - cx) < 50 and abs(py - cy) < 50:
                tracks[tid] = (cx, cy)

                prev_y_global = py + ROI_Y1
                cy_global = cy + ROI_Y1

                if tid not in counted_ids:
                    if prev_y_global < LINE_Y <= cy_global:
                        vehicle_count += 1
                        counted_ids.add(tid)
                assigned = True
                break


        if not assigned:
            tracks[next_id] = (cx, cy)
            next_id += 1

        # -------- DRAW --------
        # cv2.rectangle(roi,
        #               (x, y),
        #               (x + w, y + h),
        #               (0,255,0), 2)

        cv2.circle(frame, (int(cx + ROI_X1), int(cy_global)), 4, (0,0,255), -1)

    # -------- DENSITY --------
    moving_pixels = cv2.countNonZero(fg)
    road_pixels = fg.shape[0] * fg.shape[1]
    density = moving_pixels / road_pixels

    gray_density = int(min(density * 255, 255))
    density_img = np.full((100, 300), gray_density, dtype=np.uint8)

    # -------- DISPLAY --------
    cv2.rectangle(frame, (ROI_X1, ROI_Y1), (ROI_X2, ROI_Y2), (255,0,0), 2)
    cv2.line(frame, (ROI_X1, LINE_Y), (ROI_X2, LINE_Y), (0,0,255), 2)

    cv2.putText(frame, f"Vehicles: {vehicle_count}",
                (20,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,255), 2)

    cv2.putText(frame, f"Density: {density:.2f}",
                (20,80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,255), 2)

    cv2.imshow("Traffic", frame)
    cv2.imshow("Foreground", fg)
    cv2.imshow("ROI",roi)
    # cv2.imshow("Density (Gray)", density_img)

    if cv2.waitKey(500) & 0xFF == 27:
        break
print(f"Vehicles: {vehicle_count}")
print(f"Density: {density:.2f}")
cap.release()
cv2.destroyAllWindows()