"""
CSV Manager for participant data and recording logs
Handles thread-safe reading and writing of CSV files
"""

import pandas as pd
import os
from datetime import datetime
import threading
import config

class CSVManager:
    def __init__(self):
        self.lock = threading.Lock()
        self.initialize_csv_files()
    
    def initialize_csv_files(self):
        """Initialize participant and log CSV files if they don't exist"""
        # Initialize participants CSV
        if not os.path.exists(config.PARTICIPANTS_CSV):
            df = pd.DataFrame(columns=config.PARTICIPANT_FIELDS)
            df.to_csv(config.PARTICIPANTS_CSV, index=False)
        
        # Initialize data collection log CSV
        if not os.path.exists(config.DATA_COLLECTION_LOG_CSV):
            log_columns = [
                "Timestamp",
                "Participant_Name",
                "Gesture_Name",
                "Trial_Number",
                "Event"
            ]
            df = pd.DataFrame(columns=log_columns)
            df.to_csv(config.DATA_COLLECTION_LOG_CSV, index=False)
    
    def load_participants(self):
        """Load all participants from CSV"""
        with self.lock:
            try:
                df = pd.read_csv(config.PARTICIPANTS_CSV)
                return df.to_dict('records')
            except Exception as e:
                print(f"Error loading participants: {e}")
                return []
    
    def add_participant(self, participant_data):
        """Add a new participant to the CSV"""
        with self.lock:
            try:
                df = pd.read_csv(config.PARTICIPANTS_CSV)
                new_row = pd.DataFrame([participant_data])
                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv(config.PARTICIPANTS_CSV, index=False)
                return True
            except Exception as e:
                print(f"Error adding participant: {e}")
                return False
    
    def update_participant(self, participant_name, updated_data):
        """Update an existing participant's information"""
        with self.lock:
            try:
                df = pd.read_csv(config.PARTICIPANTS_CSV)
                # Find the row with matching name
                mask = df['Name'] == participant_name
                if mask.any():
                    # Update the row
                    for key, value in updated_data.items():
                        if key in df.columns:
                            df.loc[mask, key] = value
                    df.to_csv(config.PARTICIPANTS_CSV, index=False)
                    return True
                return False
            except Exception as e:
                print(f"Error updating participant: {e}")
                return False
    
    def participant_exists(self, participant_name):
        """Check if a participant already exists"""
        with self.lock:
            try:
                df = pd.read_csv(config.PARTICIPANTS_CSV)
                return participant_name in df['Name'].values
            except Exception as e:
                print(f"Error checking participant: {e}")
                return False
    
    def log_recording_event(self, participant_name, gesture_name, trial_number):
        """Log a recording event to the data collection log"""
        with self.lock:
            try:
                df = pd.read_csv(config.DATA_COLLECTION_LOG_CSV)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                new_log = {
                    "Timestamp": timestamp,
                    "Participant_Name": participant_name,
                    "Gesture_Name": gesture_name,
                    "Trial_Number": trial_number,
                    "Event": "Recording_Started"
                }
                new_row = pd.DataFrame([new_log])
                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv(config.DATA_COLLECTION_LOG_CSV, index=False)
                return timestamp
            except Exception as e:
                print(f"Error logging event: {e}")
                return None
    
    def get_next_trial_number(self, participant_name, gesture_name):
        """Get the next trial number for a participant-gesture combination"""
        with self.lock:
            try:
                df = pd.read_csv(config.DATA_COLLECTION_LOG_CSV)
                # Filter for this participant and gesture
                mask = (df['Participant_Name'] == participant_name) & \
                       (df['Gesture_Name'] == gesture_name)
                trials = df[mask]['Trial_Number'].values
                
                if len(trials) > 0:
                    return int(max(trials)) + 1
                else:
                    return 1
            except Exception as e:
                print(f"Error getting trial number: {e}")
                return 1
