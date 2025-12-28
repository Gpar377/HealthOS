"""Generate realistic synthetic wearable data with correlations."""
import pandas as pd
import random
from datetime import datetime, timedelta
import json
from typing import Dict

def generate_wearable_data(days: int = 30) -> pd.DataFrame:
    """Generate realistic synthetic wearable data with correlations."""
    
    data = []
    start_date = datetime.now() - timedelta(days=days)
    
    # Initialize baseline values
    baseline_sleep = 7.0
    baseline_stress = 50
    consecutive_poor_sleep = 0
    workout_load = 0  # Accumulated training load
    
    for day in range(days):
        current_date = start_date + timedelta(days=day)
        is_weekend = current_date.weekday() >= 5
        
        # REALISTIC SLEEP PATTERNS
        if is_weekend:
            sleep_hours = random.uniform(7.0, 9.0)  # Better sleep on weekends
        else:
            sleep_hours = random.uniform(6.0, 8.0)
        
        # Stress affects sleep
        stress_level = baseline_stress + random.randint(-10, 10)
        if stress_level > 70:
            sleep_hours *= 0.85  # High stress reduces sleep
        
        # Workout load affects sleep
        if workout_load > 15:  # Overtraining
            sleep_hours *= 0.90
            stress_level += 10
        
        # Occasional bad nights
        if random.random() < 0.15:
            sleep_hours = random.uniform(4.5, 6.0)
            consecutive_poor_sleep += 1
        else:
            consecutive_poor_sleep = 0
        
        # Chronic sleep deprivation increases stress
        if consecutive_poor_sleep > 2:
            stress_level = min(stress_level + 15, 95)
        
        sleep_hours = round(sleep_hours, 1)
        stress_level = max(20, min(90, stress_level))
        
        # REALISTIC SLEEP QUALITY
        if sleep_hours >= 7.5:
            deep_sleep_pct = random.uniform(0.18, 0.25)
            interruptions = random.randint(1, 3)
        elif sleep_hours >= 6.5:
            deep_sleep_pct = random.uniform(0.15, 0.20)
            interruptions = random.randint(2, 4)
        else:
            deep_sleep_pct = random.uniform(0.10, 0.17)
            interruptions = random.randint(3, 6)
        
        # REALISTIC ACTIVITY PATTERNS
        if is_weekend:
            steps = random.randint(8000, 15000)
        else:
            steps = random.randint(4000, 10000)
        
        # Low sleep reduces activity
        if sleep_hours < 6:
            steps = int(steps * 0.75)
        
        # REALISTIC WORKOUT PATTERNS
        # Don't workout if very tired or stressed
        if sleep_hours < 5.5 or stress_level > 80:
            workout_done = False
            workout_intensity = 0
        elif consecutive_poor_sleep > 2:
            workout_done = False
            workout_intensity = 0
        else:
            # 3-5 workouts per week
            workout_probability = 0.5 if not is_weekend else 0.6
            workout_done = random.random() < workout_probability
            
            if workout_done:
                # Intensity based on recovery
                if sleep_hours >= 7.5 and stress_level < 60:
                    workout_intensity = random.randint(6, 9)
                elif sleep_hours >= 6.5:
                    workout_intensity = random.randint(4, 7)
                else:
                    workout_intensity = random.randint(2, 5)
            else:
                workout_intensity = 0
        
        # Update workout load
        if workout_done:
            workout_load += workout_intensity
        workout_load = max(0, workout_load - 2)  # Recovery over time
        
        # REALISTIC HEART RATE
        # Resting HR increases with stress and poor sleep
        resting_hr = 60 + int((stress_level - 50) / 10) + (3 if sleep_hours < 6 else 0)
        resting_hr = max(55, min(80, resting_hr))
        
        avg_hr = resting_hr + random.randint(10, 20)
        max_hr = 180 - (current_date.year - 1990) + random.randint(-10, 10)  # Age-adjusted
        
        # REALISTIC CALORIES
        base_calories = 1800
        activity_calories = int(steps / 100) + (workout_intensity * 50)
        calories_burned = base_calories + activity_calories + random.randint(-100, 100)
        
        data.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "sleep_hours": sleep_hours,
            "deep_sleep_pct": round(deep_sleep_pct, 2),
            "sleep_interruptions": interruptions,
            "steps": steps,
            "resting_hr": resting_hr,
            "avg_hr": avg_hr,
            "max_hr": max_hr,
            "stress_level": stress_level,
            "workout_done": workout_done,
            "workout_intensity": workout_intensity,
            "calories_burned": calories_burned
        })
        
        # Update baseline stress (trends over time)
        if consecutive_poor_sleep > 3:
            baseline_stress = min(baseline_stress + 2, 75)
        elif sleep_hours >= 7.5 and workout_done:
            baseline_stress = max(baseline_stress - 1, 40)
    
    return pd.DataFrame(data)

def create_user_profile() -> Dict:
    """Create sample user profile."""
    
    profile = {
        "user_id": "user_001",
        "name": "Demo User",
        "age": 28,
        "gender": "other",
        "weight": 70,
        "goals": ["build_strength", "improve_sleep", "reduce_stress"],
        "constraints": {
            "dietary_restrictions": [],
            "time_availability": 45,
            "equipment": ["dumbbells", "yoga_mat", "resistance_bands"],
            "budget": "moderate"
        },
        "preferences": {
            "workout_time": "morning",
            "workout_types": ["strength", "yoga"],
            "meal_complexity": "simple"
        },
        "schedule": {
            "wake_time": "07:00",
            "work_start": "09:00",
            "work_end": "18:00",
            "bedtime_target": "23:00"
        }
    }
    
    return profile

if __name__ == "__main__":
    print("Generating realistic synthetic wearable data...")
    
    # Generate data
    df = generate_wearable_data(30)
    df.to_csv("data/wearable_data.csv", index=False)
    print(f"Generated {len(df)} days of wearable data with realistic correlations")
    
    # Create user profile
    profile = create_user_profile()
    with open("data/user_profile.json", "w") as f:
        json.dump(profile, f, indent=2)
    print("Created user profile")
    
    # Display statistics
    print("\nData Statistics:")
    print(f"Average sleep: {df['sleep_hours'].mean():.1f}h")
    print(f"Sleep range: {df['sleep_hours'].min():.1f}h - {df['sleep_hours'].max():.1f}h")
    print(f"Average stress: {df['stress_level'].mean():.0f}/100")
    print(f"Total workouts: {df['workout_done'].sum()}")
    print(f"Average steps: {df['steps'].mean():.0f}")
    
    # Show correlations
    print("\nCorrelations:")
    print(f"Sleep vs Stress: {df['sleep_hours'].corr(df['stress_level']):.2f}")
    print(f"Sleep vs Workout Intensity: {df['sleep_hours'].corr(df['workout_intensity']):.2f}")
    
    print("\nSample Data (last 5 days):")
    print(df.tail())
