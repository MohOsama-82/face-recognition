import cv2
import numpy as np
import time
import os

# Folder to save crossed object images
save_folder = 'crossed_vehicles'
if not os.path.exists(save_folder):
    os.makedirs(save_folder)

cap = cv2.VideoCapture(r"C:\Users\Admin\Downloads\2103099-uhd_3840_2160_30fps.mp4")  # Replace with your video path

# Get frame dimensions
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Better background subtractor settings
subtractor = cv2.createBackgroundSubtractorMOG2(
    history=500,          # Longer history = better background learning
    varThreshold=50,      # Adjust for sensitivity
    detectShadows=True
)


# ROI settings (adjusted to prevent slicing errors)
roi_x, roi_y = 2580, 1280
roi_w = frame_width - roi_x  # Fix: Prevent overflow by setting to remaining width
roi_h = min(int(frame_height * 0.7), frame_height - roi_y)  # Safe height
roi = (roi_x, roi_y, roi_w, roi_h)

# Counting line (local to ROI)
local_line_y = int(roi_h * 0.65)  # 65% down the ROI (local coord)
count_line_y = roi_y + local_line_y  # Absolute for main frame drawing
line_thickness = 2
line_color = (0, 255, 255)  # Yellow

# Tracking variables
prev_centroids = {}  # {id: (cx, cy)}
next_id = 0
min_area = 1000        # Min contour area (increase if too much noise)
max_dist = 80          # Max distance to match same object
counts = 0             # Total crossed vehicles
start_time = time.time()
density_history = []   # For average density

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Convert to gray for processing (as requested)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Make a copy for drawing (keep color for display)
    display = frame.copy()

    # Extract ROI from gray for processing
    roi_gray = gray[roi_y:roi_y+roi_h, roi_x:roi_x+roi_w]

    # Extract color ROI for drawing
    roi_color = frame[roi_y:roi_y+roi_h, roi_x:roi_x+roi_w]

    # Apply background subtraction on gray ROI (convert to 3-channel if needed, but MOG2 accepts gray)
    fgmask = subtractor.apply(cv2.cvtColor(roi_color, cv2.COLOR_BGR2GRAY))  # Use gray for simplicity

    # Clean the mask VERY well (enhanced noise cleaning)
    fgmask = cv2.GaussianBlur(fgmask, (5, 5), 0)
    fgmask = cv2.medianBlur(fgmask, 5)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    fgmask = cv2.morphologyEx(fgmask, cv2.MORPH_OPEN, kernel, iterations=2)   # Remove small noise
    fgmask = cv2.morphologyEx(fgmask, cv2.MORPH_CLOSE, kernel, iterations=3)  # Fill holes
    fgmask = cv2.dilate(fgmask, kernel, iterations=2)                         # Expand objects

    # Threshold to binary for cleaner contours
    _, fgmask = cv2.threshold(fgmask, 200, 255, cv2.THRESH_BINARY)

    # Find contours
    contours, _ = cv2.findContours(fgmask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    current_centroids = {}

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue

        x, y, w, h = cv2.boundingRect(cnt)
        cx = x + w // 2
        cy = y + h // 2

        # Draw detection on ROI color
        cv2.rectangle(roi_color, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.circle(roi_color, (cx, cy), 6, (255, 0, 255), -1)  # Magenta centroid

        # Match with previous frame (simple nearest neighbor)
        matched_id = None
        min_distance = float('inf')

        for obj_id, (px, py) in prev_centroids.items():
            dist = np.sqrt((cx - px)**2 + (cy - py)**2)
            if dist < min_distance and dist < max_dist:
                min_distance = dist
                matched_id = obj_id

        if matched_id is not None:
            current_centroids[matched_id] = (cx, cy)
            # Check crossing (only downward direction, using LOCAL coords)
            prev_cy = prev_centroids[matched_id][1]
            if prev_cy < local_line_y and cy >= local_line_y:  # Crossed downward
                counts += 1
                # Save image
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                save_path = os.path.join(save_folder, f'vehicle_{counts}_{timestamp}.jpg')
                cv2.imwrite(save_path, frame)
                print(f"Vehicle #{counts} crossed! Saved: {save_path}")
        else:
            # New object
            current_centroids[next_id] = (cx, cy)
            next_id += 1

    # Update previous for next frame
    prev_centroids = current_centroids.copy()

    # Calculate traffic density (vehicles per second, rolling average)
    elapsed = time.time() - start_time
    if elapsed > 0:
        current_density = counts / elapsed  # obj/sec
        density_history.append(current_density)
        if len(density_history) > 60:
            density_history.pop(0)
        avg_density = np.mean(density_history)
    else:
        avg_density = 0

    # Draw ROI rectangle on main frame
    cv2.rectangle(display, (roi_x, roi_y), (roi_x + roi_w, roi_y + roi_h), (255, 255, 0), 2)  # Cyan ROI

    # Draw counting line on main frame
    cv2.line(display, (roi_x, count_line_y), (roi_x + roi_w, count_line_y), line_color, line_thickness)

    # Draw counting line on ROI (for the ROI window)
    cv2.line(roi_color, (0, local_line_y), (roi_w, local_line_y), line_color, line_thickness)

    # Put text on main frame
    cv2.putText(display, f"VEHICLES: {counts}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
    cv2.putText(display, f"DENSITY: {avg_density:.2f} veh/sec", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
    cv2.putText(display, "Counting Line ↓", (roi_x + 10, count_line_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, line_color, 2)

    # Show windows
    cv2.imshow('Original with ROI & Line', display)
    cv2.imshow('Clean Mask', fgmask)
    cv2.imshow('Detection + Tracking (ROI)', roi_color)

    if cv2.waitKey(500) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()