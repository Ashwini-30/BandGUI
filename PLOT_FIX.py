"""
Complete corrected update_fmg_plots function for recording_page.py

Replace the existing update_fmg_plots method with this version.
This matches the working tkinter reference code.
"""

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
                self.fmg1_fsr_plot.plot(time_axis, df1[col_name].values,
                                       pen=pg.mkPen(color=fsr_colors[i], width=2),
                                       name=fsr_labels[i])
        
        # IMU Plot - Clear and redraw
        self.fmg1_imu_plot.clear()
        imu_colors = ['#e74c3c', '#3498db', '#2ecc71',  # Roll, Pitch, Yaw
                      '#f39c12', '#9b59b6', '#1abc9c',  # Accel X, Y, Z
                      '#e67e22', '#c0392b', '#2980b9',  # Gyro X, Y, Z
                      '#27ae60', '#d35400', '#8e44ad']  # Mag X, Y, Z
        imu_labels = ['Roll', 'Pitch', 'Yaw',
                      'Accel_X', 'Accel_Y', 'Accel_Z',
                      'Gyro_X', 'Gyro_Y', 'Gyro_Z',
                      'Mag_X', 'Mag_Y', 'Mag_Z']
        
        for i, label in enumerate(imu_labels):
            if label in df1.columns:
                self.fmg1_imu_plot.plot(time_axis, df1[label].values,
                                       pen=pg.mkPen(color=imu_colors[i], width=1.5),
                                       name=label)
    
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
                                       pen=pg.mkPen(color=fsr_colors[i], width=2),
                                       name=fsr_labels[i])
        
        # IMU Plot
        self.fmg2_imu_plot.clear()
        imu_colors = ['#e74c3c', '#3498db', '#2ecc71',
                      '#f39c12', '#9b59b6', '#1abc9c',
                      '#e67e22', '#c0392b', '#2980b9',
                      '#27ae60', '#d35400', '#8e44ad']
        imu_labels = ['Roll', 'Pitch', 'Yaw',
                      'Accel_X', 'Accel_Y', 'Accel_Z',
                      'Gyro_X', 'Gyro_Y', 'Gyro_Z',
                      'Mag_X', 'Mag_Y', 'Mag_Z']
        
        for i, label in enumerate(imu_labels):
            if label in df2.columns:
                self.fmg2_imu_plot.plot(time_axis, df2[label].values,
                                       pen=pg.mkPen(color=imu_colors[i], width=1.5),
                                       name=label)
