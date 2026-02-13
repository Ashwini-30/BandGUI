"""
Main Application Entry Point
Multimodal Gesture Data Acquisition GUI
"""

import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt6.QtCore import Qt
import config
from utils.logger import setup_logger
from pages.home_page import HomePage
from pages.participant_page import ParticipantPage
from pages.gesture_page import GesturePage
from pages.recording_page import RecordingPage


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        
        # Setup logger
        self.logger = setup_logger()
        self.logger.info("Application starting...")
        
        # Create directories
        config.create_directories()
        
        # Initialize UI
        self.init_ui()
    
    def init_ui(self):
        """Initialize the main window"""
        self.setWindowTitle(config.APP_NAME)
        
        # Set optimal window size for laptop screens
        # 1280x720 fits comfortably on all laptops including MacBook Air
        window_width = 1280
        window_height = 720
        
        # Set minimum window size to prevent content from being too cramped
        self.setMinimumSize(1024, 600)
        
        # Center window on screen
        screen = QApplication.primaryScreen().availableGeometry()
        x = (screen.width() - window_width) // 2 + screen.x()
        y = (screen.height() - window_height) // 2 + screen.y()
        
        self.setGeometry(x, y, window_width, window_height)
        
        # Create stacked widget for page navigation
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        # Create pages
        self.home_page = HomePage()
        self.participant_page = ParticipantPage()
        self.gesture_page = GesturePage()
        self.recording_page = RecordingPage()
        
        # Add pages to stacked widget
        self.stacked_widget.addWidget(self.home_page)
        self.stacked_widget.addWidget(self.participant_page)
        self.stacked_widget.addWidget(self.gesture_page)
        self.stacked_widget.addWidget(self.recording_page)
        
        # Connect navigation signals
        self.setup_navigation()
        
        # Show home page
        self.show_home()
        
        self.logger.info("UI initialized successfully")
    
    def setup_navigation(self):
        """Setup navigation between pages"""
        # Home page navigation
        self.home_page.navigate_to_participant.connect(self.show_participant)
        
        # Participant page navigation
        self.participant_page.navigate_to_home.connect(self.show_home)
        self.participant_page.navigate_to_gesture.connect(self.show_gesture)
        
        # Gesture page navigation
        self.gesture_page.navigate_to_participant.connect(self.show_participant)
        self.gesture_page.navigate_to_recording.connect(self.show_recording)
        
        # Recording page navigation
        self.recording_page.navigate_to_gesture.connect(self.show_gesture_from_recording)
    
    def show_home(self):
        """Show home page"""
        self.stacked_widget.setCurrentWidget(self.home_page)
        self.logger.info("Navigated to Home page")
    
    def show_participant(self):
        """Show participant page"""
        self.participant_page.load_participants()
        self.stacked_widget.setCurrentWidget(self.participant_page)
        self.logger.info("Navigated to Participant page")
    
    def show_gesture(self, participant_name):
        """Show gesture selection page"""
        self.gesture_page.set_participant(participant_name)
        self.stacked_widget.setCurrentWidget(self.gesture_page)
        self.logger.info(f"Navigated to Gesture page for participant: {participant_name}")
    
    def show_recording(self, participant_name, gesture_name):
        """Show recording page"""
        self.recording_page.set_session(participant_name, gesture_name)
        self.stacked_widget.setCurrentWidget(self.recording_page)
        self.logger.info(f"Navigated to Recording page - Participant: {participant_name}, Gesture: {gesture_name}")
    
    def show_gesture_from_recording(self):
        """Return to gesture page from recording"""
        # Re-set participant for gesture page
        if self.recording_page.participant_name:
            self.gesture_page.set_participant(self.recording_page.participant_name)
        self.stacked_widget.setCurrentWidget(self.gesture_page)
        self.logger.info("Navigated back to Gesture page from Recording")
    
    def closeEvent(self, event):
        """Handle application close"""
        self.logger.info("Application closing...")
        # Clean up recording page
        if hasattr(self.recording_page, 'recording_manager'):
            self.recording_page.recording_manager.stop_sensors()
        event.accept()


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
