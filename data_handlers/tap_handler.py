"""
TAP Strap Data Handler
Integrates with TAP Strap SDK for real data collection
DISABLED SIMULATOR FALLBACK - ENSURES ONLY REAL DATA IS COLLECTED
"""

import numpy as np
import pandas as pd
import threading
import time
import asyncio
import config

# Try to import TAP SDK, fallback to simulator if not available
try:
    from tapsdk import TapSDK, TapInputMode
    TAP_SDK_AVAILABLE = True
except Exception as e:
    TAP_SDK_AVAILABLE = False
    print(f"TAP SDK Import Error: {e}")
    # print("TAP SDK not available, but simulator mode is disabled by default.")


class TapSDKWrapper(threading.Thread):
    """
    Wraps the Async TAP SDK in a dedicated thread to run its event loop.
    This allows the synchronous PyQt GUI to interact with the async SDK.
    """
    def __init__(self, strap_id):
        super().__init__(daemon=True)
        self.strap_id = strap_id
        self.loop = None
        self.tap_sdk = None
        self.ready_event = threading.Event()
        self.callbacks = {
            'connect': None,
            'disconnect': None,
            'raw_data': None
        }

    
    def run(self):
        """
        Run the asyncio event loop in this thread.
        Handles TAP SDK initialization and catches errors if no devices are paired.
        """
        try:
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            self.tap_sdk = TapSDK(loop=self.loop)
            self.ready_event.set()
            
            # Start the SDK run task
            self.loop.create_task(self._safe_run_sdk())
            
            print(f"TAP Strap {self.strap_id}: SDK Thread Started")
            self.loop.run_forever()
        except Exception as e:
            print(f"TAP Strap {self.strap_id}: SDK Thread Setup Error: {e}")

    async def _safe_run_sdk(self):
        """Run SDK with error handling for missing devices"""
        try:
            await self.tap_sdk.run()
        except IndexError:
            # This specific error happens when no TAP straps are paired/found
            print(f"TAP Strap {self.strap_id}: No paired TAP devices found (IndexError). Please pair a TAP Strap in Bluetooth settings.")
        except Exception as e:
            error_msg = str(e)
            print(f"TAP Strap {self.strap_id}: SDK Run Error: {e}")
            if "Bluetooth device is turned off" in error_msg:
                print(f"TAP Strap {self.strap_id}: CHECK BLUETOOTH PERMISSIONS! Ensure Terminal has Bluetooth access in System Settings.")
            elif "disconnected" in error_msg.lower():
                 print(f"TAP Strap {self.strap_id}: Bluetooth disconnected.")

    def register_callbacks(self, on_connect, on_disconnect, on_raw_data):
        """Register callbacks safely from main thread"""
        self.callbacks['connect'] = on_connect
        self.callbacks['disconnect'] = on_disconnect
        self.callbacks['raw_data'] = on_raw_data
        
        if self.loop and self.loop.is_running():
            asyncio.run_coroutine_threadsafe(self._register_async(), self.loop)

    async def _register_async(self):
        """Coroutine to register callbacks with SDK"""
        if self.tap_sdk:
            await self.tap_sdk.register_connection_events(self.callbacks['connect'])
            await self.tap_sdk.register_disconnection_events(self.callbacks['disconnect'])
            await self.tap_sdk.register_raw_data_events(self.callbacks['raw_data'])
            print(f"TAP Strap {self.strap_id}: Callbacks registered")

    def set_raw_mode(self):
        """Enable raw data mode safely from main thread"""
        if self.loop and self.loop.is_running():
            asyncio.run_coroutine_threadsafe(self._set_raw_mode_async(), self.loop)

    async def _set_raw_mode_async(self):
        """Coroutine to set raw input mode"""
        if self.tap_sdk:
            print(f"TAP Strap {self.strap_id}: Setting raw mode...")
            # Using defaults: ±4G fingers, ±500dps gyro, ±4G IMU accel
            # sensitivity = [finger_accel, imu_gyro, imu_accel]
            mode = TapInputMode("raw", sensitivity=[2, 3, 2])
            await self.tap_sdk.set_input_mode(mode)
            print(f"TAP Strap {self.strap_id}: Raw mode command sent")


