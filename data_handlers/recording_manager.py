"""
Recording Manager
Coordinates synchronized recording from all sensors
Manages file structure and naming conventions
"""

import os
import threading
import time
from datetime import datetime
import config
from utils.csv_manager import CSVManager
from data_handlers.fmg_handler import create_fmg_band
from data_handlers.tap_handler import TapStrapHandler
from data_handlers.mediapipe_handler import MediaPipeHandler


class RecordingManager:
    """Manages synchronized multimodal data recording"""
    
    def __init__(self):
        self.csv_manager = CSVManager()
        
        # Initialize all sensors - FMG bands with hardware support
        self.fmg_band_1 = create_fmg_band(band_id=1, port=config.FMG_BAND_1_PORT)
        self.fmg_band_2 = create_fmg_band(band_id=2, port=config.FMG_BAND_2_PORT)
        self.tap_strap_1 = TapStrapHandler(strap_id=1)
        self.tap_strap_2 = TapStrapHandler(strap_id=2)
        self.mediapipe = MediaPipeHandler()
        
        self.is_recording = False
        self.recording_thread = None
        self.recording_duration = config.RECORDING_DURATION
        
        # Current session info
        self.participant_name = None
        self.gesture_name = None
        self.trial_number = None
        self.trial_folder = None
        self.timestamp = None
    
    def initialize_sensors(self):
        """Initialize all sensors for live streaming"""
        # Start FMG bands
        self.fmg_band_1.start_streaming()
        self.fmg_band_2.start_streaming()
        
        # Start TAP straps
        self.tap_strap_1.start_streaming()
        self.tap_strap_2.start_streaming()
        
        # Start camera
        self.mediapipe.start_camera()
    
    def stop_sensors(self):
        """Stop all sensor streaming"""
        self.fmg_band_1.stop_streaming()
        self.fmg_band_2.stop_streaming()
        self.tap_strap_1.stop_streaming()
        self.tap_strap_2.stop_streaming()
        self.mediapipe.stop_camera()
    
    def prepare_recording(self, participant_name, gesture_name):
        """Prepare for recording - create folder structure"""
        self.participant_name = participant_name
        self.gesture_name = gesture_name
        
        # Get next trial number
        self.trial_number = self.csv_manager.get_next_trial_number(
            participant_name, gesture_name
        )
        
        # Create folder structure
        participant_folder = os.path.join(config.DATA_DIR, participant_name)
        gesture_folder = os.path.join(participant_folder, gesture_name)
        self.trial_folder = os.path.join(gesture_folder, f"Trial_{self.trial_number:02d}")
        
        os.makedirs(self.trial_folder, exist_ok=True)
        
        # Generate timestamp
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        return self.trial_number
    
    def start_recording(self):
        """Start synchronized recording from all sensors"""
        if self.is_recording:
            return False
        
        # Log the recording event
        self.csv_manager.log_recording_event(
            self.participant_name,
            self.gesture_name,
            self.trial_number
        )
        
        self.is_recording = True
        self.recording_thread = threading.Thread(target=self._recording_loop, daemon=True)
        self.recording_thread.start()
        
        return True
    
    def _recording_loop(self):
        """Main recording loop - runs for fixed duration"""
        # Start all sensors recording
        self.fmg_band_1.start_recording()
        self.fmg_band_2.start_recording()
        self.tap_strap_1.start_recording()
        self.tap_strap_2.start_recording()
        self.mediapipe.start_recording()
        
        # Record for specified duration
        time.sleep(self.recording_duration)
        
        # Stop all sensors
        fmg1_data = self.fmg_band_1.stop_recording()
        fmg2_data = self.fmg_band_2.stop_recording()
        tap1_data = self.tap_strap_1.stop_recording()
        tap2_data = self.tap_strap_2.stop_recording()
        mediapipe_data = self.mediapipe.stop_recording()
        
        # Save all data files
        self._save_all_data(fmg1_data, fmg2_data, tap1_data, tap2_data, mediapipe_data)
        
        self.is_recording = False
    
    def _save_all_data(self, fmg1_data, fmg2_data, tap1_data, tap2_data, mediapipe_data):
        """Save all sensor data to CSV files"""
        base_filename = f"{self.participant_name}_{self.gesture_name}_Trial{self.trial_number:02d}"
        
        # Save FMG Band 1
        fmg1_path = os.path.join(self.trial_folder, f"{base_filename}_FMG_Band_1.csv")
        self.fmg_band_1.save_to_csv(fmg1_path, fmg1_data)
        
        # Save FMG Band 2
        fmg2_path = os.path.join(self.trial_folder, f"{base_filename}_FMG_Band_2.csv")
        self.fmg_band_2.save_to_csv(fmg2_path, fmg2_data)
        
        # Save TAP Strap 1
        if tap1_data is not None and not tap1_data.empty:
            tap1_path = os.path.join(self.trial_folder, f"{base_filename}_TAP_Strap_1.csv")
            self.tap_strap_1.save_to_csv(tap1_path, tap1_data)
            print(f"TAP Strap 1: Saved data to {tap1_path}")
        else:
            print(f"TAP Strap 1: No data to save")
        
        # Save TAP Strap 2
        if tap2_data is not None and not tap2_data.empty:
            tap2_path = os.path.join(self.trial_folder, f"{base_filename}_TAP_Strap_2.csv")
            self.tap_strap_2.save_to_csv(tap2_path, tap2_data)
            print(f"TAP Strap 2: Saved data to {tap2_path}")
        else:
            print(f"TAP Strap 2: No data to save")
        
        # Save MediaPipe Landmarks (CV Landmarks)
        mediapipe_path = os.path.join(self.trial_folder, f"{base_filename}_CV_Landmarks.csv")
        self.mediapipe.save_to_csv(mediapipe_path, mediapipe_data)
        
        print(f"Recording saved to: {self.trial_folder}")
    
    def get_recording_status(self):
        """Get current recording status"""
        return {
            "is_recording": self.is_recording,
            "participant": self.participant_name,
            "gesture": self.gesture_name,
            "trial": self.trial_number
        }
