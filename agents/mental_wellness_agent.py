"""Mental Wellness Agent for stress management and cognitive health."""
from typing import Dict, Any, List
from .base_agent import BaseAgent, AgentMessage
import google.generativeai as genai

class MentalWellnessAgent(BaseAgent):
    """Agent responsible for mental health and stress management."""
    
    def __init__(self, llm=None):
        super().__init__(name="MentalWellnessAgent", role="Mental Health & Stress Management", llm=llm)
        
        # Intervention library
        self.interventions = {
            "breathing": [
                {"name": "Box Breathing", "duration": 5, "description": "4-4-4-4 pattern"},
                {"name": "4-7-8 Breathing", "duration": 10, "description": "Calming technique"}
            ],
            "meditation": [
                {"name": "Body Scan", "duration": 15, "description": "Progressive relaxation"},
                {"name": "Mindfulness", "duration": 10, "description": "Present moment awareness"}
            ],
            "journaling": [
                {"prompt": "What are 3 things you're grateful for today?"},
                {"prompt": "What's one challenge you overcame this week?"},
                {"prompt": "How are you feeling right now, and why?"}
            ]
        }
    
    def think(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze mental wellness and recommend interventions."""
        
        context = observation.get("context", {})
        user_data = context.get("user_data", {})
        
        # Analyze stress level
        stress_analysis = self._analyze_stress(user_data)
        
        # Detect patterns
        patterns = self._detect_stress_patterns(user_data)
        
        # Recommend intervention
        intervention = self._recommend_intervention(stress_analysis, user_data)
        
        # Check for burnout risk
        burnout_risk = self._assess_burnout_risk(user_data)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(stress_analysis, burnout_risk)
        
        decision = {
            "agent": self.name,
            "recommendation_type": "mental_wellness",
            "stress_analysis": stress_analysis,
            "patterns": patterns,
            "intervention": intervention,
            "burnout_risk": burnout_risk,
            "reasoning": reasoning,
            "priority": self._calculate_priority(stress_analysis, burnout_risk),
            "time_required": intervention.get("duration", 10),
            "override_other_agents": burnout_risk["level"] == "high"
        }
        
        return decision
    
    def _analyze_stress(self, user_data: Dict) -> Dict:
        """Analyze current stress level."""
        
        stress_level = user_data.get("stress_level", 50)
        sleep_hours = user_data.get("sleep_hours", 7)
        recent_workouts = user_data.get("recent_workouts", 3)
        
        # Calculate stress score
        stress_score = stress_level
        
        # Adjust for sleep
        if sleep_hours < 6:
            stress_score += 15
        elif sleep_hours < 7:
            stress_score += 5
        
        # Adjust for overtraining
        if recent_workouts > 5:
            stress_score += 10
        
        stress_score = min(100, stress_score)
        
        # Categorize
        if stress_score >= 75:
            category = "high"
            impact = "Significant impact on health and performance"
        elif stress_score >= 50:
            category = "moderate"
            impact = "Manageable but needs attention"
        else:
            category = "low"
            impact = "Healthy stress levels"
        
        return {
            "score": int(stress_score),
            "category": category,
            "impact": impact,
            "factors": self._identify_stress_factors(user_data)
        }
    
    def _identify_stress_factors(self, user_data: Dict) -> List[str]:
        """Identify contributing stress factors."""
        
        factors = []
        
        if user_data.get("sleep_hours", 7) < 6:
            factors.append("Sleep deprivation")
        
        if user_data.get("stress_level", 50) > 70:
            factors.append("High baseline stress")
        
        if user_data.get("recent_workouts", 3) > 5:
            factors.append("Potential overtraining")
        
        sleep_debt = user_data.get("sleep_debt", 0)
        if sleep_debt > 3:
            factors.append(f"Sleep debt: {sleep_debt}h")
        
        return factors if factors else ["No major stressors detected"]
    
    def _detect_stress_patterns(self, user_data: Dict) -> Dict:
        """Detect stress patterns over time."""
        
        # Simplified pattern detection
        stress_level = user_data.get("stress_level", 50)
        
        if stress_level > 70:
            pattern = "chronic_high"
            recommendation = "Consider lifestyle changes"
        elif stress_level > 50:
            pattern = "elevated"
            recommendation = "Regular stress management needed"
        else:
            pattern = "normal"
            recommendation = "Maintain current practices"
        
        return {
            "pattern": pattern,
            "recommendation": recommendation,
            "trend": "stable"  # Would track over time
        }
    
    def _recommend_intervention(self, stress_analysis: Dict, user_data: Dict) -> Dict:
        """Recommend stress management intervention."""
        
        stress_score = stress_analysis["score"]
        time_available = user_data.get("time_available", 45)
        
        if stress_score >= 75:
            # High stress - breathing + meditation
            return {
                "type": "breathing",
                "activity": self.interventions["breathing"][1],
                "duration": 10,
                "urgency": "high",
                "description": "Immediate stress relief needed"
            }
        elif stress_score >= 50:
            # Moderate stress - meditation
            if time_available >= 15:
                return {
                    "type": "meditation",
                    "activity": self.interventions["meditation"][0],
                    "duration": 15,
                    "urgency": "moderate",
                    "description": "Proactive stress management"
                }
            else:
                return {
                    "type": "breathing",
                    "activity": self.interventions["breathing"][0],
                    "duration": 5,
                    "urgency": "moderate",
                    "description": "Quick stress relief"
                }
        else:
            # Low stress - journaling for maintenance
            return {
                "type": "journaling",
                "activity": self.interventions["journaling"][0],
                "duration": 10,
                "urgency": "low",
                "description": "Maintain mental wellness"
            }
    
    def _assess_burnout_risk(self, user_data: Dict) -> Dict:
        """Assess risk of burnout."""
        
        stress_level = user_data.get("stress_level", 50)
        sleep_debt = user_data.get("sleep_debt", 0)
        recent_workouts = user_data.get("recent_workouts", 3)
        
        # Calculate burnout score
        burnout_score = 0
        
        if stress_level > 75:
            burnout_score += 3
        elif stress_level > 60:
            burnout_score += 2
        
        if sleep_debt > 5:
            burnout_score += 3
        elif sleep_debt > 3:
            burnout_score += 2
        
        if recent_workouts > 6:
            burnout_score += 2
        elif recent_workouts > 5:
            burnout_score += 1
        
        # Categorize risk
        if burnout_score >= 6:
            level = "high"
            action = "Immediate rest and recovery needed"
        elif burnout_score >= 3:
            level = "moderate"
            action = "Reduce intensity, increase recovery"
        else:
            level = "low"
            action = "Continue current approach"
        
        return {
            "score": burnout_score,
            "level": level,
            "action": action
        }
    
    def _generate_reasoning(self, stress_analysis: Dict, burnout_risk: Dict) -> str:
        """Generate reasoning for mental wellness recommendations."""
        
        if self.llm:
            prompt = f"""As a mental wellness coach, explain this assessment:

Stress Level: {stress_analysis['category']} ({stress_analysis['score']}/100)
Factors: {', '.join(stress_analysis['factors'])}
Burnout Risk: {burnout_risk['level']}

Provide caring, brief explanation (2-3 sentences) about mental health status."""
            
            try:
                response = self.llm.generate_content(prompt)
                return response.text.strip()
            except:
                pass
        
        # Fallback
        if stress_analysis["category"] == "high":
            return f"Stress is elevated at {stress_analysis['score']}/100. {stress_analysis['impact']}. Prioritize stress management today."
        elif stress_analysis["category"] == "moderate":
            return f"Stress at {stress_analysis['score']}/100 is manageable but needs attention. Regular stress relief will prevent escalation."
        else:
            return f"Stress levels are healthy at {stress_analysis['score']}/100. Maintain current wellness practices."
    
    def _calculate_priority(self, stress_analysis: Dict, burnout_risk: Dict) -> int:
        """Calculate priority for mental wellness recommendations."""
        
        if burnout_risk["level"] == "high":
            return 10  # Override everything
        elif stress_analysis["category"] == "high":
            return 8
        elif stress_analysis["category"] == "moderate":
            return 6
        else:
            return 4
    
    def create_recommendation_message(self, decision: Dict, recipient: str = "ExecutiveAgent") -> AgentMessage:
        """Create mental wellness recommendation message."""
        
        msg_type = "alert" if decision.get("override_other_agents", False) else "recommendation"
        
        return AgentMessage(
            sender=self.name,
            recipient=recipient,
            msg_type=msg_type,
            content=decision,
            priority=decision["priority"]
        )
