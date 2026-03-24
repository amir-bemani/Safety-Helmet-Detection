
import cv2
import numpy as np
from ultralytics import YOLO
import time

print("Libraries imported successfully!")
print(f"OpenCV version: {cv2.__version__}")
print(f"NumPy version: {np.__version__}")
model = YOLO('yolov8n.pt')
print("YOLOv8 model loaded successfully!")

class_names = model.names
print("YOLOv8 detected classes:", class_names)

person_class_id = None

for class_id, name in class_names.items():
    if name == 'person':
        person_class_id = class_id

if person_class_id is None:
    print("Warning: 'person' class ID not found.")
    exit()

print(f"Person class ID: {person_class_id}")

import argparse
parser = argparse.ArgumentParser(description="Real-Time Safety Helmet Detection")
parser.add_argument('--source', type=str, default='0', help='Video source (0 for webcam, or path to video file)')
args = parser.parse_args()

try:
    video_source = int(args.source)
except ValueError:
    video_source = args.source

cap = cv2.VideoCapture(video_source)

if not cap.isOpened():
    print(f"Error: Could not open video source: {video_source}")
    exit()

print(f"Video source '{video_source}' opened successfully.")
# Function to detect helmet based on color (yellow, red, blue, green) with skin tone filtering
def is_helmet_present(frame, x1, y1, x2, y2, helmet_history=None):
    """
    Analyzes a specified region of interest (helmet_region) within a frame
    to detect the presence of a helmet based on color with smoothing, filtering out skin tones.

    Args:
        frame (np.array): The current video frame.
        x1 (int): Top-left x-coordinate of the person's bounding box.
        y1 (int): Top-left y-coordinate of the person's bounding box.
        x2 (int): Bottom-right x-coordinate of the person's bounding box.
        y2 (int): Bottom-right y-coordinate of the person's bounding box.
        helmet_history (list): History of helmet detection results for smoothing.

    Returns:
        bool: True if a helmet is detected, False otherwise.
    """
    # Check for invalid or too small bounding boxes
    if (x2 - x1) < 20 or (y2 - y1) < 20:
        print("Invalid bounding box: too small.")
        return False

    # Extract helmet region (top seventh of the bounding box, shifted higher, extended downward)
    box_height = y2 - y1
    helmet_region_height = box_height // 7  # Smaller region to avoid bounding box colors
    helmet_y_start = max(0, y1 - helmet_region_height)
    helmet_y_end = y1 + helmet_region_height
    helmet_region = frame[helmet_y_start:helmet_y_end, x1:x2]
    
    # Check if the extracted helmet region is empty
    if helmet_region.size == 0:
        print("Empty helmet region.")
        return False
    
    # Convert the helmet region to HSV color space
    hsv = cv2.cvtColor(helmet_region, cv2.COLOR_BGR2HSV)
    
    # Define color ranges for helmet colors, tightened to exclude skin tones
    # Yellow
    lower_yellow = np.array([15, 100, 100])
    upper_yellow = np.array([35, 255, 255])
    # Red (two ranges for HSV hue wrap-around)
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([15, 255, 255])
    lower_red2 = np.array([165, 100, 100])
    upper_red2 = np.array([180, 255, 255])
    # Blue
    lower_blue = np.array([80, 80, 80])
    upper_blue = np.array([150, 255, 255])
    # Green
    lower_green = np.array([30, 80, 80])
    upper_green = np.array([90, 255, 255])

    # Define skin tone range (common for light to medium skin in HSV)
    lower_skin = np.array([0, 10, 60])
    upper_skin = np.array([30, 80, 200])

    # Create masks for each color
    mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
    mask_red = cv2.bitwise_or(cv2.inRange(hsv, lower_red1, upper_red1), cv2.inRange(hsv, lower_red2, upper_red2))
    mask_blue = cv2.inRange(hsv, lower_blue, upper_blue)
    mask_green = cv2.inRange(hsv, lower_green, upper_green)
    mask_skin = cv2.inRange(hsv, lower_skin, upper_skin)
    
    # Combine all helmet color masks
    mask = cv2.bitwise_or(cv2.bitwise_or(cv2.bitwise_or(mask_yellow, mask_red), mask_blue), mask_green)
    
    # Subtract skin mask to exclude skin tones
    mask = cv2.bitwise_and(mask, cv2.bitwise_not(mask_skin))
    
    # Count colored pixels
    colored_pixels = cv2.countNonZero(mask)
    print(f"Colored pixels in helmet region: {colored_pixels}")
    
    # Calculate dynamic threshold, very lenient for small regions
    helmet_area = helmet_region.shape[0] * helmet_region.shape[1]
    dynamic_threshold_percentage = 0.10 if helmet_area > 10000 else 0.05
    dynamic_threshold = int(helmet_area * dynamic_threshold_percentage)
    min_valid_threshold = max(20, int(helmet_area * 0.005))
    final_threshold = max(dynamic_threshold, min_valid_threshold)
    
    print(f"Helmet region area: {helmet_area}, Dynamic threshold: {final_threshold}")
    
    # Check pixel concentration (ensure colored pixels are not too sparse)
    if colored_pixels > 0:
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            largest_contour_area = max(cv2.contourArea(c) for c in contours)
            if largest_contour_area < 6:
                colored_pixels = 0
    
    # Display color mask for debugging
    cv2.imshow("Helmet Color Mask", mask)
    
    # Initial helmet detection based on color
    current_has_helmet = colored_pixels > final_threshold
    
    # Apply smoothing using helmet history, shorter for distant people
    if helmet_history is not None:
        history_limit = 3 if helmet_area < 10000 else 5
        helmet_history.append(1 if current_has_helmet else 0)
        if len(helmet_history) > history_limit:
            helmet_history.pop(0)
        return sum(helmet_history) > len(helmet_history) / 2
    
    return current_has_helmet