class TapStrapHandler:
    """Handles TAP Strap data collection (REAL HARDWARE ONLY BY DEFAULT)"""
    
    def __init__(self, strap_id=1, use_simulator=False):
        self.strap_id = strap_id
        self.sampling_rate = config.TAP_SAMPLING_RATE
        self.imu_sampling_rate = config.TAP_IMU_SAMPLING_RATE
        
        # STRICT MODE: Default use_simulator to False.
        # This prevents falling back to fake data unless explicitly requested.
        self.use_simulator = use_simulator
        
        if not TAP_SDK_AVAILABLE and not self.use_simulator:
             print(f"TAP Strap {self.strap_id}: SDK not available. No data will be collected.")
        
        self.is_recording = False
        self.data_buffer = []
        self.lock = threading.Lock()
        self.thread = None
        
        # Channel definitions
        self.fingers = ["Thumb", "Index", "Middle", "Ring", "Little"]
        self.axes = ["X", "Y", "Z"]
        
        # Finger accelerometer channels
        self.finger_channels = []
        for finger in self.fingers:
            for axis in self.axes:
                self.finger_channels.append(f"{finger}_Accel_{axis}")
        
        # Thumb IMU channels (accel + gyro)
        self.thumb_imu_channels = [
            "Thumb_IMU_Accel_X", "Thumb_IMU_Accel_Y", "Thumb_IMU_Accel_Z",
            "Thumb_IMU_Gyro_X", "Thumb_IMU_Gyro_Y", "Thumb_IMU_Gyro_Z"
        ]
        
        self.all_channels = ["Timestamp"] + self.finger_channels + self.thumb_imu_channels
        # Connection state
        self.connected = False
        
        # TAP SDK Wrapper
        self.sdk_wrapper = None
        
        # Data buffering for split packets
        self._pending_finger_data = None
        self._pending_imu_data = None
        self._pending_timestamp = None
        
        # Initialize SDK if available and we want real data
        if not self.use_simulator and TAP_SDK_AVAILABLE:
            self._initialize_sdk()
    
    def _generate_sample(self):
        """Generate simulated TAP strap data"""
        timestamp = time.time()
        
        # Finger accelerometer data (5 fingers × 3 axes) in g
        finger_accel = np.random.uniform(-2, 2, config.TAP_FINGER_CHANNELS)
        
        # Thumb IMU data (accel + gyro)
        thumb_accel = np.random.uniform(-2, 2, 3)
        thumb_gyro = np.random.uniform(-250, 250, 3)
        thumb_imu = np.concatenate([thumb_accel, thumb_gyro])
        
        return [timestamp] + finger_accel.tolist() + thumb_imu.tolist()
    
    def _stream_data_simulator(self):
        """Simulator mode data streaming"""
        interval = 1.0 / self.sampling_rate
        
        while self.is_recording:
            sample = self._generate_sample()
            
            with self.lock:
                self.data_buffer.append(sample)
            
            time.sleep(interval)
    
    def start_streaming(self):
        """Start data streaming"""
        if not self.is_recording:
            self.is_recording = True
            
            if self.use_simulator:
                self.thread = threading.Thread(target=self._stream_data_simulator, daemon=True)
                self.thread.start()
            else:
                if self.sdk_wrapper:
                    self.sdk_wrapper.set_raw_mode()
    
    def stop_streaming(self):
        """Stop data streaming"""
        self.is_recording = False
        
        if self.thread:
            self.thread.join(timeout=1.0)
    
    def get_latest_data(self, num_samples=100):
        """Get latest samples for visualization"""
        with self.lock:
            if len(self.data_buffer) == 0:
                return None
            
            samples = self.data_buffer[-num_samples:]
            return pd.DataFrame(samples, columns=self.all_channels)
    
    def start_recording(self):
        """Start recording - clears buffer"""
        with self.lock:
            self.data_buffer = []
            self._pending_finger_data = None
            self._pending_imu_data = None
        self.start_streaming()
    
    def stop_recording(self):
        """Stop recording and return data"""
        self.stop_streaming()
        
        with self.lock:
            if len(self.data_buffer) == 0:
                return None
            
            df = pd.DataFrame(self.data_buffer, columns=self.all_channels)
            self.data_buffer = []  # Clear buffer after saving
            return df
    
    def save_to_csv(self, filepath, data):
        """Save data to CSV"""
        try:
            if data is not None and not data.empty:
                data.to_csv(filepath, index=False)
                return True
            return False
        except Exception as e:
            print(f"Error saving TAP data: {e}")
            return False
    
    def get_finger_data(self):
        """Get all sensor data for plotting (21 channels total)"""
        df = self.get_latest_data()
        if df is not None:
            # Return all finger accel + thumb IMU channels (15 + 6 = 21)
            all_sensor_columns = self.finger_channels + self.thumb_imu_channels
            return df[all_sensor_columns].values
        return None
    
    def is_connected(self):
        """Check if TAP Strap is connected (hardware vs simulator)"""
        if self.use_simulator:
            return True
        else:
            return self.connected
    
    def get_status_text(self):
        """Get status text for display"""
        with self.lock:
            buffer_size = len(self.data_buffer)
        
        mode = "Simulator" if self.use_simulator else "Hardware"
        status = "Recording" if self.is_recording else "Idle"
        connection = "Connected" if self.connected else "Not Connected"
        if self.use_simulator:
            connection = "Running"
        
        return f"TAP Strap {self.strap_id} ({mode})\n{connection}\nSamples: {buffer_size}"
    
    def _initialize_sdk(self):
        """Initialize TAP SDK Wrapper"""
        try:
            self.sdk_wrapper = TapSDKWrapper(self.strap_id)
            self.sdk_wrapper.start()
            
            # Wait for loop to be ready
            if self.sdk_wrapper.ready_event.wait(timeout=5.0):
                self.sdk_wrapper.register_callbacks(
                    self._on_connect,
                    self._on_disconnect,
                    self._on_raw_data
                )
            else:
                 print(f"TAP Strap {self.strap_id}: SDK Thread timed out")
                 # Do NOT fallback to simulator

        except Exception as e:
            print(f"TAP Strap {self.strap_id}: SDK initialization failed - {e}")
            # Do NOT fallback to simulator
    
    def _on_connect(self, identifier, name, fw):
        """Called when TAP strap connects"""
        print(f"TAP Strap {self.strap_id}: Connected - {identifier}, {name}, FW: {fw}")
        self.connected = True
    
    def _on_disconnect(self, identifier):
        """Called when TAP strap disconnects"""
        print(f"TAP Strap {self.strap_id}: Disconnected - {identifier}")
        self.connected = False
    
    def _on_raw_data(self, identifier, packets):
        """
        Called when raw sensor data arrives.
        Handles split packets by buffering data until a complete sample (finger + IMU) is available.
        """
        current_time = time.time()
        
        try:
             for m in packets:
                 if m['type'] == 'raw':
                     # The payload for 'raw' usually contains the finger accelerometers
                     payload = m['payload']
                     
                     # Check if it looks like finger data (5 items * 3 axes = 15 or List of 5 tuples)
                     if isinstance(payload, list) and len(payload) == 5:
                         # Assume valid finger data: [[x,y,z], [x,y,z], ...]
                         flat_fingers = []
                         for f in payload:
                             if len(f) == 3:
                                 flat_fingers.extend(f)
                         if len(flat_fingers) == 15:
                             with self.lock:
                                 self._pending_finger_data = flat_fingers
                                 if self._pending_timestamp is None:
                                     self._pending_timestamp = current_time
                     elif isinstance(payload, list) and len(payload) == 15:
                         with self.lock:
                             self._pending_finger_data = payload
                             if self._pending_timestamp is None:
                                 self._pending_timestamp = current_time
                         
                 elif m['type'] == 'imu':
                     # Payload for imu: usually [ax, ay, az, gx, gy, gz]
                     payload = m['payload']
                     if isinstance(payload, list) and len(payload) == 6:
                         with self.lock:
                             self._pending_imu_data = payload
                             if self._pending_timestamp is None:
                                 self._pending_timestamp = current_time
            
             # Check if we have both parts
             with self.lock:
                 if self._pending_finger_data and self._pending_imu_data:
                     # Use the timestamp from when the first data arrived
                     timestamp = self._pending_timestamp if self._pending_timestamp else current_time
                     
                     sample = [timestamp] + self._pending_finger_data + self._pending_imu_data
                     self.data_buffer.append(sample)
                     
                     # Keep buffer size manageable
                     if len(self.data_buffer) > 5000:
                         self.data_buffer = self.data_buffer[-5000:]
                     
                     # Reset pending data
                     self._pending_finger_data = None
                     self._pending_imu_data = None
                     self._pending_timestamp = None
             
        except Exception as e:
            print(f"Error parsing raw data: {e}")
