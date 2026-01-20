# 5G-Advanced Digital Twin Simulator

## Agentic AI for Real-Time Optimization of 5G-Advanced Networks

A predictive network simulation platform that tests and validates 5G network configurations before deployment using parallel what-if simulations and AI-driven strategy competition.

```
┌─────────────────────────────────────────────────────────────┐
│                  CONFIGURATION INPUT                         │
│     (From Intent-Based System or Manual Entry)              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                 STRATEGY GENERATION                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │Conservative│ │ Balanced │ │Aggressive│                  │
│  └──────────┘  └──────────┘  └──────────┘                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              PARALLEL SIMULATION ENGINE                      │
│  • Runs multiple strategies simultaneously                   │
│  • Injects chaos/failure scenarios                          │
│  • Collects comprehensive metrics                           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              EVALUATION & SCORING                            │
│  • QoS Score (latency, throughput, packet loss)            │
│  • Resource Efficiency                                       │
│  • Resilience Score (failure handling)                      │
│  • Energy Efficiency                                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              RECOMMENDATION                                  │
│  Winner + Confidence Level + Warnings                       │
└─────────────────────────────────────────────────────────────┘
```

## Features

### 🔮 Digital Twin Simulation
- High-fidelity 5G-Advanced network simulation
- Models network slicing (eMBB, URLLC, mMTC)
- Simulates QoS parameters and RAN configurations
- Accelerated simulation (100x real-time)

### 🏁 Strategy Competition
- Generates multiple optimization strategies
- Parallel execution for fair comparison
- Configurable strategy types:
  - Conservative (resource-efficient)
  - Balanced (trade-off optimization)
  - Aggressive (performance-maximized)
  - Resilient (fault-tolerant)
  - Energy-efficient (green optimization)
  - Latency-optimized (URLLC focus)

### 🔥 Chaos Engineering
- Built-in failure injection scenarios
- Tests network resilience before deployment
- Scenarios include:
  - Cell failures (single/multiple)
  - User spikes (moderate/extreme)
  - Bandwidth degradation
  - Latency spikes
  - Cascading failures
  - Power outages

### 📊 Multi-Criteria Evaluation
- QoS Score (35% weight)
- Resource Efficiency (20% weight)
- Resilience Score (25% weight)
- Energy Efficiency (10% weight)
- Cost Score (10% weight)

### 🤖 AI-Powered Analysis
- CrewAI multi-agent orchestration
- Intelligent strategy recommendations
- Natural language explanations
- Confidence-based deployment advice

## Installation

```bash
# Clone the repository
cd C:\Users\danyh\5g-digital-twin

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env with your API keys
```

## Usage

### Streamlit Dashboard

```bash
streamlit run app.py
```

### Programmatic API

```python
from integration.api import DigitalTwinAPI

# Initialize API
api = DigitalTwinAPI()

# Validate a configuration
config = {
    "network_slice": {
        "type": "eMBB",
        "allocated_bandwidth": 200,
        "latency_target": 40,
        "priority": 2,
    },
    "ran_configuration": {
        "active_cells": 30,
        "mimo_mode": "8x8",
    }
}

result = api.validate_configuration(config, event_type="stadium_event")
print(result)

# Compare strategies
comparison = api.compare_strategies(
    base_config=config,
    event_type="stadium_event",
    num_strategies=3
)
print(f"Winner: {comparison['winner']['strategy_name']}")
print(f"Confidence: {comparison['confidence']:.0%}")
```

### Integration with Intent-Based System

```python
from integration.api import DigitalTwinAPI
from integration.config_adapter import ConfigAdapter

# Adapt configuration from Intent-Based System
adapter = ConfigAdapter()
twin_config = adapter.from_intent_system(intent_system_output)

# Validate through Digital Twin
api = DigitalTwinAPI()
validation_result = api.validate_configuration(twin_config)

if validation_result["status"] == "validated":
    print(f"Configuration validated with {validation_result['confidence']:.0%} confidence")
    print(f"Predicted latency: {validation_result['predicted_metrics']['latency_ms']} ms")
```

## Project Structure

