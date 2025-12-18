# Student Attentiveness Detection System - Usage Guide

## Quick Start

### Step 1: Install Dependencies
```bash
pip install opencv-python mediapipe numpy
```

### Step 2: Run the System
```bash
python attentiveness_detector.py
```

### Step 3: Test the Installation (Optional)
```bash
python test_system.py
```

---

## System Overview

This system uses computer vision to detect whether a student is attentive based on:
- **Face Detection**: Is the student's face visible?
- **Eye Monitoring**: Are the eyes open (Eye Aspect Ratio)?
- **Head Pose**: Is the head facing forward?

---

## How Attentiveness is Determined

### Primary Method (MediaPipe)
When MediaPipe is available, the system uses:

1. **Eye Aspect Ratio (EAR)**
   - Measures eye openness
   - Threshold: > 0.25 = eyes open
   - < 0.25 = eyes closed or drowsy

2. **Head Pose Estimation**
   - Yaw: left/right head rotation
   - Pitch: up/down head rotation
   - Threshold: < 25° from center = facing forward

3. **Combined Logic**
   - **ATTENTIVE** = Eyes open AND head forward
   - **NOT ATTENTIVE** = Eyes closed OR head turned away

### Fallback Method (OpenCV Haar Cascades)
When MediaPipe is not available:

1. **Face Detection**
   - Uses Haar Cascade classifier

2. **Eye Detection**
   - Detects eyes within face region
   - At least 1 eye = potentially attentive
   - 2 eyes = more reliably attentive

---

## Controls and Interface

### Keyboard Controls
- **'q'**: Quit the application
- **'s'**: Save current frame as image
- **Ctrl+C**: Emergency stop

### On-Screen Display

The interface shows:

```
┌─────────────────────────────────┐
│ ATTENTIVE / NOT ATTENTIVE       │  ← Status (Green/Red)
│                                 │
│ Face: Yes/No                    │  ← Face detected?
│ EAR: 0.XXX                      │  ← Eye aspect ratio
│ Yaw: XX.X deg                   │  ← Head rotation (L/R)
│ Pitch: XX.X deg                 │  ← Head rotation (U/D)
│ Attentive: XX.Xs                │  ← Duration in state
└─────────────────────────────────┘
```

---

## Configuration and Customization

### Adjustable Parameters

Edit these values in `attentiveness_detector.py`:

```python
detector = AttentivenessDetector(
    ear_threshold=0.25,           # Eye Aspect Ratio threshold
    head_pose_threshold=25.0,     # Head angle threshold (degrees)
    consecutive_frames=3          # Frames to confirm state change
)
```

### Parameter Tuning Guide

**ear_threshold (default: 0.25)**
- Lower value (0.20): Stricter - requires very open eyes
- Higher value (0.30): More lenient - allows slightly closed eyes
- Typical range: 0.20 - 0.35

**head_pose_threshold (default: 25.0)**
- Lower value (15.0): Stricter - student must face directly forward
- Higher value (35.0): More lenient - allows more head movement
- Typical range: 15.0 - 40.0 degrees

**consecutive_frames (default: 3)**
- Lower value (1): More responsive but may have false positives
- Higher value (5): More stable but slower to respond
- Typical range: 1 - 10 frames
- At 30 FPS: 3 frames = 0.1 seconds delay

---

## Use Cases and Applications

### 1. Online Learning
- Monitor student engagement during virtual classes
- Provide feedback to instructors about class attention levels
- Identify when students need breaks

### 2. Self-Study Sessions
- Personal productivity tool
- Track focus time and breaks
- Build better study habits

### 3. Educational Research
- Collect data on learning patterns
- Analyze correlation between attentiveness and performance
- Study optimal lesson lengths

### 4. Driver Safety (with modifications)
- Detect drowsy driving
- Alert system for fatigue detection

---

## Using Different Video Sources

### Webcam (Default)
```python
VIDEO_SOURCE = 0  # Primary webcam
# or
VIDEO_SOURCE = 1  # Secondary webcam
```

### Video File
```python
VIDEO_SOURCE = "path/to/video.mp4"
VIDEO_SOURCE = r"C:\Users\edwin\Videos\lecture.mp4"  # Windows path
```

### IP Camera / RTSP Stream
```python
VIDEO_SOURCE = "rtsp://192.168.1.100:554/stream"
```

---

## Understanding the Metrics

### Eye Aspect Ratio (EAR)

**What it measures:**
- Ratio of eye height to eye width
- Based on 6 facial landmarks per eye

**Interpretation:**
- 0.35 - 0.40: Eyes wide open (alert)
- 0.25 - 0.35: Eyes normally open (attentive)
- 0.15 - 0.25: Eyes partially closed (drowsy)
- 0.00 - 0.15: Eyes closed (sleeping/blinking)

**Formula:**
```
EAR = (|p2 - p6| + |p3 - p5|) / (2 * |p1 - p4|)
```

Where p1-p6 are eye landmark points.

### Head Pose Angles

**Yaw (Horizontal rotation):**
- 0°: Looking straight ahead
- +ve: Looking to their left
- -ve: Looking to their right
- Range: ±25° considered "forward-facing"

