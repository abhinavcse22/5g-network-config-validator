"""
5G Digital Twin - Strategy Templates
Predefined optimization strategies for different scenarios
"""

STRATEGY_TEMPLATES = {
    "conservative": {
        "id": "conservative",
        "name": "Conservative Strategy",
        "description": "Minimize resource usage while maintaining SLA requirements",
        "type": "conservative",
        "parameters": {
            "resource_allocation": {
                "bandwidth_multiplier": 1.0,
                "cell_activation_threshold": 0.85,  # Activate new cells at 85% load
                "power_reduction_enabled": True,
                "spectrum_efficiency_priority": True,
            },
            "network_slice": {
                "over_provisioning_factor": 1.1,  # 10% buffer
                "priority_adjustment": 0,
            },
            "ran_configuration": {
                "mimo_mode": "4x4",
                "scheduler": "proportional_fair",
                "power_save_mode": True,
            },
            "optimization_goals": {
                "minimize_energy": True,
                "minimize_cost": True,
                "maintain_sla": True,
            },
        },
    },

    "balanced": {
        "id": "balanced",
        "name": "Balanced Strategy",
        "description": "Balance between performance, resources, and cost",
        "type": "balanced",
        "parameters": {
            "resource_allocation": {
                "bandwidth_multiplier": 1.2,
                "cell_activation_threshold": 0.75,
                "power_reduction_enabled": False,
                "spectrum_efficiency_priority": False,
            },
            "network_slice": {
                "over_provisioning_factor": 1.25,  # 25% buffer
                "priority_adjustment": 0,
            },
            "ran_configuration": {
                "mimo_mode": "4x4",
                "scheduler": "weighted_fair",
                "power_save_mode": False,
            },
            "optimization_goals": {
                "minimize_energy": False,
                "minimize_cost": False,
                "maintain_sla": True,
                "optimize_throughput": True,
            },
        },
    },

    "aggressive": {
        "id": "aggressive",
        "name": "Aggressive Strategy",
        "description": "Maximize performance with higher resource allocation",
        "type": "aggressive",
        "parameters": {
            "resource_allocation": {
                "bandwidth_multiplier": 1.5,
                "cell_activation_threshold": 0.60,  # Proactively activate cells
                "power_reduction_enabled": False,
                "spectrum_efficiency_priority": False,
            },
            "network_slice": {
                "over_provisioning_factor": 1.5,  # 50% buffer
                "priority_adjustment": -1,  # Higher priority (lower number)
            },
            "ran_configuration": {
                "mimo_mode": "8x8",
                "scheduler": "strict_priority",
                "power_save_mode": False,
                "carrier_aggregation": True,
            },
            "optimization_goals": {
                "maximize_throughput": True,
                "minimize_latency": True,
                "maintain_sla": True,
            },
        },
    },

    "resilient": {
        "id": "resilient",
        "name": "Resilient Strategy",
        "description": "Focus on fault tolerance and quick recovery",
        "type": "resilient",
        "parameters": {
            "resource_allocation": {
                "bandwidth_multiplier": 1.3,
                "cell_activation_threshold": 0.65,
                "redundancy_factor": 1.5,  # 50% redundancy
                "failover_enabled": True,
            },
            "network_slice": {
                "over_provisioning_factor": 1.4,
                "priority_adjustment": 0,
                "backup_slice_enabled": True,
            },
            "ran_configuration": {
                "mimo_mode": "4x4",
                "scheduler": "weighted_fair",
                "inter_cell_handover_optimization": True,
                "load_balancing_enabled": True,
            },
            "optimization_goals": {
                "maximize_availability": True,
                "minimize_recovery_time": True,
                "maintain_sla": True,
            },
        },
    },

    "energy_efficient": {
        "id": "energy_efficient",
        "name": "Energy Efficient Strategy",
        "description": "Optimize for minimal energy consumption",
        "type": "energy_efficient",
        "parameters": {
            "resource_allocation": {
                "bandwidth_multiplier": 0.9,
                "cell_activation_threshold": 0.90,
                "power_reduction_enabled": True,
                "dynamic_cell_sleep": True,
            },
            "network_slice": {
                "over_provisioning_factor": 1.05,
                "priority_adjustment": 1,  # Slightly lower priority
            },
            "ran_configuration": {
                "mimo_mode": "2x2",
                "scheduler": "proportional_fair",
                "power_save_mode": True,
                "lean_carrier": True,
            },
            "optimization_goals": {
                "minimize_energy": True,
                "maintain_sla": True,
                "carbon_aware": True,
            },
        },
    },

    "latency_optimized": {
        "id": "latency_optimized",
        "name": "Latency Optimized Strategy",
        "description": "Minimize latency for real-time applications",
        "type": "latency_optimized",
        "parameters": {
            "resource_allocation": {
                "bandwidth_multiplier": 1.3,
                "cell_activation_threshold": 0.60,
                "edge_processing_enabled": True,
            },
            "network_slice": {
                "type": "URLLC",
                "over_provisioning_factor": 1.3,
                "priority_adjustment": -2,  # High priority
            },
            "ran_configuration": {
                "mimo_mode": "4x4",
                "scheduler": "strict_priority",
                "mini_slot_enabled": True,
                "preemption_enabled": True,
            },
            "optimization_goals": {
                "minimize_latency": True,
                "minimize_jitter": True,
                "maintain_sla": True,
            },
        },
    },
}


# Event-specific strategy recommendations
EVENT_STRATEGY_MAPPING = {
    "stadium_event": ["aggressive", "resilient"],
    "concert": ["aggressive", "balanced"],
    "emergency": ["latency_optimized", "resilient"],
    "iot_deployment": ["energy_efficient", "conservative"],
    "healthcare": ["latency_optimized", "resilient"],
    "transportation": ["latency_optimized", "resilient"],
    "smart_factory": ["resilient", "balanced"],
    "video_conferencing": ["balanced", "aggressive"],
    "gaming": ["latency_optimized", "aggressive"],
    "normal": ["balanced", "conservative", "energy_efficient"],
}
