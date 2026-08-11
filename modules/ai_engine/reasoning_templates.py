"""
Medisynth Live – AI Reasoning Templates
Provides structured, human-readable explanations for vital sign deviations.
"""

def generate_reasoning(condition: str, primary_value: float, primary_metric: str, deviation_pct: float, duration_s: float, secondary_factors: list = None) -> str:
    """Generate a medically understandable explanation."""
    base_msg = f"The Medisynth AI engine has detected a potential {condition} event. "
    base_msg += f"This conclusion was reached because the patient's {primary_metric} measured {primary_value:.1f}, "
    
    if deviation_pct > 0:
        base_msg += f"which represents a {deviation_pct:.1f}% deviation from their personalized baseline. "
    else:
        base_msg += "which falls outside established safe physiological limits. "
        
    if duration_s > 0:
        base_msg += f"Crucially, this abnormality has been sustained continuously for {duration_s:.0f} seconds, confirming it is not a transient artifact. "
    else:
        base_msg += "This indicates a sudden and acute physiological change requiring immediate verification. "
        
    if secondary_factors:
        factors_str = ", ".join(secondary_factors)
        base_msg += f"The severity of this event is compounded by concurrent anomalies: {factors_str}."
        
    return base_msg

def get_risk_category(confidence: float, severity: str) -> str:
    if severity == "critical":
        return "Critical"
    elif severity == "warning":
        if confidence > 80:
            return "High"
        return "Moderate"
    return "Low"
