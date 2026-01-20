"""
5G Digital Twin - Configuration Settings
Simulation and evaluation parameters for 5G-Advanced network digital twin
"""

import os
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# LLM CONFIGURATION
# =============================================================================
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Model Selection
LLM_MODELS = {
    "groq": "llama-3.3-70b-versatile",
    "openai": "gpt-4o-mini",
    "gemini": "gemini-1.5-flash",
}

LLM_TEMPERATURE = 0.7

# =============================================================================
# SIMULATION CONFIGURATION
# =============================================================================
SIMULATION_CONFIG = {
    "time_step_ms": 100,              # Simulation time step in milliseconds
    "default_duration_minutes": 60,    # Default simulation duration
    "parallel_simulations": 5,         # Number of parallel strategy simulations
    "acceleration_factor": 100,        # 100x faster than real-time
    "random_seed": None,               # Set for reproducibility, None for random
}

# =============================================================================
# 5G-ADVANCED NETWORK PARAMETERS (3GPP Release 18)
# =============================================================================
NETWORK_CONFIG = {
    "total_bandwidth_mhz": 400,
    "max_cells": 50,
    "max_slices": 10,
    "frequency_bands": ["n77", "n78", "n79"],  # 5G NR bands
    "max_users_per_cell": 200,
    "base_latency_ms": 10,
    "base_throughput_mbps": 100,
}

# =============================================================================
# NETWORK SLICE PROFILES (3GPP TS 23.501)
# =============================================================================
SLICE_PROFILES = {
    "eMBB": {
        "sst": 1,
        "description": "Enhanced Mobile Broadband",
        "default_bandwidth_mbps": 100,
        "latency_target_ms": 50,
        "priority": 5,
        "reliability": 0.99,
    },
    "URLLC": {
        "sst": 2,
        "description": "Ultra-Reliable Low-Latency",
        "default_bandwidth_mbps": 50,
        "latency_target_ms": 1,
        "priority": 1,
        "reliability": 0.99999,
    },
    "mMTC": {
        "sst": 3,
        "description": "Massive Machine Type Communications",
        "default_bandwidth_mbps": 10,
        "latency_target_ms": 100,
        "priority": 8,
        "reliability": 0.95,
    },
}

# =============================================================================
# QoS PROFILES (3GPP TS 23.501 - 5QI Values)
# =============================================================================
QOS_PROFILES = {
    "conversational_voice": {"5qi": 1, "priority": 20, "delay_budget_ms": 100, "error_rate": 1e-2},
    "live_video": {"5qi": 2, "priority": 40, "delay_budget_ms": 150, "error_rate": 1e-3},
    "real_time_gaming": {"5qi": 3, "priority": 30, "delay_budget_ms": 50, "error_rate": 1e-3},
    "video_buffered": {"5qi": 4, "priority": 50, "delay_budget_ms": 300, "error_rate": 1e-6},
    "mission_critical": {"5qi": 5, "priority": 10, "delay_budget_ms": 100, "error_rate": 1e-6},
    "tcp_default": {"5qi": 9, "priority": 90, "delay_budget_ms": 300, "error_rate": 1e-6},
}

# =============================================================================
# KPI THRESHOLDS
# =============================================================================
KPI_THRESHOLDS = {
    "latency_ms": {"target": 50, "warning": 80, "critical": 100},
    "throughput_mbps": {"target": 100, "warning": 60, "critical": 30},
    "packet_loss_percent": {"target": 0.01, "warning": 0.1, "critical": 1.0},
    "cell_load_percent": {"target": 70, "warning": 85, "critical": 95},
    "energy_efficiency": {"target": 0.8, "warning": 0.6, "critical": 0.4},
}

# =============================================================================
# STRATEGY CONFIGURATION
# =============================================================================
STRATEGY_CONFIG = {
    "num_strategies": 3,              # Number of strategies to generate
    "strategy_types": [
        "conservative",               # Minimize resource usage, maintain SLA
        "balanced",                   # Balance performance and resources
        "aggressive",                 # Maximize performance, higher resource usage
    ],
    "evaluation_metrics": [
        "qos_score",
        "resource_efficiency",
        "resilience_score",
        "energy_score",
        "cost_score",
    ],
    "metric_weights": {
        "qos_score": 0.35,
        "resource_efficiency": 0.20,
        "resilience_score": 0.25,
        "energy_score": 0.10,
        "cost_score": 0.10,
    },
}

# =============================================================================
# CHAOS/FAILURE INJECTION CONFIGURATION
# =============================================================================
CHAOS_CONFIG = {
    "enabled": True,
    "failure_types": [
        "cell_failure",
        "user_spike",
        "bandwidth_degradation",
        "latency_spike",
        "packet_loss_burst",
        "power_outage",
        "interference",
    ],
    "failure_probability": 0.15,      # Probability of failure per simulation step
    "failure_duration_range": (5, 30), # Duration in simulation seconds
    "cascade_probability": 0.1,       # Probability of cascading failures
}

# =============================================================================
# EVALUATION CONFIGURATION
# =============================================================================
EVALUATION_CONFIG = {
    "confidence_threshold": 0.7,      # Minimum confidence to recommend deployment
    "min_simulation_runs": 3,         # Minimum runs for statistical significance
    "outlier_removal": True,          # Remove outlier results
    "comparison_method": "weighted_average",  # How to compare strategies
}

# =============================================================================
# AGENT CONFIGURATION
# =============================================================================
AGENT_CONFIG = {
    "verbose": True,
    "max_iterations": 10,
    "temperature": 0.7,
}

# =============================================================================
# EVENT PROFILES FOR SIMULATION
# =============================================================================
EVENT_PROFILES = {
    "stadium_event": {
        "user_multiplier": 5.0,
        "load_increase": 0.30,
        "latency_factor": 1.5,
        "duration_hours": 4,
    },
    "concert": {
        "user_multiplier": 4.0,
        "load_increase": 0.25,
        "latency_factor": 1.4,
        "duration_hours": 3,
    },
    "emergency": {
        "user_multiplier": 1.2,
        "load_increase": 0.10,
        "latency_factor": 0.5,  # Lower latency required
        "duration_hours": 2,
    },
    "iot_deployment": {
        "user_multiplier": 10.0,
        "load_increase": 0.20,
        "latency_factor": 1.2,
        "duration_hours": 24,
    },
    "normal": {
        "user_multiplier": 1.0,
        "load_increase": 0.0,
        "latency_factor": 1.0,
        "duration_hours": 24,
    },
}
