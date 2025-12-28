# HealthOS - Personal Health Operating System

> **Multi-Agent AI System for Holistic Health Management**

HealthOS is a sophisticated multi-agent system that demonstrates advanced agentic AI capabilities including autonomous reasoning, conflict resolution, multi-step planning, and adaptive decision-making in the healthcare and fitness domain.

Built for the **Innov-AI-tion Hackathon** by demonstrating cutting-edge agentic AI patterns.

---

## Problem Statement

Modern health management is fragmented across multiple apps and services. Users struggle to:
- Balance competing health priorities (fitness vs recovery vs nutrition)
- Make informed decisions with limited time and energy
- Understand why certain recommendations are made
- Adapt plans based on changing conditions and real-time data

**HealthOS solves this** by deploying 7 specialized AI agents that collaborate, negotiate, and make transparent decisions on your behalf.

---

## Architecture

### System Overview

```mermaid
graph TB
    subgraph "User Layer"
        U[User Data & Context]
    end
    
    subgraph "Data Layer"
        D[Data Integration Agent]
        WD[Wearable Data]
    end
    
    subgraph "Specialist Agents"
        S[Sleep Agent]
        F[Fitness Agent]
        N[Nutrition Agent]
        M[Mental Wellness Agent]
        H[Habit Agent]
    end
    
    subgraph "Orchestration Layer"
        E[Executive Agent]
        MB[Message Bus]
    end
    
    subgraph "Tools & Memory"
        T[Tool Registry]
        MEM[Decision Memory]
    end
    
    U --> D
    WD --> D
    D --> E
    S --> MB
    F --> MB
    N --> MB
    M --> MB
    H --> MB
    MB --> E
    E --> MEM
    S -.uses.-> T
    F -.uses.-> T
    N -.uses.-> T
    E --> |Final Decision| U
    
    style E fill:#ff6b6b
    style MB fill:#4ecdc4
    style D fill:#95e1d3
    style S fill:#f38181
    style F fill:#aa96da
    style N fill:#fcbad3
    style M fill:#a8d8ea
    style H fill:#ffccbc
```

### Agent Roles

#### Executive Agent (Orchestrator)
- **Responsibility**: Meta-level decision-making and conflict resolution
- **Capabilities**: Prioritize competing recommendations, resolve conflicts, allocate resources, generate transparent explanations
- **Agentic Features**: Multi-objective optimization, meta-reasoning with LLM

#### Fitness Agent
- **Responsibility**: Workout planning and progression
- **Capabilities**: Generate personalized workouts, implement progressive overload, adjust intensity based on recovery
- **Agentic Features**: Goal-oriented planning, tool use, adaptation

#### Sleep Agent
- **Responsibility**: Recovery management
- **Capabilities**: Analyze sleep quality, calculate sleep debt, force rest days when critical, recommend optimal bedtimes
- **Agentic Features**: Autonomous override, constraint reasoning

#### Nutrition Agent
- **Responsibility**: Meal planning and macro optimization
- **Capabilities**: Calculate macros, generate meal plans, post-workout nutrition timing, hydration recommendations
- **Agentic Features**: Multi-constraint optimization, personalization

#### Mental Wellness Agent
- **Responsibility**: Stress management and burnout prevention
- **Capabilities**: Stress analysis, burnout risk assessment, intervention recommendations
- **Agentic Features**: Risk detection, proactive interventions

#### Habit Agent
- **Responsibility**: Behavioral tracking and motivation
- **Capabilities**: Streak tracking, compliance analysis, motivational messaging
- **Agentic Features**: Pattern recognition, adaptive encouragement

#### Data Integration Agent
- **Responsibility**: Wearable data analysis
- **Capabilities**: Trend analysis, anomaly detection, health score calculation
- **Agentic Features**: Multi-metric synthesis, alerting

---

## Key Agentic Capabilities

### Goal-Oriented Behavior
Each agent has clear objectives aligned with user health goals and performs long-term planning (weekly workout splits, sleep debt recovery).

### Multi-Step Reasoning
Agents follow observe → think → act → reflect loops with complex decision chains (e.g., "sleep debt → check stress → adjust workout → explain").

### Autonomous Decision-Making
Agents make independent recommendations. Sleep agent can autonomously override fitness recommendations when recovery is critical.

### Tool Interaction
- Workout plan generator
- Recovery score calculator
- Sleep quality analyzer
- Macro calculator
- Stress assessor

### Conflict Resolution
Executive agent detects resource conflicts (time, energy) and uses priority scoring to resolve competing recommendations with transparent reasoning.

