"""
Create a visual diagram explaining the attentiveness detection system
"""

import cv2
import numpy as np


def create_system_diagram():
    """Create a visual flowchart of the system"""
    
    # Create canvas
    width, height = 1200, 800
    img = np.ones((height, width, 3), dtype=np.uint8) * 255
    
    # Colors
    blue = (200, 100, 50)
    green = (100, 200, 100)
    red = (100, 100, 200)
    gray = (200, 200, 200)
    black = (0, 0, 0)
    
    # Title
    cv2.putText(img, "Student Attentiveness Detection System", (200, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, black, 2)
    
    # Step 1: Input
    cv2.rectangle(img, (50, 100), (350, 180), blue, -1)
    cv2.putText(img, "1. VIDEO INPUT", (100, 145),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(img, "Webcam / Video File", (90, 170),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Arrow
    cv2.arrowedLine(img, (200, 180), (200, 230), black, 2)
    
    # Step 2: Face Detection
    cv2.rectangle(img, (50, 230), (350, 310), green, -1)
    cv2.putText(img, "2. FACE DETECTION", (80, 270),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, black, 2)
    cv2.putText(img, "MediaPipe / Haar Cascade", (70, 295),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    
    # Arrow
    cv2.arrowedLine(img, (200, 310), (200, 360), black, 2)
    
    # Step 3: Feature Extraction (split)
    cv2.rectangle(img, (50, 360), (350, 490), gray, -1)
    cv2.putText(img, "3. FEATURE EXTRACTION", (60, 395),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, black, 2)
    
    # Sub-features
    cv2.rectangle(img, (70, 410), (190, 470), (220, 220, 255), -1)
    cv2.putText(img, "Eye Aspect", (80, 435),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    cv2.putText(img, "Ratio (EAR)", (80, 455),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    
    cv2.rectangle(img, (210, 410), (330, 470), (255, 220, 220), -1)
    cv2.putText(img, "Head Pose", (220, 435),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    cv2.putText(img, "Estimation", (220, 455),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    
    # Arrow
    cv2.arrowedLine(img, (200, 490), (200, 540), black, 2)
    
    # Step 4: Classification
    cv2.rectangle(img, (50, 540), (350, 620), (150, 150, 255), -1)
    cv2.putText(img, "4. CLASSIFICATION", (80, 585),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, black, 2)
    cv2.putText(img, "Attentive / Not Attentive", (70, 605),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    
    # Arrow
    cv2.arrowedLine(img, (200, 620), (200, 670), black, 2)
    
    # Step 5: Output
    cv2.rectangle(img, (50, 670), (350, 750), red, -1)
    cv2.putText(img, "5. VISUAL OUTPUT", (90, 715),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(img, "Overlay + Metrics Display", (70, 735),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Right side - Metrics explanation
    x_offset = 450
    
    cv2.putText(img, "KEY METRICS", (x_offset + 100, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, black, 2)
    
    # EAR
    cv2.rectangle(img, (x_offset, 150), (x_offset + 700, 250), (240, 240, 240), -1)
    cv2.rectangle(img, (x_offset, 150), (x_offset + 700, 250), black, 2)
    cv2.putText(img, "Eye Aspect Ratio (EAR)", (x_offset + 20, 180),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, black, 2)
    cv2.putText(img, "Measures: Eye openness", (x_offset + 20, 205),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    cv2.putText(img, "Threshold: > 0.25 = Eyes Open", (x_offset + 20, 225),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, green, 1)
    cv2.putText(img, "          < 0.25 = Eyes Closed", (x_offset + 20, 242),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, red, 1)
    
    # Head Pose
    cv2.rectangle(img, (x_offset, 270), (x_offset + 700, 390), (240, 240, 240), -1)
    cv2.rectangle(img, (x_offset, 270), (x_offset + 700, 390), black, 2)
    cv2.putText(img, "Head Pose Estimation", (x_offset + 20, 300),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, black, 2)
    cv2.putText(img, "Yaw: Horizontal rotation (left/right)", (x_offset + 20, 325),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    cv2.putText(img, "Pitch: Vertical rotation (up/down)", (x_offset + 20, 345),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    cv2.putText(img, "Threshold: < 25 degrees = Forward-facing", (x_offset + 20, 370),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, green, 1)
    
    # Classification Logic
    cv2.rectangle(img, (x_offset, 410), (x_offset + 700, 530), (240, 240, 240), -1)
    cv2.rectangle(img, (x_offset, 410), (x_offset + 700, 530), black, 2)
    cv2.putText(img, "Classification Logic", (x_offset + 20, 440),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, black, 2)
    cv2.putText(img, "ATTENTIVE:", (x_offset + 20, 470),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, green, 2)
    cv2.putText(img, "Eyes Open AND Head Forward", (x_offset + 200, 470),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    cv2.putText(img, "NOT ATTENTIVE:", (x_offset + 20, 500),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, red, 2)
    cv2.putText(img, "Eyes Closed OR Head Turned", (x_offset + 200, 500),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, black, 1)
    
    # Usage
    cv2.rectangle(img, (x_offset, 550), (x_offset + 700, 750), (240, 255, 240), -1)
    cv2.rectangle(img, (x_offset, 550), (x_offset + 700, 750), black, 2)
    cv2.putText(img, "HOW TO USE", (x_offset + 220, 580),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, black, 2)
    
    cv2.putText(img, "1. Install: pip install opencv-python mediapipe numpy",
                (x_offset + 20, 620), cv2.FONT_HERSHEY_SIMPLEX, 0.45, black, 1)
    cv2.putText(img, "2. Demo: python run_demo.py",
                (x_offset + 20, 650), cv2.FONT_HERSHEY_SIMPLEX, 0.45, black, 1)
    cv2.putText(img, "3. Webcam: python attentiveness_detector.py",
                (x_offset + 20, 680), cv2.FONT_HERSHEY_SIMPLEX, 0.45, black, 1)
    cv2.putText(img, "4. Controls: Press 'q' to quit, 's' to save frame",
                (x_offset + 20, 710), cv2.FONT_HERSHEY_SIMPLEX, 0.45, black, 1)
    
    return img


# Create and save diagram
print("Creating system diagram...")
diagram = create_system_diagram()
cv2.imwrite("system_diagram.png", diagram)
print("✓ Saved: system_diagram.png")
print("\nThis diagram explains how the system works!")
