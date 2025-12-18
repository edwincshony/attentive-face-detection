"""
Automated Test - Runs image demo automatically
"""

import cv2
import numpy as np
from attentiveness_detector import AttentivenessDetector
import time


def create_demo_face():
    """Create a realistic demo face image"""
    
    img = np.ones((480, 640, 3), dtype=np.uint8) * 240
    
    # Gradient background
    for i in range(480):
        color = int(220 + (i / 480) * 20)
        img[i, :] = [color, color - 10, color - 20]
    
    # Face
    face_center = (320, 240)
    face_radius = 100
    cv2.circle(img, face_center, face_radius, (220, 180, 150), -1)
    cv2.circle(img, face_center, face_radius, (180, 140, 110), 2)
    
    # Eyes
    left_eye = (face_center[0] - 35, face_center[1] - 20)
    right_eye = (face_center[0] + 35, face_center[1] - 20)
    
    cv2.ellipse(img, left_eye, (20, 12), 0, 0, 360, (255, 255, 255), -1)
    cv2.ellipse(img, right_eye, (20, 12), 0, 0, 360, (255, 255, 255), -1)
    cv2.circle(img, left_eye, 8, (50, 50, 50), -1)
    cv2.circle(img, right_eye, 8, (50, 50, 50), -1)
    
    # Eyebrows
    cv2.ellipse(img, (left_eye[0], left_eye[1] - 18), (25, 5), 0, 0, 180, (100, 70, 50), 2)
    cv2.ellipse(img, (right_eye[0], right_eye[1] - 18), (25, 5), 0, 0, 180, (100, 70, 50), 2)
    
    # Nose
    nose_tip = (face_center[0], face_center[1] + 15)
    cv2.line(img, (nose_tip[0], nose_tip[1] - 25), nose_tip, (180, 140, 110), 2)
    
    # Mouth
    cv2.ellipse(img, (face_center[0], face_center[1] + 35), (30, 20), 0, 0, 180, (150, 100, 80), 2)
    
    cv2.putText(img, "DEMO: Simulated Student Face", (150, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 50, 50), 2)
    
    return img


print("=" * 60)
print("Attentiveness Detection - Automated Demo")
print("=" * 60)
print("\nGenerating demo face...")

demo_img = create_demo_face()
cv2.imwrite("demo_face.jpg", demo_img)
print("✓ Saved: demo_face.jpg")

print("\nInitializing detector...")
detector = AttentivenessDetector()

print("✓ Detector initialized")
print("\nProcessing demo image...\n")

for i in range(5):
    img = demo_img.copy()
    noise = np.random.randint(-5, 5, img.shape, dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    annotated_img, metrics = detector.process_frame(img)
    
    status = "ATTENTIVE" if metrics['attentive'] else "NOT ATTENTIVE"
    print(f"Frame {i+1}/5: {status}")
    print(f"  Face: {metrics['face_detected']}, EAR: {metrics['ear']:.3f}")
    
    if i == 4:
        cv2.imwrite("demo_output.jpg", annotated_img)

print("\n✓ Saved: demo_output.jpg")

detector.release()

print("\n" + "=" * 60)
print("Demo completed successfully!")
print("\nGenerated files:")
print("  - demo_face.jpg (input)")
print("  - demo_output.jpg (with annotations)")
print("\nTo run with webcam:")
print("  python attentiveness_detector.py")
print("=" * 60)
