"""Nutrition Agent for meal planning and dietary optimization."""
from typing import Dict, Any, List
from .base_agent import BaseAgent, AgentMessage
import google.generativeai as genai

class NutritionAgent(BaseAgent):
    """Agent responsible for nutrition planning and meal optimization."""
    
    def __init__(self, llm=None):
        super().__init__(name="NutritionAgent", role="Nutrition & Meal Planning", llm=llm)
        
        # Meal database
        self.meals = {
            "breakfast": [
                {"name": "Greek Yogurt Bowl", "protein": 25, "carbs": 35, "fats": 8, "calories": 310},
                {"name": "Oatmeal with Berries", "protein": 12, "carbs": 55, "fats": 6, "calories": 320},
                {"name": "Egg White Omelet", "protein": 30, "carbs": 15, "fats": 5, "calories": 230}
            ],
            "lunch": [
                {"name": "Grilled Chicken Salad", "protein": 40, "carbs": 25, "fats": 12, "calories": 380},
                {"name": "Quinoa Buddha Bowl", "protein": 18, "carbs": 50, "fats": 15, "calories": 420},
                {"name": "Turkey Wrap", "protein": 35, "carbs": 40, "fats": 10, "calories": 400}
            ],
            "dinner": [
                {"name": "Salmon with Vegetables", "protein": 45, "carbs": 30, "fats": 20, "calories": 500},
                {"name": "Lean Beef Stir-fry", "protein": 40, "carbs": 35, "fats": 15, "calories": 460},
                {"name": "Tofu Curry", "protein": 25, "carbs": 45, "fats": 18, "calories": 450}
            ]
        }
    
    def think(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate nutrition recommendations based on user context."""
        
        context = observation.get("context", {})
        user_data = context.get("user_data", {})
        
        # Calculate macro targets
        macros = self._calculate_macros(user_data)
        
        # Generate meal plan
        meal_plan = self._generate_meal_plan(macros, user_data)
        
        # Post-workout nutrition
        post_workout = self._post_workout_nutrition(user_data)
        
        # Hydration recommendation
        hydration = self._calculate_hydration(user_data)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(macros, user_data)
        
        decision = {
            "agent": self.name,
            "recommendation_type": "nutrition",
            "daily_macros": macros,
            "meal_plan": meal_plan,
            "post_workout": post_workout,
            "hydration": hydration,
            "reasoning": reasoning,
            "priority": self._calculate_priority(user_data),
            "time_required": 15  # Time to prep meals
        }
        
        return decision
    
    def _calculate_macros(self, user_data: Dict) -> Dict:
        """Calculate daily macro targets based on goals."""
        
        # Base calculation (simplified)
        weight_kg = user_data.get("weight", 70)
        goal = user_data.get("goal", "general_fitness")
        workout_intensity = user_data.get("last_workout_intensity", 5)
        
        if goal == "build_strength":
            protein = weight_kg * 2.2  # High protein
            carbs = weight_kg * 3.5
            fats = weight_kg * 0.8
        elif goal == "lose_weight":
            protein = weight_kg * 2.0
            carbs = weight_kg * 2.0
            fats = weight_kg * 0.6
        else:  # maintenance
            protein = weight_kg * 1.8
            carbs = weight_kg * 3.0
            fats = weight_kg * 0.8
        
        # Adjust for workout
        if workout_intensity > 6:
            carbs *= 1.2
            protein *= 1.1
        
        calories = (protein * 4) + (carbs * 4) + (fats * 9)
        
        return {
            "protein": int(protein),
            "carbs": int(carbs),
            "fats": int(fats),
            "calories": int(calories)
        }
    
    def _generate_meal_plan(self, macros: Dict, user_data: Dict) -> Dict:
        """Generate daily meal plan."""
        
        # Simple meal selection
        breakfast = self.meals["breakfast"][0]
        lunch = self.meals["lunch"][0]
        dinner = self.meals["dinner"][0]
        
        # Calculate snacks needed
        meal_protein = breakfast["protein"] + lunch["protein"] + dinner["protein"]
        protein_gap = macros["protein"] - meal_protein
        
        snacks = []
        if protein_gap > 20:
            snacks.append({"name": "Protein Shake", "protein": 25, "carbs": 5, "fats": 2})
        if protein_gap > 40:
            snacks.append({"name": "Greek Yogurt", "protein": 15, "carbs": 10, "fats": 3})
        
        return {
            "breakfast": breakfast,
            "lunch": lunch,
            "dinner": dinner,
            "snacks": snacks,
            "total_protein": meal_protein + sum(s["protein"] for s in snacks),
            "total_calories": (breakfast["calories"] + lunch["calories"] + 
                             dinner["calories"] + sum(s.get("calories", 100) for s in snacks))
        }
    
    def _post_workout_nutrition(self, user_data: Dict) -> Dict:
        """Recommend post-workout nutrition."""
        
        workout_intensity = user_data.get("last_workout_intensity", 0)
        
        if workout_intensity > 6:
            return {
                "timing": "Within 30 minutes",
                "recommendation": "Protein shake + banana",
                "protein": 30,
                "carbs": 40,
                "reasoning": "High intensity workout requires quick protein + carbs"
            }
        elif workout_intensity > 3:
            return {
                "timing": "Within 1 hour",
                "recommendation": "Greek yogurt with berries",
                "protein": 20,
                "carbs": 25,
                "reasoning": "Moderate workout needs protein for recovery"
            }
        else:
            return {
                "timing": "Regular meal schedule",
                "recommendation": "No special timing needed",
                "reasoning": "Light activity doesn't require immediate nutrition"
            }
    
    def _calculate_hydration(self, user_data: Dict) -> Dict:
        """Calculate hydration needs."""
        
        weight_kg = user_data.get("weight", 70)
        workout_intensity = user_data.get("last_workout_intensity", 0)
        
        # Base: 30ml per kg
        base_water = weight_kg * 30
        
        # Add for workout
        workout_water = workout_intensity * 250  # 250ml per intensity point
        
        total_ml = base_water + workout_water
        
        return {
            "daily_target_ml": int(total_ml),
            "daily_target_liters": round(total_ml / 1000, 1),
            "glasses": int(total_ml / 250),
            "reasoning": f"Base hydration + {workout_water}ml for workout"
        }
    
    def _generate_reasoning(self, macros: Dict, user_data: Dict) -> str:
        """Generate reasoning for nutrition plan."""
        
        if self.llm:
            prompt = f"""As a nutrition coach, explain this meal plan:

Goal: {user_data.get('goal', 'general_fitness')}
Daily Macros: {macros['protein']}g protein, {macros['carbs']}g carbs, {macros['fats']}g fats
Calories: {macros['calories']}

Provide brief explanation (2-3 sentences) for why these macros support the goal."""
            
            try:
                response = self.llm.generate_content(prompt)
                return response.text.strip()
            except:
                pass
        
        # Fallback
        return f"Targeting {macros['protein']}g protein for muscle recovery, {macros['carbs']}g carbs for energy, and {macros['fats']}g fats for hormonal health. Total: {macros['calories']} calories aligned with your {user_data.get('goal', 'fitness')} goal."
    
    def _calculate_priority(self, user_data: Dict) -> int:
        """Calculate priority for nutrition recommendations."""
        
        # Nutrition is always important but not urgent
        return 6
    
    def create_recommendation_message(self, decision: Dict, recipient: str = "ExecutiveAgent") -> AgentMessage:
        """Create nutrition recommendation message."""
        
        return AgentMessage(
            sender=self.name,
            recipient=recipient,
            msg_type="recommendation",
            content=decision,
            priority=decision["priority"]
        )
