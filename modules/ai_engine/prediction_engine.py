"""
Medisynth Live – Prediction Engine (Real-Time Detection)
Rule-based detection combined with XAI explanation generation and confidence scoring.
"""

import time
import numpy as np
from typing import List, Optional
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

from .explanation_engine import ExplanationEngine, Detection, AIAnalysisResult, ThinkingStep
from .confidence_engine import calculate_confidence
from .reasoning_templates import generate_reasoning, get_risk_category

class PredictionEngine:
    def __init__(self):
        self.hr_history: List[float] = []
        self.spo2_history: List[float] = []
        self.bp_sys_history: List[float] = []
        self.rr_history: List[float] = []
        self.temp_history: List[float] = []
        self.timestamps: List[float] = []
        
        self.tachy_start: Optional[float] = None
        self.brady_start: Optional[float] = None
        self.hypoxia_start: Optional[float] = None
        self.hyper_bp_start: Optional[float] = None
        self.hypo_bp_start: Optional[float] = None
        self.tachypnea_start: Optional[float] = None
        self.fever_start: Optional[float] = None
        
        self.explanation_engine = ExplanationEngine()
        self.last_analysis: Optional[AIAnalysisResult] = None

    def analyze(self, hr: float, spo2: float,
                bp_sys: float = 120, bp_dia: float = 80,
                rr: float = 16, temp: float = 36.8,
                baseline_hr: Optional[float] = None,
                baseline_spo2: Optional[float] = None,
                confidence: float = 100.0) -> AIAnalysisResult:
        now = time.time()
        self.hr_history.append(hr)
        self.spo2_history.append(spo2)
        self.bp_sys_history.append(bp_sys)
        self.rr_history.append(rr)
        self.temp_history.append(temp)
        self.timestamps.append(now)

        max_pts = config.HISTORY_MAX_POINTS
        for hist in [self.hr_history, self.spo2_history, self.bp_sys_history,
                     self.rr_history, self.temp_history, self.timestamps]:
            if len(hist) > max_pts:
                del hist[:-max_pts]

        self.explanation_engine.clear()
        detections: List[Detection] = []

        # ── Heart Rate ──
        self.explanation_engine.add_step(now, "Analyzing heart rate pattern…", "💓", "info")
        hr_det = self._check_heart_rate(hr, now, baseline_hr)
        if hr_det:
            detections.append(hr_det)
            self.explanation_engine.add_step(now, f"HR {hr:.0f} bpm — {hr_det.condition} detected", "⚠️", hr_det.severity)

        # ── SpO2 ──
        self.explanation_engine.add_step(now, "Checking oxygen saturation levels…", "🫁", "info")
        spo2_det = self._check_spo2(spo2, now, baseline_spo2)
        if spo2_det:
            detections.append(spo2_det)
            self.explanation_engine.add_step(now, f"SpO₂ {spo2:.1f}% — {spo2_det.condition} detected", "⚠️", spo2_det.severity)

        # ── BP ──
        self.explanation_engine.add_step(now, "Evaluating blood pressure…", "🩸", "info")
        bp_det = self._check_blood_pressure(bp_sys, bp_dia, now)
        if bp_det:
            detections.append(bp_det)
            self.explanation_engine.add_step(now, f"BP {bp_sys:.0f}/{bp_dia:.0f} — {bp_det.condition}", "⚠️", bp_det.severity)

        # ── Multi-vital (Shock) ──
        if len(self.hr_history) >= 5:
            self.explanation_engine.add_step(now, "Cross-correlating vital signs…", "🔗", "info")
            shock_det = self._check_shock_pattern(hr, spo2, bp_sys)
            if shock_det:
                detections.append(shock_det)
                self.explanation_engine.add_step(now, f"Compound: {shock_det.condition}", "🚨", shock_det.severity)

        anomaly = self._compute_anomaly_score(hr, spo2, bp_sys, rr, temp)
        
        overall = "stable"
        if any(d.severity == "critical" for d in detections):
            overall = "critical"
        elif any(d.severity == "warning" for d in detections):
            overall = "monitoring"

        summary = self.explanation_engine.generate_final_summary(detections, hr, spo2)
        
        if detections:
            icon = "🔴" if overall == "critical" else "🟡"
            factors = "".join(f"• {d.reasoning}<br>" for d in detections)
            max_conf = max(d.confidence for d in detections)
            
            formatted_msg = (
                f"<div style='margin-bottom:8px;'><strong style='color:#a78bfa;'>AI Conclusion:</strong><br>{summary}</div>"
                f"<div style='margin-bottom:8px;'><strong style='color:#7986cb;'>Detailed Reasoning:</strong><br><span style='color:#c5cae9;'>{factors}</span></div>"
                f"<div><strong style='color:#00d4aa;'>Confidence:</strong><br>{max_conf:.0f}%</div>"
            )
            self.explanation_engine.add_step(now, formatted_msg, icon, overall)
        else:
            self.explanation_engine.add_step(now, "<strong style='color:#a78bfa;'>AI Conclusion:</strong><br>All vital signs within normal parameters ✓<br><br><strong style='color:#00d4aa;'>Confidence:</strong><br>98%", "🟢", "info")

        result = AIAnalysisResult(
            thinking_steps=list(self.explanation_engine.steps),
            detections=detections,
            overall_status=overall,
            summary=summary,
            timestamp=now,
            anomaly_score=anomaly
        )
        self.last_analysis = result
        return result

    def _check_heart_rate(self, hr: float, now: float, baseline_hr: Optional[float]) -> Optional[Detection]:
        if hr > config.TACHYCARDIA_HR_THRESHOLD:
            if self.tachy_start is None:
                self.tachy_start = now
            duration = now - self.tachy_start
            severity = "critical" if hr > 140 else "warning"
            
            dev_pct = ((hr - baseline_hr) / baseline_hr * 100) if baseline_hr else 0
            conf = calculate_confidence(self.hr_history, duration, base_confidence=75.0)
            risk = get_risk_category(conf, severity)
            
            reason = generate_reasoning(
                condition="Tachycardia", primary_value=hr, primary_metric="Heart Rate", 
                deviation_pct=dev_pct, duration_s=duration
            )
            
            return Detection(
                condition="Tachycardia", severity=severity, confidence=conf, risk_category=risk,
                evidence=[f"HR {hr:.0f} bpm exceeds {config.TACHYCARDIA_HR_THRESHOLD} bpm"],
                reasoning=reason,
                recommendation="Monitor closely. Seek medical attention if persistent.",
                duration_s=duration,
            )
        else:
            self.tachy_start = None

        if hr < config.BRADYCARDIA_HR_THRESHOLD:
            if self.brady_start is None:
                self.brady_start = now
            duration = now - self.brady_start
            
            dev_pct = ((baseline_hr - hr) / baseline_hr * 100) if baseline_hr else 0
            conf = calculate_confidence(self.hr_history, duration, base_confidence=70.0)
            risk = get_risk_category(conf, "warning")
            reason = generate_reasoning("Bradycardia", hr, "Heart Rate", dev_pct, duration)
            
            return Detection(
                condition="Bradycardia", severity="warning", confidence=conf, risk_category=risk,
                evidence=[f"HR {hr:.0f} bpm below {config.BRADYCARDIA_HR_THRESHOLD} bpm"],
                reasoning=reason,
                recommendation="May require medical evaluation.", duration_s=duration,
            )
        else:
            self.brady_start = None
            
        return None

    def _check_spo2(self, spo2: float, now: float, baseline_spo2: Optional[float]) -> Optional[Detection]:
        if spo2 < config.HYPOXIA_SPO2_THRESHOLD:
            if self.hypoxia_start is None:
                self.hypoxia_start = now
            duration = now - self.hypoxia_start
            severity = "critical" if spo2 < 88 or duration >= config.HYPOXIA_SUSTAINED_S else "warning"
            
            dev_pct = ((baseline_spo2 - spo2) / baseline_spo2 * 100) if baseline_spo2 else 0
            conf = calculate_confidence(self.spo2_history, duration, base_confidence=80.0)
            risk = get_risk_category(conf, severity)
            reason = generate_reasoning("Hypoxia", spo2, "Oxygen Saturation", dev_pct, duration)
            
            return Detection(
                condition="Hypoxia", severity=severity, confidence=conf, risk_category=risk,
                evidence=[f"SpO₂ {spo2:.1f}% below {config.HYPOXIA_SPO2_THRESHOLD}%"],
                reasoning=reason,
                recommendation="Immediate medical attention recommended.",
                duration_s=duration,
            )
        else:
            self.hypoxia_start = None
        return None

    def _check_blood_pressure(self, sys: float, dia: float, now: float) -> Optional[Detection]:
        if sys > config.HYPERTENSION_SYS_THRESHOLD or dia > config.HYPERTENSION_DIA_THRESHOLD:
            if self.hyper_bp_start is None:
                self.hyper_bp_start = now
            duration = now - self.hyper_bp_start
            severity = "critical" if sys > 180 or dia > 120 else "warning"
            conf = calculate_confidence(self.bp_sys_history, duration, base_confidence=75.0)
            risk = get_risk_category(conf, severity)
            reason = generate_reasoning("Hypertension", sys, "Systolic BP", 0, duration)
            return Detection(
                condition="Hypertension", severity=severity, confidence=conf, risk_category=risk,
                evidence=[f"BP {sys:.0f}/{dia:.0f} mmHg — elevated"],
                reasoning=reason,
                recommendation="Hypertensive crisis risk. Monitor and treat.",
                duration_s=duration,
            )
        else:
            self.hyper_bp_start = None

        if sys < config.HYPOTENSION_SYS_THRESHOLD:
            if self.hypo_bp_start is None:
                self.hypo_bp_start = now
            duration = now - self.hypo_bp_start
            severity = "critical" if sys < 80 else "warning"
            conf = calculate_confidence(self.bp_sys_history, duration, base_confidence=70.0)
            risk = get_risk_category(conf, severity)
            reason = generate_reasoning("Hypotension", sys, "Systolic BP", 0, duration)
            return Detection(
                condition="Hypotension", severity=severity, confidence=conf, risk_category=risk,
                evidence=[f"BP {sys:.0f}/{dia:.0f} mmHg — low"],
                reasoning=reason,
                recommendation="Risk of organ hypoperfusion. Immediate action needed.",
                duration_s=duration,
            )
        else:
            self.hypo_bp_start = None
        return None

    def _check_shock_pattern(self, hr, spo2, bp_sys) -> Optional[Detection]:
        if hr > config.SHOCK_HR_MIN and bp_sys < config.SHOCK_SYS_MAX and spo2 < config.SHOCK_SPO2_MAX:
            conf = 95.0
            risk = get_risk_category(conf, "critical")
            reason = "Critical compound deterioration detected: Heart rate is highly elevated while both Blood Pressure and Oxygen saturation are critically low, indicating potential shock."
            return Detection(
                condition="Shock Pattern Detected", severity="critical", confidence=conf, risk_category=risk,
                evidence=[
                    f"Tachycardia (HR {hr:.0f})",
                    f"Hypotension (SYS {bp_sys:.0f})",
                    f"Hypoxemia (SpO₂ {spo2:.1f}%)"
                ],
                reasoning=reason,
                recommendation="🚨 CRITICAL: Shock pattern identified. Immediate emergency intervention required.",
            )
        return None

    def _compute_anomaly_score(self, hr, spo2, bp_sys, rr, temp) -> float:
        scores = []
        scores.append(min(1.0, max(0, abs(hr - 72) - 20) / 80))
        scores.append(min(1.0, max(0, 97 - spo2) / 15))
        scores.append(min(1.0, max(0, abs(bp_sys - 120) - 15) / 60))
        scores.append(min(1.0, max(0, abs(rr - 16) - 4) / 16))
        scores.append(min(1.0, max(0, abs(temp - 36.8) - 0.5) / 2.5))
        weights = [0.3, 0.25, 0.2, 0.15, 0.1]
        return round(sum(s * w for s, w in zip(scores, weights)), 3)

    def reset(self):
        for h in [self.hr_history, self.spo2_history, self.bp_sys_history,
                  self.rr_history, self.temp_history, self.timestamps]:
            h.clear()
        self.tachy_start = None
        self.brady_start = None
        self.hypoxia_start = None
        self.hyper_bp_start = None
        self.hypo_bp_start = None
        self.tachypnea_start = None
        self.fever_start = None
        self.last_analysis = None
