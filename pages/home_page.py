"""
Home/Welcome Page
Professional welcome screen with split layout and navigation
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QSizePolicy, QSpacerItem, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QPixmap
import config
import os


class ScaledImageLabel(QLabel):
    """Custom QLabel that scales image to fit without overflow"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.pixmap_original = None
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("background: transparent; border: none;")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(1, 1)
    
    def setPixmapOriginal(self, pixmap):
        """Store original pixmap and trigger resize"""
        self.pixmap_original = pixmap
        self.updateScaledPixmap()
    
    def updateScaledPixmap(self):
        """Update pixmap to fit current size"""
        if self.pixmap_original:
            scaled = self.pixmap_original.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            super().setPixmap(scaled)
    
    def resizeEvent(self, event):
        """Handle resize events"""
        super().resizeEvent(event)
        self.updateScaledPixmap()


class HomePage(QWidget):
    """Welcome page with modern split-layout UI"""
    
    # Signals for navigation
    navigate_to_participant = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface with split layout"""
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left half - Image display (fills completely)
        left_panel = self.create_image_panel()
        main_layout.addWidget(left_panel, 1)
        
        # Right half - Title and information
        right_panel = self.create_info_panel()
        main_layout.addWidget(right_panel, 1)
        
        self.setLayout(main_layout)
    
    def create_image_panel(self):
        """Create left panel with gesture placeholder image filling entire space"""
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {config.THEME_COLOR}, stop:1 {config.ACCENT_COLOR});
                border: none;
            }}
        """)
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Custom image label that scales properly
        self.image_label = ScaledImageLabel()
        
        # Load placeholder image
        image_path = os.path.join(config.IMAGES_DIR, "gesture_placeholder.png")
        
        if os.path.exists(image_path):
            pixmap = QPixmap(image_path)
            self.image_label.setPixmapOriginal(pixmap)
        else:
            # Fallback emoji
            self.image_label.setText("🤲")
            self.image_label.setStyleSheet("color: white; font-size: 180px; background: transparent;")
        
        layout.addWidget(self.image_label)
        panel.setLayout(layout)
        return panel
    
    def create_info_panel(self):
        """Create right panel with title and information"""
        panel = QFrame()
        panel.setStyleSheet(f"background-color: {config.SURFACE_COLOR}; border: none;")
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Add vertical spacer at top
        layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        # Application icon/logo
        icon_label = QLabel("")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("font-size: 48px;")
        layout.addWidget(icon_label)
        
        # Title
        title_label = QLabel(config.APP_NAME)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setWordWrap(True)
        title_font = QFont("Arial", 24, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {config.THEME_COLOR};")
        layout.addWidget(title_label)
        
        # Version
        version_label = QLabel(f"Version {config.APP_VERSION}")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_font = QFont("Arial", 10)
        version_label.setFont(version_font)
        version_label.setStyleSheet(f"color: {config.TEXT_SECONDARY};")
        layout.addWidget(version_label)
        
        # Subtitle
        subtitle_label = QLabel("Multimodal Gesture Data Acquisition")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_font = QFont("Arial", 13, QFont.Weight.DemiBold)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet(f"color: {config.ACCENT_COLOR};")
        layout.addWidget(subtitle_label)
        
        layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed))
        
        # Description
        description = QLabel(
            "Professional desktop application for synchronized gesture data recording:\n\n"
            "• Two FMG Bands (FSR + IMU)\n"
            "• Two TAP Strap Devices\n"
            "• MediaPipe Computer Vision"
        )
        description.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        description.setWordWrap(True)
        desc_font = QFont("Arial", 11)
        description.setFont(desc_font)
        description.setStyleSheet(f"""
            color: {config.TEXT_COLOR}; 
            padding: 15px;
            background-color: {config.BACKGROUND_COLOR};
            border-radius: 6px;
            border-left: 3px solid {config.ACCENT_COLOR};
        """)
        layout.addWidget(description)
        
        # Add spacer
        layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed))
        
        # Start button
        start_button = QPushButton("Start Data Collection →")
        start_button.setMinimumHeight(50)
        start_font = QFont("Arial", 14, QFont.Weight.Bold)
        start_button.setFont(start_font)
        start_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.ACCENT_COLOR};
                color: white;
                border: none;
                padding: 14px 28px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 8px;
            }}
            QPushButton:hover {{
                background-color: {config.SECONDARY_COLOR};
            }}
            QPushButton:pressed {{
                background-color: {config.THEME_COLOR};
            }}
        """)
        start_button.clicked.connect(self.on_start_clicked)
        layout.addWidget(start_button)
        
        # Add vertical spacer at bottom
        layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        # Footer
        footer_label = QLabel("© 2026 Multimodal Gesture Data Acquisition System")
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_font = QFont("Arial", 8)
        footer_label.setFont(footer_font)
        footer_label.setStyleSheet(f"color: {config.TEXT_SECONDARY};")
        layout.addWidget(footer_label)
        
        panel.setLayout(layout)
        return panel
    
    def on_start_clicked(self):
        """Handle start button click"""
        self.navigate_to_participant.emit()
