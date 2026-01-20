"""
5G Digital Twin - Chaos Engineering Scenarios
Predefined failure scenarios for testing network resilience
"""

FAILURE_SCENARIOS = {
    "cell_failure_single": {
        "name": "Single Cell Failure",
        "description": "Simulate failure of a single cell/base station",
        "type": "cell_failure",
        "severity": "medium",
        "parameters": {
            "num_cells_affected": 1,
            "failure_duration_seconds": 30,
            "cascade_probability": 0.0,
        },
        "expected_impact": {
            "capacity_reduction_percent": 5,
            "latency_increase_factor": 1.2,
            "affected_users_percent": 5,
        },
    },

    "cell_failure_multiple": {
        "name": "Multiple Cell Failure",
        "description": "Simulate coordinated failure of multiple cells",
        "type": "cell_failure",
        "severity": "high",
        "parameters": {
            "num_cells_affected": 5,
            "failure_duration_seconds": 60,
            "cascade_probability": 0.2,
        },
        "expected_impact": {
            "capacity_reduction_percent": 25,
            "latency_increase_factor": 1.8,
            "affected_users_percent": 25,
        },
    },

    "user_spike_moderate": {
        "name": "Moderate User Spike",
        "description": "Sudden increase in connected users",
        "type": "user_spike",
        "severity": "medium",
        "parameters": {
            "user_multiplier": 2.0,
            "spike_duration_seconds": 120,
            "ramp_up_seconds": 10,
        },
        "expected_impact": {
            "load_increase_percent": 30,
            "latency_increase_factor": 1.4,
            "throughput_decrease_percent": 15,
        },
    },

    "user_spike_extreme": {
        "name": "Extreme User Spike",
        "description": "Major surge in connected users (event scenario)",
        "type": "user_spike",
        "severity": "critical",
        "parameters": {
            "user_multiplier": 5.0,
            "spike_duration_seconds": 180,
            "ramp_up_seconds": 30,
        },
        "expected_impact": {
            "load_increase_percent": 70,
            "latency_increase_factor": 2.5,
            "throughput_decrease_percent": 40,
        },
    },

    "bandwidth_degradation_gradual": {
        "name": "Gradual Bandwidth Degradation",
        "description": "Slow degradation of available bandwidth",
        "type": "bandwidth_degradation",
        "severity": "low",
        "parameters": {
            "degradation_percent": 20,
            "degradation_duration_seconds": 300,
            "recovery_rate_percent_per_second": 1,
        },
        "expected_impact": {
            "throughput_decrease_percent": 20,
            "latency_increase_factor": 1.2,
        },
    },

    "bandwidth_degradation_sudden": {
        "name": "Sudden Bandwidth Degradation",
        "description": "Rapid loss of available bandwidth",
        "type": "bandwidth_degradation",
        "severity": "high",
        "parameters": {
            "degradation_percent": 50,
            "degradation_duration_seconds": 60,
            "recovery_rate_percent_per_second": 2,
        },
        "expected_impact": {
            "throughput_decrease_percent": 50,
            "latency_increase_factor": 2.0,
        },
    },

    "latency_spike": {
        "name": "Latency Spike",
        "description": "Sudden increase in network latency",
        "type": "latency_spike",
        "severity": "medium",
        "parameters": {
            "latency_multiplier": 3.0,
            "spike_duration_seconds": 45,
            "jitter_increase_factor": 2.0,
        },
        "expected_impact": {
            "latency_increase_factor": 3.0,
            "qos_degradation_percent": 30,
        },
    },

    "packet_loss_burst": {
        "name": "Packet Loss Burst",
        "description": "Sudden increase in packet loss",
        "type": "packet_loss_burst",
        "severity": "medium",
        "parameters": {
            "packet_loss_percent": 5.0,
            "burst_duration_seconds": 30,
        },
        "expected_impact": {
            "packet_loss_increase_percent": 5,
            "retransmission_increase_percent": 20,
        },
    },

    "interference_moderate": {
        "name": "Moderate Interference",
        "description": "Increased interference from adjacent cells or external sources",
        "type": "interference",
        "severity": "medium",
        "parameters": {
            "interference_level": "moderate",
            "affected_cells_percent": 30,
            "duration_seconds": 120,
        },
        "expected_impact": {
            "throughput_decrease_percent": 25,
            "latency_increase_factor": 1.3,
            "error_rate_increase_factor": 2.0,
        },
    },

    "power_outage_partial": {
        "name": "Partial Power Outage",
        "description": "Power failure affecting subset of network",
        "type": "power_outage",
        "severity": "high",
        "parameters": {
            "affected_cells_percent": 20,
            "outage_duration_seconds": 90,
            "backup_power_available": True,
        },
        "expected_impact": {
            "capacity_reduction_percent": 20,
            "latency_increase_factor": 1.5,
        },
    },

    "cascading_failure": {
        "name": "Cascading Failure",
        "description": "Failure that propagates through network components",
        "type": "cascading_failure",
        "severity": "critical",
        "parameters": {
            "initial_failure_type": "cell_failure",
            "cascade_probability": 0.5,
            "max_cascade_depth": 3,
            "total_duration_seconds": 180,
        },
        "expected_impact": {
            "capacity_reduction_percent": 40,
            "latency_increase_factor": 3.0,
            "affected_users_percent": 50,
        },
    },

    "slice_isolation_breach": {
        "name": "Slice Isolation Breach",
        "description": "Traffic leakage between network slices",
        "type": "slice_breach",
        "severity": "high",
        "parameters": {
            "affected_slices": ["eMBB", "URLLC"],
            "breach_duration_seconds": 60,
            "traffic_leakage_percent": 10,
        },
        "expected_impact": {
            "qos_degradation_percent": 20,
            "isolation_violation": True,
        },
    },
}


# Scenario combinations for comprehensive testing
SCENARIO_SUITES = {
    "basic": [
        "cell_failure_single",
        "user_spike_moderate",
        "latency_spike",
    ],
    "standard": [
        "cell_failure_single",
        "cell_failure_multiple",
        "user_spike_moderate",
        "bandwidth_degradation_gradual",
        "latency_spike",
        "packet_loss_burst",
    ],
    "comprehensive": list(FAILURE_SCENARIOS.keys()),
    "stress_test": [
        "cell_failure_multiple",
        "user_spike_extreme",
        "bandwidth_degradation_sudden",
        "cascading_failure",
    ],
    "event_simulation": [
        "user_spike_extreme",
        "bandwidth_degradation_gradual",
        "interference_moderate",
    ],
}
