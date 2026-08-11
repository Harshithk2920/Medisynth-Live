"""
Medisynth Live – Confidence Engine
Calculates confidence scores for AI predictions and detections based on data volume, variability, and signal stability.
"""

import numpy as np
from typing import List

def calculate_confidence(history: List[float], duration_s: float, base_confidence: float = 70.0) -> float:
    """
    Calculate an overall confidence score based on the length of abnormal duration
    and the variance of recent data.
    """
    if not history:
        return 50.0
        
    # More duration = higher confidence (up to a cap)
    duration_bonus = min(25.0, duration_s * 1.5)
    
    # High variance slightly reduces confidence
    std_dev = np.std(history[-10:]) if len(history) >= 10 else 0
    variance_penalty = min(15.0, std_dev * 2.0)
    
    # Base confidence + duration bonus - variance penalty
    confidence = base_confidence + duration_bonus - variance_penalty
    
    return max(0.0, min(100.0, confidence))

def aggregate_confidence(confidences: List[float]) -> float:
    if not confidences:
        return 98.0
    return max(confidences)
