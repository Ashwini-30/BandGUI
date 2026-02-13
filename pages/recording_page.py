"""
Recording Page - Main data acquisition interface
Live visualization of all sensors, video player, and recording controls
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QGridLayout, QGroupBox, QProgressBar, QSizePolicy, QSpacerItem, QSlider)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QUrl
from PyQt6.QtGui import QFont, QPixmap, QImage, QPainter
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
import pyqtgraph as pg
import cv2
import numpy as np
import config
import os
from data_handlers.recording_manager import RecordingManager


class RecordingPage(QWidget):
    """Main recording interface with live sensor visualizations and video player"""
    
    # Signals
    navigate_to_gesture = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.participant_name = None
        self.gesture_name = None
        self.trial_number = None
        self.current_gesture_index = 0
        self.all_gestures = config.ALL_GESTURES
        
        # Recording manager
        self.recording_manager = RecordingManager()
        
        # Video player
        self.media_player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.audio_output)
        
        # Audio player for recording start sound
        self.audio_player = QMediaPlayer()
        self.audio_player_output = QAudioOutput()
        self.audio_player.setAudioOutput(self.audio_player_output)
        
        # Load recording start audio
        audio_path = os.path.join(config.AUDIO_DIR, "GUIaudio.mp3")
        if os.path.exists(audio_path):
            self.audio_player.setSource(QUrl.fromLocalFile(audio_path))
        
        # Timers for updating displays
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_displays)
        self.update_timer.setInterval(100)  # Update every 100ms
        
        self.recording_timer = QTimer()
        self.recording_timer.timeout.connect(self.update_recording_progress)
        self.recording_timer.setInterval(100)
        
        self.recording_start_time = 0
        self.recording_elapsed = 0
        
        self.init_ui()
    
    def set_session(self, participant_name, gesture_name):
        """Set current recording session"""
        self.participant_name = participant_name
        self.gesture_name = gesture_name
        
        # Find gesture index for navigation
        if gesture_name in self.all_gestures:
            self.current_gesture_index = self.all_gestures.index(gesture_name)
        
        # Prepare recording
        self.trial_number = self.recording_manager.prepare_recording(
            participant_name, gesture_name
        )
        
        # Update UI
        self.update_gesture_display()
        
        # Start sensor streaming
        self.recording_manager.initialize_sensors()
        
        # Update connection status for all sensors
        self.update_connection_status()
        
        # Start update timer
        self.update_timer.start()
    
    def update_gesture_display(self):
        """Update gesture image, video, and labels"""
        # Update labels
        self.participant_label.setText(f"Participant: {self.participant_name}")
        self.gesture_label.setText(f"Gesture: {self.gesture_name}")
        self.trial_label.setText(f"Trial: {self.trial_number}")
        
        # Update gesture image - try multiple formats
        image_found = False
        for ext in ['.png', '.jpg', '.jpeg', '.PNG', '.JPG', '.JPEG']:
            image_path = os.path.join(config.IMAGES_DIR, f"{self.gesture_name}{ext}")
            if os.path.exists(image_path):
                pixmap = QPixmap(image_path)
                scaled_pixmap = pixmap.scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation)
                self.gesture_image_label.setPixmap(scaled_pixmap)
                image_found = True
                break
        
        if not image_found:
            self.gesture_image_label.setText("🖐️")
        
        # Load gesture video - try multiple formats
        video_found = False
        for ext in ['.mp4', '.MP4', '.mov', '.MOV', '.avi', '.AVI']:
            video_path = os.path.join(config.VIDEOS_DIR, f"{self.gesture_name}{ext}")
            if os.path.exists(video_path):
                self.media_player.setSource(QUrl.fromLocalFile(video_path))
                video_found = True
                break
        
        if not video_found:
            self.media_player.setSource(QUrl())
    
    def init_ui(self):
        """Initialize UI"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(4)
        main_layout.setContentsMargins(4, 4, 4, 4)
        
        # Row 1: Header with session info
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Row 2: Camera (50%) + Image (25%) + Video (25%) - All in ONE ROW
        media_layout = QHBoxLayout()
        media_layout.setSpacing(4)
        
        # Camera feed (50% - larger)
        camera_group = self.create_camera_group()
        media_layout.addWidget(camera_group, stretch=2)
        
        # Gesture image (25%)
        gesture_image_group = self.create_gesture_image_group()
        media_layout.addWidget(gesture_image_group, stretch=1)
        
        # Video (25%)
        video_group = self.create_video_group()
        media_layout.addWidget(video_group, stretch=1)
        
        main_layout.addLayout(media_layout, stretch=0)
        
        # Row 3: TAP Straps (left) + FMG Bands (right)
        data_layout = QHBoxLayout()
        data_layout.setSpacing(4)
        
        # Left column: TAP Straps
        tap_container = QVBoxLayout()
        tap_container.setSpacing(4)
        tap1_group = self.create_tap_individual_group(1)
        tap2_group = self.create_tap_individual_group(2)
        tap_container.addWidget(tap1_group)
        tap_container.addWidget(tap2_group)
        
        # Right column: FMG Bands - Horizontal layout
        fmg_container = QHBoxLayout()
        fmg_container.setSpacing(4)
        fmg1_group = self.create_fmg_group("FMG Band 1", 1)
        fmg2_group = self.create_fmg_group("FMG Band 2", 2)
        fmg_container.addWidget(fmg1_group)
        fmg_container.addWidget(fmg2_group)
        
        data_layout.addLayout(tap_container, stretch=1)
        data_layout.addLayout(fmg_container, stretch=3)
        
        main_layout.addLayout(data_layout, stretch=1)
        
        # Row 4: Recording controls
        controls = self.create_recording_controls()
        main_layout.addWidget(controls, stretch=0)
        
        self.setLayout(main_layout)
        self.setStyleSheet(f"background-color: {config.BACKGROUND_COLOR};")
    
    def create_header(self):
        """Create header with session info"""
        header = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(15, 10, 15, 10)
        
        title = QLabel("🎥 Recording Interface")
        title_font = QFont("Arial", 18, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {config.THEME_COLOR};")
        layout.addWidget(title)
        
        layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.participant_label = QLabel("Participant: -")
        self.gesture_label = QLabel("Gesture: -")
        self.trial_label = QLabel("Trial: -")
        
        for label in [self.participant_label, self.gesture_label, self.trial_label]:
            label.setFont(QFont("Arial", 12, QFont.Weight.DemiBold))
            label.setStyleSheet(f"""
                color: {config.SURFACE_COLOR};
                background-color: {config.ACCENT_COLOR};
                padding: 6px 12px;
                border-radius: 5px;
                margin-left: 8px;
            """)
            layout.addWidget(label)
        
        header.setLayout(layout)
        header.setStyleSheet(f"background-color: {config.SURFACE_COLOR}; border-radius: 8px;")
        return header
    
    def create_gesture_image_group(self):
        """Create compact gesture image display"""
        group = QGroupBox("🖐️ Gesture")
        group.setStyleSheet(self.get_group_style())
        
        layout = QVBoxLayout()
        layout.setSpacing(2)
        layout.setContentsMargins(4, 4, 4, 4)
        
        self.gesture_image_label = QLabel()
        self.gesture_image_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.gesture_image_label.setScaledContents(True)  # Scale image to fill label
        self.gesture_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.gesture_image_label.setStyleSheet(f"""
            background-color: {config.BACKGROUND_COLOR};
            border: 2px solid {config.BORDER_COLOR};
            border-radius: 6px;
            font-size: 48px;
        """)
        self.gesture_image_label.setText("📷")
        layout.addWidget(self.gesture_image_label)
        
        group.setLayout(layout)
        return group
    
    def create_video_group(self):
        """Create compact video player"""
        group = QGroupBox("📺 Video")
        group.setStyleSheet(self.get_group_style())
        
        layout = QVBoxLayout()
        layout.setSpacing(2)
        layout.setContentsMargins(4, 4, 4, 4)
        
        # Video widget
        self.video_widget = QVideoWidget()
        self.video_widget.setMinimumSize(180, 180)
        self.video_widget.setStyleSheet(f"""
            background-color: black;
            border: 2px solid {config.BORDER_COLOR};
            border-radius: 6px;
        """)
        self.media_player.setVideoOutput(self.video_widget)
        layout.addWidget(self.video_widget)
        
        # Video controls with play, pause, and replay buttons (centered)
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(8)
        
        # Add stretch to center buttons
        controls_layout.addStretch()
        
        # Play button
        self.play_btn = QPushButton("▶")
        self.play_btn.setFixedSize(40, 30)
        self.play_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.SUCCESS_COLOR};
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: 600;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: #229954;
            }}
        """)
        self.play_btn.clicked.connect(self.play_video)
        controls_layout.addWidget(self.play_btn)
        
        # Pause button
        self.pause_btn = QPushButton("⏸")
        self.pause_btn.setFixedSize(40, 30)
        self.pause_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.WARNING_COLOR};
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: 600;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: #D35400;
            }}
        """)
        self.pause_btn.clicked.connect(self.pause_video)
        controls_layout.addWidget(self.pause_btn)
        
        # Replay button
        self.replay_btn = QPushButton("🔄")
        self.replay_btn.setFixedSize(40, 30)
        self.replay_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.ACCENT_COLOR};
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: 600;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {config.SECONDARY_COLOR};
            }}
        """)
        self.replay_btn.clicked.connect(self.replay_video)
        controls_layout.addWidget(self.replay_btn)
        
        # Add stretch to center buttons
        controls_layout.addStretch()
        
        layout.addLayout(controls_layout)
        
        group.setLayout(layout)
        return group
    
    def create_camera_group(self):
        """Create camera feed display"""
        group = QGroupBox("📹 Camera Feed (MediaPipe)")
        group.setStyleSheet(self.get_group_style())
        
        layout = QVBoxLayout()
        
        self.camera_label = QLabel()
        self.camera_label.setMinimumSize(300, 225)
        self.camera_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.camera_label.setStyleSheet(f"""
            background-color: black;
            border: 2px solid {config.ACCENT_COLOR};
            border-radius: 6px;
        """)
        self.camera_label.setText("Camera initializing...")
        layout.addWidget(self.camera_label)
        
        group.setLayout(layout)
        return group
    
    def create_fmg_group(self, title, band_id):
        """Create FMG band visualization"""
        group = QGroupBox(f"📊 {title}")
        group.setStyleSheet(self.get_group_style())
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(8, 5, 8, 5)
        
        # Connection status label - only show when not connected
        status_label = QLabel()
        status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Check connection status from recording manager
        is_connected = False
        if band_id == 1:
            is_connected = self.recording_manager.fmg_band_1.is_connected()
            self.fmg1_status_label = status_label  # Store reference
        else:
            is_connected = self.recording_manager.fmg_band_2.is_connected()
            self.fmg2_status_label = status_label  # Store reference
        
        # Only show status if NOT connected
        if not is_connected:
            status_label.setText("✗ Not Connected")
            status_label.setStyleSheet(f"""
                padding: 2px 8px;
                border-radius: 3px;
                font-size: 9px;
                font-weight: 500;
                background-color: {config.DANGER_COLOR};
                color: white;
            """)
            layout.addWidget(status_label)
        else:
            # Hide status when connected
            status_label.hide()
        
        # FSR Plot - Y-axis 0-8V, X-axis auto-scrolling
        fsr_widget = pg.PlotWidget(title="FSR Sensors (FSR1-FSR6)")
        fsr_widget.setBackground('w')
        fsr_widget.setLabel('left', 'Force (Volts)', units='V')
        fsr_widget.setLabel('bottom', 'Time', units='s')
        fsr_widget.setYRange(0, 8, padding=0)  # Fixed Y-axis 0-8V
        fsr_widget.enableAutoRange(axis='x')  # Auto X-axis for live scrolling
        fsr_widget.setMinimumHeight(280)
        fsr_widget.showGrid(x=True, y=True, alpha=0.3)
        
        # Add legend with better positioning
        legend = fsr_widget.addLegend(offset=(10, 10))
        legend.setLabelTextSize('11pt')
        
        fsr_widget.setMouseEnabled(x=False, y=False)  # Disable zooming
        
        layout.addWidget(fsr_widget)
        
        # Store references
        if band_id == 1:
            self.fmg1_fsr_plot = fsr_widget
        else:
            self.fmg2_fsr_plot = fsr_widget
        
        group.setLayout(layout)
        return group
    
    def create_tap_group(self):
        """Create TAP Strap status display"""
        group = QGroupBox("🖐️ TAP Strap Status")
        group.setStyleSheet(self.get_group_style())
        
        layout = QHBoxLayout()
        
        self.tap1_label = QLabel("TAP Strap 1\\nInitializing...")
        self.tap2_label = QLabel("TAP Strap 2\\nInitializing...")
        
        for label in [self.tap1_label, self.tap2_label]:
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet(f"""
                background-color: {config.SURFACE_COLOR};
                border: 1px solid {config.BORDER_COLOR};
                border-radius: 6px;
                padding: 20px;
                font-family: Consolas, monospace;
                font-size: 12px;
                color: {config.TEXT_COLOR};
            """)
            layout.addWidget(label)
        
        group.setLayout(layout)
        return group
    
    def create_tap_individual_group(self, strap_id):
        """Create individual TAP Strap status display with plot"""
        group = QGroupBox(f"🖐️ TAP Strap {strap_id}")
        group.setStyleSheet(self.get_group_style())
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(8, 5, 8, 5)
        
        # Connection status label - smaller and more stylish
        status_label = QLabel()
        status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Check connection status
        tap_strap = self.recording_manager.tap_strap_1 if strap_id == 1 else self.recording_manager.tap_strap_2
        is_connected = tap_strap.is_connected()
        
        if is_connected:
            status_label.setText("✓ Connected")
            status_label.setStyleSheet(f"""
                padding: 1px 6px;
                border-radius: 3px;
                font-size: 8px;
                font-weight: 600;
                background-color: {config.SUCCESS_COLOR};
                color: white;
            """)
        else:
            status_label.setText("✗ Not Connected")
            status_label.setStyleSheet(f"""
                padding: 1px 6px;
                border-radius: 3px;
                font-size: 8px;
                font-weight: 500;
                background-color: {config.DANGER_COLOR};
                color: white;
            """)
        
        layout.addWidget(status_label)
        
        # Store reference to status label
        if strap_id == 1:
            self.tap1_status_label = status_label
        else:
            self.tap2_status_label = status_label
        
        # Heat Bar Visualization
        heat_container = QWidget()
        heat_layout = QVBoxLayout()
        heat_layout.setSpacing(2)
        heat_layout.setContentsMargins(0, 5, 0, 5)
        
        # Title
        heat_title = QLabel("🔥 Finger Heat Bars")
        heat_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heat_title.setStyleSheet("font-size: 10px; font-weight: 600; padding: 3px;")
        heat_layout.addWidget(heat_title)
        
        # Finger heat bars (vertical progress bars)
        fingers = [
            ("👍", "Thumb", "thumb"),
            ("☝️", "Index", "index"),
            ("🖕", "Middle", "middle"),
            ("💍", "Ring", "ring"),
            ("🤙", "Little", "little")
        ]
        
        # Container for horizontal layout of bars
        bars_container = QHBoxLayout()
        bars_container.setSpacing(4)
        
        finger_bars = {}
        for emoji, name, key in fingers:
            finger_col = QVBoxLayout()
            finger_col.setSpacing(2)
            
            # Emoji label
            emoji_label = QLabel(emoji)
            emoji_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            emoji_label.setStyleSheet("font-size: 14px;")
            finger_col.addWidget(emoji_label)
            
            # Vertical heat bar (progress bar)
            bar = QProgressBar()
            bar.setOrientation(Qt.Orientation.Vertical)
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setTextVisible(False)
            bar.setFixedWidth(25)
            bar.setMinimumHeight(100)
            bar.setStyleSheet(f"""
                QProgressBar {{
                    border: 1px solid {config.BORDER_COLOR};
                    border-radius: 3px;
                    background-color: #e8f4f8;
                }}
                QProgressBar::chunk {{
                    background-color: #3498db;
                    border-radius: 2px;
                }}
            """)
            finger_col.addWidget(bar)
            
            # Name label
            name_label = QLabel(name)
            name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name_label.setStyleSheet("font-size: 8px; color: #7f8c8d;")
            finger_col.addWidget(name_label)
            
            finger_bars[key] = bar
            bars_container.addLayout(finger_col)
        
        heat_layout.addLayout(bars_container)
        heat_container.setLayout(heat_layout)
        layout.addWidget(heat_container)
        
        # Gyro display
        gyro_label = QLabel("Gyro: 0.0°/s")
        gyro_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gyro_label.setStyleSheet(f"""
            font-size: 9px;
            font-family: 'Courier New', monospace;
            padding: 4px;
            background-color: {config.SURFACE_COLOR};
            border: 1px solid {config.BORDER_COLOR};
            border-radius: 3px;
            color: #34495e;
        """)
        layout.addWidget(gyro_label)
        
        # Store references
        if strap_id == 1:
            self.tap1_finger_bars = finger_bars
            self.tap1_gyro_label = gyro_label
        else:
            self.tap2_finger_bars = finger_bars
            self.tap2_gyro_label = gyro_label
        
        group.setLayout(layout)
        return group
    
    def create_recording_controls(self):
        """Create recording control panel with navigation"""
        group = QGroupBox("🎬 Recording Controls")
        group.setStyleSheet(self.get_group_style())
        
        layout = QVBoxLayout()
        layout.setSpacing(8)
        
        # Progress bar - its own row
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(config.RECORDING_DURATION * 10)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Ready to record")
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                border: 2px solid {config.ACCENT_COLOR};
                border-radius: 6px;
                text-align: center;
                background-color: {config.SURFACE_COLOR};
                height: 30px;
                font-weight: 600;
            }}
            QProgressBar::chunk {{
                background-color: {config.SUCCESS_COLOR};
                border-radius: 4px;
            }}
        """)
        layout.addWidget(self.progress_bar)
        
        # All buttons in one row
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        # Previous button
        prev_btn = QPushButton("◀ Prev")
        prev_btn.setFixedHeight(36)
        prev_btn.setFixedWidth(110)
        prev_btn.setStyleSheet(config.BUTTON_STYLE)
        prev_btn.clicked.connect(self.on_previous_gesture)
        btn_layout.addWidget(prev_btn)
        
        # Next button
        next_btn = QPushButton("Next ▶")
        next_btn.setFixedHeight(36)
        next_btn.setFixedWidth(110)
        next_btn.setStyleSheet(config.BUTTON_STYLE)
        next_btn.clicked.connect(self.on_next_gesture)
        btn_layout.addWidget(next_btn)
        
        # Record button
        self.record_btn = QPushButton("🔴 RECORD")
        self.record_btn.setFixedHeight(40)
        self.record_btn.setMinimumWidth(240)
        self.record_btn.setStyleSheet(config.RECORD_BUTTON_STYLE)
        self.record_btn.clicked.connect(self.on_start_recording)
        btn_layout.addWidget(self.record_btn, stretch=1)
        
        # Back button
        back_btn = QPushButton("⬅ Back")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(110)
        back_btn.setStyleSheet(config.BUTTON_STYLE)
        back_btn.clicked.connect(self.on_back_clicked)
        btn_layout.addWidget(back_btn)
        
        layout.addLayout(btn_layout)
        
        group.setLayout(layout)
        return group
    
    def get_group_style(self):
        """Common group box style"""
        return f"""
            QGroupBox {{
                font-size: 13px;
                font-weight: 600;
                color: {config.THEME_COLOR};
                border: 2px solid {config.ACCENT_COLOR};
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
                background-color: {config.SURFACE_COLOR};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 6px;
            }}
        """
    
    def play_video(self):
        """Play video"""
        if self.media_player.source() != QUrl():
            self.media_player.play()
    
    def pause_video(self):
        """Pause video"""
        self.media_player.pause()
    
    def replay_video(self):
        """Replay video from start"""
        if self.media_player.source() != QUrl():
            self.media_player.setPosition(0)
            self.media_player.play()
    
    def on_previous_gesture(self):
        """Navigate to previous gesture"""
        if self.current_gesture_index > 0:
            self.current_gesture_index -= 1
            self.gesture_name = self.all_gestures[self.current_gesture_index]
            self.trial_number = self.recording_manager.prepare_recording(
                self.participant_name, self.gesture_name
            )
            self.update_gesture_display()
            # Update connection status for all sensors
            self.update_connection_status()
    
    def on_next_gesture(self):
        """Navigate to next gesture"""
        if self.current_gesture_index < len(self.all_gestures) - 1:
            self.current_gesture_index += 1
            self.gesture_name = self.all_gestures[self.current_gesture_index]
            self.trial_number = self.recording_manager.prepare_recording(
                self.participant_name, self.gesture_name
            )
            self.update_gesture_display()
            # Update connection status for all sensors
            self.update_connection_status()
    
    def update_displays(self):
        """Update all live displays"""
        # Update camera feed
        frame = self.recording_manager.mediapipe.get_current_frame()
        if frame is not None:
            self.display_frame(frame)
        
        # Update FMG plots
        self.update_fmg_plots()
        
        # Update TAP status
        self.update_tap_status()
        
        # Update connection status for all sensors
        self.update_connection_status()
    
    def update_connection_status(self):
        """Update connection status for all sensors"""
        # Update FMG Band 1 status - only show when not connected
        if hasattr(self, 'fmg1_status_label'):
            is_connected = self.recording_manager.fmg_band_1.is_connected()
            if is_connected:
                self.fmg1_status_label.hide()
            else:
                self.fmg1_status_label.setText("✗ Not Connected")
                self.fmg1_status_label.setStyleSheet(f"""
                    padding: 2px 8px;
                    border-radius: 3px;
                    font-size: 9px;
                    font-weight: 500;
                    background-color: {config.DANGER_COLOR};
                    color: white;
                """)
                self.fmg1_status_label.show()
        
        # Update FMG Band 2 status - only show when not connected
        if hasattr(self, 'fmg2_status_label'):
            is_connected = self.recording_manager.fmg_band_2.is_connected()
            if is_connected:
                self.fmg2_status_label.hide()
            else:
                self.fmg2_status_label.setText("✗ Not Connected")
                self.fmg2_status_label.setStyleSheet(f"""
                    padding: 2px 8px;
                    border-radius: 3px;
                    font-size: 9px;
                    font-weight: 500;
                    background-color: {config.DANGER_COLOR};
                    color: white;
                """)
                self.fmg2_status_label.show()
        
        # Update TAP Strap 1 status
        if hasattr(self, 'tap1_status_label'):
            is_connected = self.recording_manager.tap_strap_1.is_connected()
            if is_connected:
                self.tap1_status_label.setText("✓ Connected")
                self.tap1_status_label.setStyleSheet(f"""
                    padding: 1px 6px;
                    border-radius: 3px;
                    font-size: 8px;
                    font-weight: 600;
                    background-color: {config.SUCCESS_COLOR};
                    color: white;
                """)
            else:
                self.tap1_status_label.setText("✗ Not Connected")
                self.tap1_status_label.setStyleSheet(f"""
                    padding: 1px 6px;
                    border-radius: 3px;
                    font-size: 8px;
                    font-weight: 500;
                    background-color: {config.DANGER_COLOR};
                    color: white;
                """)
        
        # Update TAP Strap 2 status
        if hasattr(self, 'tap2_status_label'):
            is_connected = self.recording_manager.tap_strap_2.is_connected()
            if is_connected:
                self.tap2_status_label.setText("✓ Connected")
                self.tap2_status_label.setStyleSheet(f"""
                    padding: 1px 6px;
                    border-radius: 3px;
                    font-size: 8px;
                    font-weight: 600;
                    background-color: {config.SUCCESS_COLOR};
                    color: white;
                """)
            else:
                self.tap2_status_label.setText("✗ Not Connected")
                self.tap2_status_label.setStyleSheet(f"""
                    padding: 1px 6px;
                    border-radius: 3px;
                    font-size: 8px;
                    font-weight: 500;
                    background-color: {config.DANGER_COLOR};
                    color: white;
                """)
    
    
    def display_frame(self, frame):
        """Display camera frame"""
        # Convert to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame_rgb.shape
        bytes_per_line = ch * w
        qt_image = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        
        # Scale to fit label
        pixmap = QPixmap.fromImage(qt_image)
        scaled_pixmap = pixmap.scaled(self.camera_label.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                     Qt.TransformationMode.SmoothTransformation)
        self.camera_label.setPixmap(scaled_pixmap)
    
    def update_fmg_plots(self):
        """Update FMG band plots with time-based X-axis and fixed Y ranges"""
        # Get full dataframe to extract timestamps
        df1 = self.recording_manager.fmg_band_1.get_latest_data()
        
        if df1 is not None and len(df1) > 0:
            # Calculate time axis in seconds (relative to first sample)
            time_axis = (df1['Timestamp'].values - df1['Timestamp'].values[0])
            
            # FSR Plot - Clear and redraw
            self.fmg1_fsr_plot.clear()
            fsr_colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
            fsr_labels = ['FSR1', 'FSR2', 'FSR3', 'FSR4', 'FSR5', 'FSR6']
            
            for i in range(6):
                col_name = f"FSR_{i+1}"
                if col_name in df1.columns:
                    values = df1[col_name].values
                    self.fmg1_fsr_plot.plot(time_axis, values,
                                           pen=pg.mkPen(color=fsr_colors[i], width=2.5),
                                           name=fsr_labels[i])
        
        # Band 2 - Same process
        df2 = self.recording_manager.fmg_band_2.get_latest_data()
        
        if df2 is not None and len(df2) > 0:
            time_axis = (df2['Timestamp'].values - df2['Timestamp'].values[0])
            
            # FSR Plot
            self.fmg2_fsr_plot.clear()
            fsr_colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
            fsr_labels = ['FSR1', 'FSR2', 'FSR3', 'FSR4', 'FSR5', 'FSR6']
            
            for i in range(6):
                col_name = f"FSR_{i+1}"
                if col_name in df2.columns:
                    self.fmg2_fsr_plot.plot(time_axis, df2[col_name].values,
                                           pen=pg.mkPen(color=fsr_colors[i], width=2.5),
                                           name=fsr_labels[i])
    
    def update_tap_status(self):
        """Update TAP strap heat bar visualization"""
        import numpy as np
        
        # TAP Strap 1
        df1 = self.recording_manager.tap_strap_1.get_latest_data(num_samples=10)
        if df1 is not None and len(df1) > 0:
            if hasattr(self, 'tap1_finger_bars'):
                fingers = ['Thumb', 'Index', 'Middle', 'Ring', 'Little']
                for finger in fingers:
                    try:
                        accel_x = df1[f'{finger}_Accel_X'].values
                        accel_y = df1[f'{finger}_Accel_Y'].values
                        accel_z = df1[f'{finger}_Accel_Z'].values
                        
                        magnitude = np.sqrt(accel_x**2 + accel_y**2 + accel_z**2)
                        avg_magnitude = np.mean(magnitude)
                        
                        # Scale to 0-100 for bar
                        activity = int(avg_magnitude * 3)
                        activity = min(100, max(0, activity))
                        
                        key = finger.lower()
                        if key in self.tap1_finger_bars:
                            self.tap1_finger_bars[key].setValue(activity)
                            
                            # Apply blue→red heat gradient
                            if activity < 30:
                                color = "#3498db"  # Blue
                            elif activity < 60:
                                color = "#f39c12"  # Orange
                            else:
                                color = "#e74c3c"  # Red
                            
                            self.tap1_finger_bars[key].setStyleSheet(f"""
                                QProgressBar {{
                                    border: 1px solid {config.BORDER_COLOR};
                                    border-radius: 3px;
                                    background-color: #e8f4f8;
                                }}
                                QProgressBar::chunk {{
                                    background-color: {color};
                                    border-radius: 2px;
                                }}
                            """)
                    except Exception as e:
                        print(f"TAP1 {finger} update error: {e}")
                
                if 'Thumb_IMU_Gyro_X' in df1.columns:
                    try:
                        gyro_x = np.mean(df1['Thumb_IMU_Gyro_X'].values)
                        gyro_y = np.mean(df1['Thumb_IMU_Gyro_Y'].values)
                        gyro_z = np.mean(df1['Thumb_IMU_Gyro_Z'].values)
                        motion_intensity = np.sqrt(gyro_x**2 + gyro_y**2 + gyro_z**2)
                        self.tap1_gyro_label.setText(f"Gyro: {motion_intensity:.1f}°/s")
                    except Exception as e:
                        print(f"TAP1 gyro update error: {e}")
        
        # TAP Strap 2
        df2 = self.recording_manager.tap_strap_2.get_latest_data(num_samples=10)
        if df2 is not None and len(df2) > 0:
            if hasattr(self, 'tap2_finger_bars'):
                fingers = ['Thumb', 'Index', 'Middle', 'Ring', 'Little']
                for finger in fingers:
                    try:
                        accel_x = df2[f'{finger}_Accel_X'].values
                        accel_y = df2[f'{finger}_Accel_Y'].values
                        accel_z = df2[f'{finger}_Accel_Z'].values
                        
                        magnitude = np.sqrt(accel_x**2 + accel_y**2 + accel_z**2)
                        avg_magnitude = np.mean(magnitude)
                        
                        activity = int(avg_magnitude * 3)
                        activity = min(100, max(0, activity))
                        
                        key = finger.lower()
                        if key in self.tap2_finger_bars:
                            self.tap2_finger_bars[key].setValue(activity)
                            
                            if activity < 30:
                                color = "#3498db"
                            elif activity < 60:
                                color = "#f39c12"
                            else:
                                color = "#e74c3c"
                            
                            self.tap2_finger_bars[key].setStyleSheet(f"""
                                QProgressBar {{
                                    border: 1px solid {config.BORDER_COLOR};
                                    border-radius: 3px;
                                    background-color: #e8f4f8;
                                }}
                                QProgressBar::chunk {{
                                    background-color: {color};
                                    border-radius: 2px;
                                }}
                            """)
                    except Exception as e:
                        print(f"TAP2 {finger} update error: {e}")
                
                if 'Thumb_IMU_Gyro_X' in df2.columns:
                    try:
                        gyro_x = np.mean(df2['Thumb_IMU_Gyro_X'].values)
                        gyro_y = np.mean(df2['Thumb_IMU_Gyro_Y'].values)
                        gyro_z = np.mean(df2['Thumb_IMU_Gyro_Z'].values)
                        motion_intensity = np.sqrt(gyro_x**2 + gyro_y**2 + gyro_z**2)
                        self.tap2_gyro_label.setText(f"Gyro: {motion_intensity:.1f}°/s")
                    except Exception as e:
                        print(f"TAP2 gyro update error: {e}")
    
    def on_start_recording(self):
        """Start recording and auto-play video"""
        if self.recording_manager.is_recording:
            return
        
        # Disable button
        self.record_btn.setEnabled(False)
        self.record_btn.setText("⏺️ RECORDING...")
        
        # Reset progress
        self.progress_bar.setValue(0)
        self.recording_elapsed = 0
        
        # Play audio sound
        if self.audio_player.source() != QUrl():
            self.audio_player.play()
        
        # Auto-play video
        if self.media_player.source() != QUrl():
            self.media_player.play()
        
        # Start recording
        self.recording_manager.start_recording()
        self.recording_timer.start()
    
    def update_recording_progress(self):
        """Update recording progress bar"""
        self.recording_elapsed += 0.1
        progress = int(self.recording_elapsed * 10)
        self.progress_bar.setValue(progress)
        self.progress_bar.setFormat(f"Recording: {self.recording_elapsed:.1f}s / {config.RECORDING_DURATION}s")
        
        # Check if recording complete
        if self.recording_elapsed >= config.RECORDING_DURATION:
            self.recording_timer.stop()
            
            # Capture FMG plot images before preparing next trial
            QTimer.singleShot(200, self.capture_fmg_plot_images)
            
            # Wait a bit for file saving to complete, then prepare next trial
            QTimer.singleShot(500, self.prepare_next_trial)
            
            self.record_btn.setEnabled(True)
            self.record_btn.setText("🔴 START RECORDING")
            self.progress_bar.setFormat("Recording Complete! ✓")
            
            # Stop video
            self.media_player.pause()
    
    def capture_fmg_plot_images(self):
        """Capture and save FMG plot images to trial folder"""
        if not self.recording_manager.trial_folder:
            return
        
        base_filename = f"{self.participant_name}_{self.gesture_name}_Trial{self.trial_number:02d}"
        
        try:
            # Capture FMG Band 1 plot (FSR only)
            fmg1_image_path = os.path.join(
                self.recording_manager.trial_folder, 
                f"{base_filename}_FMG_Band_1_Plot.png"
            )
            self.save_fmg_plot(self.fmg1_fsr_plot, fmg1_image_path)
            
            # Capture FMG Band 2 plot (FSR only)
            fmg2_image_path = os.path.join(
                self.recording_manager.trial_folder, 
                f"{base_filename}_FMG_Band_2_Plot.png"
            )
            self.save_fmg_plot(self.fmg2_fsr_plot, fmg2_image_path)
            
            print(f"FMG plot images saved to: {self.recording_manager.trial_folder}")
        except Exception as e:
            print(f"Error capturing FMG plot images: {e}")
    
    def save_fmg_plot(self, fsr_plot, filepath):
        """Save FSR plot by reading CSV data and creating fresh plot"""
        import pandas as pd
        import matplotlib.pyplot as plt
        import os
        
        # Determine which band this is from the filepath
        if "Band_1" in filepath:
            csv_path = filepath.replace("_Plot.png", ".csv")
        else:
            csv_path = filepath.replace("_Plot.png", ".csv")
        
        # Check if CSV exists
        if not os.path.exists(csv_path):
            print(f"Warning: CSV not found at {csv_path}")
            return
        
        try:
            # Read the CSV
            df = pd.read_csv(csv_path)
            
            # Calculate time from timestamps (relative to start)
            time_axis = df['Timestamp'].values - df['Timestamp'].values[0]
            
            # Create new plot
            fig, ax = plt.subplots(figsize=(10, 4))
            
            # Plot each FSR channel
            fsr_colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
            for i in range(6):
                col_name = f'FSR_{i+1}'
                if col_name in df.columns:
                    ax.plot(time_axis, df[col_name].values, 
                           color=fsr_colors[i], linewidth=2, label=f'FSR{i+1}')
            
            # Set axes
            ax.set_xlim(0, 17)
            ax.set_ylim(0, 8)
            ax.set_xlabel('Time (s)', fontsize=10)
            ax.set_ylabel('Force (Volts)', fontsize=10)
            ax.set_title('FSR Sensors (FSR1-FSR6)', fontsize=11, fontweight='bold')
            ax.legend(loc='upper left', fontsize=9)
            ax.grid(True, alpha=0.3)
            
            # Save
            plt.tight_layout()
            plt.savefig(filepath, dpi=150, bbox_inches='tight')
            plt.close()
            
            print(f"Saved plot: {filepath}")
        except Exception as e:
            print(f"Error creating plot from CSV: {e}")
    
    def prepare_next_trial(self):
        """Prepare for the next trial after current recording is saved"""
        # Update trial number for next recording
        self.trial_number = self.recording_manager.csv_manager.get_next_trial_number(
            self.participant_name, self.gesture_name
        )
        self.trial_label.setText(f"Trial: {self.trial_number}")
        # Prepare the recording folder for next trial
        self.recording_manager.prepare_recording(self.participant_name, self.gesture_name)
    
    def on_back_clicked(self):
        """Handle back button"""
        # Stop sensors
        self.update_timer.stop()
        self.recording_manager.stop_sensors()
        self.media_player.stop()
        self.navigate_to_gesture.emit()
    
    def closeEvent(self, event):
        """Clean up on close"""
        self.update_timer.stop()
        self.recording_timer.stop()
        self.recording_manager.stop_sensors()
        self.media_player.stop()
        self.audio_player.stop()
        event.accept()
