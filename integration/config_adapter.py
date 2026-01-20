"""
5G Digital Twin - Configuration Adapter
Adapts configurations from Intent-Based System to Digital Twin format
"""

from typing import Dict, Any, Optional
import json


class ConfigAdapter:
    """
    Adapts network configurations between the Intent-Based System
    and the Digital Twin Simulator.

    This enables seamless integration between the two prototypes:
    - Intent-Based System outputs configurations
    - Digital Twin tests and validates them
    """

    def __init__(self):
        self.default_values = {
            "network_slice": {
                "type": "eMBB",
                "allocated_bandwidth": 100,
                "latency_target": 50,
                "priority": 5,
            },
            "ran_configuration": {
                "active_cells": 20,
                "mimo_mode": "4x4",
                "scheduler": "proportional_fair",
            },
            "qos_parameters": {
                "5qi": 9,
                "packet_delay_budget": 300,
                "error_rate": 1e-6,
            },
        }

    def from_intent_system(self, intent_config: Dict) -> Dict:
        """
        Convert configuration from Intent-Based System format
        to Digital Twin format.

        Args:
            intent_config: Configuration from intent-based system

        Returns:
            Configuration formatted for Digital Twin
        """
        twin_config = {
            "config_id": intent_config.get("config_id", "imported_config"),
            "source": "intent_system",
        }

        # Adapt network slice configuration
        if "network_slice" in intent_config:
            src_slice = intent_config["network_slice"]
            twin_config["network_slice"] = {
                "type": src_slice.get("type", self.default_values["network_slice"]["type"]),
                "sst": src_slice.get("sst", self._get_sst(src_slice.get("type", "eMBB"))),
                "allocated_bandwidth": src_slice.get(
                    "allocated_bandwidth",
                    src_slice.get("bandwidth_mbps",
                    self.default_values["network_slice"]["allocated_bandwidth"])
                ),
                "latency_target": src_slice.get(
                    "latency_target",
                    src_slice.get("latency_target_ms",
                    self.default_values["network_slice"]["latency_target"])
                ),
                "priority": src_slice.get(
                    "priority",
                    self.default_values["network_slice"]["priority"]
                ),
            }

        # Adapt RAN configuration
        if "ran_configuration" in intent_config:
            src_ran = intent_config["ran_configuration"]
            twin_config["ran_configuration"] = {
                "active_cells": src_ran.get(
                    "active_cells",
                    self.default_values["ran_configuration"]["active_cells"]
                ),
                "mimo_mode": src_ran.get(
                    "mimo",
                    src_ran.get("mimo_mode",
                    self.default_values["ran_configuration"]["mimo_mode"])
                ),
                "scheduler": src_ran.get(
                    "scheduler",
                    self.default_values["ran_configuration"]["scheduler"]
                ),
                "carrier_aggregation": src_ran.get("carrier_aggregation", False),
            }

        # Adapt QoS parameters
        if "qos_parameters" in intent_config:
            src_qos = intent_config["qos_parameters"]
            twin_config["qos_parameters"] = {
                "5qi": src_qos.get("5qi", self.default_values["qos_parameters"]["5qi"]),
                "packet_delay_budget": src_qos.get(
                    "packet_delay_budget",
                    self.default_values["qos_parameters"]["packet_delay_budget"]
                ),
                "error_rate": src_qos.get(
                    "packet_error_rate",
                    src_qos.get("error_rate",
                    self.default_values["qos_parameters"]["error_rate"])
                ),
                "resource_type": src_qos.get("resource_type", "Non-GBR"),
            }

        # Pass through any additional fields
        for key in ["event_type", "expected_users", "intent_type"]:
            if key in intent_config:
                twin_config[key] = intent_config[key]

        return twin_config

    def to_intent_system(self, twin_result: Dict) -> Dict:
        """
        Convert Digital Twin simulation results to Intent System format.

        Args:
            twin_result: Results from Digital Twin simulation

        Returns:
            Results formatted for Intent System consumption
        """
        intent_result = {
            "validation_status": "validated" if twin_result.get("success", False) else "failed",
            "simulation_id": twin_result.get("simulation_id", ""),
            "strategy_name": twin_result.get("strategy_name", ""),
        }

        # Convert scores
        intent_result["scores"] = {
            "overall": twin_result.get("overall_score", 0),
            "qos": twin_result.get("qos_score", 0),
            "resilience": twin_result.get("resilience_score", 0),
            "efficiency": twin_result.get("resource_efficiency_score", 0),
        }

        # Convert metrics
        intent_result["predicted_metrics"] = {
            "latency_ms": twin_result.get("avg_latency_ms", 0),
            "throughput_mbps": twin_result.get("avg_throughput_mbps", 0),
            "cell_load_percent": twin_result.get("avg_cell_load_percent", 0),
        }

        # Add confidence
        intent_result["confidence"] = twin_result.get("confidence", 0)

        # Add recommendations
        if "recommendation" in twin_result:
            intent_result["recommendation"] = twin_result["recommendation"]

        return intent_result

    def from_intent_output(self, intent_output: str) -> Dict:
        """
        Parse configuration from Intent System output string.

        Args:
            intent_output: JSON string from Intent System

        Returns:
            Parsed and adapted configuration
        """
        try:
            config = json.loads(intent_output)
            return self.from_intent_system(config)
        except json.JSONDecodeError as e:
            return {"error": f"Failed to parse Intent System output: {e}"}

    def _get_sst(self, slice_type: str) -> int:
        """Get SST value for slice type"""
        sst_mapping = {
            "eMBB": 1,
            "URLLC": 2,
            "mMTC": 3,
        }
        return sst_mapping.get(slice_type, 1)

    def validate_config(self, config: Dict) -> Dict:
        """
        Validate a configuration for completeness.

        Args:
            config: Configuration to validate

        Returns:
            Validation result with any issues found
        """
        issues = []

        # Check required fields
        if "network_slice" not in config:
            issues.append("Missing network_slice configuration")
        else:
            slice_cfg = config["network_slice"]
            if "type" not in slice_cfg:
                issues.append("Missing slice type")
            if "allocated_bandwidth" not in slice_cfg:
                issues.append("Missing allocated_bandwidth")

        # Validate ranges
        if "network_slice" in config:
            slice_cfg = config["network_slice"]
            if slice_cfg.get("allocated_bandwidth", 0) <= 0:
                issues.append("Invalid bandwidth: must be positive")
            if slice_cfg.get("latency_target", 0) <= 0:
                issues.append("Invalid latency target: must be positive")
            if not 1 <= slice_cfg.get("priority", 5) <= 10:
                issues.append("Invalid priority: must be 1-10")

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "config": config,
        }

    def merge_with_defaults(self, config: Dict) -> Dict:
        """
        Merge configuration with default values for missing fields.

        Args:
            config: Partial configuration

        Returns:
            Complete configuration with defaults applied
        """
        merged = {}

        for section, defaults in self.default_values.items():
            if section in config:
                merged[section] = {**defaults, **config[section]}
            else:
                merged[section] = defaults.copy()

        # Pass through non-default fields
        for key, value in config.items():
            if key not in self.default_values:
                merged[key] = value

        return merged
