"""Streamlit UI for HealthOS - Complete Multi-Agent Interface."""
import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
from orchestrator import HealthOS

# Page config
st.set_page_config(
    page_title="HealthOS - Complete Health Operating System",
    page_icon="🏥",
    layout="wide"
)

# Initialize session state
if 'healthos' not in st.session_state:
    st.session_state.healthos = HealthOS()
    st.session_state.current_decision = None

def main():
    """Main Streamlit app."""
    
    # Header
    st.title("🏥 HealthOS - Complete Edition")
    st.markdown("### Your Personal Health Operating System")
    st.markdown("*7-Agent AI System for Holistic Health Management*")
    
    st.divider()
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Control Panel")
        
        # Agent status
        st.subheader("🤖 Active Agents: 7")
        agents_list = [
            "1️⃣ Data Integration",
            "2️⃣ Sleep & Recovery",
            "3️⃣ Mental Wellness",
            "4️⃣ Fitness Planning",
            "5️⃣ Nutrition",
            "6️⃣ Habit Tracking",
            "7️⃣ Executive (Orchestrator)"
        ]
        for agent in agents_list:
            st.text(agent)
        
        st.divider()
        
        # Day selector
        if not st.session_state.healthos.wearable_data.empty:
            max_days = len(st.session_state.healthos.wearable_data)
            day_offset = st.slider(
                "Select Day",
                min_value=0,
                max_value=max_days-1,
                value=0,
                help="0 = most recent day"
            )
        else:
            day_offset = 0
            st.warning("No wearable data loaded")
        
        st.divider()
        
        # Actions
        if st.button("🔄 Run Complete Planning", type="primary", use_container_width=True):
            with st.spinner("All 7 agents are analyzing..."):
                decision = st.session_state.healthos.run_daily_planning(day_offset, verbose=False)
                st.session_state.current_decision = decision
                st.success("Complete planning done!")
                st.balloons()
        
        if st.button("🎬 Demo: Conflict Resolution", use_container_width=True):
            with st.spinner("Running multi-agent conflict scenario..."):
                decision = st.session_state.healthos.run_demo_scenario("conflict")
                st.session_state.current_decision = {
                    "final_decision": decision,
                    "date": "Demo Scenario",
                    "recommendations": []
                }
                st.success("Demo complete!")
        
        st.divider()
        
        # Stats
        st.metric("Total Decisions", len(st.session_state.healthos.decision_history))
        
        if st.session_state.healthos.llm:
            st.success("✅ Gemini AI Active")
        else:
            st.warning("⚠️ Running without LLM")
    
    # Main content
    if st.session_state.current_decision is None:
        show_welcome()
    else:
        show_complete_decision(st.session_state.current_decision)

def show_welcome():
    """Show welcome screen with system overview."""
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("Welcome to HealthOS Complete")
        
        st.markdown("""
        HealthOS is a **complete multi-agent AI system** with 7 specialized agents working together 
        to provide holistic health management.
        
        ### 🤖 The Agent Ecosystem:
        
        **1. Data Integration Agent** - Analyzes wearable data, detects anomalies
        
        **2. Sleep & Recovery Agent** - Monitors sleep quality, enforces rest when needed
        
        **3. Mental Wellness Agent** - Tracks stress, recommends interventions
        
        **4. Fitness Agent** - Plans workouts based on recovery status
        
        **5. Nutrition Agent** - Optimizes meals and macros for your goals
        
        **6. Habit & Accountability Agent** - Tracks streaks, provides motivation
        
        **7. Executive Agent** - Orchestrates all agents, resolves conflicts
        
        ### ✨ Key Features:
        - **Multi-Agent Collaboration**: Agents communicate and negotiate
        - **Conflict Resolution**: Executive resolves competing recommendations
        - **Transparent Reasoning**: See why each decision was made
        - **Holistic Approach**: Fitness + Nutrition + Sleep + Mental Health
        
        ### 🚀 Get Started:
        Click **"Run Complete Planning"** to see all 7 agents in action!
        """)
    
    with col2:
        st.info("### 📊 System Status\\n\\n✅ All 7 agents online\\n\\n✅ Data loaded\\n\\n✅ Ready to orchestrate")
        
        if not st.session_state.healthos.wearable_data.empty:
            st.metric("Days of Data", len(st.session_state.healthos.wearable_data))

