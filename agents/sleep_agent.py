"""Sleep Agent for recovery management and sleep optimization."""
from typing import Dict, Any
from .base_agent import BaseAgent, AgentMessage
from tools.sleep_tools import (
    analyze_sleep_quality, 
    calculate_sleep_debt,
    should_force_rest_day,
    recommend_bedtime
)
import google.generativeai as genai

class SleepAgent(BaseAgent):
    """Agent responsible for sleep optimization and recovery management."""
    
    def __init__(self, llm=None):
        super().__init__(name="SleepAgent", role="Sleep & Recovery Management", llm=llm)
        
        # Register tools
        self.register_tool("analyze_sleep", analyze_sleep_quality,
                          "Analyze sleep quality from metrics")
        self.register_tool("calculate_debt", calculate_sleep_debt,
                          "Calculate accumulated sleep debt")
        self.register_tool("check_rest_needed", should_force_rest_day,
                          "Determine if rest day should be forced")
        self.register_tool("recommend_bedtime", recommend_bedtime,
                          "Calculate optimal bedtime")
    
    def think(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze sleep data and generate recovery recommendations."""
        
        context = observation.get("context", {})
        user_data = context.get("user_data", {})
        
        # Analyze last night's sleep
        sleep_analysis = self.use_tool(
            "analyze_sleep",
            sleep_hours=user_data.get("sleep_hours", 7),
            deep_sleep_pct=user_data.get("deep_sleep_pct", 0.20),
            interruptions=user_data.get("sleep_interruptions", 2)
        )
        
        # Calculate sleep debt
        sleep_history = user_data.get("sleep_history", [7, 6.5, 7, 6, 5.5, 7, 6.5])
        sleep_debt = self.use_tool("calculate_debt", sleep_history=sleep_history, days=7)
        
        # Check if rest day should be forced
        rest_check = self.use_tool(
            "check_rest_needed",
            sleep_debt=sleep_debt,
            recent_workouts=user_data.get("recent_workouts", 3),
            stress_level=user_data.get("stress_level", 50)
        )
        
        # Bedtime recommendation
        bedtime_rec = self.use_tool(
            "recommend_bedtime",
            wake_time=user_data.get("wake_time", "07:00"),
            sleep_debt=sleep_debt
        )
        
        # Generate reasoning
        reasoning = self._generate_reasoning(sleep_analysis, sleep_debt, rest_check)
        
        decision = {
            "agent": self.name,
            "recommendation_type": "recovery",
            "sleep_quality": sleep_analysis,
            "sleep_debt": sleep_debt,
            "force_rest": rest_check["force_rest"],
            "rest_reasoning": rest_check["reasons"],
            "bedtime_recommendation": bedtime_rec,
            "reasoning": reasoning,
            "priority": self._calculate_priority(sleep_debt, rest_check["force_rest"]),
            "override_other_agents": rest_check["force_rest"]
        }
        
        return decision
    
    def _generate_reasoning(self, sleep_analysis: Dict, sleep_debt: float, 
                           rest_check: Dict) -> str:
        """Generate human-readable reasoning for the recommendation."""
        
        if self.llm:
            prompt = f"""As a sleep and recovery specialist, explain this recommendation:

Sleep Analysis:
- Quality Score: {sleep_analysis['score']}/100
- Duration: {sleep_analysis['duration_hours']}h
- Sleep Debt: {sleep_debt}h over past week

Rest Day Needed: {rest_check['force_rest']}
Reasons: {', '.join(rest_check['reasons']) if rest_check['reasons'] else 'None'}

Provide a brief, caring explanation (2-3 sentences) about the user's recovery status."""
            
            try:
                response = self.llm.generate_content(prompt)
                return response.text.strip()
            except:
                pass
        
        # Fallback reasoning
        if rest_check["force_rest"]:
            return f"CRITICAL: {sleep_debt}h sleep debt detected. Your body needs recovery more than training right now. Rest is productive."
        elif sleep_debt > 2:
            return f"You have {sleep_debt}h sleep debt. Consider lighter activity today and prioritize sleep tonight."
        else:
            return f"Sleep quality is {sleep_analysis['quality']} ({sleep_analysis['score']}/100). Recovery is on track."
    
    def _calculate_priority(self, sleep_debt: float, force_rest: bool) -> int:
        """Calculate priority score (1-10) for this recommendation."""
        
        if force_rest:
            return 10  # Highest priority - override everything
        
        if sleep_debt > 4:
            return 9
        elif sleep_debt > 2:
            return 7
        else:
            return 5
    
    def create_recommendation_message(self, decision: Dict, recipient: str = "ExecutiveAgent") -> AgentMessage:
        """Create a message with the recovery recommendation."""
        
        msg_type = "alert" if decision["force_rest"] else "recommendation"
        
        return AgentMessage(
            sender=self.name,
            recipient=recipient,
            msg_type=msg_type,
            content=decision,
            priority=decision["priority"]
        )
