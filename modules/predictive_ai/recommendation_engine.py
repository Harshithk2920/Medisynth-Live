"""
Medisynth Live – Recommendation Engine
Generates proactive recommendations based on predictive future states.
"""

def generate_proactive_recommendation(metric: str, predicted_val: float, probability: float, window: int) -> str:
    """Generate an AI recommendation based on the predicted future state."""
    if probability < 30:
        return ""
        
    if metric == "HR":
        if predicted_val > 120:
            return f"High probability ({probability:.0f}%) of stress escalation within {window} minutes. User should rest immediately to avoid critical escalation."
        elif predicted_val < 50:
            return f"Risk of significant bradycardia in {window} minutes. Monitor consciousness."
    elif metric == "SPO2":
        if predicted_val < 92:
            return f"Respiratory instability risk increasing ({probability:.0f}% chance of hypoxia). Consider checking airway and administering oxygen."
    elif metric == "BP_SYS":
        if predicted_val > 140:
            return f"Elevated blood pressure trend identified. Risk of hypertension crisis in {window} minutes."
        elif predicted_val < 90:
            return f"Decreasing blood pressure trend. Monitor for hypoperfusion and shock within {window} minutes."
            
    return ""
