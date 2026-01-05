"""
Configuration file for hand gesture control system.
All tunable parameters for performance optimization and gesture thresholds.
"""

# ========== Camera Settings ==========
CAMERA_INDEX = 2  # DroidCam (detected at index 2), use 0 for default webcam
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
TARGET_FPS = 30

# ========== MediaPipe Settings ==========
MP_MODEL_COMPLEXITY = 0  # 0 = fastest, 1 = balanced, 2 = accurate
MP_MAX_NUM_HANDS = 2
MP_MIN_DETECTION_CONFIDENCE = 0.5
MP_MIN_TRACKING_CONFIDENCE = 0.5

# ========== Performance Settings ==========
EMA_ALPHA = 0.25  # Exponential Moving Average smoothing (0.2-0.3 range)
VELOCITY_THRESHOLD = 2  # Minimum pixel movement to update cursor (anti-jitter)

# ========== Gesture Thresholds ==========
# Pinch detection (normalized distance, 0-1 scale)
PINCH_THRESHOLD = 0.05  # Distance between fingertips to trigger pinch

# Finger counting thresholds
FINGER_TIP_THRESHOLD = 0.02  # Y-distance: tip above base joint = extended

# Fist detection
FIST_PALM_DISTANCE = 0.15  # Max distance from palm center for closed fist

# ========== Timing Parameters ==========
# Command mode activation
FIST_HOLD_TIME = 0.5  # Seconds to hold fist to enter command mode

# Cooldown timers (prevent repeated triggers)
CLICK_COOLDOWN = 0.5  # Left/right click cooldown
TASK_SWITCH_COOLDOWN = 1.0  # Alt+Tab cooldown
MINIMIZE_COOLDOWN = 1.0  # Win+Down cooldown
CLOSE_WINDOW_COOLDOWN = 1.5  # Alt+F4 cooldown (longer for safety)
CUSTOM_SHORTCUT_COOLDOWN = 1.0  # Both-hands shortcuts cooldown

# No hand detection timeouts
NO_HAND_FREEZE_TIMEOUT = 0.5  # Freeze cursor after this duration
NO_HAND_WARNING_TIMEOUT = 10.0  # Show warning message after this duration

# ========== Debug Overlay Settings ==========
SHOW_DEBUG_OVERLAY = True
SHOW_FPS = True
SHOW_MODE_INDICATOR = True
SHOW_HAND_DETECTION = True
FPS_ROLLING_WINDOW = 30  # Number of frames for FPS calculation

# Overlay colors (BGR format for OpenCV)
COLOR_TEXT = (255, 255, 255)  # White
COLOR_POINTER_MODE = (0, 255, 0)  # Green
COLOR_COMMAND_MODE = (0, 165, 255)  # Orange
COLOR_WARNING = (0, 0, 255)  # Red
COLOR_BACKGROUND = (0, 0, 0)  # Black (for text background)

# ========== Custom Shortcuts ==========
# Define your custom shortcuts for both-hands gestures
CUSTOM_SHORTCUTS = {
    'both_palms_open': None,  # To be implemented by user
    'both_pinch': None,  # To be implemented by user
}
