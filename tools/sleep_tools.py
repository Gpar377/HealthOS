"""Sleep analysis and recovery tools."""
from typing import Dict, List
from datetime import datetime, timedelta

def analyze_sleep_quality(sleep_hours: float, deep_sleep_pct: float, 
                         interruptions: int) -> Dict:
    """Analyze sleep quality and return score with insights."""
    
    # Base score from duration
    duration_score = min(sleep_hours / 8 * 40, 40)
    
    # Deep sleep quality
    deep_sleep_score = min(deep_sleep_pct * 30, 30)
    
    # Interruption penalty
    interruption_penalty = min(interruptions * 5, 20)
    
    total_score = duration_score + deep_sleep_score + 30 - interruption_penalty
    total_score = max(0, min(100, total_score))
    
    # Generate insights
    insights = []
    if sleep_hours < 7:
        insights.append("Sleep duration below recommended 7-9 hours")
    if deep_sleep_pct < 0.15:
        insights.append("Low deep sleep percentage (target: 15-25%)")
    if interruptions > 3:
        insights.append("High number of sleep interruptions")
    
    return {
        "score": int(total_score),
        "duration_hours": sleep_hours,
        "deep_sleep_percentage": deep_sleep_pct,
        "interruptions": interruptions,
        "insights": insights,
        "quality": "excellent" if total_score >= 80 else 
                  "good" if total_score >= 60 else 
                  "fair" if total_score >= 40 else "poor"
    }

def calculate_sleep_debt(sleep_history: List[float], days: int = 7) -> float:
    """Calculate accumulated sleep debt over recent days."""
    target_sleep = 8.0
    recent_sleep = sleep_history[-days:] if len(sleep_history) >= days else sleep_history
    
    debt = sum(max(0, target_sleep - hours) for hours in recent_sleep)
    return round(debt, 1)

def recommend_bedtime(wake_time: str, sleep_debt: float) -> Dict:
    """Recommend optimal bedtime based on wake time and sleep debt."""
    
    # Parse wake time
    wake_hour, wake_min = map(int, wake_time.split(':'))
    
    # Calculate needed sleep (8 hours + debt recovery)
    needed_hours = 8 + min(sleep_debt / 7, 1.5)  # Max 1.5 extra hours
    
    # Calculate bedtime
    bedtime_hour = (wake_hour - int(needed_hours)) % 24
    bedtime_min = wake_min - int((needed_hours % 1) * 60)
    
    if bedtime_min < 0:
        bedtime_min += 60
        bedtime_hour -= 1
    
    return {
        "recommended_bedtime": f"{bedtime_hour:02d}:{bedtime_min:02d}",
        "sleep_duration_needed": round(needed_hours, 1),
        "sleep_debt": sleep_debt,
        "reasoning": f"Need {needed_hours:.1f}h to recover {sleep_debt:.1f}h debt"
    }

def should_force_rest_day(sleep_debt: float, recent_workouts: int, 
                         stress_level: int) -> Dict:
    """Determine if rest day should be forced."""
    
    force_rest = False
    reasons = []
    
    if sleep_debt > 4:
        force_rest = True
        reasons.append(f"Critical sleep debt: {sleep_debt}h")
    
    if recent_workouts >= 5 and sleep_debt > 2:
        force_rest = True
        reasons.append("High training volume with insufficient recovery")
    
    if stress_level > 75 and sleep_debt > 2:
        force_rest = True
        reasons.append("High stress combined with sleep deficit")
    
    return {
        "force_rest": force_rest,
        "reasons": reasons,
        "recommendation": "Complete rest day" if force_rest else "Training can proceed"
    }
