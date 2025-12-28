"""Workout planning and fitness tools."""
from typing import Dict, List
import json

EXERCISE_DATABASE = {
    "strength": {
        "upper": ["Push-ups", "Pull-ups", "Bench Press", "Overhead Press", "Rows"],
        "lower": ["Squats", "Deadlifts", "Lunges", "Leg Press", "Calf Raises"],
        "core": ["Planks", "Crunches", "Russian Twists", "Leg Raises"]
    },
    "cardio": ["Running", "Cycling", "Jump Rope", "Burpees", "Mountain Climbers"],
    "flexibility": ["Yoga Flow", "Dynamic Stretching", "Static Stretching"]
}

def calculate_recovery_score(sleep_hours: float, workout_intensity: int, stress_level: int) -> int:
    """Calculate recovery score (0-100)."""
    sleep_score = min(sleep_hours / 8 * 40, 40)
    intensity_penalty = workout_intensity * 2
    stress_penalty = stress_level / 10 * 20
    
    score = sleep_score + 60 - intensity_penalty - stress_penalty
    return max(0, min(100, int(score)))

def generate_workout_plan(goal: str, time_available: int, recovery_score: int, 
                         equipment: List[str] = None) -> Dict:
    """Generate personalized workout plan."""
    
    # Adjust intensity based on recovery
    if recovery_score < 50:
        intensity = "light"
        exercises = EXERCISE_DATABASE["flexibility"][:2]
        duration = min(time_available, 20)
    elif recovery_score < 75:
        intensity = "moderate"
        exercises = EXERCISE_DATABASE["strength"]["upper"][:3]
        duration = min(time_available, 40)
    else:
        intensity = "high"
        exercises = (EXERCISE_DATABASE["strength"]["upper"][:2] + 
                    EXERCISE_DATABASE["strength"]["lower"][:2])
        duration = time_available
    
    workout = {
        "intensity": intensity,
        "duration_minutes": duration,
        "exercises": [
            {
                "name": ex,
                "sets": 3 if intensity != "light" else 2,
                "reps": "8-12" if intensity == "high" else "12-15",
                "rest_seconds": 90 if intensity == "high" else 60
            }
            for ex in exercises
        ],
        "reasoning": f"Recovery score: {recovery_score}/100. Adjusted to {intensity} intensity."
    }
    
    return workout

def calculate_progressive_overload(last_workout: Dict, performance: str) -> Dict:
    """Calculate next workout with progressive overload."""
    if performance == "easy":
        # Increase intensity
        return {"adjustment": "increase_weight", "percentage": 5}
    elif performance == "hard":
        # Maintain or reduce
        return {"adjustment": "maintain", "percentage": 0}
    else:
        return {"adjustment": "slight_increase", "percentage": 2.5}
