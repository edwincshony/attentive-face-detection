"""
Student Attentiveness Detection System - Demo Version
This version can work with both webcam and static images for testing
"""

import cv2
import numpy as np
from typing import Tuple, Optional
import time

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except (ImportError, AttributeError):
    MEDIAPIPE_AVAILABLE = False
    print("Warning: MediaPipe not fully available. Using fallback mode.")


class AttentivenessDetector:
    """Detects student attentiveness from webcam/video feed"""
    
    # Eye landmarks indices for MediaPipe Face Mesh
    LEFT_EYE_INDICES = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE_INDICES = [362, 385, 387, 263, 373, 380]
    
    def __init__(self, 
                 ear_threshold: float = 0.25,
                 head_pose_threshold: float = 25.0,
                 consecutive_frames: int = 3):
        """Initialize the attentiveness detector"""
        
        self.ear_threshold = ear_threshold
        self.head_pose_threshold = head_pose_threshold
        self.consecutive_frames = consecutive_frames
        
        # Initialize MediaPipe Face Mesh if available
        if MEDIAPIPE_AVAILABLE:
            try:
                self.mp_face_mesh = mp.solutions.face_mesh
                self.face_mesh = self.mp_face_mesh.FaceMesh(
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                )
                self.using_mediapipe = True
            except Exception as e:
                print(f"Error initializing MediaPipe: {e}")
                self.using_mediapipe = False
                self._init_fallback()
        else:
            self.using_mediapipe = False
            self._init_fallback()
        
        # State tracking
        self.frame_counter = 0
        self.is_attentive = True
        self.attention_start_time = time.time()
        self.inattentive_start_time = None
        
    def _init_fallback(self):
        """Initialize fallback face detection using Haar Cascades"""
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        print("Using OpenCV Haar Cascades for face detection")
    
    def calculate_ear(self, eye_landmarks: np.ndarray) -> float:
        """Calculate Eye Aspect Ratio (EAR)"""
        A = np.linalg.norm(eye_landmarks[1] - eye_landmarks[5])
        B = np.linalg.norm(eye_landmarks[2] - eye_landmarks[4])
        C = np.linalg.norm(eye_landmarks[0] - eye_landmarks[3])
        ear = (A + B) / (2.0 * C + 1e-6)
        return ear
    
    def get_eye_landmarks(self, landmarks, indices, img_w, img_h) -> np.ndarray:
        """Extract eye landmark coordinates"""
        coords = []
        for idx in indices:
            landmark = landmarks[idx]
            x = int(landmark.x * img_w)
            y = int(landmark.y * img_h)
            coords.append([x, y])
        return np.array(coords)
    
    def estimate_head_pose(self, landmarks, img_w, img_h) -> Tuple[float, float, float]:
        """Estimate head pose angles (pitch, yaw, roll)"""
        
        # 3D model points
        model_points = np.array([
            (0.0, 0.0, 0.0),             # Nose tip
            (0.0, -330.0, -65.0),        # Chin
            (-225.0, 170.0, -135.0),     # Left eye left corner
            (225.0, 170.0, -135.0),      # Right eye right corner
            (-150.0, -150.0, -125.0),    # Left mouth corner
            (150.0, -150.0, -125.0)      # Right mouth corner
        ])
        
        # 2D image points from landmarks
        image_points = np.array([
            (landmarks[1].x * img_w, landmarks[1].y * img_h),
            (landmarks[152].x * img_w, landmarks[152].y * img_h),
            (landmarks[33].x * img_w, landmarks[33].y * img_h),
            (landmarks[263].x * img_w, landmarks[263].y * img_h),
            (landmarks[61].x * img_w, landmarks[61].y * img_h),
            (landmarks[291].x * img_w, landmarks[291].y * img_h)
        ], dtype="double")
        
        # Camera internals
        focal_length = img_w
        center = (img_w / 2, img_h / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype="double")
        
        dist_coeffs = np.zeros((4, 1))
        
        success, rotation_vector, translation_vector = cv2.solvePnP(
            model_points, image_points, camera_matrix, dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE
        )
        
        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        pose_matrix = cv2.hconcat((rotation_matrix, translation_vector))
        _, _, _, _, _, _, euler_angles = cv2.decomposeProjectionMatrix(pose_matrix)
        
        pitch = euler_angles[0][0]
        yaw = euler_angles[1][0]
        roll = euler_angles[2][0]
        
        return pitch, yaw, roll
    
    def process_frame_fallback(self, frame: np.ndarray) -> Tuple[np.ndarray, dict]:
        """Process frame using Haar Cascades fallback"""
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        metrics = {
            'face_detected': False,
            'ear': 0.0,
            'pitch': 0.0,
            'yaw': 0.0,
            'roll': 0.0,
            'attentive': False,
            'attention_duration': 0,
            'inattention_duration': 0,
            'eyes_detected': 0
        }
        
        if len(faces) > 0:
            (x, y, w, h) = faces[0]
            metrics['face_detected'] = True
            
            # Draw face rectangle
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            # Detect eyes in face region
            roi_gray = gray[y:y+h, x:x+w]
            eyes = self.eye_cascade.detectMultiScale(roi_gray, 1.1, 5)
            
            metrics['eyes_detected'] = len(eyes)
            
            # Draw eyes
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (0, 255, 0), 2)
            
            # Simple attentiveness logic: face detected + at least 1 eye detected
            is_currently_attentive = len(eyes) >= 1
            
            # Estimate EAR based on eye count (simplified)
            metrics['ear'] = 0.3 if len(eyes) >= 2 else (0.15 if len(eyes) == 1 else 0.1)
            
            # Update state
            if is_currently_attentive:
                self.frame_counter = min(self.frame_counter + 1, self.consecutive_frames)
            else:
                self.frame_counter = max(self.frame_counter - 1, -self.consecutive_frames)
            
            if self.frame_counter >= self.consecutive_frames:
                if not self.is_attentive:
                    self.attention_start_time = time.time()
                    self.inattentive_start_time = None
                self.is_attentive = True
            elif self.frame_counter <= -self.consecutive_frames:
                if self.is_attentive:
                    self.inattentive_start_time = time.time()
                self.is_attentive = False
            
            metrics['attentive'] = self.is_attentive
            
            if self.is_attentive:
                metrics['attention_duration'] = time.time() - self.attention_start_time
            else:
                if self.inattentive_start_time:
                    metrics['inattention_duration'] = time.time() - self.inattentive_start_time
        else:
            # No face detected
            self.frame_counter = max(self.frame_counter - 1, -self.consecutive_frames)
            if self.frame_counter <= -self.consecutive_frames:
                if self.is_attentive:
                    self.inattentive_start_time = time.time()
                self.is_attentive = False
            
            if not self.is_attentive and self.inattentive_start_time:
                metrics['inattention_duration'] = time.time() - self.inattentive_start_time
        
        return frame, metrics
    
    def process_frame_mediapipe(self, frame: np.ndarray) -> Tuple[np.ndarray, dict]:
        """Process frame using MediaPipe"""
        
        img_h, img_w = frame.shape[:2]
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        results = self.face_mesh.process(rgb_frame)
        
        metrics = {
            'face_detected': False,
            'ear': 0.0,
            'pitch': 0.0,
            'yaw': 0.0,
            'roll': 0.0,
            'attentive': False,
            'attention_duration': 0,
            'inattention_duration': 0
        }
        
        if results.multi_face_landmarks:
            face_landmarks = results.multi_face_landmarks[0]
            landmarks = face_landmarks.landmark
            
            metrics['face_detected'] = True
            
            # Calculate EAR
            left_eye = self.get_eye_landmarks(landmarks, self.LEFT_EYE_INDICES, img_w, img_h)
            right_eye = self.get_eye_landmarks(landmarks, self.RIGHT_EYE_INDICES, img_w, img_h)
            
            left_ear = self.calculate_ear(left_eye)
            right_ear = self.calculate_ear(right_eye)
            avg_ear = (left_ear + right_ear) / 2.0
            
            # Estimate head pose
            pitch, yaw, roll = self.estimate_head_pose(landmarks, img_w, img_h)
            
            metrics['ear'] = avg_ear
            metrics['pitch'] = pitch
            metrics['yaw'] = yaw
            metrics['roll'] = roll
            
            # Check attentiveness
            is_currently_attentive = (avg_ear > self.ear_threshold and
                                     abs(yaw) < self.head_pose_threshold and
                                     abs(pitch) < self.head_pose_threshold)
            
            # Update state
            if is_currently_attentive:
                self.frame_counter = min(self.frame_counter + 1, self.consecutive_frames)
            else:
                self.frame_counter = max(self.frame_counter - 1, -self.consecutive_frames)
            
            if self.frame_counter >= self.consecutive_frames:
                if not self.is_attentive:
                    self.attention_start_time = time.time()
                    self.inattentive_start_time = None
                self.is_attentive = True
            elif self.frame_counter <= -self.consecutive_frames:
                if self.is_attentive:
                    self.inattentive_start_time = time.time()
                self.is_attentive = False
            
            metrics['attentive'] = self.is_attentive
            
            if self.is_attentive:
                metrics['attention_duration'] = time.time() - self.attention_start_time
            else:
                if self.inattentive_start_time:
                    metrics['inattention_duration'] = time.time() - self.inattentive_start_time
            
            # Draw eye landmarks
            cv2.polylines(frame, [left_eye], True, (0, 255, 0), 1)
            cv2.polylines(frame, [right_eye], True, (0, 255, 0), 1)
        else:
            self.frame_counter = max(self.frame_counter - 1, -self.consecutive_frames)
            if self.frame_counter <= -self.consecutive_frames:
                if self.is_attentive:
                    self.inattentive_start_time = time.time()
                self.is_attentive = False
            
            if not self.is_attentive and self.inattentive_start_time:
                metrics['inattention_duration'] = time.time() - self.inattentive_start_time
        
        return frame, metrics
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, dict]:
        """Process a single frame and detect attentiveness"""
        
        if self.using_mediapipe:
            frame, metrics = self.process_frame_mediapipe(frame)
        else:
            frame, metrics = self.process_frame_fallback(frame)
        
        frame = self.draw_annotations(frame, metrics)
        return frame, metrics
    
    def draw_annotations(self, frame: np.ndarray, metrics: dict) -> np.ndarray:
        """Draw visual annotations on the frame"""
        
        # Determine status color
        if metrics['attentive']:
            status_color = (0, 255, 0)  # Green
            status_text = "ATTENTIVE"
        else:
            status_color = (0, 0, 255)  # Red
            status_text = "NOT ATTENTIVE"
        
        # Draw status box
        cv2.rectangle(frame, (10, 10), (350, 180), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (350, 180), status_color, 2)
        
        # Draw status text
        cv2.putText(frame, status_text, (20, 45), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, status_color, 2)
        
        # Draw metrics
        y_offset = 80
        cv2.putText(frame, f"Face: {'Yes' if metrics['face_detected'] else 'No'}", 
                   (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        y_offset += 25
        cv2.putText(frame, f"EAR: {metrics['ear']:.3f}", (20, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        if self.using_mediapipe:
            y_offset += 25
            cv2.putText(frame, f"Yaw: {metrics['yaw']:.1f} deg", (20, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            y_offset += 25
            cv2.putText(frame, f"Pitch: {metrics['pitch']:.1f} deg", (20, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        y_offset = 155
        if metrics['attentive']:
            duration = metrics['attention_duration']
            cv2.putText(frame, f"Attentive: {duration:.1f}s", (20, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        else:
            duration = metrics['inattention_duration']
            cv2.putText(frame, f"Inattentive: {duration:.1f}s", (20, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def release(self):
        """Release resources"""
        if self.using_mediapipe:
            self.face_mesh.close()


def main():
    """Main function to run the attentiveness detector"""
    
    VIDEO_SOURCE = 0  # 0 for webcam, or path to video file
    
    print("=" * 60)
    print("Student Attentiveness Detection System")
    print("=" * 60)
    print("\nInitializing...")
    
    # Initialize detector
    detector = AttentivenessDetector(
        ear_threshold=0.25,
        head_pose_threshold=25.0,
        consecutive_frames=3
    )
    
    # Open video capture
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    
    if not cap.isOpened():
        print("Error: Could not open video source")
        print("Please ensure:")
        print("  1. Webcam is connected")
        print("  2. No other application is using the webcam")
        print("  3. You have permission to access the webcam")
        return
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("\nStarting detection...")
    print("Press 'q' to quit")
    print("Press 's' to save current frame")
    print("-" * 60)
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("End of video or cannot read frame")
                break
            
            frame_count += 1
            
            # Process frame
            annotated_frame, metrics = detector.process_frame(frame)
            
            # Display frame
            cv2.imshow('Student Attentiveness Detection', annotated_frame)
            
            # Print metrics every 30 frames
            if frame_count % 30 == 0:
                status = "ATTENTIVE" if metrics['attentive'] else "NOT ATTENTIVE"
                print(f"Frame {frame_count}: {status} | EAR: {metrics['ear']:.3f}")
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("\nExiting...")
                break
            elif key == ord('s'):
                filename = f"attentiveness_frame_{frame_count}.jpg"
                cv2.imwrite(filename, annotated_frame)
                print(f"Saved frame to {filename}")
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        detector.release()
        
        print("\n" + "=" * 60)
        print(f"Total frames processed: {frame_count}")
        print("Session completed")
        print("=" * 60)


if __name__ == "__main__":
    main()
