"""
Gesture classification module.
Detects hand gestures and manages state machines for command modes.
"""

import time
import math
import config


class GestureClassifier:
    """Classifies hand gestures and manages command mode state."""
    
    def __init__(self):
        """Initialize gesture state tracking."""
        # Command mode state
        self.command_mode_active = False
        self.fist_start_time = None
        
        # Cooldown timers
        self.last_left_click = 0
        self.last_right_click = 0
        self.last_task_switch = 0
        self.last_minimize = 0
        self.last_close_window = 0
        self.last_custom_shortcut_1 = 0
        self.last_custom_shortcut_2 = 0
    
    def _distance(self, p1, p2):
        """
        Calculate Euclidean distance between two points.
        
        Args:
            p1, p2: Tuples of (x, y) coordinates (normalized 0-1)
        
        Returns:
            float: Distance
        """
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
    
    def _is_finger_extended(self, landmarks, finger_tip_idx, finger_pip_idx):
        """
        Check if a finger is extended by comparing tip and PIP joint y-coordinates.
        
        Args:
            landmarks: List of (x, y) tuples
            finger_tip_idx: Index of fingertip landmark
            finger_pip_idx: Index of PIP joint landmark
        
        Returns:
            bool: True if finger is extended
        """
        tip_y = landmarks[finger_tip_idx][1]
        pip_y = landmarks[finger_pip_idx][1]
        
        # Finger is extended if tip is above (lower y-value) PIP joint
        return tip_y < (pip_y - config.FINGER_TIP_THRESHOLD)
    
    def _count_extended_fingers(self, landmarks):
        """
        Count number of extended fingers (excluding thumb for simplicity).
        
        Args:
            landmarks: List of (x, y) tuples (21 landmarks)
        
        Returns:
            int: Number of extended fingers (0-4, excluding thumb)
        """
        if len(landmarks) < 21:
            return 0
        
        count = 0
        
        # Index finger (tip: 8, PIP: 6)
        if self._is_finger_extended(landmarks, 8, 6):
            count += 1
        
        # Middle finger (tip: 12, PIP: 10)
        if self._is_finger_extended(landmarks, 12, 10):
            count += 1
        
        # Ring finger (tip: 16, PIP: 14)
        if self._is_finger_extended(landmarks, 16, 14):
            count += 1
        
        # Pinky (tip: 20, PIP: 18)
        if self._is_finger_extended(landmarks, 20, 18):
            count += 1
        
        return count
    
    def _is_fist(self, landmarks):
        """
        Detect if hand is in a closed fist position.
        
        Args:
            landmarks: List of (x, y) tuples
        
        Returns:
            bool: True if fist detected
        """
        if len(landmarks) < 21:
            return False
        
        # Palm center (wrist landmark 0)
        palm_center = landmarks[0]
        
        # Check if all fingertips are close to palm
        fingertip_indices = [4, 8, 12, 16, 20]  # Thumb, index, middle, ring, pinky
        
        for tip_idx in fingertip_indices:
            dist = self._distance(landmarks[tip_idx], palm_center)
            if dist > config.FIST_PALM_DISTANCE:
                return False  # At least one finger is extended
        
        return True
    
    def _is_pinch(self, landmarks, finger1_idx, finger2_idx):
        """
        Detect pinch gesture between two fingertips.
        
        Args:
            landmarks: List of (x, y) tuples
            finger1_idx: Index of first fingertip
            finger2_idx: Index of second fingertip
        
        Returns:
            bool: True if pinch detected
        """
        if len(landmarks) < 21:
            return False
        
        dist = self._distance(landmarks[finger1_idx], landmarks[finger2_idx])
        return dist < config.PINCH_THRESHOLD
    
    def _is_palm_open(self, landmarks):
        """
        Detect if palm is open (all fingers extended).
        
        Args:
            landmarks: List of (x, y) tuples
        
        Returns:
            bool: True if palm is open
        """
        if len(landmarks) < 21:
            return False
        
        # Check if at least 3 fingers are extended (more lenient for cursor control)
        extended = self._count_extended_fingers(landmarks)
        return extended >= 3
    
    def classify_right_hand(self, landmarks):
        """
        Classify right hand gestures (Pointer Mode - always active).
        
        Args:
            landmarks: List of (x, y) tuples from right hand
        
        Returns:
            dict: Detected gestures with timing checks
                {
                    'open_palm': bool,
                    'left_click': bool,  # Thumb + Index pinch
                    'right_click': bool,  # Index + Middle pinch
                    'index_tip': (x, y)  # For cursor positioning
                }
        """
        gestures = {
            'open_palm': False,
            'left_click': False,
            'right_click': False,
            'index_tip': None
        }
        
        if not landmarks or len(landmarks) < 21:
            return gestures
        
        current_time = time.time()
        
        # Open palm detection
        gestures['open_palm'] = self._is_palm_open(landmarks)
        
        # Index fingertip position (landmark 8)
        gestures['index_tip'] = landmarks[8]
        
        # Left click: Thumb (4) + Index (8) pinch
        if self._is_pinch(landmarks, 4, 8):
            if current_time - self.last_left_click > config.CLICK_COOLDOWN:
                gestures['left_click'] = True
                self.last_left_click = current_time
        
        # Right click: Index (8) + Middle (12) pinch
        if self._is_pinch(landmarks, 8, 12):
            if current_time - self.last_right_click > config.CLICK_COOLDOWN:
                gestures['right_click'] = True
                self.last_right_click = current_time
        
        return gestures
    
    def update_command_mode(self, landmarks):
        """
        Update command mode state based on left hand fist gesture.
        
        Args:
            landmarks: List of (x, y) tuples from left hand
        
        Returns:
            bool: True if command mode is active
        """
        if not landmarks or len(landmarks) < 21:
            # No hand detected, reset state
            self.command_mode_active = False
            self.fist_start_time = None
            return False
        
        current_time = time.time()
        is_fist = self._is_fist(landmarks)
        
        if is_fist:
            if self.fist_start_time is None:
                # Fist just detected, start timer
                self.fist_start_time = current_time
            elif current_time - self.fist_start_time >= config.FIST_HOLD_TIME:
                # Fist held long enough, activate command mode
                self.command_mode_active = True
        else:
            # Fist released, deactivate command mode
            if self.command_mode_active:
                self.command_mode_active = False
            self.fist_start_time = None
        
        return self.command_mode_active
    
    def classify_left_hand(self, landmarks):
        """
        Classify left hand gestures (Command Mode - gated by fist).
        
        Args:
            landmarks: List of (x, y) tuples from left hand
        
        Returns:
            dict: Detected command gestures with timing checks
                {
                    'task_switch': bool,    # 4 fingers
                    'minimize': bool,       # 2 fingers
                    'close_window': bool    # 3 fingers
                }
        """
        gestures = {
            'task_switch': False,
            'minimize': False,
            'close_window': False
        }
        
        # Only process if command mode is active
        if not self.command_mode_active:
            return gestures
        
        if not landmarks or len(landmarks) < 21:
            return gestures
        
        current_time = time.time()
        extended_count = self._count_extended_fingers(landmarks)
        
        # 4 fingers → Task switch (Alt+Tab)
        if extended_count == 4:
            if current_time - self.last_task_switch > config.TASK_SWITCH_COOLDOWN:
                gestures['task_switch'] = True
                self.last_task_switch = current_time
        
        # 2 fingers → Minimize (Win+Down)
        elif extended_count == 2:
            if current_time - self.last_minimize > config.MINIMIZE_COOLDOWN:
                gestures['minimize'] = True
                self.last_minimize = current_time
        
        # 3 fingers → Close window (Alt+F4)
        elif extended_count == 3:
            if current_time - self.last_close_window > config.CLOSE_WINDOW_COOLDOWN:
                gestures['close_window'] = True
                self.last_close_window = current_time
        
        return gestures
    
    def classify_both_hands(self, left_landmarks, right_landmarks):
        """
        Classify gestures requiring both hands visible.
        
        Args:
            left_landmarks: List of (x, y) tuples from left hand
            right_landmarks: List of (x, y) tuples from right hand
        
        Returns:
            dict: Detected both-hands gestures
                {
                    'both_palms_open': bool,
                    'both_pinch': bool
                }
        """
        gestures = {
            'both_palms_open': False,
            'both_pinch': False
        }
        
        # Only process if BOTH hands are visible
        if not left_landmarks or not right_landmarks:
            return gestures
        
        if len(left_landmarks) < 21 or len(right_landmarks) < 21:
            return gestures
        
        current_time = time.time()
        
        # Both palms open
        if self._is_palm_open(left_landmarks) and self._is_palm_open(right_landmarks):
            if current_time - self.last_custom_shortcut_1 > config.CUSTOM_SHORTCUT_COOLDOWN:
                gestures['both_palms_open'] = True
                self.last_custom_shortcut_1 = current_time
        
        # Both hands pinching (thumb+index)
        both_pinching = (self._is_pinch(left_landmarks, 4, 8) and 
                        self._is_pinch(right_landmarks, 4, 8))
        
        if both_pinching:
            if current_time - self.last_custom_shortcut_2 > config.CUSTOM_SHORTCUT_COOLDOWN:
                gestures['both_pinch'] = True
                self.last_custom_shortcut_2 = current_time
        
        return gestures