def show_complete_decision(decision_record):
    """Show complete decision with all agent recommendations."""
    
    final_decision = decision_record.get("final_decision", {})
    recommendations = decision_record.get("recommendations", [])
    user_context = decision_record.get("user_context", {})
    
    # Header
    st.header(f"📋 Complete Health Plan - {decision_record.get('date', 'Today')}")
    
    # User context metrics
    st.subheader("📊 Your Status Today")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        sleep_hours = user_context.get("sleep_hours", 0)
        st.metric("Sleep", f"{sleep_hours}h", delta=f"{sleep_hours - 7:.1f}h")
    
    with col2:
        stress = user_context.get("stress_level", 0)
        st.metric("Stress", f"{stress}/100")
    
    with col3:
        steps = user_context.get("steps", 0)
        st.metric("Steps", f"{steps:,}")
    
    with col4:
        time_avail = user_context.get("time_available", 0)
        st.metric("Time", f"{time_avail} min")
    
    with col5:
        sleep_debt = user_context.get("sleep_debt", 0)
        st.metric("Sleep Debt", f"{sleep_debt}h")
    
    st.divider()
    
    # Agent recommendations
    st.subheader("🤖 All Agent Recommendations")
    
    if recommendations:
        # Create tabs for each agent
        agent_names = [rec.get('agent', 'Unknown') for rec in recommendations]
        tabs = st.tabs(agent_names)
        
        for tab, rec in zip(tabs, recommendations):
            with tab:
                show_agent_recommendation(rec)
    else:
        st.warning("No agent recommendations available")
    
    st.divider()
    
    # Executive decision
    st.subheader("🧠 Executive Decision & Conflict Resolution")
    
    conflicts = final_decision.get("conflicts_detected", 0)
    if conflicts > 0:
        st.warning(f"⚠️ {conflicts} conflict(s) detected and resolved")
        
        for conflict in final_decision.get("conflicts", []):
            with st.expander(f"Conflict: {conflict.get('type', 'Unknown')}"):
                st.json(conflict)
    else:
        st.success("✅ No conflicts - all recommendations compatible")
    
    # Final recommendation
    st.markdown("### 📌 Final Recommendation")
    
    summary = final_decision.get("executive_summary", "Decision made.")
    st.info(summary)
    
    if "final_recommendation" in final_decision:
        final_rec = final_decision["final_recommendation"]
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"**Selected Agent:** {final_rec.get('agent', 'Combined')}")
            st.markdown(f"**Reasoning:** {final_rec.get('reasoning', 'Optimal choice')}")
        
        with col2:
            priority = final_rec.get('priority', 5)
            st.metric("Priority Score", f"{priority}/10")
    
    # Full reasoning trace
    with st.expander("🔍 View Complete Reasoning Trace"):
        st.json(final_decision)

def show_agent_recommendation(rec):
    """Show individual agent recommendation with details."""
    
    agent_name = rec.get('agent', 'Unknown')
    
    # Priority badge
    priority = rec.get('priority', 5)
    priority_color = "🔴" if priority >= 8 else "🟡" if priority >= 5 else "🟢"
    st.markdown(f"**Priority:** {priority_color} {priority}/10")
    
    # Reasoning
    st.markdown("**Reasoning:**")
    st.write(rec.get('reasoning', 'No reasoning provided'))
    
    st.divider()
    
    # Agent-specific details
    if agent_name == "DataIntegrationAgent":
        health_score = rec.get('health_score', {})
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Health Score", f"{health_score.get('overall', 0)}/100")
            st.metric("Grade", health_score.get('grade', 'N/A'))
        with col2:
            st.metric("Status", health_score.get('status', 'Unknown'))
        
        anomalies = rec.get('anomalies', [])
        if anomalies:
            st.warning(f"⚠️ {len(anomalies)} anomaly(ies) detected")
            for anom in anomalies:
                st.markdown(f"- {anom.get('description', 'Unknown')}")
    
    elif agent_name == "FitnessAgent":
        workout = rec.get('workout_plan', {})
        st.markdown(f"**Intensity:** {workout.get('intensity', 'N/A').upper()}")
        st.markdown(f"**Duration:** {workout.get('duration_minutes', 0)} minutes")
        st.metric("Recovery Score", f"{rec.get('recovery_score', 0)}/100")
        
        exercises = workout.get('exercises', [])
        if exercises:
            st.markdown("**Exercises:**")
            for ex in exercises:
                st.markdown(f"- {ex['name']}: {ex['sets']} sets × {ex['reps']} reps")
    
    elif agent_name == "SleepAgent":
        sleep_quality = rec.get('sleep_quality', {})
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Sleep Score", f"{sleep_quality.get('score', 0)}/100")
        with col2:
            st.metric("Sleep Debt", f"{rec.get('sleep_debt', 0)}h")
        
        if rec.get('force_rest', False):
            st.error("⚠️ REST DAY ENFORCED")
            for reason in rec.get('rest_reasoning', []):
                st.markdown(f"- {reason}")
    
    elif agent_name == "NutritionAgent":
        macros = rec.get('daily_macros', {})
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Calories", macros.get('calories', 0))
        with col2:
            st.metric("Protein", f"{macros.get('protein', 0)}g")
        with col3:
            st.metric("Carbs", f"{macros.get('carbs', 0)}g")
        with col4:
            st.metric("Fats", f"{macros.get('fats', 0)}g")
        
        hydration = rec.get('hydration', {})
        st.info(f"💧 Hydration: {hydration.get('daily_target_liters', 0)}L ({hydration.get('glasses', 0)} glasses)")
    
    elif agent_name == "MentalWellnessAgent":
        stress_analysis = rec.get('stress_analysis', {})
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Stress Level", f"{stress_analysis.get('score', 0)}/100")
            st.metric("Category", stress_analysis.get('category', 'Unknown').upper())
        with col2:
            burnout = rec.get('burnout_risk', {})
            st.metric("Burnout Risk", burnout.get('level', 'Unknown').upper())
        
        intervention = rec.get('intervention', {})
        st.info(f"🧘 Recommended: {intervention.get('type', 'None')} ({intervention.get('duration', 0)} min)")
    
    elif agent_name == "HabitAgent":
        streaks = rec.get('streaks', {})
        compliance = rec.get('compliance', {})
        
        col1, col2, col3 = st.columns(3)
        with col1:
            workout_streak = streaks.get('workout', {})
            st.metric("Workout Streak", f"{workout_streak.get('current', 0)} days")
        with col2:
            sleep_streak = streaks.get('sleep', {})
            st.metric("Sleep Streak", f"{sleep_streak.get('current', 0)} days")
        with col3:
            st.metric("Compliance", f"{compliance.get('overall_rate', 0)}%")
        
        motivation = rec.get('motivation', {})
        st.success(f"💪 {motivation.get('message', 'Keep going!')}")

if __name__ == "__main__":
    main()
