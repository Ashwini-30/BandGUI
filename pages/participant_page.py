"""
Participant Information Page
Add, edit, and select participants with detailed information
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QLineEdit, QComboBox, QTextEdit, QFormLayout, QGroupBox,
                             QListWidget, QMessageBox, QScrollArea, QSpacerItem, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
import config
from utils.csv_manager import CSVManager


class ParticipantPage(QWidget):
    """Participant management page"""
    
    # Signals
    navigate_to_gesture = pyqtSignal(str)  # Pass participant name
    navigate_to_home = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.csv_manager = CSVManager()
        self.selected_participant = None
        self.editing_mode = False
        self.init_ui()
        self.load_participants()
    
    def init_ui(self):
        """Initialize UI"""
        main_layout = QHBoxLayout()
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(12, 12, 12, 12)
        
        # Left side - Participant list (fixed width for better layout)
        left_panel = self.create_participant_list_panel()
        left_panel.setMinimumWidth(280)
        left_panel.setMaximumWidth(350)
        main_layout.addWidget(left_panel)
        
        # Right side - Participant form (takes remaining space)
        right_panel = self.create_participant_form_panel()
        main_layout.addWidget(right_panel, stretch=1)
        
        self.setLayout(main_layout)
        self.setStyleSheet(f"background-color: {config.BACKGROUND_COLOR};")
    
    def create_participant_list_panel(self):
        """Create left panel with participant list"""
        panel = QGroupBox("Existing Participants")
        panel.setStyleSheet(f"""
            QGroupBox {{
                font-size: 14px;
                font-weight: 600;
                color: {config.THEME_COLOR};
                border: 2px solid {config.ACCENT_COLOR};
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: {config.SURFACE_COLOR};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }}
        """)
        
        layout = QVBoxLayout()
        
        # Participant list
        self.participant_list = QListWidget()
        self.participant_list.setStyleSheet(f"""
            QListWidget {{
                border: 1px solid {config.BORDER_COLOR};
                border-radius: 6px;
                padding: 5px;
                background-color: {config.SURFACE_COLOR};
                font-size: 13px;
            }}
            QListWidget::item {{
                padding: 12px 10px;
                border-bottom: 1px solid {config.BORDER_COLOR};
                border-radius: 4px;
                margin: 2px;
                min-height: 20px;
            }}
            QListWidget::item:selected {{
                background-color: {config.ACCENT_COLOR};
                color: white;
                font-weight: 600;
            }}
            QListWidget::item:hover {{
                background-color: {config.BACKGROUND_COLOR};
            }}
        """)
        self.participant_list.setWordWrap(True)
        self.participant_list.itemClicked.connect(self.on_participant_selected)
        layout.addWidget(self.participant_list)
        
        # Buttons
        btn_layout = QVBoxLayout()
        
        new_btn = QPushButton("➕ New Participant")
        new_btn.setStyleSheet(config.BUTTON_STYLE)
        new_btn.clicked.connect(self.on_new_participant)
        btn_layout.addWidget(new_btn)
        
        edit_btn = QPushButton("✏️ Edit Selected")
        edit_btn.setStyleSheet(config.BUTTON_STYLE)
        edit_btn.clicked.connect(self.on_edit_participant)
        btn_layout.addWidget(edit_btn)
        
        layout.addLayout(btn_layout)
        
        panel.setLayout(layout)
        return panel
    
    def create_participant_form_panel(self):
        """Create right panel with participant form"""
        panel = QGroupBox("Participant Information")
        panel.setStyleSheet(f"""
            QGroupBox {{
                font-size: 14px;
                font-weight: 600;
                color: {config.THEME_COLOR};
                border: 2px solid {config.ACCENT_COLOR};
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: {config.SURFACE_COLOR};
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Scroll area for form - takes most of the space
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"QScrollArea {{ border: none; background-color: {config.SURFACE_COLOR}; }}")
        scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        form_widget = QWidget()
        form_layout = QFormLayout()
        form_layout.setSpacing(8)
        form_layout.setContentsMargins(10, 10, 10, 10)
        
        # Input fields
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter full name")
        
        self.mobile_input = QLineEdit()
        self.mobile_input.setPlaceholderText("Enter mobile number")
        
        self.age_input = QLineEdit()
        self.age_input.setPlaceholderText("Enter age")
        
        self.gender_input = QComboBox()
        self.gender_input.addItems(["Male", "Female", "Other"])
        
        self.height_input = QLineEdit()
        self.height_input.setPlaceholderText("Enter height in cm")
        
        self.weight_input = QLineEdit()
        self.weight_input.setPlaceholderText("Enter weight in kg")
        
        self.handedness_input = QComboBox()
        self.handedness_input.addItems(["Right", "Left", "Ambidextrous"])
        
        self.dominant_hand_input = QComboBox()
        self.dominant_hand_input.addItems(["Right", "Left"])
        
        self.forearm_circ_input = QLineEdit()
        self.forearm_circ_input.setPlaceholderText("Enter forearm circumference in cm")
        
        self.forearm_length_input = QLineEdit()
        self.forearm_length_input.setPlaceholderText("Enter forearm length in cm")
        
        self.additional_input = QTextEdit()
        self.additional_input.setPlaceholderText("Enter any additional details...")
        self.additional_input.setMaximumHeight(50)
        self.additional_input.setMinimumHeight(50)
        
        # Style inputs
        input_style = f"""
            QLineEdit, QComboBox, QTextEdit {{
                padding: 6px;
                border: 1px solid {config.BORDER_COLOR};
                border-radius: 6px;
                background-color: {config.SURFACE_COLOR};
                font-size: 13px;
            }}
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{
                border: 2px solid {config.ACCENT_COLOR};
                outline: none;
            }}
        """
        self.setStyleSheet(self.styleSheet() + input_style)
        
        # Add fields to form
        form_layout.addRow("Name *:", self.name_input)
        form_layout.addRow("Mobile Number:", self.mobile_input)
        form_layout.addRow("Age:", self.age_input)
        form_layout.addRow("Gender:", self.gender_input)
        form_layout.addRow("Height (cm):", self.height_input)
        form_layout.addRow("Weight (kg):", self.weight_input)
        form_layout.addRow("Handedness:", self.handedness_input)
        form_layout.addRow("Dominant Hand:", self.dominant_hand_input)
        form_layout.addRow("Forearm Circ. (cm):", self.forearm_circ_input)
        form_layout.addRow("Forearm Length (cm):", self.forearm_length_input)
        form_layout.addRow("Additional Details:", self.additional_input)
        
        form_widget.setLayout(form_layout)
        scroll.setWidget(form_widget)
        
        # Add scroll area with stretch factor so it takes available space
        layout.addWidget(scroll, stretch=1)
        
        # Action buttons - always visible at bottom
        action_layout = QHBoxLayout()
        action_layout.setSpacing(10)
        
        save_btn = QPushButton("💾 Save Participant")
        save_btn.setMinimumHeight(40)
        save_btn.setStyleSheet(config.BUTTON_STYLE)
        save_btn.clicked.connect(self.on_save_participant)
        action_layout.addWidget(save_btn)
        
        proceed_btn = QPushButton("▶️ Proceed to Gestures")
        proceed_btn.setMinimumHeight(40)
        proceed_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.SUCCESS_COLOR};
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #229954; }}
        """)
        proceed_btn.clicked.connect(self.on_proceed_to_gestures)
        action_layout.addWidget(proceed_btn)
        
        layout.addLayout(action_layout, stretch=0)
        
        # Back button - always visible
        back_btn = QPushButton("⬅️ Back to Home")
        back_btn.setMinimumHeight(40)
        back_btn.setStyleSheet(config.BUTTON_STYLE)
        back_btn.clicked.connect(self.navigate_to_home.emit)
        layout.addWidget(back_btn, stretch=0)
        
        panel.setLayout(layout)
        return panel
    
    def load_participants(self):
        """Load participants from CSV"""
        self.participant_list.clear()
        participants = self.csv_manager.load_participants()
        
        for participant in participants:
            self.participant_list.addItem(participant.get('Name', 'Unknown'))
    
    def on_participant_selected(self, item):
        """Handle participant selection"""
        self.selected_participant = item.text()
        # Optionally load and display participant data
    
    def on_new_participant(self):
        """Clear form for new participant"""
        self.editing_mode = False
        self.selected_participant = None
        self.clear_form()
    
    def on_edit_participant(self):
        """Edit selected participant"""
        if not self.selected_participant:
            QMessageBox.warning(self, "No Selection", "Please select a participant to edit.")
            return
        
        self.editing_mode = True
        self.load_participant_data(self.selected_participant)
    
    def clear_form(self):
        """Clear all form fields"""
        self.name_input.clear()
        self.mobile_input.clear()
        self.age_input.clear()
        self.height_input.clear()
        self.weight_input.clear()
        self.forearm_circ_input.clear()
        self.forearm_length_input.clear()
        self.additional_input.clear()
    
    def load_participant_data(self, name):
        """Load participant data into form"""
        participants = self.csv_manager.load_participants()
        
        for p in participants:
            if p.get('Name') == name:
                self.name_input.setText(str(p.get('Name', '')))
                self.mobile_input.setText(str(p.get('Mobile_Number', '')))
                self.age_input.setText(str(p.get('Age', '')))
                self.height_input.setText(str(p.get('Height_cm', '')))
                self.weight_input.setText(str(p.get('Weight_kg', '')))
                self.forearm_circ_input.setText(str(p.get('Forearm_Circumference_cm', '')))
                self.forearm_length_input.setText(str(p.get('Forearm_Length_cm', '')))
                self.additional_input.setText(str(p.get('Additional_Details', '')))
                break
    
    def on_save_participant(self):
        """Save participant data"""
        name = self.name_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Invalid Input", "Name is required!")
            return
        
        # Collect data
        participant_data = {
            'Name': name,
            'Mobile_Number': self.mobile_input.text(),
            'Age': self.age_input.text(),
            'Gender': self.gender_input.currentText(),
            'Height_cm': self.height_input.text(),
            'Weight_kg': self.weight_input.text(),
            'Handedness': self.handedness_input.currentText(),
            'Dominant_Hand': self.dominant_hand_input.currentText(),
            'Forearm_Circumference_cm': self.forearm_circ_input.text(),
            'Forearm_Length_cm': self.forearm_length_input.text(),
            'Additional_Details': self.additional_input.toPlainText()
        }
        
        if self.editing_mode:
            success = self.csv_manager.update_participant(self.selected_participant, participant_data)
            action = "updated"
        else:
            if self.csv_manager.participant_exists(name):
                QMessageBox.warning(self, "Duplicate", "Participant already exists!")
                return
            success = self.csv_manager.add_participant(participant_data)
            action = "added"
        
        if success:
            QMessageBox.information(self, "Success", f"Participant {action} successfully!")
            self.load_participants()
            self.clear_form()
            self.selected_participant = name
        else:
            QMessageBox.critical(self, "Error", f"Failed to {action[:-2]} participant.")
    
    def on_proceed_to_gestures(self):
        """Proceed to gesture selection"""
        if not self.selected_participant:
            QMessageBox.warning(self, "No Selection", "Please select a participant first!")
            return
        
        self.navigate_to_gesture.emit(self.selected_participant)
