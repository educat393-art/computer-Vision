import cv2
import numpy as np

IMAGE_PATH = 'snapshot1.jpg'   
OUTPUT_IMAGE = 'birds_eye_view.jpg' 
SCALE = 50                         
PREVIEW_SIZE = 500

src_points = []
dist_points = []
live_warped_image = None

def get_perspective_points(event, x, y, flags, param):
    global src_points, img_clone
    
    if event == cv2.EVENT_LBUTTONDOWN:
        if len(src_points) < 4:
            src_points.append([x, y])
            print(f"Point {len(src_points)} added: ({x}, {y})")
            cv2.circle(img, (x, y), 5, (0, 255, 0), -1)
            cv2.imshow("Click 4 Points", img)
        else:
            print("You already have 4 points. Press 'c' to continue.")

# --- Mouse callback for the SECOND window (Distance Measurement) ---
def get_distance_points(event, x, y, flags, param):
    global dist_points, warped_image
    
    if event == cv2.EVENT_LBUTTONDOWN:
        # Add the clicked point
        dist_points.append((x, y))
        
        # Draw a red circle at the clicked point
        cv2.circle(warped_image, (x, y), 5, (0, 0, 255), -1)
        
        # If we have two points, calculate the distance
        if len(dist_points) == 2:
            p1 = dist_points[0]
            p2 = dist_points[1]
            
            # 1. Calculate pixel distance using Pythagorean theorem
            #    d = sqrt((x2-x1)^2 + (y2-y1)^2)
            pixel_distance = np.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)
            
            # 2. Convert pixel distance to real-world distance
            #    We defined our map as 50 pixels per meter
            real_distance_m = pixel_distance / SCALE
            
            print(f"\n--- Distance Calculated ---")
            print(f"Pixel distance: {pixel_distance:.2f} pixels")
            print(f"Real distance:  {real_distance_m:.2f} meters")
            
            # 3. Draw the line and text on the image
            cv2.line(warped_image, p1, p2, (0, 0, 255), 2)
            cv2.putText(warped_image, f"{real_distance_m:.2f} meters", (p1[0], p1[1] - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Reset points for next measurement
            dist_points = [] 
            
        cv2.imshow("Bird's Eye Map - Click two points to measure", warped_image)


img = cv2.imread(IMAGE_PATH)
if img is None:
    print(f"ERROR: Could not load image from {IMAGE_PATH}")
    exit()

img_clone = img.copy() 

cv2.namedWindow("Click 4 Points")
cv2.namedWindow("Live Bird's Eye Preview") # New window for the live view
cv2.setMouseCallback("Click 4 Points", get_perspective_points)

print("\n=== STAGE 1: CALIBRATION ===")
print("Click the 4 corners of your polygon (Top-Left, Top-Right, Bottom-Right, Bottom-Left)")
print("As you click the 4th point, a live preview will appear.")
print("Press 'c' to calculate. Press 'r' to reset.")

while True:
    
    # ----------------------------------------------------
    # NEW CODE FOR LIVE PREVIEW
    # ----------------------------------------------------
    if len(src_points) == 4:
        # 1. Define fixed destination points for the live preview
        src_points_np = np.float32(src_points)
        
        # Use a fixed size for the preview (e.g., 500x500)
        dst_points_preview = np.float32([
            [0, 0],
            [PREVIEW_SIZE - 1, 0],
            [PREVIEW_SIZE - 1, PREVIEW_SIZE - 1],
            [0, PREVIEW_SIZE - 1]
        ])
        
        # 2. Calculate the perspective matrix for the preview
        H_matrix_preview = cv2.getPerspectiveTransform(src_points_np, dst_points_preview)
        
        # 3. Apply the transformation
        live_warped_image = cv2.warpPerspective(img_clone, H_matrix_preview, (PREVIEW_SIZE, PREVIEW_SIZE))
        
        # 4. Show the live preview
        cv2.imshow("Live Bird's Eye Preview", live_warped_image)
    # ----------------------------------------------------
    
    cv2.imshow("Click 4 Points", img)
    key = cv2.waitKey(1) & 0xFF
    
    if key == ord("r"):
        print("Resetting points.")
        src_points = []
        img = img_clone.copy()
        cv2.imshow("Click 4 Points", img)
        cv2.destroyWindow("Live Bird's Eye Preview") # Close the preview window on reset
        cv2.namedWindow("Live Bird's Eye Preview") # Re-create it
        
    elif key == ord("c"):
        if len(src_points) == 4:
            print("Calculating perspective...")
            break
        else:
            print(f"You only have {len(src_points)} points. Please click 4.")
            
cv2.destroyAllWindows() # Now close both windows


try:
    # We ask for the dimensions AFTER the user has clicked the points
    real_width_m = float(input("\nEnter the REAL-WORLD width (in meters) of the polygon you just drew: "))
    real_length_m = float(input("Enter the REAL-WORLD length (in meters) of the polygon you just drew: "))
except ValueError:
    print("Invalid input. Please enter numbers (e.g., 12.5).")
    exit()
MAP_WIDTH = int(real_width_m * SCALE)
MAP_HEIGHT = int(real_length_m * SCALE)
print(f"Creating a map of {MAP_WIDTH}x{MAP_HEIGHT} pixels (at {SCALE} pixels/meter)")

src_points_np = np.float32(src_points)

dst_points_np = np.float32([
    [0, 0],
    [MAP_WIDTH - 1, 0],
    [MAP_WIDTH - 1, MAP_HEIGHT - 1],
    [0, MAP_HEIGHT - 1]
])

H_matrix = cv2.getPerspectiveTransform(src_points_np, dst_points_np)

warped_image = cv2.warpPerspective(img_clone, H_matrix, (MAP_WIDTH, MAP_HEIGHT))
cv2.imwrite(OUTPUT_IMAGE, warped_image)

print(f"SUCCESS! ✨ Saved new map to {OUTPUT_IMAGE}")

print("\n=== STAGE 2: MEASUREMENT ===")
print("A new window will open with your flat map.")
print("Click any two points on the map to measure the real-world distance.")
print("Press 'q' to quit.")

cv2.namedWindow("Bird's Eye Map - Click two points to measure")
cv2.setMouseCallback("Bird's Eye Map - Click two points to measure", get_distance_points)

while True:
    cv2.imshow("Bird's Eye Map - Click two points to measure", warped_image)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break

cv2.destroyAllWindows()
print("Program finished.")