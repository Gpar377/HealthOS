"""Main orchestrator for HealthOS multi-agent system - COMPLETE VERSION."""
import os
import json
import pandas as pd
from datetime import datetime
from typing import Dict, Any, List
from dotenv import load_dotenv
import google.generativeai as genai
import logging

from agents.base_agent import MessageBus
from agents.executive_agent import ExecutiveAgent
from agents.fitness_agent import FitnessAgent
from agents.sleep_agent import SleepAgent
from agents.nutrition_agent import NutritionAgent
from agents.mental_wellness_agent import MentalWellnessAgent
from agents.habit_agent import HabitAgent
from agents.data_integration_agent import DataIntegrationAgent

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("HealthOS")

class HealthOS:
    """Complete multi-agent orchestrator for holistic health management."""
    
    def __init__(self):
        # Initialize Gemini
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.llm = genai.GenerativeModel('gemini-1.5-flash')
        else:
            print("WARNING: No GOOGLE_API_KEY found. Running with limited reasoning.")
            self.llm = None
        
        # Initialize message bus
        self.message_bus = MessageBus()
        
        # Initialize ALL 7 agents
        self.executive = ExecutiveAgent(llm=self.llm)
        self.fitness = FitnessAgent(llm=self.llm)
        self.sleep = SleepAgent(llm=self.llm)
        self.nutrition = NutritionAgent(llm=self.llm)
        self.mental_wellness = MentalWellnessAgent(llm=self.llm)
        self.habit = HabitAgent(llm=self.llm)
        self.data_integration = DataIntegrationAgent(llm=self.llm)
        
        self.agents = {
            "executive": self.executive,
            "fitness": self.fitness,
            "sleep": self.sleep,
            "nutrition": self.nutrition,
            "mental_wellness": self.mental_wellness,
            "habit": self.habit,
            "data_integration": self.data_integration
        }
        
        # Load user data
        self.user_profile = self._load_user_profile()
        self.wearable_data = self._load_wearable_data()
        
        # Decision history
        self.decision_history = []
    
    def _load_user_profile(self) -> Dict:
        """Load user profile from file."""
        try:
            with open("data/user_profile.json", "r") as f:
                profile = json.load(f)
                # Add weight if not present
                if "weight" not in profile:
                    profile["weight"] = 70
                return profile
        except FileNotFoundError:
            return {
                "goals": ["general_fitness"],
                "weight": 70,
                "constraints": {"time_availability": 45},
                "preferences": {"workout_time": "morning"},
                "schedule": {"wake_time": "07:00"}
            }
    
    def _load_wearable_data(self) -> pd.DataFrame:
        """Load wearable data from CSV."""
        try:
            return pd.read_csv("data/wearable_data.csv")
        except FileNotFoundError:
            return pd.DataFrame()
    
    def get_current_user_context(self, day_offset: int = 0) -> Dict[str, Any]:
        """Get comprehensive user context from latest data."""
        
        if self.wearable_data.empty:
            # Default context
            return {
                "sleep_hours": 7.0,
                "stress_level": 50,
                "time_available": 45,
                "last_workout_days_ago": 1,
                "last_workout_intensity": 5,
                "weight": 70
            }
        
        # Get data for specific day
        day_data = self.wearable_data.iloc[-(1 + day_offset)]
        
        # Get sleep history (last 7 days)
        sleep_history = self.wearable_data["sleep_hours"].tail(7).tolist()
        
        # Count recent workouts
        recent_workouts = self.wearable_data["workout_done"].tail(7).sum()
        
        # Calculate sleep debt
        from tools.sleep_tools import calculate_sleep_debt
        sleep_debt = calculate_sleep_debt(sleep_history)
        
        context = {
            "date": day_data["date"],
            "sleep_hours": day_data["sleep_hours"],
            "deep_sleep_pct": day_data["deep_sleep_pct"],
            "sleep_interruptions": day_data["sleep_interruptions"],
            "sleep_history": sleep_history,
            "sleep_debt": sleep_debt,
            "stress_level": day_data["stress_level"],
            "steps": day_data["steps"],
            "recent_workouts": int(recent_workouts),
            "last_workout_intensity": day_data["workout_intensity"],
            "last_workout_days_ago": 1,
            "time_available": self.user_profile["constraints"]["time_availability"],
            "goal": self.user_profile["goals"][0] if self.user_profile["goals"] else "general_fitness",
            "equipment": self.user_profile["constraints"]["equipment"],
            "wake_time": self.user_profile["schedule"]["wake_time"],
            "weight": self.user_profile.get("weight", 70)
        }
        
        return context
    
    def run_daily_planning(self, day_offset: int = 0, verbose: bool = True) -> Dict[str, Any]:
        """Run complete daily planning cycle with ALL agents."""
        
        # Get current context
        user_context = self.get_current_user_context(day_offset)
        
        if verbose:
            print(f"\n{'='*70}")
            print(f"HEALTHOS DAILY PLANNING - {user_context.get('date', 'Today')}")
            print(f"{'='*70}\n")
        
        # Step 1: ALL agents observe and think
        if verbose:
            print("Gathering recommendations from ALL 7 agents...\n")
        
        recommendations = []
        
        # Run each agent with error handling
        agents_to_run = [
            ("data_integration", self.data_integration, {"context": {"user_data": user_context, "wearable_data": self.wearable_data}}),
            ("sleep", self.sleep, {"context": {"user_data": user_context}}),
            ("mental_wellness", self.mental_wellness, {"context": {"user_data": user_context}}),
            ("fitness", self.fitness, {"context": {"user_data": user_context}}),
            ("nutrition", self.nutrition, {"context": {"user_data": user_context}}),
            ("habit", self.habit, {"context": {"user_data": user_context}})
        ]
        
        for idx, (agent_name, agent, context) in enumerate(agents_to_run, 1):
            try:
                obs = agent.observe(context)
                decision = agent.think(obs)
                recommendations.append(decision)
                
                if verbose:
                    self._print_agent_summary(idx, agent, decision)
                    
            except Exception as e:
                logger.error(f"Agent {agent_name} failed: {e}")
                if verbose:
                    print(f"[{idx}] {agent.name}: ERROR - {str(e)[:50]}\n")
                # Continue with other agents
        
        # Step 2: Executive orchestrates
        if verbose:
            print(f"{'='*70}")
            print("EXECUTIVE AGENT ORCHESTRATING...")
            print(f"{'='*70}\n")
        
        try:
            final_decision = self.executive.orchestrate(recommendations, user_context)
        except Exception as e:
            logger.error(f"Executive orchestration failed: {e}")
            # Fallback: return first recommendation
            final_decision = {
                "decision_type": "error_fallback",
                "conflicts_detected": 0,
                "final_recommendation": recommendations[0] if recommendations else {},
                "executive_summary": f"Error in orchestration: {str(e)[:100]}"
            }
        
        # Step 3: Display final decision
        if verbose:
            self._display_final_decision(final_decision)
        
        # Save decision
        decision_record = {
            "timestamp": datetime.now().isoformat(),
            "date": user_context.get("date", "today"),
            "user_context": user_context,
            "recommendations": recommendations,
            "final_decision": final_decision
        }
        self.decision_history.append(decision_record)
        
        return decision_record
    
    def _print_agent_summary(self, idx: int, agent, decision: Dict):
        """Print agent recommendation summary."""  
        agent_name = agent.name
        
        print(f"[{idx}] {agent_name}:")
        
        if agent_name == "DataIntegrationAgent":
            print(f"    Health Score: {decision['health_score']['overall']}/100 ({decision['health_score']['status']})")
            print(f"    Anomalies: {len(decision['anomalies'])}")
        elif agent_name == "SleepAgent":
            print(f"    Sleep Quality: {decision['sleep_quality']['quality'].upper()} ({decision['sleep_quality']['score']}/100)")
            print(f"    Sleep Debt: {decision['sleep_debt']}h")
            print(f"    Force Rest: {'YES' if decision['force_rest'] else 'NO'}")
        elif agent_name == "MentalWellnessAgent":
            print(f"    Stress Level: {decision['stress_analysis']['category'].upper()} ({decision['stress_analysis']['score']}/100)")
            print(f"    Burnout Risk: {decision['burnout_risk']['level'].upper()}")
            print(f"    Intervention: {decision['intervention']['type']}")
        elif agent_name == "FitnessAgent":
            print(f"    Workout: {decision['workout_plan']['intensity'].upper()} intensity")
            print(f"    Duration: {decision['time_required']} minutes")
            print(f"    Recovery Score: {decision['recovery_score']}/100")
        elif agent_name == "NutritionAgent":
            print(f"    Daily Calories: {decision['daily_macros']['calories']}")
            print(f"    Protein: {decision['daily_macros']['protein']}g")
            print(f"    Hydration: {decision['hydration']['daily_target_liters']}L")
        elif agent_name == "HabitAgent":
            print(f"    Workout Streak: {decision['streaks']['workout']['current']} days")
            print(f"    Compliance: {decision['compliance']['overall_rate']}%")
            print(f"    Motivation: {decision['motivation']['type'].upper()}")
        
        print(f"    Priority: {decision['priority']}/10\n")
    
    def _display_final_decision(self, final_decision: Dict):
        """Display final executive decision."""
        
        print(f"{'='*70}")
        print("FINAL DECISION")
        print(f"{'='*70}\n")
        
        conflicts = final_decision.get("conflicts_detected", 0)
        if conflicts > 0:
            print(f"CONFLICTS DETECTED: {conflicts}")
            for conflict in final_decision.get("conflicts", []):
                print(f"  - {conflict['type']}: {conflict.get('overriding_agent', 'Multiple agents')}")
            print()
        
        print(f"Decision Type: {final_decision['decision_type'].upper()}")
        print(f"\nExecutive Summary:")
        print(f"{final_decision.get('executive_summary', 'Decision made.')}\n")
        
        if "final_recommendation" in final_decision:
            final_rec = final_decision["final_recommendation"]
            print(f"PRIMARY RECOMMENDATION: {final_rec.get('agent', 'Combined')}")
            print(f"Reasoning: {final_rec.get('reasoning', 'Optimal choice')}\n")
        
        print(f"{'='*70}\n")
    
    def save_decision_history(self, filepath: str = "memory/decisions.json"):
        """Save decision history to file."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w") as f:
            json.dump(self.decision_history, f, indent=2, default=str)
        print(f"Decision history saved to {filepath}")
    
    def run_demo_scenario(self, scenario: str = "conflict"):
        """Run specific demo scenarios."""
        
        if scenario == "conflict":
            print("\nDEMO SCENARIO: Multi-Agent Conflict Resolution")
            print("Simulating: Poor sleep (5h) + High stress (80) + Scheduled workout\n")
            
            # Override context for demo
            demo_context = self.get_current_user_context()
            demo_context["sleep_hours"] = 5.0
            demo_context["sleep_history"] = [6, 5.5, 7, 5, 5.5, 6, 5]
            demo_context["stress_level"] = 80
            demo_context["time_available"] = 30
            demo_context["sleep_debt"] = 5.0
            
            # Run ALL agents
            recommendations = []
            
            # Get all agent recommendations
            for agent_name, agent in self.agents.items():
                if agent_name != "executive":
                    obs = agent.observe({"context": {"user_data": demo_context}})
                    decision = agent.think(obs)
                    recommendations.append(decision)
                    print(f"{agent.name}: Priority {decision['priority']}/10")
            
            print("\nExecutive resolving conflicts...\n")
            final_decision = self.executive.orchestrate(recommendations, demo_context)
            
            return final_decision

def main():
    """Main entry point."""
    
    print("="*70)
    print("HEALTHOS - PERSONAL HEALTH OPERATING SYSTEM")
    print("Complete Multi-Agent Health Management")
    print("="*70)
    print("\nActive Agents: 7")
    print("  1. Data Integration Agent")
    print("  2. Sleep & Recovery Agent")
    print("  3. Mental Wellness Agent")
    print("  4. Fitness Agent")
    print("  5. Nutrition Agent")
    print("  6. Habit & Accountability Agent")
    print("  7. Executive Agent (Orchestrator)\n")
    
    # Initialize system
    healthos = HealthOS()
    
    # Run daily planning
    decision = healthos.run_daily_planning()
    
    # Save history
    healthos.save_decision_history()
    
    print(f"{'='*70}")
    print("DAILY PLANNING COMPLETE!")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    main()
