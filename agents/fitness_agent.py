"""Fitness Agent for workout planning and progression - PRODUCTION VERSION."""
from typing import Dict, Any
from .base_agent import BaseAgent, AgentMessage
from tools.workout_tools import generate_workout_plan, calculate_recovery_score
import google.generativeai as genai
import logging

logger = logging.getLogger("HealthOS.FitnessAgent")

class FitnessAgent(BaseAgent):
    """Agent responsible for fitness planning and workout recommendations."""
    
    def __init__(self, llm=None):
        super().__init__(name="FitnessAgent", role="Workout Planning & Progression", llm=llm)
        
        self.register_tool("generate_workout", generate_workout_plan, 
                          "Generate personalized workout plan")
        self.register_tool("calculate_recovery", calculate_recovery_score,
                          "Calculate recovery score from metrics")
        
        logger.info(f"{self.name} initialized with LLM: {llm is not None}")
    
    def think(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze user state and generate workout recommendation."""
        
        context = observation.get("context", {})
        user_data = context.get("user_data", {})
        
        logger.info(f"{self.name}: Analyzing user data for workout recommendation")
        
        # Extract relevant metrics
        sleep_hours = user_data.get("sleep_hours", 7)
        stress_level = user_data.get("stress_level", 50)
        last_workout_days_ago = user_data.get("last_workout_days_ago", 1)
        
        # Calculate recovery score
        try:
            recovery_score = self.use_tool(
                "calculate_recovery",
                sleep_hours=sleep_hours,
                workout_intensity=user_data.get("last_workout_intensity", 5),
                stress_level=stress_level
            )
            logger.debug(f"Recovery score calculated: {recovery_score}/100")
        except Exception as e:
            logger.error(f"Failed to calculate recovery score: {e}")
            recovery_score = 50  # Default fallback
        
        # Generate workout plan
        try:
            workout_plan = self.use_tool(
                "generate_workout",
                goal=user_data.get("goal", "general_fitness"),
                time_available=user_data.get("time_available", 45),
                recovery_score=recovery_score,
                equipment=user_data.get("equipment", [])
            )
            logger.debug(f"Workout plan generated: {workout_plan['intensity']} intensity")
        except Exception as e:
            logger.error(f"Failed to generate workout plan: {e}")
            workout_plan = {"intensity": "light", "duration_minutes": 20, "exercises": []}
        
        # Generate structured reasoning
        reasoning = self._generate_structured_reasoning(user_data, recovery_score, workout_plan)
        
        decision = {
            "agent": self.name,
            "recommendation_type": "workout",
            "recovery_score": recovery_score,
            "workout_plan": workout_plan,
            "reasoning": reasoning["summary"],
            "reasoning_detailed": reasoning,
            "priority": self._calculate_priority(recovery_score, last_workout_days_ago),
            "time_required": workout_plan["duration_minutes"]
        }
        
        logger.info(f"{self.name}: Recommendation generated with priority {decision['priority']}/10")
        
        return decision
    
    def _generate_structured_reasoning(self, user_data: Dict, recovery_score: int, 
                                      workout_plan: Dict) -> Dict:
        """Generate structured, detailed reasoning."""
        
        # Collect factors
        factors = []
        if user_data.get('sleep_hours', 7) < 6:
            factors.append(f"insufficient sleep ({user_data.get('sleep_hours')}h)")
        if user_data.get('stress_level', 50) > 70:
            factors.append(f"elevated stress ({user_data.get('stress_level')}/100)")
        if recovery_score < 50:
            factors.append(f"low recovery score ({recovery_score}/100)")
        
        # Options considered
        options = [
            {"option": "High intensity", "viable": recovery_score > 75},
            {"option": "Moderate intensity", "viable": 50 <= recovery_score <= 75},
            {"option": "Light activity", "viable": recovery_score < 50}
        ]
        
        # Use LLM for sophisticated reasoning if available
        if self.llm:
            prompt = f"""As an expert fitness coach, provide detailed workout reasoning:

User Status:
- Sleep: {user_data.get('sleep_hours', 7)}h
- Stress: {user_data.get('stress_level', 50)}/100
- Recovery Score: {recovery_score}/100
- Recent workouts: {user_data.get('recent_workouts', 0)}/week
- Goal: {user_data.get('goal', 'general_fitness')}

Recommended Workout:
- Intensity: {workout_plan['intensity']}
- Duration: {workout_plan['duration_minutes']} minutes
- Exercises: {len(workout_plan['exercises'])}

Provide analysis in this format:
1. Current training state assessment
2. Why this intensity is appropriate
3. How this fits progression
4. Precautions to take

Be specific and actionable (3-4 sentences)."""
            
            try:
                response = self.llm.generate_content(prompt)
                llm_reasoning = response.text.strip()
                logger.info(f"{self.name}: LLM reasoning generated successfully")
            except Exception as e:
                logger.warning(f"{self.name}: LLM reasoning failed: {e}. Using rule-based fallback.")
                llm_reasoning = self._fallback_reasoning(recovery_score, factors, workout_plan)
        else:
            logger.info(f"{self.name}: No LLM available, using rule-based reasoning")
            llm_reasoning = self._fallback_reasoning(recovery_score, factors, workout_plan)
        
        return {
            "observation": f"Sleep: {user_data.get('sleep_hours')}h, Stress: {user_data.get('stress_level')}/100, Recovery: {recovery_score}/100",
            "factors_considered": factors if factors else ["All metrics within normal range"],
            "options_evaluated": options,
            "selected_option": workout_plan['intensity'],
            "rationale": llm_reasoning,
            "summary": llm_reasoning.split('.')[0] + '.' if '.' in llm_reasoning else llm_reasoning[:100]
        }
    
    def _fallback_reasoning(self, recovery_score: int, factors: list, workout_plan: Dict) -> str:
        """Sophisticated rule-based reasoning when LLM unavailable."""
        
        if recovery_score < 50:
            base = f"Your recovery score is {recovery_score}/100, indicating your body needs lighter activity."
            if factors:
                base += f" Contributing factors: {', '.join(factors)}."
            base += f" Recommending {workout_plan['intensity']} intensity to maintain consistency while prioritizing recovery. This prevents overtraining and supports long-term progress."
        elif recovery_score < 75:
            base = f"Good recovery at {recovery_score}/100. Your body is ready for moderate training."
            if factors:
                base += f" Monitoring: {', '.join(factors)}."
            base += f" {workout_plan['intensity'].capitalize()} intensity will build fitness without overtaxing your system. Focus on quality movement and proper form."
        else:
            base = f"Excellent recovery at {recovery_score}/100! You're primed for challenging work."
            base += f" {workout_plan['intensity'].capitalize()} intensity workout will maximize training adaptations. Push hard but listen to your body for any warning signs."
        
        return base
    
    def _calculate_priority(self, recovery_score: int, days_since_workout: int) -> int:
        """Calculate priority score (1-10) for this recommendation."""
        
        priority = min(days_since_workout * 2, 8)
        
        if recovery_score < 50:
            priority = max(priority - 3, 1)
        elif recovery_score > 80:
            priority = min(priority + 2, 10)
        
        return priority
    
    def create_recommendation_message(self, decision: Dict, recipient: str = "ExecutiveAgent") -> AgentMessage:
        """Create a message with the workout recommendation."""
        
        return AgentMessage(
            sender=self.name,
            recipient=recipient,
            msg_type="recommendation",
            content=decision,
            priority=decision["priority"]
        )
