"""
MediaPipe Hand Landmark Detection Handler
Captures webcam feed and detects hand landmarks in real-time
"""

import cv2
import pandas as pd
import numpy as np
import threading
import time
from datetime import datetime
import config

# Try to import mediapipe, fallback to OpenCV-only mode if not available
try:
    import mediapipe as mp
    if hasattr(mp, 'solutions'):
        MEDIAPIPE_AVAILABLE = True
    else:
        print("⚠ MediaPipe installed but solutions module missing. Running in OpenCV-only mode.")
        MEDIAPIPE_AVAILABLE = False
except ImportError:
    print("⚠ MediaPipe not available. Running in OpenCV-only mode.")
    MEDIAPIPE_AVAILABLE = False


class MediaPipeHandler:
    """Handles MediaPipe hand landmark detection and recording"""
    
    def __init__(self, camera_id=None):
        self.camera_id = camera_id if camera_id is not None else config.CAMERA_INDEX
        self.cap = None
        self.is_running = False
        self.is_recording = False
        self.current_frame = None
        self.current_landmarks = None
        self.data_buffer = []
        self.lock = threading.Lock()
        self.thread = None
        
        # Initialize MediaPipe if available
        if MEDIAPIPE_AVAILABLE:
            self.mp_hands = mp.solutions.hands
            self.mp_drawing = mp.solutions.drawing_utils
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
        else:
            self.mp_hands = None
            self.mp_drawing = None
            self.hands = None
            print("MediaPipe hand tracking disabled - camera feed only")
        
        # Landmark column names (21 landmarks × 3 coordinates)
        self.landmark_columns = ["Timestamp"]
        for i in range(config.MEDIAPIPE_LANDMARKS):
            self.landmark_columns.extend([
                f"Landmark_{i}_X",
                f"Landmark_{i}_Y",
                f"Landmark_{i}_Z"
            ])
    
    def start_camera(self):
        """Initialize and start camera capture"""
        if self.cap is None:
            self.cap = cv2.VideoCapture(self.camera_id)
            self.cap.set(cv2.CAP_PROP_FPS, config.CAMERA_FPS)
        
        if not self.is_running:
            self.is_running = True
            self.thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.thread.start()
    
    def stop_camera(self):
        """Stop camera capture"""
        self.is_running = False
        
        if self.thread:
            self.thread.join(timeout=2.0)
        
        if self.cap:
            self.cap.release()
            self.cap = None
    
    def _capture_loop(self):
        """Main camera capture and processing loop"""
        while self.is_running:
            ret, frame = self.cap.read()
            
            if not ret:
                print("Failed to read frame from camera")
                time.sleep(0.1)
                continue
            
            # Process with MediaPipe if available
            frame_with_landmarks = frame.copy()
            landmarks_data = None
            
            if MEDIAPIPE_AVAILABLE and self.hands is not None:
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Process with MediaPipe
                results = self.hands.process(frame_rgb)
                
                # Draw landmarks on frame
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Draw landmarks with visible colors
                        self.mp_drawing.draw_landmarks(
                            frame_with_landmarks,
                            hand_landmarks,
                            self.mp_hands.HAND_CONNECTIONS,
                            self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=4),  # Green landmarks
                            self.mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2, circle_radius=2)  # Blue connections
                        )
                        
                        # Extract landmark coordinates (use first detected hand)
                        if landmarks_data is None:
                            landmarks_data = []
                            for landmark in hand_landmarks.landmark:
                                landmarks_data.extend([landmark.x, landmark.y, landmark.z])
            else:
                # No hand tracking - just show camera feed
                # Add text overlay
                cv2.putText(frame_with_landmarks, "MediaPipe unavailable - Camera feed only", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Update current frame and landmarks
            with self.lock:
                self.current_frame = frame_with_landmarks
                self.current_landmarks = landmarks_data
                
                # If recording, save landmarks to buffer
                if self.is_recording and landmarks_data is not None:
                    timestamp = time.time()
                    sample = [timestamp] + landmarks_data
                    self.data_buffer.append(sample)
            
            # Small delay to control frame rate
            time.sleep(1.0 / config.CAMERA_FPS)
    
    def get_current_frame(self):
        """Get the latest processed frame with landmarks"""
        with self.lock:
            if self.current_frame is not None:
                return self.current_frame.copy()
        return None
    
    def get_current_landmarks(self):
        """Get current landmark coordinates"""
        with self.lock:
            return self.current_landmarks
    
    def start_recording(self):
        """Start recording landmarks"""
        with self.lock:
            self.data_buffer = []
            self.is_recording = True
    
    def stop_recording(self):
        """Stop recording and return collected data"""
        with self.lock:
            self.is_recording = False
            
            if len(self.data_buffer) == 0:
                return None
            
            df = pd.DataFrame(self.data_buffer, columns=self.landmark_columns)
            self.data_buffer = []
            return df
    
    def save_to_csv(self, filepath, data):
        """Save landmark data to CSV"""
        try:
            if data is not None and not data.empty:
                data.to_csv(filepath, index=False)
                print(f"✓ MediaPipe landmarks saved: {filepath} ({len(data)} frames)")
                return True
            else:
                print(f"⚠ MediaPipe: No landmark data collected (no hand detected during recording)")
                return False
        except Exception as e:
            print(f"✗ Error saving MediaPipe data: {e}")
            return False
    
    def get_frame_count(self):
        """Get number of recorded frames"""
        with self.lock:
            return len(self.data_buffer)
    
    def is_hand_detected(self):
        """Check if hand is currently detected"""
        with self.lock:
            return self.current_landmarks is not None
