# Hand Gesture Control System

A low-latency hand gesture virtual mouse system for Windows 11 that replaces physical mouse using real-time hand gestures. Built with MediaPipe Hands and optimized for instant response with target performance of ≥30 FPS and <80ms latency.

## Features

### 🖱️ Right Hand - Pointer Mode (Always Active)
- **Open Palm** → Cursor follows index finger
- **Thumb + Index Pinch** → Left click
- **Index + Middle Pinch** → Right click

### ⌨️ Left Hand - Command Mode (Gated)
- **Closed Fist (0.5s hold)** → Activate command mode
- **4 Fingers Extended** → Task switch (Alt+Tab)
- **2 Fingers Extended** → Minimize window (Win+Down)
- **3 Fingers Extended** → Close window (Alt+F4)

### 🤝 Both Hands - Custom Shortcuts
- **Both Palms Open** → Custom shortcut 1 (placeholder)
- **Both Hands Pinching** → Custom shortcut 2 (placeholder)

## System Requirements

- **OS**: Windows 11
- **Python**: 3.8+
- **Camera**: Webcam or phone camera streamed to PC (30-60 FPS)
- **Hardware**: CPU capable of ≥30 FPS processing

## Installation

1. **Clone or navigate to project directory**
   ```bash
   cd hand_gesture_control
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation**
   ```bash
   python -c "from src.camera import Camera; print('Installation successful!')"
   ```

## Camera Setup

### Using Phone Camera

This system works with phone camera apps that stream video to your PC:

1. **Install a camera streaming app on your phone:**
   - DroidCam (Android/iOS)
   - IP Webcam (Android)
   - EpocCam (iOS)

2. **Configure the app to stream at 640×480 resolution**

3. **Update `config.py` if needed:**
   ```python
   CAMERA_INDEX = 1  # Change from 0 if using external camera
   ```

4. **Test camera connection:**
   ```bash
   python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Failed')"
   ```

## Usage

1. **Start the system**
   ```bash
   python src/main.py
   ```

2. **Position your hands in camera view**
   - Ensure good lighting
   - Keep hands within camera frame
   - Start with right hand open palm to control cursor

3. **Exit**
   - Press **ESC** to quit

## Gesture Reference

### Right Hand Gestures (Always Active)

| Gesture | Description | Action |
|---------|-------------|--------|
| ![Open Palm](https://via.placeholder.com/100x100.png?text=Open+Palm) | All fingers extended | Move cursor |
| ![Pinch](https://via.placeholder.com/100x100.png?text=Thumb+Index) | Thumb touches index finger | Left click |
| ![Pinch](https://via.placeholder.com/100x100.png?text=Index+Middle) | Index touches middle finger | Right click |

### Left Hand Gestures (Command Mode)

**First:** Hold closed fist for 0.5 seconds to enter command mode

| Gesture | Description | Action |
|---------|-------------|--------|
| ![4 Fingers](https://via.placeholder.com/100x100.png?text=4+Fingers) | 4 fingers extended | Alt+Tab |
| ![2 Fingers](https://via.placeholder.com/100x100.png?text=2+Fingers) | 2 fingers extended | Minimize (Win+Down) |
| ![3 Fingers](https://via.placeholder.com/100x100.png?text=3+Fingers) | 3 fingers extended | Close window (Alt+F4) |

**Exit command mode:** Open fist (extend fingers)

## Configuration

Edit `config.py` to customize:

### Performance Tuning
```python
EMA_ALPHA = 0.25              # Cursor smoothing (0.2-0.3 recommended)
VELOCITY_THRESHOLD = 2        # Anti-jitter threshold (pixels)
```

### Gesture Thresholds
```python
PINCH_THRESHOLD = 0.05        # Pinch sensitivity (0.03-0.07)
FIST_HOLD_TIME = 0.5          # Command mode activation time (seconds)
```

### Cooldown Timers
```python
CLICK_COOLDOWN = 0.5          # Prevent double-clicks
TASK_SWITCH_COOLDOWN = 1.0
MINIMIZE_COOLDOWN = 1.0
CLOSE_WINDOW_COOLDOWN = 1.5   # Longer for safety
```

### Debug Overlay
```python
SHOW_DEBUG_OVERLAY = True     # Toggle FPS/mode display
SHOW_FPS = True
SHOW_MODE_INDICATOR = True
SHOW_HAND_DETECTION = True
```

## Performance Optimization

### Target Metrics
- **FPS**: ≥30 FPS
- **Latency**: <80ms gesture-to-action
- **CPU Usage**: ≤40%

### Tips for Better Performance

1. **Lighting**: Ensure good, even lighting on hands
2. **Background**: Use plain background for better hand detection
3. **Camera Quality**: Higher FPS camera = lower latency
4. **Close Other Apps**: Free up CPU resources
5. **Adjust MediaPipe Settings**: In `config.py`, keep `MP_MODEL_COMPLEXITY = 0`

### Monitoring Performance

The debug overlay shows:
- **FPS counter** (top-left)
- **Active mode** (POINTER/COMMAND)
- **Hand detection status** (Left ✓/✗, Right ✓/✗)

## Troubleshooting

### Camera Issues

**Problem**: "Failed to open camera"
- **Solution**: Check `CAMERA_INDEX` in `config.py` (try 0, 1, 2)
- **Solution**: Ensure camera app is running (if using phone)
- **Solution**: Close other apps using the camera

### Hand Detection Issues

**Problem**: "No hand detected" appears
- **Solution**: Improve lighting on hands
- **Solution**: Move hands closer to camera
- **Solution**: Ensure hands are fully visible (not cut off)

**Problem**: Hand detected but wrong handedness
- **Solution**: MediaPipe sometimes mislabels hands in extreme angles
- **Solution**: Keep hands in natural, front-facing position

### Cursor Jitter

**Problem**: Cursor jumps or jitters
- **Solution**: Increase `EMA_ALPHA` in `config.py` (0.3 for more smoothing)
- **Solution**: Increase `VELOCITY_THRESHOLD` (3-5 pixels)
- **Solution**: Keep hand more steady

### Gesture Not Triggering

**Problem**: Pinch not clicking
- **Solution**: Decrease `PINCH_THRESHOLD` (try 0.03)
- **Solution**: Ensure fingers are visible and clearly pinching

**Problem**: Command mode not activating
- **Solution**: Hold fist more tightly
- **Solution**: Decrease `FIST_PALM_DISTANCE` in `config.py`

**Problem**: Commands triggered repeatedly
- **Solution**: Cooldown timers working as designed
- **Solution**: Increase cooldown values in `config.py` if needed

### Performance Issues

**Problem**: FPS < 30
- **Solution**: Close other applications
- **Solution**: Lower camera resolution (already at 640×480, lowest recommended)
- **Solution**: Ensure `MP_MODEL_COMPLEXITY = 0` in `config.py`

**Problem**: High latency
- **Solution**: Decrease `EMA_ALPHA` (0.2 for less smoothing, faster response)
- **Solution**: Check CPU usage in Task Manager

## Custom Shortcuts

To implement custom shortcuts for both-hands gestures:

1. **Edit `src/mouse_control.py`:**
   ```python
   def custom_shortcut_1(self):
       # Example: Take screenshot
       pyautogui.hotkey('win', 'printscreen')
   
   def custom_shortcut_2(self):
       # Example: Open application
       pyautogui.hotkey('win', 'r')
       time.sleep(0.2)
       pyautogui.write('notepad')
       pyautogui.press('enter')
   ```

2. **Update `config.py` if needed:**
   ```python
   CUSTOM_SHORTCUTS = {
       'both_palms_open': 'Screenshot',
       'both_pinch': 'Open Notepad'
   }
   ```

## Project Structure

```
hand_gesture_control/
├── src/
│   ├── camera.py          # Video stream handling with FPS tracking
│   ├── hand_tracking.py   # MediaPipe hand detection & handedness
│   ├── gestures.py        # Gesture classification & state machines
│   ├── mouse_control.py   # EMA smoothing & OS actions
│   └── main.py            # Pipeline orchestration
├── config.py              # All tunable parameters
├── requirements.txt       # Dependencies
└── README.md             # This file
```

## Safety Notes

⚠️ **Important Warnings:**

- The system executes **Alt+F4** (close window) when 3 fingers are extended in command mode
- **Save your work** before testing command mode gestures
- Windows may prompt for accessibility permissions on first run
- Press **ESC** immediately to exit if any unexpected behavior occurs

## Known Limitations

- Indoor lighting only (poor low-light performance)
- Single user (optimized for max 2 hands from one person)
- Fixed 640×480 resolution (balance between speed and accuracy)
- Windows 11 only (PyAutoGUI key combinations may differ on other OS)

## License

This project is for educational and personal use.

## Credits

Built with:
- [MediaPipe Hands](https://google.github.io/mediapipe/solutions/hands.html) by Google
- [OpenCV](https://opencv.org/) for computer vision
- [PyAutoGUI](https://pyautogui.readthedocs.io/) for system control
