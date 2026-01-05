"""
Main orchestration module for hand gesture control system.
Coordinates all components and runs the main loop.
"""

import cv2
import time
import sys
sys.path.append('..')  # Add parent directory to path for config import

import config
from src.camera import Camera
from src.hand_tracking import HandTracker
from src.gestures import GestureClassifier
from src.mouse_control import MouseController


class DebugOverlay:
    """Renders debug information on video feed."""
    
    @staticmethod
    def render(frame, fps, mode, hands_detected, show_warning=False):
        """
        Render debug overlay on frame.
        
        Args:
            frame: BGR image
            fps: Current FPS value
            mode: Current mode ('POINTER' or 'COMMAND')
            hands_detected: Dict with 'left' and 'right' booleans
            show_warning: Show "No hand detected" warning
        
        Returns:
            frame: Frame with overlay rendered
        """
        if not config.SHOW_DEBUG_OVERLAY:
            return frame
        
        h, w = frame.shape[:2]
        
        # Prepare text lines
        lines = []
        
        if config.SHOW_FPS:
            lines.append(f"FPS: {fps:.1f}")
        
        if config.SHOW_MODE_INDICATOR:
            mode_text = f"Mode: {mode} MODE"
            lines.append(mode_text)
        
        if config.SHOW_HAND_DETECTION:
            left_status = "✓" if hands_detected['left'] else "✗"
            right_status = "✓" if hands_detected['right'] else "✗"
            lines.append(f"Left: {left_status}  Right: {right_status}")
        
        # Render lines (top-left corner)
        y_offset = 30
        for line in lines:
            # Draw background rectangle for better readability
            (text_w, text_h), _ = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(frame, (5, y_offset - 20), (15 + text_w, y_offset + 5), 
                         config.COLOR_BACKGROUND, -1)
            
            # Choose color based on mode
            if "COMMAND" in line:
                color = config.COLOR_COMMAND_MODE
            elif "POINTER" in line:
                color = config.COLOR_POINTER_MODE
            else:
                color = config.COLOR_TEXT
            
            cv2.putText(frame, line, (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, color, 2)
            y_offset += 30
        
        # Show warning message in center if no hand detected
        if show_warning:
            warning_text = "No hand detected"
            (text_w, text_h), _ = cv2.getTextSize(warning_text, cv2.FONT_HERSHEY_SIMPLEX, 
                                                   1.2, 3)
            text_x = (w - text_w) // 2
            text_y = (h + text_h) // 2
            
            # Background rectangle
            cv2.rectangle(frame, (text_x - 10, text_y - 30), 
                         (text_x + text_w + 10, text_y + 10), 
                         config.COLOR_BACKGROUND, -1)
            
            cv2.putText(frame, warning_text, (text_x, text_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, config.COLOR_WARNING, 3)
        
        return frame


class HandGestureController:
    """Main controller orchestrating the entire system."""
    
    def __init__(self):
        """Initialize all components."""
        print("[INFO] Initializing Hand Gesture Control System...")
        
        self.camera = Camera()
        self.hand_tracker = HandTracker()
        self.gesture_classifier = GestureClassifier()
        self.mouse_controller = MouseController()
        self.overlay = DebugOverlay()
        
        # Timing for no-hand detection
        self.last_hand_seen_time = time.time()
        
        print(f"[INFO] System initialized successfully!")
        print(f"[INFO] Screen resolution: {self.mouse_controller.screen_width}x{self.mouse_controller.screen_height}")
        print(f"[INFO] Camera resolution: {config.FRAME_WIDTH}x{config.FRAME_HEIGHT}")
        print("[INFO] Press ESC to exit")
    
    def run(self):
        """Main loop."""
        try:
            while True:
                # Read frame
                frame = self.camera.read()
                if frame is None:
                    print("[ERROR] Failed to read frame from camera")
                    break
                
                # Process hands
                hand_data = self.hand_tracker.process(frame)
                
                # Check if any hand is detected
                any_hand_detected = hand_data['left']['visible'] or hand_data['right']['visible']
                current_time = time.time()
                
                if any_hand_detected:
                    self.last_hand_seen_time = current_time
                    self.mouse_controller.unfreeze_cursor()
                
                # === RIGHT HAND: Pointer Mode (Always Active) ===
                if hand_data['right']['visible']:
                    right_gestures = self.gesture_classifier.classify_right_hand(
                        hand_data['right']['landmarks']
                    )
                    
                    # Update cursor position if palm is open
                    if right_gestures['open_palm'] and right_gestures['index_tip']:
                        x, y = right_gestures['index_tip']
                        self.mouse_controller.update_cursor(x, y)
                    
                    # Execute clicks
                    if right_gestures['left_click']:
                        self.mouse_controller.left_click()
                        print("[ACTION] Left Click")
                    
                    if right_gestures['right_click']:
                        self.mouse_controller.right_click()
                        print("[ACTION] Right Click")
                
                # === LEFT HAND: Command Mode ===
                if hand_data['left']['visible']:
                    # Update command mode state
                    command_mode = self.gesture_classifier.update_command_mode(
                        hand_data['left']['landmarks']
                    )
                    
                    # Classify command gestures (only if command mode active)
                    left_gestures = self.gesture_classifier.classify_left_hand(
                        hand_data['left']['landmarks']
                    )
                    
                    # Execute commands
                    if left_gestures['task_switch']:
                        self.mouse_controller.task_switch()
                        print("[ACTION] Task Switch (Alt+Tab)")
                    
                    if left_gestures['minimize']:
                        self.mouse_controller.minimize_window()
                        print("[ACTION] Minimize Window (Win+Down)")
                    
                    if left_gestures['close_window']:
                        self.mouse_controller.close_window()
                        print("[ACTION] Close Window (Alt+F4)")
                else:
                    # Left hand not visible, ensure command mode is reset
                    command_mode = self.gesture_classifier.update_command_mode(None)
                
                # === BOTH HANDS: Custom Shortcuts ===
                if hand_data['left']['visible'] and hand_data['right']['visible']:
                    both_gestures = self.gesture_classifier.classify_both_hands(
                        hand_data['left']['landmarks'],
                        hand_data['right']['landmarks']
                    )
                    
                    if both_gestures['both_palms_open']:
                        self.mouse_controller.custom_shortcut_1()
                        print("[ACTION] Custom Shortcut 1 (Both Palms Open)")
                    
                    if both_gestures['both_pinch']:
                        self.mouse_controller.custom_shortcut_2()
                        print("[ACTION] Custom Shortcut 2 (Both Pinch)")
                
                # === Handle No Hand Detection ===
                time_since_last_hand = current_time - self.last_hand_seen_time
                
                if time_since_last_hand > config.NO_HAND_FREEZE_TIMEOUT:
                    self.mouse_controller.freeze_cursor()
                
                show_warning = time_since_last_hand > config.NO_HAND_WARNING_TIMEOUT
                
                # === Render Debug Overlay ===
                mode_text = "COMMAND" if self.gesture_classifier.command_mode_active else "POINTER"
                hands_detected = {
                    'left': hand_data['left']['visible'],
                    'right': hand_data['right']['visible']
                }
                
                frame = self.overlay.render(
                    frame, 
                    self.camera.get_fps(), 
                    mode_text,
                    hands_detected,
                    show_warning
                )
                
                # Optionally draw hand landmarks for debugging
                # frame = self.hand_tracker.draw_landmarks(frame, hand_data)
                
                # Display frame
                cv2.imshow("Hand Gesture Control", frame)
                
                # Exit on ESC key
                key = cv2.waitKey(1) & 0xFF
                if key == 27:  # ESC
                    print("[INFO] ESC pressed, exiting...")
                    break
        
        except KeyboardInterrupt:
            print("\n[INFO] Interrupted by user")
        
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources."""
        print("[INFO] Cleaning up...")
        self.camera.release()
        self.hand_tracker.release()
        cv2.destroyAllWindows()
        print("[INFO] Goodbye!")


def main():
    """Entry point."""
    controller = HandGestureController()
    controller.run()


if __name__ == "__main__":
    main()
