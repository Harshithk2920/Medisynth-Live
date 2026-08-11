"""
Medisynth Live – Trend Analysis Engine
Analyzes long-term physiological trends and generates AI-like insights.
"""

from typing import List
import numpy as np

def analyze_trends(hr_history: List[float], spo2_history: List[float], bp_sys_history: List[float]) -> List[str]:
    """Analyze recent history to produce trend insights."""
    insights = []
    
    if len(hr_history) > 30:
        hr_recent = np.mean(hr_history[-10:])
        hr_past = np.mean(hr_history[:10])
        if hr_recent > hr_past + 5:
            insights.append("Heart rate gradually increased over the monitored period")
        elif hr_recent < hr_past - 5:
            insights.append("Heart rate steadily decreased, showing improved relaxation")
    
    if len(spo2_history) > 30:
        spo2_recent = np.mean(spo2_history[-10:])
        spo2_past = np.mean(spo2_history[:10])
        if spo2_recent < spo2_past - 1.5:
            insights.append("Oxygen stability slightly declining over time")
            
    if len(hr_history) > 60:
        hrv_recent = np.std(hr_history[-20:])
        hrv_past = np.std(hr_history[:20])
        if hrv_recent > hrv_past * 1.5:
            insights.append("Stress accumulation detected over past sessions")
            insights.append("Recovery quality decreased after repeated stress episodes")
            
    if not insights:
        insights.append("Physiological markers remaining stable")
        insights.append("Good recovery and baseline adherence")
        
    return insights

def generate_cross_graph_analysis(hr_history: List[float], spo2_history: List[float], score_history: List[float]) -> str:
    """
    Synthesize a comprehensive paragraph explaining the correlation between the raw vitals graph
    and the AI anomaly trend graph.
    """
    if len(hr_history) < 10 or len(score_history) < 10:
        return "Not enough data collected yet to perform a comprehensive cross-graph analysis."

    # Look at the most recent window (last 30 seconds if available) vs a previous baseline window
    window = min(30, len(hr_history) // 2)
    hr_start = np.mean(hr_history[-(window*2):-window])
    hr_end = np.mean(hr_history[-window:])
    
    spo2_start = np.mean(spo2_history[-(window*2):-window])
    spo2_end = np.mean(spo2_history[-window:])
    
    score_start = np.mean(score_history[-(window*2):-window])
    score_end = np.mean(score_history[-window:])
    
    analysis_parts = []
    
    # 1. Analyze the Vitals Graph
    hr_change = hr_end - hr_start
    spo2_change = spo2_end - spo2_start
    
    vitals_desc = "The upper vitals chart indicates "
    if hr_change > 10 and spo2_change < -2:
        vitals_desc += f"an acute stress response, with Heart Rate spiking from {hr_start:.0f} to {hr_end:.0f} bpm while SpO₂ dropped from {spo2_start:.1f}% to {spo2_end:.1f}%."
    elif hr_change > 10:
        vitals_desc += f"a significant elevation in Heart Rate (from {hr_start:.0f} to {hr_end:.0f} bpm) with relatively stable oxygenation."
    elif spo2_change < -3:
        vitals_desc += f"a concerning desaturation event, with SpO₂ falling to {spo2_end:.1f}%, despite stable heart rates."
    elif abs(hr_change) < 5 and abs(spo2_change) < 1:
        vitals_desc += "stable physiological parameters across both heart rate and oxygen saturation."
    else:
        vitals_desc += "minor fluctuations in primary vitals that remain within expected bounds."
        
    analysis_parts.append(vitals_desc)
    
    # 2. Analyze the Anomaly Trend Graph
    score_change = score_end - score_start
    
    trend_desc = "Correspondingly, the anomaly trend analysis below reflects "
    if score_end < 40 and score_change < -10:
        trend_desc += f"a steep decline in the patient's overall Health Score (dropping from {score_start:.0f} to {score_end:.0f}), crossing the critical threshold."
    elif score_end < 75 and score_change < -5:
        trend_desc += f"a degradation in stability, pushing the Health Score down to {score_end:.0f} (Warning Zone)."
    elif score_change > 10:
        trend_desc += f"a strong recovery pattern, with the Health Score improving from {score_start:.0f} to {score_end:.0f} as vitals stabilize."
    elif score_end >= 90:
        trend_desc += "an excellent and sustained health score, indicating robust physiological compensation."
    else:
        trend_desc += f"a relatively stable risk profile, holding steady around {score_end:.0f}/100."
        
    analysis_parts.append(trend_desc)
    
    # 3. Synthesize the conclusion
    if score_end < 40:
        analysis_parts.append("<b>Conclusion:</b> This multi-vital correlation strongly indicates an active, severe physiological event requiring immediate clinical intervention.")
    elif score_end < 75:
        analysis_parts.append("<b>Conclusion:</b> These correlated deviations suggest mounting physiological stress; close monitoring is advised.")
    else:
        analysis_parts.append("<b>Conclusion:</b> The dual-graph data confirms that the patient is currently in a stable, low-risk state with no immediate concerns.")

    return " ".join(analysis_parts)
