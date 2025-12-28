"""Habit & Accountability Agent for behavior change and consistency."""
from typing import Dict, Any, List
from datetime import datetime, timedelta
from .base_agent import BaseAgent, AgentMessage
import google.generativeai as genai

class HabitAgent(BaseAgent):
    """Agent responsible for habit formation and accountability."""
    
    def __init__(self, llm=None):
        super().__init__(name="HabitAgent", role="Habit Formation & Accountability", llm=llm)
        
        # Habit tracking
        self.streaks = {
            "workout": 0,
            "sleep": 0,
            "nutrition": 0,
            "wellness": 0
        }
        
        # Motivational messages
        self.messages = {
            "encouragement": [
                "You're building momentum!",
                "Consistency is key - keep going!",
                "Every day counts toward your goal"
            ],
            "compassion": [
                "It's okay to have off days",
                "Rest is part of progress",
                "Tomorrow is a fresh start"
            ],
            "celebration": [
                "Amazing streak! You're crushing it!",
                "This is what dedication looks like!",
                "You've earned this progress!"
            ]
        }
    
    def think(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze habits and provide accountability."""
        
        context = observation.get("context", {})
        user_data = context.get("user_data", {})
        
        # Update streaks
        streaks = self._calculate_streaks(user_data)
        
        # Analyze compliance patterns
        compliance = self._analyze_compliance(user_data)
        
        # Generate motivation
        motivation = self._generate_motivation(streaks, compliance)
        
        # Behavioral insights
        insights = self._behavioral_insights(user_data, compliance)
        
        # Intervention if needed
        intervention = self._check_intervention_needed(compliance, streaks)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(streaks, compliance)
        
        decision = {
            "agent": self.name,
            "recommendation_type": "habit_accountability",
            "streaks": streaks,
            "compliance": compliance,
            "motivation": motivation,
            "insights": insights,
            "intervention": intervention,
            "reasoning": reasoning,
            "priority": self._calculate_priority(compliance),
            "time_required": 0  # No time needed, just awareness
        }
        
        return decision
    
    def _calculate_streaks(self, user_data: Dict) -> Dict:
        """Calculate current streaks across domains."""
        
        # Simplified - would track over time
        recent_workouts = user_data.get("recent_workouts", 0)
        sleep_quality = user_data.get("sleep_hours", 7)
        
        workout_streak = min(recent_workouts, 7)
        sleep_streak = 7 if sleep_quality >= 7 else 3
        
        return {
            "workout": {
                "current": workout_streak,
                "best": max(workout_streak, 10),
                "status": "active" if workout_streak > 0 else "broken"
            },
            "sleep": {
                "current": sleep_streak,
                "best": max(sleep_streak, 14),
                "status": "active" if sleep_quality >= 6.5 else "at_risk"
            },
            "overall_health": {
                "current": min(workout_streak, sleep_streak),
                "status": "strong" if workout_streak >= 3 and sleep_streak >= 5 else "needs_attention"
            }
        }
    
    def _analyze_compliance(self, user_data: Dict) -> Dict:
        """Analyze compliance with recommendations."""
        
        recent_workouts = user_data.get("recent_workouts", 0)
        sleep_hours = user_data.get("sleep_hours", 7)
        stress_level = user_data.get("stress_level", 50)
        
        # Calculate compliance rate
        workout_compliance = min(recent_workouts / 4 * 100, 100)  # Target 4/week
        sleep_compliance = 100 if sleep_hours >= 7 else (sleep_hours / 7 * 100)
        
        overall_compliance = (workout_compliance + sleep_compliance) / 2
        
        # Identify patterns
        if recent_workouts == 0:
            pattern = "skipping_workouts"
            concern = "high"
        elif sleep_hours < 6:
            pattern = "sleep_deprivation"
            concern = "high"
        elif overall_compliance < 60:
            pattern = "low_consistency"
            concern = "moderate"
        else:
            pattern = "good_consistency"
            concern = "low"
        
        return {
            "overall_rate": int(overall_compliance),
            "workout_rate": int(workout_compliance),
            "sleep_rate": int(sleep_compliance),
            "pattern": pattern,
            "concern_level": concern
        }
    
    def _generate_motivation(self, streaks: Dict, compliance: Dict) -> Dict:
        """Generate appropriate motivational message."""
        
        overall_streak = streaks["overall_health"]["current"]
        compliance_rate = compliance["overall_rate"]
        
        if overall_streak >= 7:
            message_type = "celebration"
            message = self.messages["celebration"][0]
        elif compliance_rate >= 70:
            message_type = "encouragement"
            message = self.messages["encouragement"][0]
        else:
            message_type = "compassion"
            message = self.messages["compassion"][0]
        
        return {
            "type": message_type,
            "message": message,
            "timing": "morning" if compliance_rate < 70 else "evening"
        }
    
    def _behavioral_insights(self, user_data: Dict, compliance: Dict) -> List[str]:
        """Generate behavioral insights."""
        
        insights = []
        
        recent_workouts = user_data.get("recent_workouts", 0)
        if recent_workouts > 5:
            insights.append("High workout frequency - ensure adequate recovery")
        elif recent_workouts < 2:
            insights.append("Low workout frequency - consider scheduling workouts")
        
        if compliance["pattern"] == "skipping_workouts":
            insights.append("Workout consistency needs attention")
        
        if compliance["pattern"] == "sleep_deprivation":
            insights.append("Sleep is impacting overall health - prioritize bedtime")
        
        if compliance["overall_rate"] >= 80:
            insights.append("Excellent consistency! You're building strong habits")
        
        return insights if insights else ["Maintain current habits"]
    
    def _check_intervention_needed(self, compliance: Dict, streaks: Dict) -> Dict:
        """Check if behavioral intervention is needed."""
        
        if compliance["concern_level"] == "high":
            return {
                "needed": True,
                "type": "motivational",
                "action": "Schedule check-in to identify barriers",
                "urgency": "high"
            }
        elif streaks["overall_health"]["status"] == "needs_attention":
            return {
                "needed": True,
                "type": "supportive",
                "action": "Adjust goals to be more achievable",
                "urgency": "moderate"
            }
        else:
            return {
                "needed": False,
                "type": "none",
                "action": "Continue current approach",
                "urgency": "low"
            }
    
    def _generate_reasoning(self, streaks: Dict, compliance: Dict) -> str:
        """Generate reasoning for habit recommendations."""
        
        if self.llm:
            prompt = f"""As a habit coach, provide feedback on this progress:

Workout Streak: {streaks['workout']['current']} days
Sleep Streak: {streaks['sleep']['current']} days
Overall Compliance: {compliance['overall_rate']}%
Pattern: {compliance['pattern']}

Provide brief, motivating feedback (2-3 sentences)."""
            
            try:
                response = self.llm.generate_content(prompt)
                return response.text.strip()
            except:
                pass
        
        # Fallback
        if compliance["overall_rate"] >= 80:
            return f"Outstanding {compliance['overall_rate']}% compliance! Your consistency is building lasting habits. Keep this momentum going."
        elif compliance["overall_rate"] >= 60:
            return f"Good progress at {compliance['overall_rate']}% compliance. Small improvements each day lead to big results."
        else:
            return f"Compliance at {compliance['overall_rate']}% needs attention. Let's identify barriers and adjust your approach."
    
    def _calculate_priority(self, compliance: Dict) -> int:
        """Calculate priority for habit recommendations."""
        
        if compliance["concern_level"] == "high":
            return 7
        elif compliance["concern_level"] == "moderate":
            return 5
        else:
            return 3
    
    def create_recommendation_message(self, decision: Dict, recipient: str = "ExecutiveAgent") -> AgentMessage:
        """Create habit accountability message."""
        
        return AgentMessage(
            sender=self.name,
            recipient=recipient,
            msg_type="recommendation",
            content=decision,
            priority=decision["priority"]
        )