**Pitch (Vertical rotation):**
- 0°: Looking straight ahead
- +ve: Looking up
- -ve: Looking down
- Range: ±25° considered "forward-facing"

**Roll (Tilt):**
- 0°: Head upright
- +ve: Head tilted right
- -ve: Head tilted left
- (Currently not used for attentiveness detection)

---

## Troubleshooting

### Problem: "Could not open video source"

**Solutions:**
1. Check webcam is connected
2. Close other apps using webcam (Zoom, Teams, etc.)
3. Try different VIDEO_SOURCE values (0, 1, 2)
4. Check webcam permissions in Windows Settings
5. Restart your computer

### Problem: Low frame rate / lag

**Solutions:**
1. Close other applications
2. Reduce video resolution:
   ```python
   cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
   cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
   ```
3. Use fallback mode (Haar Cascades)
4. Upgrade hardware

### Problem: Face not detected

**Solutions:**
1. Ensure good lighting
2. Face camera directly
3. Move closer to camera
4. Remove obstructions (hat, mask for optimal detection)
5. Check camera is not covered

### Problem: Detection is too sensitive / not sensitive enough

**Solutions:**
1. Adjust ear_threshold:
   - Too many false "NOT ATTENTIVE": increase to 0.30
   - Too lenient: decrease to 0.20

2. Adjust head_pose_threshold:
   - Too strict: increase to 35.0
   - Too lenient: decrease to 15.0

3. Adjust consecutive_frames:
   - Too jittery: increase to 5
   - Too slow: decrease to 1

### Problem: MediaPipe not working

**Solution:**
The system automatically falls back to OpenCV Haar Cascades.
This is less accurate but still functional.

To fix MediaPipe:
```bash
pip uninstall mediapipe
pip install mediapipe
```

---

## Advanced Features

### Saving Detection Data

Add this to the main loop to log data:

```python
import csv

# Before loop
csv_file = open('attentiveness_log.csv', 'w', newline='')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(['Frame', 'Timestamp', 'Attentive', 'EAR', 'Yaw', 'Pitch'])

# In loop after process_frame
csv_writer.writerow([
    frame_count,
    time.time(),
    metrics['attentive'],
    metrics['ear'],
    metrics['yaw'],
    metrics['pitch']
])

# After loop
csv_file.close()
```

### Adding Email Alerts

```python
import smtplib

def send_alert(duration):
    if duration > 60:  # Alert if inattentive for 60 seconds
        # Send email (configure SMTP settings)
        pass
```

### Integration with Learning Management Systems

The system can be integrated with platforms like:
- Canvas
- Moodle
- Google Classroom

By sending API requests with attentiveness data.

---

## Performance Optimization

### For Low-End Hardware
```python
# Reduce resolution
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

# Process every Nth frame
if frame_count % 3 == 0:
    annotated_frame, metrics = detector.process_frame(frame)
```

### For High Accuracy
```python
# Increase resolution
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Lower thresholds
ear_threshold=0.23
head_pose_threshold=20.0
consecutive_frames=5
```

---

## Privacy and Ethics

### Important Considerations

1. **Informed Consent**: Always inform users they are being monitored
2. **Data Privacy**: Don't store video unless necessary
3. **Transparency**: Explain how the system works
4. **Limitations**: Acknowledge the system is not perfect
5. **No Punishment**: Use for feedback, not punishment
6. **Accessibility**: Consider students with conditions affecting eye closure

### Best Practices

- Use locally, don't send data to cloud without consent
- Delete recordings after analysis
- Provide opt-out options
- Don't make high-stakes decisions solely on this data
- Consider cultural differences in body language

---

## Technical Specifications

**Supported Platforms:**
- Windows 10/11
- macOS 10.14+
- Linux (Ubuntu 18.04+)

**Python Version:**
- Python 3.7 - 3.11

**Hardware Requirements:**
- Webcam (minimum 640x480 resolution)
- 4GB RAM minimum
- 2GHz dual-core processor minimum

**Dependencies:**
- OpenCV 4.x
- MediaPipe 0.9+
- NumPy 1.20+

---

## Future Enhancements

Potential improvements:
- [ ] Multi-face tracking for classroom monitoring
- [ ] Emotion detection (engaged vs. bored)
- [ ] Attention heatmap over time
- [ ] Mobile app version
- [ ] Cloud dashboard for instructors
- [ ] Integration with Zoom/Teams
- [ ] Gaze tracking (where exactly are they looking?)
- [ ] Distraction detection (phone usage, etc.)

---

## Support and Resources

### Documentation
- MediaPipe: https://google.github.io/mediapipe/
- OpenCV: https://docs.opencv.org/

### Research Papers
- Eye Aspect Ratio for drowsiness detection
- Head pose estimation using PnP
- Attention detection in e-learning

---

## License and Credits

This is an educational project demonstrating computer vision for attentiveness detection.

**Technologies Used:**
- MediaPipe (Google)
- OpenCV
- NumPy

**Inspiration:**
- Drowsiness detection systems
- Online learning engagement tools
- Focus tracking applications
