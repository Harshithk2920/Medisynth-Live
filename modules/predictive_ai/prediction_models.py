"""
Medisynth Live – Prediction Models
Contains logic to predict future vital values using current features and lightweight models.
(Uses deterministic slope-based extrapolation and probability mapping for fast real-time inference)
"""

import numpy as np
from typing import Dict, Tuple

def predict_future_value(current_value: float, features: Dict[str, float], window_minutes: int, update_interval_s: int = 2) -> Tuple[float, float]:
    """
    Predict future value and confidence using the current slope and variability.
    
    Args:
        current_value: Current vital sign value.
        features: The extracted features (mean, std, slope, min, max).
        window_minutes: How many minutes into the future to predict (5, 10, 15).
        update_interval_s: Seconds between readings.
    
    Returns:
        Predicted value, Confidence (0-100)
    """
    slope_per_reading = features.get("slope", 0)
    std_dev = features.get("std", 0)
    
    # Readings in the future window
    future_readings = (window_minutes * 60) / update_interval_s
    
    # Predict value
    predicted_val = current_value + (slope_per_reading * future_readings)
    
    # Calculate confidence (drops as time goes further and variance increases)
    # Base confidence
    confidence = max(0, 100 - (window_minutes * 3))
    
    # Penalty for high variance
    variance_penalty = min(30, std_dev * 2.5)
    
    # Penalty for steep slope
    slope_penalty = min(20, abs(slope_per_reading) * 10)
    
    final_confidence = max(10, min(95, confidence - variance_penalty - slope_penalty))
    
    return predicted_val, final_confidence

def calculate_risk_probability(predicted_val: float, metric_type: str) -> float:
    """Calculate probability (0-100%) of hitting critical state based on predicted value."""
    prob = 0.0
    if metric_type == "HR":
        if predicted_val > 120:
            prob = min(99.0, (predicted_val - 120) * 2)
        elif predicted_val < 50:
            prob = min(99.0, (50 - predicted_val) * 3)
    elif metric_type == "SPO2":
        if predicted_val < 92:
            prob = min(99.0, (92 - predicted_val) * 8)
    elif metric_type == "BP_SYS":
        if predicted_val > 140:
            prob = min(99.0, (predicted_val - 140) * 1.5)
        elif predicted_val < 90:
            prob = min(99.0, (90 - predicted_val) * 2)
    return max(0.0, prob)
