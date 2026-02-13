"""
Configuration file for Multimodal Gesture Data Acquisition GUI
Contains all constants, file paths, and settings
"""

import os

# Application Settings
APP_NAME = "Multimodal Gesture Data Acquisition System"
APP_VERSION = "1.0.0"

# Recording Settings
RECORDING_DURATION = 17  # seconds
FMG_SAMPLING_RATE = 200  # Hz
TAP_SAMPLING_RATE = 200  # Hz for finger accelerometers
TAP_IMU_SAMPLING_RATE = 208  # Hz for thumb IMU
CAMERA_FPS = 30  # frames per second
CAMERA_INDEX = 1  # Camera device index (0 = default, 1 = external)

# FMG Band Hardware Configuration
FMG_BAND_1_PORT = "/dev/tty.usbserial-10"
FMG_BAND_2_PORT = "/dev/tty.usbserial-110"
FMG_BAUD_RATE = 115200
FMG_SERIAL_TIMEOUT = 1.0  # seconds

# FMG Band Data Configuration
FMG_FSR_CHANNELS = 6          # 6 FSR sensors per band
FMG_IMU_CHANNELS = 12         # 3 orientation + 3 accel + 3 gyro + 3 magnetometer
FMG_TOTAL_CHANNELS = FMG_FSR_CHANNELS + FMG_IMU_CHANNELS  # 18 total channels

# TAP Strap Configuration
TAP_FINGERS = 5  # Thumb, Index, Middle, Ring, Little
TAP_AXES = 3  # X, Y, Z
TAP_FINGER_CHANNELS = TAP_FINGERS * TAP_AXES  # 15 channels
TAP_IMU_CHANNELS = 6  # accel_xyz, gyro_xyz

# MediaPipe Configuration
MEDIAPIPE_LANDMARKS = 21  # hand landmarks
MEDIAPIPE_COORDS = 3  # x, y, z per landmark

# Gesture List
ALPHABETIC_GESTURES = [chr(i) for i in range(ord('A'), ord('Z') + 1)]
NUMERIC_GESTURES = [str(i) for i in range(1, 10) if i not in [2]]  # Exclude 0 and 2
FUNCTIONAL_GESTURES = [
    "Thumbs_Up",
    "Thumbs_Down",
    "Radial_Deviation",
    "Ulnar_Deviation",
    "Fist_Close",
    "Flex",
    "Extend"
]

ALL_GESTURES = ALPHABETIC_GESTURES + NUMERIC_GESTURES + FUNCTIONAL_GESTURES

# Directory Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "Data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
VIDEOS_DIR = os.path.join(ASSETS_DIR, "videos")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")

# CSV Files
PARTICIPANTS_CSV = os.path.join(BASE_DIR, "participants.csv")
DATA_COLLECTION_LOG_CSV = os.path.join(BASE_DIR, "data_collection_log.csv")

# Participant Fields
PARTICIPANT_FIELDS = [
    "Name",
    "Mobile_Number",
    "Age",
    "Gender",
    "Height_cm",
    "Weight_kg",
    "Handedness",
    "Dominant_Hand",
    "Forearm_Circumference_cm",
    "Forearm_Length_cm",
    "Additional_Details"
]

# UI Styling - Modern Teal Theme
THEME_COLOR = "#2a4349"  # Primary dark teal
ACCENT_COLOR = "#3d7a82"  # Medium teal
SECONDARY_COLOR = "#5fa8b3"  # Light teal
SUCCESS_COLOR = "#27AE60"  # Green
WARNING_COLOR = "#E67E22"  # Orange
DANGER_COLOR = "#E74C3C"  # Red
BACKGROUND_COLOR = "#f5f7f8"  # Light gray
SURFACE_COLOR = "#ffffff"  # White
TEXT_COLOR = "#2a4349"  # Primary dark teal
TEXT_SECONDARY = "#6b7f84"  # Muted teal
BORDER_COLOR = "#d0dde0"  # Light border

BUTTON_STYLE = f"""
    QPushButton {{
        background-color: {ACCENT_COLOR};
        color: white;
        border: none;
        padding: 12px 24px;
        font-size: 14px;
        font-weight: 600;
        border-radius: 6px;
    }}
    QPushButton:hover {{
        background-color: {SECONDARY_COLOR};
    }}
    QPushButton:pressed {{
        background-color: {THEME_COLOR};
    }}
    QPushButton:disabled {{
        background-color: {BORDER_COLOR};
        color: {TEXT_SECONDARY};
    }}
"""

RECORD_BUTTON_STYLE = f"""
    QPushButton {{
        background-color: {DANGER_COLOR};
        color: white;
        border: none;
        padding: 10px 20px;
        font-size: 15px;
        font-weight: bold;
        border-radius: 8px;
    }}
    QPushButton:hover {{
        background-color: #C0392B;
    }}
    QPushButton:pressed {{
        background-color: #A93226;
    }}
    QPushButton:disabled {{
        background-color: {BORDER_COLOR};
        color: {TEXT_SECONDARY};
    }}
"""

# Ensure directories exist
def create_directories():
    """Create all necessary directories if they don't exist"""
    dirs = [DATA_DIR, ASSETS_DIR, VIDEOS_DIR, IMAGES_DIR, AUDIO_DIR]
    for directory in dirs:
        os.makedirs(directory, exist_ok=True)