### Adaptation
System adjusts recommendations based on real-time data and personalizes to user constraints and preferences.

---

## Quick Start

### Prerequisites
- Python 3.11+
- Google Gemini API key (free from [Google AI Studio](https://makersuite.google.com/app/apikey))

### Installation

```bash
# Clone repository
git clone https://github.com/Gpar377/HealthOS.git
cd HealthOS

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# Generate synthetic data
python data/generate_data.py
```

### Run Locally

**Option 1: Command Line**
```bash
python orchestrator.py
```

**Option 2: Web Interface**
```bash
streamlit run app.py
```

**Option 3: Docker**
```bash
docker-compose up
```

Access the UI at: `http://localhost:8501`

---

## Demo Scenarios

### Scenario 1: Conflict Resolution
**Setup**: User has 30 minutes free, slept poorly (5 hours), high stress

**Agent Outputs**:
- **Fitness Agent**: "High-intensity workout recommended" (Priority: 7/10)
- **Sleep Agent**: "REST NEEDED - critical sleep debt" (Priority: 10/10)

**Executive Decision**:
- Detects override conflict
- Sleep agent wins due to critical priority
- Recommends: Light yoga + early bedtime
- **Reasoning**: "Your recovery is priority. Maintaining streak with modified activity."

### Scenario 2: Multi-Day Planning
**Setup**: User wants to build strength over 4 weeks

**Agent Collaboration**:
- Week 1: Fitness plans 3x/week strength training
- Week 2: Sleep detects poor recovery → adjusts to 2x/week
- Week 3: User feedback "too easy" → increases intensity
- Week 4: Habit agent celebrates consistency → bonus challenge

**Demonstrates**: Planning, adaptation, learning

---

## Project Structure

```
healthos/
├── agents/                 # Agent implementations
│   ├── base_agent.py      # Base class with reasoning loop
│   ├── executive_agent.py # Orchestrator with conflict resolution
│   ├── fitness_agent.py   # Workout planning
│   ├── sleep_agent.py     # Recovery management
│   ├── nutrition_agent.py # Meal planning
│   ├── mental_wellness_agent.py # Stress management
│   ├── habit_agent.py     # Behavioral tracking
│   └── data_integration_agent.py # Wearable data analysis
├── tools/                  # Tool functions
│   ├── workout_tools.py   # Fitness calculations
│   └── sleep_tools.py     # Sleep analysis
├── utils/                  # Utilities
│   └── logger.py          # Logging configuration
├── data/                   # Data files
│   ├── generate_data.py   # Synthetic data generator
│   ├── wearable_data.csv  # Generated wearable data
│   └── user_profile.json  # User configuration
├── orchestrator.py         # Main orchestration logic
├── app.py                  # Streamlit UI
├── requirements.txt        # Dependencies
├── Dockerfile             # Container config
└── docker-compose.yml     # Docker orchestration
```

---

## Technical Highlights

### LLM Integration (Google Gemini)
- **Primary**: Gemini 1.5 Flash (free, fast)
- **Usage**: Complex reasoning, natural language explanations
- **Fallback**: Rule-based logic when API unavailable

### Agent Communication
- **Pattern**: Blackboard + Message Passing
- **Protocol**: Structured messages with priority
- **Coordination**: Executive agent as central orchestrator

### Decision-Making
- **Priority Scoring**: Weighted multi-criteria (health impact 40%, urgency 30%, user preference 30%, feasibility 10%)
- **Conflict Resolution**: Override rules + priority queue
- **Explainability**: Full reasoning trace for every decision

---

## Deployment

### Streamlit Cloud (Recommended)
1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repository
4. Add `GOOGLE_API_KEY` to secrets
5. Deploy!

### Railway / Render
1. Connect GitHub repository
2. Set environment variable: `GOOGLE_API_KEY`
3. Deploy with Dockerfile

### Docker
```bash
docker build -t healthos .
docker run -p 8501:8501 -e GOOGLE_API_KEY=your_key healthos
```

---

## Future Enhancements

- User preference learning from overrides
- Integration with real wearables (Fitbit, Apple Watch)
- Voice interface
- Calendar integration
- Vector memory for long-term context
- Mobile app

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## License

MIT License - feel free to use and modify!

---

## Acknowledgments

- Google Gemini for free, powerful LLM API
- Streamlit for easy deployment
- Open-source community

---

## Contact

For questions or feedback, please open an issue on GitHub.

---

**Built with AI agents for the Innov-AI-tion Hackathon**
