"""
Gesture Selection Page
Displays all available gestures as interactive image cards
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QGridLayout, QGroupBox, QScrollArea, QSpacerItem, QSizePolicy, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QPixmap
import config
import os


class GestureCard(QPushButton):
    """Custom button widget displaying gesture image and name"""
    
    def __init__(self, gesture_name, parent=None):
        super().__init__(parent)
        self.gesture_name = gesture_name
        self.setMinimumSize(140, 180)
        self.setMaximumSize(140, 180)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the gesture card UI"""
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.SURFACE_COLOR};
                border: 2px solid {config.BORDER_COLOR};
                border-radius: 10px;
                padding: 8px;
                text-align: center;
            }}
            QPushButton:hover {{
                border: 2px solid {config.ACCENT_COLOR};
                background-color: {config.BACKGROUND_COLOR};
            }}
            QPushButton:pressed {{
                background-color: {config.ACCENT_COLOR};
                color: white;
            }}
        """)
        
        # Layout for card content
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(8, 8, 8, 8)
        
        # Image label
        image_label = QLabel()
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_label.setFixedSize(120, 120)
        
        # Try to load gesture image - support multiple formats
        image_found = False
        for ext in ['.png', '.jpg', '.jpeg', '.PNG', '.JPG', '.JPEG']:
            image_path = os.path.join(config.IMAGES_DIR, f"{self.gesture_name}{ext}")
            if os.path.exists(image_path):
                pixmap = QPixmap(image_path)
                scaled_pixmap = pixmap.scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation)
                image_label.setPixmap(scaled_pixmap)
                image_found = True
                break
        
        if not image_found:
            # Fallback placeholder
            image_label.setText("📷")
            image_label.setStyleSheet(f"font-size: 48px; color: {config.TEXT_SECONDARY};")
        
        layout.addWidget(image_label)
        
        # Gesture name label
        name_label = QLabel(self.gesture_name)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setWordWrap(True)
        name_font = QFont("Arial", 10, QFont.Weight.DemiBold)
        name_label.setFont(name_font)
        name_label.setStyleSheet(f"color: {config.THEME_COLOR}; background: transparent; border: none;")
        layout.addWidget(name_label)
        
        # Dummy widget to contain layout (since QPushButton needs special handling)
        # We'll use text instead
        self.setText("")
        

class GesturePage(QWidget):
    """Gesture selection page with image cards"""
    
    # Signals
    navigate_to_recording = pyqtSignal(str, str)  # participant_name, gesture_name
    navigate_to_participant = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.participant_name = None
        self.init_ui()
    
    def set_participant(self, participant_name):
        """Set current participant"""
        self.participant_name = participant_name
        self.participant_label.setText(f"Participant: {participant_name}")
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel("Select Gesture")
        title_font = QFont("Arial", 24, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {config.THEME_COLOR};")
        header_layout.addWidget(title_label)
        
        header_layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.participant_label = QLabel("Participant: None")
        participant_font = QFont("Arial", 14, QFont.Weight.DemiBold)
        self.participant_label.setFont(participant_font)
        self.participant_label.setStyleSheet(f"""
            color: {config.SURFACE_COLOR};
            background-color: {config.ACCENT_COLOR};
            padding: 8px 16px;
            border-radius: 6px;
        """)
        header_layout.addWidget(self.participant_label)
        
        layout.addLayout(header_layout)
        
        # Scroll area for gestures
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: {config.SURFACE_COLOR};
                border-radius: 8px;
            }}
        """)
        
        gestures_widget = QWidget()
        gestures_layout = QVBoxLayout()
        gestures_layout.setSpacing(20)
        gestures_layout.setContentsMargins(15, 15, 15, 15)
        
        # Alphabetic gestures (A-Z)
        alpha_group = self.create_gesture_group("Alphabetic Gestures (A-Z)", config.ALPHABETIC_GESTURES, 5)
        gestures_layout.addWidget(alpha_group)
        
        # Numeric gestures (1-9, excluding 0 and 2)
        numeric_group = self.create_gesture_group("Numeric Gestures (1-9)", config.NUMERIC_GESTURES, 5)
        gestures_layout.addWidget(numeric_group)
        
        # Functional gestures
        functional_group = self.create_gesture_group("Functional Gestures", config.FUNCTIONAL_GESTURES, 5)
        gestures_layout.addWidget(functional_group)
        
        gestures_widget.setLayout(gestures_layout)
        scroll.setWidget(gestures_widget)
        layout.addWidget(scroll)
        
        # Back button
        back_btn = QPushButton("← Back to Participant")
        back_btn.setMinimumHeight(45)
        back_btn.setStyleSheet(config.BUTTON_STYLE)
        back_btn.clicked.connect(self.navigate_to_participant.emit)
        layout.addWidget(back_btn)
        
        self.setLayout(layout)
        self.setStyleSheet(f"background-color: {config.BACKGROUND_COLOR};")
    
    def create_gesture_group(self, title, gestures, columns):
        """Create a group of gesture image cards"""
        group = QGroupBox(title)
        group.setStyleSheet(f"""
            QGroupBox {{
                font-size: 14px;
                font-weight: 600;
                color: {config.THEME_COLOR};
                border: 2px solid {config.ACCENT_COLOR};
                border-radius: 10px;
                margin-top: 12px;
                padding-top: 20px;
                padding-bottom: 15px;
                background-color: {config.SURFACE_COLOR};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px;
            }}
        """)
        
        # Container widget with flow layout
        container = QWidget()
        grid_layout = QGridLayout()
        grid_layout.setSpacing(15)
        grid_layout.setContentsMargins(15, 10, 15, 10)
        
        for i, gesture in enumerate(gestures):
            row = i // columns
            col = i % columns
            
            # Create card-style button with image
            card_btn = QPushButton()
            card_btn.setMinimumSize(140, 180)
            card_btn.setMaximumSize(140, 180)
            card_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            
            # Card styling
            card_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {config.SURFACE_COLOR};
                    border: 2px solid {config.BORDER_COLOR};
                    border-radius: 10px;
                    padding: 0px;
                }}
                QPushButton:hover {{
                    border: 3px solid {config.ACCENT_COLOR};
                    background-color: {config.BACKGROUND_COLOR};
                }}
                QPushButton:pressed {{
                    background-color: {config.ACCENT_COLOR};
                }}
            """)
            
            # Create card content
            card_layout = QVBoxLayout()
            card_layout.setSpacing(8)
            card_layout.setContentsMargins(10, 10, 10, 10)
            
            # Image
            image_label = QLabel()
            image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            image_label.setFixedSize(115, 115)
            
            # Try to load image with multiple formats
            image_found = False
            for ext in ['.png', '.jpg', '.jpeg', '.PNG', '.JPG', '.JPEG']:
                image_path = os.path.join(config.IMAGES_DIR, f"{gesture}{ext}")
                if os.path.exists(image_path):
                    pixmap = QPixmap(image_path)
                    scaled_pixmap = pixmap.scaled(115, 115, Qt.AspectRatioMode.KeepAspectRatio,
                                                 Qt.TransformationMode.SmoothTransformation)
                    image_label.setPixmap(scaled_pixmap)
                    image_label.setStyleSheet("background: transparent;")
                    image_found = True
                    break
            
            if not image_found:
                # Fallback
                image_label.setText("🖐️")
                image_label.setStyleSheet(f"font-size: 52px; color: {config.TEXT_SECONDARY}; background: transparent;")
            
            card_layout.addWidget(image_label)
            
            # Gesture name
            name_label = QLabel(gesture)
            name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name_label.setWordWrap(True)
            name_font = QFont("Arial", 10, QFont.Weight.DemiBold)
            name_label.setFont(name_font)
            name_label.setStyleSheet(f"color: {config.THEME_COLOR}; background: transparent;")
            name_label.setMaximumHeight(35)
            card_layout.addWidget(name_label)
            
            card_btn.setLayout(card_layout)
            card_btn.clicked.connect(lambda checked, g=gesture: self.on_gesture_selected(g))
            
            grid_layout.addWidget(card_btn, row, col)
        
        container.setLayout(grid_layout)
        
        # Add container to group
        group_layout = QVBoxLayout()
        group_layout.addWidget(container)
        group.setLayout(group_layout)
        
        return group
    
    def on_gesture_selected(self, gesture_name):
        """Handle gesture selection"""
        if self.participant_name:
            self.navigate_to_recording.emit(self.participant_name, gesture_name)
