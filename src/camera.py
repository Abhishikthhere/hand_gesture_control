"""
Camera module for video stream handling.
Provides a simple wrapper around OpenCV VideoCapture with FPS tracking.
"""

import cv2
import time
from collections import deque
import config


class Camera:
    """Handles video stream capture and FPS calculation."""
    
    def __init__(self, camera_index=config.CAMERA_INDEX):
        """
        Initialize camera with fixed resolution.
        
        Args:
            camera_index: Camera device index (default from config)
        """
        self.cap = cv2.VideoCapture(camera_index)
        
        # Set resolution to 640x480 (fixed)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        
        # FPS tracking
        self.fps_history = deque(maxlen=config.FPS_ROLLING_WINDOW)
        self.last_time = time.time()
        self.current_fps = 0
        
        if not self.cap.isOpened():
            raise RuntimeError("Failed to open camera. Check camera index or connection.")
    
    def read(self):
        """
        Read a frame from the camera and update FPS.
        
        Returns:
            frame: BGR image array, or None if read failed
        """
        ret, frame = self.cap.read()
        
        if not ret:
            return None
        
        # Update FPS calculation
        current_time = time.time()
        time_diff = current_time - self.last_time
        
        if time_diff > 0:
            fps = 1.0 / time_diff
            self.fps_history.append(fps)
            self.current_fps = sum(self.fps_history) / len(self.fps_history)
        
        self.last_time = current_time
        
        return frame
    
    def get_fps(self):
        """
        Get current rolling average FPS.
        
        Returns:
            float: Current FPS
        """
        return self.current_fps
    
    def release(self):
        """Release camera resources."""
        if self.cap.isOpened():
            self.cap.release()
    
    def __del__(self):
        """Cleanup on deletion."""
        self.release()