```
5g-digital-twin/
├── app.py                      # Streamlit dashboard
├── requirements.txt            # Dependencies
├── README.md                   # Documentation
│
├── simulator/                  # Core simulation engine
│   ├── network_model.py        # Data models (NetworkState, Metrics, etc.)
│   ├── simulation_engine.py    # Main simulation logic
│   └── parallel_executor.py    # Parallel strategy execution
│
├── strategies/                 # Strategy generation
│   ├── strategy_generator.py   # Strategy creation logic
│   └── strategy_templates.py   # Predefined strategy templates
│
├── evaluation/                 # Scoring and comparison
│   ├── scoring.py              # Multi-criteria scoring engine
│   └── comparator.py           # Strategy comparison logic
│
├── chaos/                      # Chaos engineering
│   ├── failure_injector.py     # Failure injection system
│   └── scenarios.py            # Predefined failure scenarios
│
├── agents/                     # AI agents (CrewAI)
│   ├── crew.py                 # Agent orchestration
│   ├── twin_agent.py           # Digital Twin Agent
│   ├── analyst_agent.py        # Strategy Analyst Agent
│   └── tools.py                # Agent tools
│
├── integration/                # External integration
│   ├── api.py                  # Programmatic API
│   └── config_adapter.py       # Config format adapter
│
├── config/                     # Configuration
│   └── settings.py             # Application settings
│
└── data/                       # Data storage
```

## Combining with Intent-Based System

This Digital Twin prototype is designed to complement the Intent-Based Network Programming system. Together they form a complete pipeline:

```
┌─────────────────────────────────────────────────────────────┐
│                    INTENT-BASED SYSTEM                       │
│  "Optimize for 50K users streaming at stadium tomorrow"     │
│                              │                               │
│                              ▼                               │
│              ┌───────────────────────────┐                  │
│              │ Configuration Generated    │                  │
│              │ - Network Slice: eMBB     │                  │
│              │ - Bandwidth: 300 Mbps     │                  │
│              │ - Active Cells: 35        │                  │
│              └───────────────────────────┘                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    DIGITAL TWIN SYSTEM                       │
│                              │                               │
│              ┌───────────────────────────┐                  │
│              │ Simulation & Validation    │                  │
│              │ - Test multiple strategies │                  │
│              │ - Inject failure scenarios │                  │
│              │ - Compare performance     │                  │
│              └───────────────────────────┘                  │
│                              │                               │
│                              ▼                               │
│              ┌───────────────────────────┐                  │
│              │ Recommendation             │                  │
│              │ - Winner: Aggressive       │                  │
│              │ - Confidence: 94%          │                  │
│              │ - Predicted: 35ms latency  │                  │
│              └───────────────────────────┘                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    DEPLOY WITH CONFIDENCE
```

## 3GPP Release 18 Compliance

This implementation aligns with 3GPP Release 18 (5G-Advanced) specifications:

| Specification | Feature |
|--------------|---------|
| TS 28.104 | Management capabilities, simulation-based validation |
| TR 28.908 | Network Digital Twin study |
| TS 23.501 | Network slicing (eMBB, URLLC, mMTC), 5QI values |
| TS 28.312 | Intent-driven management integration |
| TS 28.105 | AI/ML for network management |

## Configuration

### LLM Providers

The system supports multiple LLM providers:

- **Groq** (Default, Free): `llama-3.3-70b-versatile`
- **OpenAI**: `gpt-4o-mini`
- **Google Gemini**: `gemini-1.5-flash`

Configure in `.env`:
```
LLM_PROVIDER=groq
GROQ_API_KEY=your_key_here
```

### Simulation Parameters

Adjust in `config/settings.py`:
```python
SIMULATION_CONFIG = {
    "time_step_ms": 100,
    "default_duration_minutes": 60,
    "parallel_simulations": 5,
    "acceleration_factor": 100,
}
```

## API Reference

### DigitalTwinAPI

| Method | Description |
|--------|-------------|
| `validate_configuration(config, event_type)` | Validate config through simulation |
| `compare_strategies(base_config, event_type, num_strategies)` | Compare multiple strategies |
| `get_recommendation(intent_data)` | Get strategy recommendations |
| `run_what_if(config, scenario)` | Run what-if analysis |
| `run_resilience_test(config, failure_suite)` | Run chaos engineering tests |

## License

Academic/Research Use

## Author

Part of the "Agentic AI for Real-Time Optimization of 5G-Advanced Networks" research project.
