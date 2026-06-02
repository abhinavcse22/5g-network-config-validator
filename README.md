# 5G-Advanced Digital Twin Simulator

Agentic AI for real-time validation and optimization of 5G-Advanced network configurations through predictive parallel simulation.

## Overview

A predictive network simulation platform that tests and validates 5G configurations **before deployment** using parallel what-if simulations and AI-driven strategy competition. Networks are modeled as digital twins and subjected to realistic failure scenarios and load conditions before changes are rolled out.

## How It Works

```
Configuration Input
       |
       v
Parallel What-If Simulations
(multiple strategies run simultaneously)
       |
       v
AI Strategy Competition
(agents evaluate and rank outcomes)
       |
       v
Best Configuration Selected
```

## Key Capabilities

- **Predictive Simulation** — Test configurations in a digital twin before live deployment
- **Parallel Execution** — Multiple strategies evaluated simultaneously for speed
- **AI Strategy Competition** — Agents propose and rank competing configurations
- **Chaos Engineering** — Inject realistic failure scenarios (node failures, congestion, interference)
- **What-If Analysis** — Explore configuration space without risk to production

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python |
| Agent Orchestration | CrewAI |
| Simulation Engine | Custom parallel network model |
| Configuration | Pydantic settings |

## Project Structure

```
agents/        # AI agents (analyst, twin, crew coordination)
chaos/         # Failure injection and scenario generation
config/        # Environment and model settings
simulator/     # Network model, parallel executor, simulation engine
strategies/    # Strategy generator and templates
evaluation/    # Scoring and result comparison
app.py         # Main entry point
```

## Getting Started

```bash
git clone https://github.com/DAleid/5g-digital-twin.git
cd 5g-digital-twin
pip install -r requirements.txt
cp .env.example .env    # Add API keys
python app.py
```

## Use Cases

- Validate RAN configuration changes before rollout
- Stress-test network slices under failure conditions
- Compare competing optimization strategies offline
- Generate deployment recommendations from simulation results

## License

MIT License