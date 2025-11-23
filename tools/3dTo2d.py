import cv2
import numpy as np

IMAGE_PATH = 'snapshot.jpg'
OUTPUT_IMAGE = 'flattened.jpg'
MAP_WIDTH = 600
MAP_HEIGHT = 800

src_points = []

def get_mouse_clicks(event, x, y, flags, param):
    global src_points
    
    if event == cv2.EVENT_LBUTTONDOWN:
        if len(src_points) < 4:
            src_points.append([x, y])
            print(f"Point {len(src_points)} added: ({x}, {y})")
            
            cv2.circle(img, (x, y), 5, (0, 255, 0), -1)
            cv2.imshow("Click 4 Points", img)
        else:
            print("You already have 4 points. Press 'c' to continue.")

img = cv2.imread(IMAGE_PATH)
if img is None:
    print(f"ERROR: Could not load image from {IMAGE_PATH}")
else:
    img_clone = img.copy()
    
    cv2.namedWindow("Click 4 Points")
    cv2.setMouseCallback("Click 4 Points", get_mouse_clicks)
    
    print("Welcome! Please click the 4 corners of the road in this order:")
    print("1: Top-Left  ->  2: Top-Right  ->  3: Bottom-Right  ->  4: Bottom-Left")
    print("Press 'c' to calculate the map.")
    print("Press 'r' to reset your points.")
    
    while True:
        cv2.imshow("Click 4 Points", img)
        key = cv2.waitKey(1) & 0xFF

        if key == ord("r"):
            print("Resetting points. Please click 4 new points.")
            src_points = []
            img = img_clone.copy()
            cv2.imshow("Click 4 Points", img)

        elif key == ord("c"):
            if len(src_points) == 4:
                print("Calculating perspective transform...")
                break
            else:
                print(f"You only have {len(src_points)} points. Please click 4 points first.")

    cv2.destroyAllWindows()
    
    src_points_np = np.float32(src_points)

    dst_points = np.float32([
        [0, 0],
        [MAP_WIDTH, 0],
        [MAP_WIDTH, MAP_HEIGHT],
        [0, MAP_HEIGHT]
    ])
    
    
    H_matrix = cv2.getPerspectiveTransform(src_points_np, dst_points)
    
    warped_image = cv2.warpPerspective(img_clone, H_matrix, (MAP_WIDTH, MAP_HEIGHT))
    
    cv2.imwrite(OUTPUT_IMAGE, warped_image)
    print(f"SUCCESS! ✨ Saved new map to {OUTPUT_IMAGE}")