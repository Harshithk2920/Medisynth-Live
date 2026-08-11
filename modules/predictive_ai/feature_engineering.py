"""
Medisynth Live – Feature Engineering
Extracts rolling-window features for the predictive models.
"""

import numpy as np
from typing import List, Dict

def extract_features(history: List[float], window_size: int = 10) -> Dict[str, float]:
    """Extract statistical features from a rolling window of history data."""
    if not history or len(history) < window_size:
        return {"mean": 0, "std": 0, "slope": 0, "min": 0, "max": 0}

    window = history[-window_size:]
    x = np.arange(len(window))
    
    mean_val = np.mean(window)
    std_val = np.std(window)
    
    # Calculate slope (linear trend)
    slope = 0
    if len(window) > 1:
        coeffs = np.polyfit(x, window, 1)
        slope = coeffs[0]

    return {
        "mean": float(mean_val),
        "std": float(std_val),
        "slope": float(slope),
        "min": float(np.min(window)),
        "max": float(np.max(window))
    }
