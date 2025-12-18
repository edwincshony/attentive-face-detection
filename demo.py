"""
Demo Script - Test Attentiveness Detection with Generated Demo Image
This script demonstrates the system without requiring a webcam
"""

import cv2
import numpy as np
from attentiveness_detector import AttentivenessDetector
import time


def create_demo_image():
    """Create a demo image with a simple face representation"""
    
    # Create blank canvas
    img = np.ones((480, 640, 3), dtype=np.uint8) * 240
    
    # Add gradient background
    for i in range(480):
        color = int(220 + (i / 480) * 20)
        img[i, :] = [color, color - 10, color - 20]
    
    # Simple face representation (circle)
    face_center = (320, 240)
    face_radius = 100
    
    # Face
    cv2.circle(img, face_center, face_radius, (220, 180, 150), -1)
    cv2.circle(img, face_center, face_radius, (180, 140, 110), 2)
    
    # Eyes
    left_eye_center = (face_center[0] - 35, face_center[1] - 20)
    right_eye_center = (face_center[0] + 35, face_center[1] - 20)
    
    # Eye whites
    cv2.ellipse(img, left_eye_center, (20, 12), 0, 0, 360, (255, 255, 255), -1)
    cv2.ellipse(img, right_eye_center, (20, 12), 0, 0, 360, (255, 255, 255), -1)
    
    # Pupils
    cv2.circle(img, left_eye_center, 8, (50, 50, 50), -1)
    cv2.circle(img, right_eye_center, 8, (50, 50, 50), -1)
    
    # Eyebrows
    cv2.ellipse(img, (left_eye_center[0], left_eye_center[1] - 18), 
                (25, 5), 0, 0, 180, (100, 70, 50), 2)
    cv2.ellipse(img, (right_eye_center[0], right_eye_center[1] - 18), 
                (25, 5), 0, 0, 180, (100, 70, 50), 2)
    
    # Nose
    nose_tip = (face_center[0], face_center[1] + 15)
    cv2.line(img, (nose_tip[0], nose_tip[1] - 25), nose_tip, (180, 140, 110), 2)
    
    # Mouth (smile)
    cv2.ellipse(img, (face_center[0], face_center[1] + 35), 
                (30, 20), 0, 0, 180, (150, 100, 80), 2)
    
    # Add text
    cv2.putText(img, "DEMO: Simulated Student Face", (150, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 50, 50), 2)
    
    cv2.putText(img, "This is a demo image for testing", (180, 430),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 1)
    
    return img


def run_demo_with_image():
    """Run demo with a simulated image"""
    
    print("=" * 60)
    print("Attentiveness Detection - IMAGE DEMO MODE")
    print("=" * 60)
    print("\nThis demo shows how the system works without a webcam.")
    print("It uses a simple generated face image.")
    print("\nNote: For best results, use with a real webcam!")
    print("-" * 60)
    
    # Create demo image
    demo_img = create_demo_image()
    
    # Save demo image
    cv2.imwrite("demo_face.jpg", demo_img)
    print("\n✓ Generated demo face image: demo_face.jpg")
    
    # Initialize detector
    print("✓ Initializing detector...")
    detector = AttentivenessDetector()
    
    # Process the demo image
    print("✓ Processing image...\n")
    
    # Simulate multiple frames with slight variations
    for i in range(10):
        # Create slight variations
        img = demo_img.copy()
        
        # Add some noise to simulate video
        noise = np.random.randint(-5, 5, img.shape, dtype=np.int16)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        # Process frame
        annotated_img, metrics = detector.process_frame(img)
        
        # Display results
        status = "ATTENTIVE" if metrics['attentive'] else "NOT ATTENTIVE"
        print(f"Frame {i+1}: {status}")
        print(f"  - Face Detected: {metrics['face_detected']}")
        print(f"  - EAR: {metrics['ear']:.3f}")
        
        if i == 9:  # Save last frame
            cv2.imwrite("demo_output.jpg", annotated_img)
            print(f"\n✓ Saved annotated output: demo_output.jpg")
        
        time.sleep(0.1)
    
    detector.release()
    
    print("\n" + "=" * 60)
    print("Demo completed!")
    print("\nTo run with your webcam, execute:")
    print("  python attentiveness_detector.py")
    print("=" * 60)


def run_demo_with_webcam():
    """Run a quick demo with webcam (5 seconds)"""
    
    print("=" * 60)
    print("Attentiveness Detection - WEBCAM DEMO MODE")
    print("=" * 60)
    print("\nRunning 5-second demo with webcam...")
    print("Press 'q' to quit early")
    print("-" * 60)
    
    detector = AttentivenessDetector()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("\n✗ Webcam not accessible. Running image demo instead...\n")
        cap.release()
        detector.release()
        run_demo_with_image()
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    start_time = time.time()
    frame_count = 0
    
    print("\n✓ Webcam detected. Starting demo...")
    
    try:
        while time.time() - start_time < 5:  # 5 second demo
            ret, frame = cap.read()
            
            if not ret:
                break
            
            frame_count += 1
            annotated_frame, metrics = detector.process_frame(frame)
            
            cv2.imshow('Demo - Press Q to quit', annotated_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    except KeyboardInterrupt:
        pass
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        detector.release()
        
        print(f"\n✓ Processed {frame_count} frames in 5 seconds")
        print(f"✓ Average FPS: {frame_count/5:.1f}")
        print("\n" + "=" * 60)
        print("Demo completed!")
        print("\nFor full system, run:")
        print("  python attentiveness_detector.py")
        print("=" * 60)


def show_menu():
    """Show demo menu"""
    
    print("\n" + "=" * 60)
    print("Student Attentiveness Detection - DEMO")
    print("=" * 60)
    print("\nChoose demo mode:")
    print("  1. Image Demo (no webcam required)")
    print("  2. Webcam Demo (5 seconds)")
    print("  3. Exit")
    print("-" * 60)
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == '1':
        run_demo_with_image()
    elif choice == '2':
        run_demo_with_webcam()
    elif choice == '3':
        print("\nExiting demo. Goodbye!")
    else:
        print("\nInvalid choice. Please run again.")


if __name__ == "__main__":
    show_menu()
