"""
Medisynth Live – Forecasting Engine
Main entry point for calculating 5/10/15 minute predictive health insights.
"""

from dataclasses import dataclass
from typing import List, Optional, Dict
import numpy as np

from .feature_engineering import extract_features
from .prediction_models import predict_future_value, calculate_risk_probability
from .recommendation_engine import generate_proactive_recommendation

@dataclass
class PredictionWindow:
    window_minutes: int
    predicted_hr: float
    predicted_spo2: float
    probability_hr_risk: float
    probability_spo2_risk: float
    confidence: float
    recommendation: str

@dataclass
class ForecastResult:
    windows: List[PredictionWindow]
    overall_trend: str  # improving, stable, deteriorating
    critical_warning: Optional[str]

class ForecastingEngine:
    def __init__(self, history_window: int = 30):
        self.history_window = history_window
        self.hr_history: List[float] = []
        self.spo2_history: List[float] = []
        
    def add_reading(self, hr: float, spo2: float):
        self.hr_history.append(hr)
        self.spo2_history.append(spo2)
        if len(self.hr_history) > self.history_window:
            self.hr_history = self.hr_history[-self.history_window:]
            self.spo2_history = self.spo2_history[-self.history_window:]
            
    def generate_forecast(self, current_hr: float, current_spo2: float, update_interval_s: int = 2) -> Optional[ForecastResult]:
        if len(self.hr_history) < 10:
            return None
            
        hr_features = extract_features(self.hr_history)
        spo2_features = extract_features(self.spo2_history)
        
        windows = []
        critical_warning = None
        trend = "stable"
        
        # Check overall trend
        hr_slope = hr_features.get("slope", 0)
        spo2_slope = spo2_features.get("slope", 0)
        if hr_slope > 0.3 or spo2_slope < -0.1:
            trend = "deteriorating"
        elif hr_slope < -0.3 and spo2_slope >= 0:
            trend = "improving"
            
        for mins in [5, 10, 15]:
            pred_hr, conf_hr = predict_future_value(current_hr, hr_features, mins, update_interval_s)
            pred_spo2, conf_spo2 = predict_future_value(current_spo2, spo2_features, mins, update_interval_s)
            
            prob_hr = calculate_risk_probability(pred_hr, "HR")
            prob_spo2 = calculate_risk_probability(pred_spo2, "SPO2")
            
            rec_hr = generate_proactive_recommendation("HR", pred_hr, prob_hr, mins)
            rec_spo2 = generate_proactive_recommendation("SPO2", pred_spo2, prob_spo2, mins)
            
            final_rec = rec_hr
            if rec_spo2:
                final_rec = f"{final_rec} {rec_spo2}".strip()
                
            if (prob_hr > 75 or prob_spo2 > 75) and not critical_warning:
                critical_warning = final_rec
                
            windows.append(PredictionWindow(
                window_minutes=mins,
                predicted_hr=round(pred_hr, 1),
                predicted_spo2=round(pred_spo2, 1),
                probability_hr_risk=prob_hr,
                probability_spo2_risk=prob_spo2,
                confidence=min(conf_hr, conf_spo2),
                recommendation=final_rec
            ))
            
        return ForecastResult(windows=windows, overall_trend=trend, critical_warning=critical_warning)
