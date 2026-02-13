# Running the Multimodal Gesture Data Acquisition GUI

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

Note: If you encounter issues with `tap-python-sdk`, the application will run in simulator mode.

## Running the Application

```bash
python main.py
```

## Application Workflow

1. **Home Page**: Welcome screen with "Start Data Collection" button
2. **Participant Page**: Add/edit participant information
3. **Gesture Selection**: Choose from 44 available gestures (A-Z, 0-9, functional)
4. **Recording Interface**: 
   - Live camera feed with MediaPipe hand landmarks
   - Real-time FMG band plots (2 bands)
   - TAP Strap status (2 straps)
   - 11-second fixed recording duration
   - Data saved automatically in structured folders

## Data Output

Recorded data is saved in:
```
Data/
└── Participant_Name/
    └── Gesture_Name/
        └── Trial_01/
            ├── ParticipantName_GestureName_Trial01_Timestamp_FMG_Band_1.csv
            ├── ParticipantName_GestureName_Trial01_Timestamp_FMG_Band_2.csv
            ├── ParticipantName_GestureName_Trial01_Timestamp_TAP_Strap_1.csv
            ├── ParticipantName_GestureName_Trial01_Timestamp_TAP_Strap_2.csv
            └── ParticipantName_GestureName_Trial01_Timestamp_MediaPipe_Landmarks.csv
```

## Features

- ✅ Synchronized multimodal data recording
- ✅ Real-time sensor visualizations
- ✅ Professional UI with PyQt5
- ✅ Automatic trial numbering
- ✅ Participant management with CSV storage
- ✅ MediaPipe hand landmark detection
- ✅ FMG band simulator (6 FSR + 9 IMU channels)
- ✅ TAP Strap simulator (ready for real hardware)

## Hardware Integration

### FMG Bands
The current implementation uses a simulator. To integrate real FMG bands, modify `data_handlers/fmg_handler.py` with your hardware API.

### TAP Straps
The application is ready for TAP Strap hardware. Ensure devices are paired via Bluetooth before launching the app. If hardware is unavailable, simulator mode activates automatically.

## Troubleshooting

**Camera not working?**
- Check camera permissions on macOS (System Preferences → Security & Privacy → Camera)
- Verify no other application is using the camera

**Import errors?**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Some packages may require specific versions

**GUI not displaying properly?**
- Try updating PyQt5: `pip install --upgrade PyQt5`
