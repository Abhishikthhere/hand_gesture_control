"""
Hand tracking module using MediaPipe Hands.
Detects hand landmarks and classifies handedness (left vs right).
"""

import cv2
import mediapipe as mp
import config


class HandTracker:
    """Handles hand detection and landmark extraction using MediaPipe."""
    
    def __init__(self):
        """Initialize MediaPipe Hands with optimized settings."""
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            model_complexity=config.MP_MODEL_COMPLEXITY,
            max_num_hands=config.MP_MAX_NUM_HANDS,
            min_detection_confidence=config.MP_MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.MP_MIN_TRACKING_CONFIDENCE
        )
        
        # For debug visualization (optional)
        self.mp_draw = mp.solutions.drawing_utils
    
    def process(self, frame):
        """
        Process frame to detect hands and extract landmarks.
        
        Args:
            frame: BGR image from camera
        
        Returns:
            dict: Hand data with structure:
                {
                    'left': {
                        'visible': bool,
                        'landmarks': [(x, y), ...],  # 21 points, normalized 0-1
                        'handedness': 'Left'
                    },
                    'right': {
                        'visible': bool,
                        'landmarks': [(x, y), ...],
                        'handedness': 'Right'
                    }
                }
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        # Initialize return structure
        hand_data = {
            'left': {'visible': False, 'landmarks': [], 'handedness': 'Left'},
            'right': {'visible': False, 'landmarks': [], 'handedness': 'Right'}
        }
        
        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, 
                                                   results.multi_handedness):
                # Get handedness label (Left or Right)
                hand_label = handedness.classification[0].label
                
                # Extract landmarks as (x, y) tuples (normalized 0-1)
                landmarks = []
                for lm in hand_landmarks.landmark:
                    landmarks.append((lm.x, lm.y))
                
                # Store in appropriate hand slot
                if hand_label == 'Left':
                    hand_data['left']['visible'] = True
                    hand_data['left']['landmarks'] = landmarks
                else:  # Right
                    hand_data['right']['visible'] = True
                    hand_data['right']['landmarks'] = landmarks
        
        return hand_data
    
    def draw_landmarks(self, frame, hand_data):
        """
        Draw hand landmarks on frame for debugging.
        
        Args:
            frame: BGR image to draw on
            hand_data: Hand data from process()
        
        Returns:
            frame: Frame with drawn landmarks
        """
        # Convert landmarks back to MediaPipe format for drawing
        # (This is for debug only, disabled in production)
        for hand_key in ['left', 'right']:
            if hand_data[hand_key]['visible']:
                landmarks = hand_data[hand_key]['landmarks']
                
                # Draw each landmark
                for idx, (x, y) in enumerate(landmarks):
                    cx = int(x * frame.shape[1])
                    cy = int(y * frame.shape[0])
                    cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)
                
                # Draw connections (simplified)
                connections = [
                    (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
                    (0, 5), (5, 6), (6, 7), (7, 8),  # Index
                    (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
                    (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
                    (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
                    (5, 9), (9, 13), (13, 17)  # Palm
                ]
                
                for start, end in connections:
                    if start < len(landmarks) and end < len(landmarks):
                        x1, y1 = landmarks[start]
                        x2, y2 = landmarks[end]
                        cx1, cy1 = int(x1 * frame.shape[1]), int(y1 * frame.shape[0])
                        cx2, cy2 = int(x2 * frame.shape[1]), int(y2 * frame.shape[0])
                        cv2.line(frame, (cx1, cy1), (cx2, cy2), (255, 255, 255), 2)
        
        return frame
    
    def release(self):
        """Release MediaPipe resources."""
        self.hands.close()
    
    def __del__(self):
        """Cleanup on deletion."""
        self.release()