# Initialize counters and variables for the detection loop
frame_count = 0
no_helmet_violations = 0
start_time = time.time()
frame_skip = 1  # Process every frame
violation_logs = []  # Store timestamps of violations
helmet_histories = {}  # Dictionary to store helmet detection history per person

# Initialize helmet_count and no_helmet_count outside the loop for global access
helmet_count = 0
no_helmet_count = 0

# Assuming 'model' and 'cap' are defined elsewhere in your complete script.
# For example:
# model = YOLO('yolov8n.pt')
# cap = cv2.VideoCapture(0) # or 'path/to/your/video.mp4'

print("Starting detection. Press 'q' to quit.")

# Main real-time video processing loop
while True:
    ret, frame = cap.read()
    
    if not ret:
        print("End of stream or error.")
        break
    
    frame_count += 1
    if frame_count % frame_skip != 0:
        continue

    results = model(frame, stream=True, verbose=False)
    detected_persons_boxes = []

    # Reset counts for the current frame
    current_frame_helmet_count = 0
    current_frame_no_helmet_count = 0
    current_frame_violations = 0

    for r in results:
        boxes = r.boxes
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            
            if conf > 0.5 and cls == person_class_id:
                area = (x2 - x1) * (y2 - y1)
                if 5000 < area < 500000:
                    detected_persons_boxes.append((x1, y1, x2, y2))

    # Process each detected person
    for idx, (p_x1, p_y1, p_x2, p_y2) in enumerate(detected_persons_boxes):
        # Use unique identifier for each person (based on index in frame)
        person_id = f"person_{frame_count}_{idx}"
        if person_id not in helmet_histories:
            helmet_histories[person_id] = []
        
        # Check for helmet with history-based smoothing
        has_helmet = is_helmet_present(frame, p_x1, p_y1, p_x2, p_y2, helmet_histories[person_id])
        
        if has_helmet:
            current_frame_helmet_count += 1
            color = (255, 255, 255)  # White for "Helmet"
            label = "Helmet"
        else:
            current_frame_no_helmet_count += 1
            current_frame_violations += 1
            violation_logs.append(time.time())
            color = (42, 42, 165)  # Dark Brown for "NO HELMET!"
            label = "NO HELMET!"
        
        # Draw bounding box and label with thinner lines
        cv2.rectangle(frame, (p_x1, p_y1), (p_x2, p_y2), color, 1)  # Thickness reduced to 1
        # Modified line: Changed y-coordinate for text placement to be below the bounding box
        cv2.putText(frame, label, (p_x1, p_y2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

    no_helmet_violations += current_frame_violations
    helmet_count += current_frame_helmet_count
    no_helmet_count += current_frame_no_helmet_count

    # Display counts on frame
    cv2.putText(frame, f"With Helmet: {current_frame_helmet_count}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(frame, f"Without Helmet: {current_frame_no_helmet_count}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (42, 42, 165), 2)

    print(f"Persons detected: {len(detected_persons_boxes)}")

    cv2.imshow("Helmet Detection", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()

print("\nDetection process finished.")
print(f"Total frames processed: {frame_count}")
print(f"Total 'No Helmet' violations detected: {no_helmet_violations}")
print(f"Final count - With Helmet: {helmet_count}, Without Helmet: {no_helmet_count}")

if violation_logs:
    print("\n--- Violation Log ---")
    for i, timestamp in enumerate(violation_logs):
        print(f"Violation {i+1}: At {time.ctime(timestamp)}")
else:
    print("\nNo 'No Helmet' violations recorded during this session.")

print("\nProject execution complete.")