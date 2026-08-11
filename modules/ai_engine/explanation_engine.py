"""
Medisynth Live – Explanation Engine
Core engine for generating XAI (Explainable AI) steps, formatting detection reasons,
and maintaining the detailed reasoning history.
"""

from dataclasses import dataclass
from typing import List, Optional

@dataclass
class ThinkingStep:
    """A single reasoning step for the AI thinking panel."""
    timestamp: float
    message: str
    icon: str = "🔍"
    severity: str = "info"  # info, warning, critical


@dataclass
class Detection:
    """A detected condition with explainable evidence."""
    condition: str
    severity: str  # normal, warning, critical
    confidence: float
    risk_category: str
    evidence: List[str]
    reasoning: str  # The new XAI generated reason
    recommendation: str
    duration_s: float = 0


@dataclass
class AIAnalysisResult:
    """Complete AI analysis output."""
    thinking_steps: List[ThinkingStep]
    detections: List[Detection]
    overall_status: str  # stable, monitoring, critical
    summary: str
    timestamp: float = 0
    anomaly_score: float = 0.0  # 0-1 composite anomaly


class ExplanationEngine:
    def __init__(self):
        self.steps: List[ThinkingStep] = []

    def clear(self):
        self.steps = []

    def add_step(self, timestamp: float, message: str, icon: str = "🔍", severity: str = "info"):
        self.steps.append(ThinkingStep(timestamp, message, icon, severity))
        
    def generate_final_summary(self, detections: List[Detection], hr: float, spo2: float) -> str:
        if not detections:
            return f"All vitals normal — HR {hr:.0f} bpm, SpO₂ {spo2:.1f}%"
        critical = [d for d in detections if d.severity == "critical"]
        if critical:
            conditions = ", ".join(d.condition for d in critical)
            return f"⚠️ CRITICAL: {conditions} — immediate attention required"
        conditions = ", ".join(d.condition for d in detections)
        return f"⚠️ Monitoring: {conditions.lower()} detected"
