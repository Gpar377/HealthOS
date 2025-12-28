"""Data Integration Agent for wearable data processing and insights."""
from typing import Dict, Any, List
import pandas as pd
from .base_agent import BaseAgent, AgentMessage

class DataIntegrationAgent(BaseAgent):
    """Agent responsible for data processing and anomaly detection."""
    
    def __init__(self, llm=None):
        super().__init__(name="DataIntegrationAgent", role="Data Analysis & Insights", llm=llm)
    
    def think(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze wearable data and detect anomalies."""
        
        context = observation.get("context", {})
        user_data = context.get("user_data", {})
        wearable_data = context.get("wearable_data", None)
        
        # Analyze trends
        trends = self._analyze_trends(user_data, wearable_data)
        
        # Detect anomalies
        anomalies = self._detect_anomalies(user_data)
        
        # Generate insights
        insights = self._generate_insights(trends, anomalies)
        
        # Health score
        health_score = self._calculate_health_score(user_data, trends)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(health_score, anomalies)
        
        decision = {
            "agent": self.name,
            "recommendation_type": "data_insights",
            "trends": trends,
            "anomalies": anomalies,
            "insights": insights,
            "health_score": health_score,
            "reasoning": reasoning,
            "priority": self._calculate_priority(anomalies),
            "time_required": 0
        }
        
        return decision
    
    def _analyze_trends(self, user_data: Dict, wearable_data: pd.DataFrame = None) -> Dict:
        """Analyze trends in health metrics."""
        
        # Simplified trend analysis
        sleep_hours = user_data.get("sleep_hours", 7)
        sleep_history = user_data.get("sleep_history", [7] * 7)
        stress_level = user_data.get("stress_level", 50)
        steps = user_data.get("steps", 5000)
        
        # Calculate averages
        avg_sleep = sum(sleep_history) / len(sleep_history) if sleep_history else 7
        
        # Determine trends
        sleep_trend = "improving" if sleep_hours > avg_sleep else "declining" if sleep_hours < avg_sleep else "stable"
        activity_trend = "high" if steps > 8000 else "moderate" if steps > 5000 else "low"
        
        return {
            "sleep": {
                "current": sleep_hours,
                "average_7d": round(avg_sleep, 1),
                "trend": sleep_trend,
                "change": round(sleep_hours - avg_sleep, 1)
            },
            "activity": {
                "current_steps": steps,
                "trend": activity_trend,
                "target": 10000
            },
            "stress": {
                "current": stress_level,
                "trend": "elevated" if stress_level > 60 else "normal"
            }
        }
    
    def _detect_anomalies(self, user_data: Dict) -> List[Dict]:
        """Detect anomalies in health data."""
        
        anomalies = []
        
        # Sleep anomaly
        sleep_hours = user_data.get("sleep_hours", 7)
        if sleep_hours < 5:
            anomalies.append({
                "type": "sleep_deprivation",
                "severity": "high",
                "metric": "sleep_hours",
                "value": sleep_hours,
                "threshold": 5,
                "description": "Critically low sleep detected"
            })
        elif sleep_hours < 6:
            anomalies.append({
                "type": "low_sleep",
                "severity": "moderate",
                "metric": "sleep_hours",
                "value": sleep_hours,
                "threshold": 6,
                "description": "Below recommended sleep duration"
            })
        
        # Stress anomaly
        stress_level = user_data.get("stress_level", 50)
        if stress_level > 80:
            anomalies.append({
                "type": "high_stress",
                "severity": "high",
                "metric": "stress_level",
                "value": stress_level,
                "threshold": 80,
                "description": "Stress levels critically elevated"
            })
        
        # Activity anomaly
        steps = user_data.get("steps", 5000)
        if steps < 3000:
            anomalies.append({
                "type": "low_activity",
                "severity": "moderate",
                "metric": "steps",
                "value": steps,
                "threshold": 3000,
                "description": "Very low physical activity"
            })
        
        # Overtraining check
        recent_workouts = user_data.get("recent_workouts", 0)
        sleep_debt = user_data.get("sleep_debt", 0)
        if recent_workouts > 6 and sleep_debt > 3:
            anomalies.append({
                "type": "overtraining_risk",
                "severity": "high",
                "metric": "workout_frequency",
                "value": recent_workouts,
                "threshold": 6,
                "description": "High training volume with insufficient recovery"
            })
        
        return anomalies
    
    def _generate_insights(self, trends: Dict, anomalies: List[Dict]) -> List[str]:
        """Generate actionable insights from data."""
        
        insights = []
        
        # Sleep insights
        sleep_trend = trends["sleep"]["trend"]
        if sleep_trend == "declining":
            insights.append(f"Sleep declining by {abs(trends['sleep']['change'])}h - prioritize bedtime routine")
        elif sleep_trend == "improving":
            insights.append(f"Sleep improving by {trends['sleep']['change']}h - maintain current habits")
        
        # Activity insights
        if trends["activity"]["trend"] == "low":
            insights.append("Activity below target - aim for 10,000 steps daily")
        elif trends["activity"]["trend"] == "high":
            insights.append("Great activity levels - keep moving!")
        
        # Anomaly insights
        high_severity_anomalies = [a for a in anomalies if a["severity"] == "high"]
        if high_severity_anomalies:
            insights.append(f"ALERT: {len(high_severity_anomalies)} critical health metric(s) detected")
        
        # Stress insights
        if trends["stress"]["trend"] == "elevated":
            insights.append("Stress elevated - incorporate stress management techniques")
        
        return insights if insights else ["All metrics within normal ranges"]
    
    def _calculate_health_score(self, user_data: Dict, trends: Dict) -> Dict:
        """Calculate overall health score."""
        
        # Components
        sleep_score = min(user_data.get("sleep_hours", 7) / 8 * 100, 100)
        activity_score = min(user_data.get("steps", 5000) / 10000 * 100, 100)
        stress_score = 100 - user_data.get("stress_level", 50)
        recovery_score = 100 - (user_data.get("sleep_debt", 0) * 10)
        
        # Weighted average
        overall_score = (
            sleep_score * 0.3 +
            activity_score * 0.2 +
            stress_score * 0.3 +
            recovery_score * 0.2
        )
        
        overall_score = max(0, min(100, overall_score))
        
        # Grade
        if overall_score >= 80:
            grade = "A"
            status = "Excellent"
        elif overall_score >= 70:
            grade = "B"
            status = "Good"
        elif overall_score >= 60:
            grade = "C"
            status = "Fair"
        else:
            grade = "D"
            status = "Needs Improvement"
        
        return {
            "overall": int(overall_score),
            "grade": grade,
            "status": status,
            "components": {
                "sleep": int(sleep_score),
                "activity": int(activity_score),
                "stress": int(stress_score),
                "recovery": int(recovery_score)
            }
        }
    
    def _generate_reasoning(self, health_score: Dict, anomalies: List[Dict]) -> str:
        """Generate reasoning for data insights."""
        
        score = health_score["overall"]
        status = health_score["status"]
        
        if anomalies:
            return f"Health score: {score}/100 ({status}). {len(anomalies)} anomaly(ies) detected requiring attention."
        else:
            return f"Health score: {score}/100 ({status}). All metrics within healthy ranges."
    
    def _calculate_priority(self, anomalies: List[Dict]) -> int:
        """Calculate priority based on anomalies."""
        
        if any(a["severity"] == "high" for a in anomalies):
            return 9
        elif anomalies:
            return 6
        else:
            return 3
    
    def create_recommendation_message(self, decision: Dict, recipient: str = "ExecutiveAgent") -> AgentMessage:
        """Create data insights message."""
        
        msg_type = "alert" if decision["priority"] >= 9 else "recommendation"
        
        return AgentMessage(
            sender=self.name,
            recipient=recipient,
            msg_type=msg_type,
            content=decision,
            priority=decision["priority"]
        )
