"""
Quick Test Script for Attentiveness Detection System
This script provides a simple way to test if all dependencies are installed correctly
"""

import sys

def test_imports():
    """Test if all required libraries are installed"""
    
    print("Testing imports...")
    print("-" * 60)
    
    try:
        import cv2
        print(f"✓ OpenCV version: {cv2.__version__}")
    except ImportError as e:
        print(f"✗ OpenCV import failed: {e}")
        return False
    
    try:
        import mediapipe as mp
        print(f"✓ MediaPipe version: {mp.__version__}")
    except ImportError as e:
        print(f"✗ MediaPipe import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✓ NumPy version: {np.__version__}")
    except ImportError as e:
        print(f"✗ NumPy import failed: {e}")
        return False
    
    print("-" * 60)
    print("✓ All dependencies installed successfully!")
    return True


def test_camera():
    """Test if camera is accessible"""
    
    print("\nTesting camera access...")
    print("-" * 60)
    
    import cv2
    
    cap = cv2.VideoCapture(0)
    
    if cap.isOpened():
        print("✓ Camera is accessible")
        ret, frame = cap.read()
        if ret:
            print(f"✓ Camera resolution: {frame.shape[1]}x{frame.shape[0]}")
        cap.release()
        return True
    else:
        print("✗ Camera not accessible")
        print("  This may be normal if no webcam is connected")
        return False


def test_mediapipe():
    """Test MediaPipe face mesh initialization"""
    
    print("\nTesting MediaPipe Face Mesh...")
    print("-" * 60)
    
    try:
        import mediapipe as mp
        
        mp_face_mesh = mp.solutions.face_mesh
        face_mesh = mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        print("✓ MediaPipe Face Mesh initialized successfully")
        face_mesh.close()
        return True
    except Exception as e:
        print(f"✗ MediaPipe initialization failed: {e}")
        return False


def main():
    """Run all tests"""
    
    print("=" * 60)
    print("Attentiveness Detection System - Test Suite")
    print("=" * 60)
    print()
    
    results = []
    
    # Test 1: Import test
    results.append(("Imports", test_imports()))
    
    if results[0][1]:
        # Test 2: Camera test
        results.append(("Camera", test_camera()))
        
        # Test 3: MediaPipe test
        results.append(("MediaPipe", test_mediapipe()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:.<40} {status}")
    
    print("=" * 60)
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n✓ All tests passed! System is ready to use.")
        print("\nTo run the attentiveness detector, execute:")
        print("  python attentiveness_detector.py")
    else:
        print("\n✗ Some tests failed. Please check the errors above.")
        print("Note: Camera test failure is acceptable if no webcam is connected.")
    
    print()


if __name__ == "__main__":
    main()
