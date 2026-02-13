

# Multimodal Gesture Data Acquisition GUI

**FMG Bands + TAP Strap + MediaPipe Computer Vision**

---

## 1. Project Description

This project is a **desktop-based Graphical User Interface (GUI)** for **synchronized multimodal gesture data acquisition**.

The system records gesture data **simultaneously** from:

* Two FMG bands (FSR + IMU)
* Two TAP Strap wearable devices (Bluetooth)
* Computer vision hand landmarks using MediaPipe

The GUI is designed for **gesture recognition research**, **sign language datasets**, and **biomedical sensing experiments**, with a strong focus on **structured data collection**, **repeatability**, and **professional UI/UX**.

---

## 2. System Components

### 2.1 FMG Bands (2 Units)

Each FMG band provides:

**FSR Data**

* 6 force-sensitive resistor channels

**IMU Data**

* Roll
* Pitch
* Yaw
* Accelerometer X, Y, Z
* Gyroscope X, Y, Z

**Total channels per FMG band:**
6 FSR + 9 IMU = **15 channels**

Both FMG bands are displayed **separately** in the GUI using real-time plots.

---

### 2.2 TAP Strap Devices (2 Units)

Two TAP Strap devices are connected via Bluetooth using the official Python SDK:
[https://github.com/TapWithUs/tap-python-sdk](https://github.com/TapWithUs/tap-python-sdk)
(TapWithUs)

Each TAP Strap provides:

**Finger Accelerometers**

* Five fingers (Thumb, Index, Middle, Ring, Little)
* 3-axis accelerometer per finger
* Sampling rate: **200 Hz**
* Configurable ranges: ±2G, ±4G, ±8G, ±16G

**Thumb IMU**

* 3-axis accelerometer
* 3-axis gyroscope
* Sampling rate: **208 Hz**
* Accelerometer range: ±2G to ±16G
* Gyroscope range: ±125 to ±2000 dps

All TAP Strap data streams are **visualized live** to confirm data capture.

---

### 2.3 Computer Vision (MediaPipe)

* Live RGB camera feed
* MediaPipe hand landmark detection
* Landmark points overlaid on the video
* Landmark coordinates recorded frame-by-frame

---

## 3. GUI Pages and Workflow

The GUI follows a **fixed step-by-step workflow** to avoid data inconsistency.

---

## 4. Home / Welcome Page

* Professional welcome screen
* Project title and description
* Clean and modern UI design
* Navigation buttons to:

  * Participant Information
  * Gesture Recording

---

## 5. Participant Information Page

This page is used to **register, edit, and select participants**.

### 5.1 Collected Participant Details

The following fields are collected:

* Name
* Mobile Number
* Age
* Gender
* Height (cm)
* Weight (kg)
* Handedness (Right / Left / Ambidextrous)
* Dominant hand (for single-hand gestures)
* Forearm Circumference (cm)
* Forearm Length (cm)
* Additional Details

### 5.2 Participant Data Handling

* All participant data is stored in a **common CSV file**
* On opening the page:

  * Existing participant names are displayed
  * Each participant has an **Edit option**
* New participants can be added
* CSV read/write operations are handled internally by the GUI

After selecting or adding a participant, the user proceeds to the **Gesture Selection Page**.

---

## 6. Gesture Selection Page

The gesture selection page displays the full gesture list.

### 6.1 Supported Gestures

**Alphanumeric Gestures**

* A–Z
* 0–9

**Functional / Anatomical Gestures**

* Thumbs Up
* Thumbs Down
* Pronation
* Supination
* Radial Deviation
* Ulnar Deviation
* Fist Close
* Rest

Once a gesture is selected, the system moves to the **Main Recording Page**.

---

## 7. Main Recording Page

This is the **core data acquisition interface**.

### 7.1 Live Visual Components

* Camera feed with MediaPipe hand landmarks
* FMG Band 1 plots:

  * 6-channel FSR
  * IMU signals
* FMG Band 2 plots:

  * 6-channel FSR
  * IMU signals
* TAP Strap 1 live sensor data
* TAP Strap 2 live sensor data

These visuals allow the operator to confirm that **all sensors are actively streaming**.

---

### 7.2 Gesture Guidance

For each selected gesture:

* Gesture **demonstration video**

  * Includes a Play button
* Gesture **static image**
* **Common instruction audio**

  * Same audio used for all gestures

---

## 8. Recording Logic

### 8.1 Start Recording

When the **Start Recording** button is pressed:

1. A new folder is created using the **participant name**
2. Inside it, a folder is created for the **selected gesture**
3. Inside the gesture folder, a **trial folder** is created
4. All sensor recordings start simultaneously
5. Gesture video plays automatically
6. Instruction audio plays automatically
7. Gesture image is displayed

---

### 8.2 Recording Duration

* Fixed recording duration: **11 seconds**
* Recording stops automatically after 11 seconds
* Manual stopping is not allowed

---

### 8.3 Trial Handling

* Each gesture maintains its own trial counter
* Trial number increments automatically every time recording starts
* Trials are unique per **participant + gesture**

---

## 9. Data Storage Structure

```
Data/
└── Participant_Name/
    └── Gesture_Name/
        └── Trial_01/
            ├── FMG_Band_1.csv
            ├── FMG_Band_2.csv
            ├── TAP_Strap_1.csv
            ├── TAP_Strap_2.csv
            ├── MediaPipe_Landmarks.csv
        └── Trial_02/
```

Only **recorded data files** are stored inside trial folders.

---

## 10. File Naming Convention

Each file name includes:

```
ParticipantName_GestureName_TrialNumber_Timestamp.csv
```

This ensures:

* Clear traceability
* Easy dataset parsing
* Long-term usability

---

## 11. Data Collection Log CSV

A **separate CSV file** is maintained to log:

* Participant name
* Gesture name
* Trial number
* Timestamp
* Recording event (Start pressed)

This file tracks **who recorded what and when**.

---

## 12. TAP Strap Data Reading (Reference)

Example TAP Strap raw data acquisition code:

```python
import asyncio
from tapsdk import TapSDK, TapInputMode

class TapReader:
    def __init__(self, logger):
        self.logger = logger

    def on_raw(self, _, packets):
        for p in packets:
            t = str(p["type"]).lower()
            d = p["payload"]

            if "imu" in t:
                self.logger.log_tap_imu(d[:3], d[3:])
            elif "accel" in t:
                finger = t.split("_")[-1]
                self.logger.log_tap_accel(finger, d)

    async def run(self):
        tap = TapSDK()
        await tap.run()
        await tap.register_raw_data_events(self.on_raw)
        await tap.set_input_mode(
            TapInputMode("raw", sensitivity=[3, 3, 3])
        )

        while True:
            await asyncio.sleep(0.01)
```

---

## 13. UI / UX Requirements

* Highly professional appearance
* Consistent color theme
* Clear navigation flow
* Real-time feedback for sensor activity
* Minimal distractions during recording
* Research-lab–grade layout

---

## 14. Intended Use

* Gesture recognition dataset creation
* FMG and IMU signal analysis
* Multimodal sensor fusion
* Sign language research
* Biomedical and rehabilitation studies

---

## 15. End Note

This GUI provides a **structured, synchronized, and scalable framework** for multimodal gesture data acquisition, ensuring **high-quality datasets** and **repeatable experiments**.

