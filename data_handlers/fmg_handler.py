"""
FMG Band Data Handler - CORRECTED VERSION
Ensures proper serial data streaming and visualization
"""

import numpy as np
import pandas as pd
import threading
import time
from datetime import datetime
import config

# Try to import pyserial for hardware support
try:
    import serial
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False
    print("Warning: pyserial not available. FMG bands will not work.")



class FMGBandHardware:
    """Real FMG band hardware interface using serial port"""
    
    # Track used ports across instances to prevent conflicts
    used_ports = set()

    def __init__(self, band_id=1, port=None):
        self.band_id = band_id
        self.port = port or (config.FMG_BAND_1_PORT if band_id == 1 else config.FMG_BAND_2_PORT)
        self.sampling_rate = config.FMG_SAMPLING_RATE
        self.is_streaming = False
        self.is_recording = False
        self.data_buffer = []
        self.lock = threading.Lock()
        self.thread = None
        self.serial_connection = None
        self.connected = False
        
        # Channel names - CORRECTED ORDER: IMU first, then FSR
        # Serial data order: Roll,Pitch,Yaw, Ax,Ay,Az, Gx,Gy,Gz, Mx,My,Mz, FSR1-6
        self.imu_channels = [
            "Roll", "Pitch", "Yaw",
            "Accel_X", "Accel_Y", "Accel_Z",
            "Gyro_X", "Gyro_Y", "Gyro_Z",
            "Mag_X", "Mag_Y", "Mag_Z"
        ]
        self.fsr_channels = [f"FSR_{i+1}" for i in range(config.FMG_FSR_CHANNELS)]
        self.all_channels = ["Timestamp"] + self.imu_channels + self.fsr_channels
        
        # Try to connect to hardware
        self._connect_hardware()
    
    def _connect_hardware(self):
        """Attempt to connect to FMG band via serial port"""
        if not SERIAL_AVAILABLE:
            print(f"FMG Band {self.band_id}: pyserial not available")
            return False
        
        target_port = self.port
        available_ports = self._find_available_ports()
        
        # Filter out already used ports
        available_ports = [p for p in available_ports if p not in FMGBandHardware.used_ports]
        
        # Try to connect to the specific port first if not used
        if target_port not in FMGBandHardware.used_ports:
            try:
                self.serial_connection = serial.Serial(
                    port=target_port,
                    baudrate=config.FMG_BAUD_RATE,
                    timeout=config.FMG_SERIAL_TIMEOUT,
                )
                self.connected = True
                FMGBandHardware.used_ports.add(target_port)
                print(f"✓ FMG Band {self.band_id} connected to {target_port}")
                return True
            except (serial.SerialException, FileNotFoundError, OSError):
                pass
        
        print(f"✗ FMG Band {self.band_id}: Could not connect to {target_port}. Searching for other ports...")
        
        if not available_ports:
            print(f"✗ FMG Band {self.band_id}: No available serial ports found.")
            # Fallback to simulator? No, hardware only request.
            self.connected = False
            return False
        
        print(f"Found available ports: {available_ports}")
        
        # Auto-discovery logic
        candidate_port = None
        if len(available_ports) > 0:
             # Just take the first available one
             candidate_port = available_ports[0]
        
        if candidate_port:
            try:
                self.serial_connection = serial.Serial(
                    port=candidate_port,
                    baudrate=config.FMG_BAUD_RATE,
                    timeout=config.FMG_SERIAL_TIMEOUT
                )
                self.connected = True
                self.port = candidate_port # Update port
                FMGBandHardware.used_ports.add(candidate_port)
                print(f"✓ FMG Band {self.band_id} connected to {candidate_port} (Auto-discovered)")
                return True
            except serial.SerialException as e:
                 print(f"✗ FMG Band {self.band_id}: Failed to connect to {candidate_port} - {e}")
        
        self.connected = False
        return False

    def _find_available_ports(self):
        """Find available USB serial ports"""
        import glob
        # Mac OS specific patterns
        ports = glob.glob('/dev/tty.usbserial*') + glob.glob('/dev/tty.usbstick*')
        return sorted(ports)
    
    def _parse_serial_data(self, line):
        """Parse a line of serial data from FMG band"""
        try:
            parts = line.strip().split(',')
            timestamp = time.time()
            
            # Full 18-channel format: first 12 are IMU, last 6 are FSR
            if len(parts) == config.FMG_TOTAL_CHANNELS:  # 18 channels
                values = [float(x) for x in parts]
                imu_values = values[:12]  # First 12: IMU data
                fsr_values = values[-6:]   # Last 6: FSR1-6
                sample = [timestamp] + imu_values + fsr_values
                return sample
            
            # Legacy 9-channel format
            elif len(parts) == 9:
                fsr_and_orientation = [float(x) for x in parts]
                missing_imu = [0.0] * 9
                sample = [timestamp] + fsr_and_orientation + missing_imu
                return sample
            
            else:
                return None
                
        except (ValueError, AttributeError) as e:
            return None
    
    def _stream_data(self):
        """Continuous data streaming from serial port"""
        print(f"FMG Band {self.band_id}: Streaming thread started")
        while self.is_streaming and self.connected:
            try:
                if self.serial_connection and self.serial_connection.in_waiting:
                    line = self.serial_connection.readline().decode('utf-8').strip()
                    sample = self._parse_serial_data(line)
                    
                    if sample:
                        with self.lock:
                            self.data_buffer.append(sample)
                            # Keep buffer manageable during live view, but large enough for recording
                            # At 200Hz, need 3400 samples for 17s, use 5000 for safety
                            if len(self.data_buffer) > 5000:
                                self.data_buffer = self.data_buffer[-5000:]
                else:
                    time.sleep(0.001)
            except (serial.SerialException, UnicodeDecodeError, OSError) as e:
                print(f"FMG Band {self.band_id}: Connection error - {e}")
                self.connected = False
                break
        print(f"FMG Band {self.band_id}: Streaming thread stopped")
    
    def start_streaming(self):
        """Start continuous data streaming"""
        if not self.connected:
            print(f"FMG Band {self.band_id}: Not connected, cannot stream")
            return
        
        if not self.is_streaming:
            self.is_streaming = True
            self.thread = threading.Thread(target=self._stream_data, daemon=True)
            self.thread.start()
            print(f"FMG Band {self.band_id}: Started streaming")
    
    def stop_streaming(self):
        """Stop data streaming"""
        self.is_streaming = False
        if self.thread:
            self.thread.join(timeout=1.0)
        print(f"FMG Band {self.band_id}: Stopped streaming")
    
    def get_latest_data(self, num_samples=100):
        """Get the latest N samples for visualization"""
        with self.lock:
            if len(self.data_buffer) == 0:
                return None
            
            samples = self.data_buffer[-num_samples:]
            return pd.DataFrame(samples, columns=self.all_channels)
    
    def start_recording(self):
        """Start recording - clears buffer and begins fresh"""
        with self.lock:
            self.data_buffer = []
        self.is_recording = True
        if not self.is_streaming:
            self.start_streaming()
    
    def stop_recording(self):
        """Stop recording and return all collected data"""
        self.is_recording = False
        
        with self.lock:
            if len(self.data_buffer) == 0:
                return None
            
            df = pd.DataFrame(self.data_buffer, columns=self.all_channels)
            return df
    
    def is_connected(self):
        """Check if TAP Strap is connected (hardware vs simulator)"""
        # Only return True if using actual hardware (not simulator)
        return self.connected
    
    def save_to_csv(self, filepath, data):
        """Save recorded data to CSV file"""
        try:
            if data is not None and not data.empty:
                data.to_csv(filepath, index=False)
                return True
            return False
        except Exception as e:
            print(f"Error saving FMG data: {e}")
            return False
    
    def get_fsr_data(self):
        """Get only FSR channel data for plotting"""
        df = self.get_latest_data()
        if df is not None:
            return df[self.fsr_channels].values
        return None
    
    def get_imu_data(self):
        """Get only IMU channel data for plotting"""
        df = self.get_latest_data()
        if df is not None:
            return df[self.imu_channels].values
        return None
    
    def is_connected(self):
        """Check if hardware is connected"""
        return self.connected
    
    def close(self):
        """Close serial connection"""
        self.stop_streaming()
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            # Release port
            if self.port in FMGBandHardware.used_ports:
                FMGBandHardware.used_ports.remove(self.port)
            print(f"FMG Band {self.band_id}: Serial port closed")


# Simulator class removed - hardware only


def create_fmg_band(band_id=1, port=None, force_simulator=False):
    """Factory function to create FMG band instance (hardware only)"""
    if not SERIAL_AVAILABLE:
        print(f"FMG Band {band_id}: pyserial not available - hardware cannot be used")
        return FMGBandHardware(band_id=band_id, port=port)
    
    # Only use hardware
    return FMGBandHardware(band_id=band_id, port=port)
