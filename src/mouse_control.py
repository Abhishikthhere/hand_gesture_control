"""
Mouse control module.
Handles cursor movement with EMA smoothing and executes OS actions via PyAutoGUI.
"""

import pyautogui
import config


# Disable PyAutoGUI fail-safe (Ctrl+C to exit is handled by main)
pyautogui.FAILSAFE = False


class MouseController:
    """Manages cursor movement and system actions."""
    
    def __init__(self):
        """Initialize mouse controller with screen dimensions."""
        self.screen_width, self.screen_height = pyautogui.size()
        
        # EMA smoothing state
        self.smooth_x = None
        self.smooth_y = None
        self.ema_alpha = config.EMA_ALPHA
        
        # Cursor freeze state
        self.frozen = False
    
    def _apply_ema(self, new_x, new_y):
        """
        Apply Exponential Moving Average smoothing to coordinates.
        
        Args:
            new_x, new_y: Raw cursor coordinates (screen space)
        
        Returns:
            (smooth_x, smooth_y): Smoothed coordinates
        """
        if self.smooth_x is None or self.smooth_y is None:
            # First update, initialize
            self.smooth_x = new_x
            self.smooth_y = new_y
        else:
            # Apply EMA: smooth = alpha * new + (1 - alpha) * old
            self.smooth_x = self.ema_alpha * new_x + (1 - self.ema_alpha) * self.smooth_x
            self.smooth_y = self.ema_alpha * new_y + (1 - self.ema_alpha) * self.smooth_y
        
        return self.smooth_x, self.smooth_y
    
    def _map_to_screen(self, norm_x, norm_y):
        """
        Map normalized hand coordinates (0-1) to screen coordinates.
        Apply mirror effect for natural hand-cursor mapping.
        
        Args:
            norm_x, norm_y: Normalized coordinates (0-1) from camera frame
        
        Returns:
            (screen_x, screen_y): Screen coordinates
        """
        # Mirror x-axis for natural movement (flip horizontally)
        screen_x = int((1 - norm_x) * self.screen_width)
        screen_y = int(norm_y * self.screen_height)
        
        # Clamp to screen bounds
        screen_x = max(0, min(screen_x, self.screen_width - 1))
        screen_y = max(0, min(screen_y, self.screen_height - 1))
        
        return screen_x, screen_y
    
    def update_cursor(self, norm_x, norm_y):
        """
        Update cursor position with EMA smoothing and velocity thresholding.
        
        Args:
            norm_x, norm_y: Normalized index fingertip coordinates (0-1)
        """
        if self.frozen:
            return
        
        # Map to screen space
        screen_x, screen_y = self._map_to_screen(norm_x, norm_y)
        
        # Apply EMA smoothing
        smooth_x, smooth_y = self._apply_ema(screen_x, screen_y)
        
        # Velocity thresholding: ignore micro-movements
        current_x, current_y = pyautogui.position()
        dx = abs(smooth_x - current_x)
        dy = abs(smooth_y - current_y)
        
        if dx > config.VELOCITY_THRESHOLD or dy > config.VELOCITY_THRESHOLD:
            # Move cursor (duration=0 for instant movement)
            pyautogui.moveTo(int(smooth_x), int(smooth_y), duration=0)
    
    def freeze_cursor(self):
        """
        Freeze cursor movement (called when no hand detected).
        Prevents random jumps on re-detection.
        """
        self.frozen = True
        # Reset smoothing state so next detection starts fresh
        self.smooth_x = None
        self.smooth_y = None
    
    def unfreeze_cursor(self):
        """Unfreeze cursor movement."""
        self.frozen = False
    
    def left_click(self):
        """Execute left mouse click."""
        pyautogui.click(button='left')
    
    def right_click(self):
        """Execute right mouse click."""
        pyautogui.click(button='right')
    
    def task_switch(self):
        """Execute Alt+Tab to switch tasks."""
        pyautogui.hotkey('alt', 'tab')
    
    def minimize_window(self):
        """Execute Win+Down to minimize current window."""
        pyautogui.hotkey('win', 'down')
    
    def close_window(self):
        """Execute Alt+F4 to close current window."""
        pyautogui.hotkey('alt', 'f4')
    
    def custom_shortcut_1(self):
        """
        Execute custom shortcut 1 (to be implemented by user).
        Example: Open application, screenshot, etc.
        """
        # Placeholder - implement your custom action
        print("[INFO] Custom Shortcut 1 triggered (not implemented)")
    
    def custom_shortcut_2(self):
        """
        Execute custom shortcut 2 (to be implemented by user).
        Example: Volume control, media playback, etc.
        """
        # Placeholder - implement your custom action
        print("[INFO] Custom Shortcut 2 triggered (not implemented)")
