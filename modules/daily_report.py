"""
Medisynth Live – Daily Report Logger
Logs patient vitals periodically to a daily CSV file for record keeping and reporting.
"""

import os
import time
import csv
from datetime import datetime

class DailyReportLogger:
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        self.last_log_time = 0
        self.log_interval_s = 60  # Log once per minute by default

    def get_daily_filename(self) -> str:
        date_str = datetime.now().strftime("%Y-%m-%d")
        return os.path.join(self.log_dir, f"patient_vitals_{date_str}.csv")

    def log_vitals(self, patient_name: str, hr: float, spo2: float, bp_sys: float, bp_dia: float, rr: float, temp: float, health_score: float, status: str):
        now = time.time()
        if now - self.last_log_time < self.log_interval_s:
            return  # Skip if too soon
        
        self.last_log_time = now
        filename = self.get_daily_filename()
        file_exists = os.path.isfile(filename)
        
        try:
            with open(filename, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(["Timestamp", "Patient Name", "Heart Rate (bpm)", "SpO2 (%)", "BP Systolic (mmHg)", "BP Diastolic (mmHg)", "Resp Rate", "Temp (C)", "Health Score", "Status"])
                
                timestamp_str = datetime.fromtimestamp(now).strftime("%Y-%m-%d %H:%M:%S")
                writer.writerow([
                    timestamp_str, patient_name,
                    f"{hr:.1f}", f"{spo2:.1f}", f"{bp_sys:.0f}", f"{bp_dia:.0f}",
                    f"{rr:.0f}", f"{temp:.1f}", f"{health_score:.1f}", status
                ])
        except Exception as e:
            print(f"Error writing to daily log: {e}")

    def get_todays_log_content(self) -> str:
        filename = self.get_daily_filename()
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                return f.read()
        return "No data logged for today yet."
