"""
5G Digital Twin - Failure Injector
Injects failures into simulations for chaos engineering testing
"""

import random
from datetime import datetime
from typing import Dict, List, Optional, Callable
import uuid

from .scenarios import FAILURE_SCENARIOS, SCENARIO_SUITES
from simulator.network_model import NetworkState, NetworkMetrics


class FailureInjector:
    """
    Injects controlled failures into network simulations.
    Implements chaos engineering principles for 5G networks.
    """

    def __init__(self, seed: Optional[int] = None):
        """
        Initialize failure injector.

        Args:
            seed: Random seed for reproducible failures
        """
        if seed is not None:
            random.seed(seed)

        self.scenarios = FAILURE_SCENARIOS
        self.active_failures: List[Dict] = []
        self.failure_history: List[Dict] = []
        self.callbacks: List[Callable] = []

    def inject_failure(
        self,
        scenario_name: str,
        state: NetworkState
    ) -> Dict:
        """
        Inject a specific failure scenario.

        Args:
            scenario_name: Name of scenario from FAILURE_SCENARIOS
            state: Current network state to affect

        Returns:
            Failure record with details
        """
        if scenario_name not in self.scenarios:
            return {"error": f"Unknown scenario: {scenario_name}"}

        scenario = self.scenarios[scenario_name]

        failure = {
            "id": f"failure_{str(uuid.uuid4())[:8]}",
            "scenario_name": scenario_name,
            "type": scenario["type"],
            "severity": scenario["severity"],
            "parameters": scenario["parameters"].copy(),
            "expected_impact": scenario["expected_impact"].copy(),
            "started_at": datetime.now().isoformat(),
            "duration_remaining": scenario["parameters"].get("failure_duration_seconds",
                                  scenario["parameters"].get("spike_duration_seconds",
                                  scenario["parameters"].get("duration_seconds", 30))),
            "status": "active",
            "actual_impact": {},
        }

        # Apply initial failure effects
        self._apply_failure_effect(failure, state)

        self.active_failures.append(failure)

        # Notify callbacks
        for callback in self.callbacks:
            callback("failure_injected", failure)

        return failure

    def inject_random_failure(
        self,
        state: NetworkState,
        severity_filter: List[str] = None
    ) -> Dict:
        """
        Inject a random failure from available scenarios.

        Args:
            state: Current network state
            severity_filter: Optional list of severities to choose from

        Returns:
            Failure record
        """
        available = list(self.scenarios.keys())

        if severity_filter:
            available = [
                name for name, scenario in self.scenarios.items()
                if scenario["severity"] in severity_filter
            ]

        if not available:
            return {"error": "No matching scenarios available"}

        scenario_name = random.choice(available)
        return self.inject_failure(scenario_name, state)

    def inject_scenario_suite(
        self,
        suite_name: str,
        state: NetworkState,
        interval_seconds: float = 30
    ) -> List[Dict]:
        """
        Inject a predefined suite of scenarios.

        Args:
            suite_name: Name of scenario suite
            state: Current network state
            interval_seconds: Time between failures

        Returns:
            List of failure records
        """
        if suite_name not in SCENARIO_SUITES:
            return [{"error": f"Unknown suite: {suite_name}"}]

        failures = []
        for scenario_name in SCENARIO_SUITES[suite_name]:
            failure = self.inject_failure(scenario_name, state)
            failures.append(failure)

        return failures

    def update(self, state: NetworkState, delta_seconds: float) -> List[Dict]:
        """
        Update active failures (for time progression).

        Args:
            state: Current network state
            delta_seconds: Time elapsed since last update

        Returns:
            List of failures that recovered
        """
        recovered = []

        for failure in self.active_failures[:]:  # Copy to allow modification
            failure["duration_remaining"] -= delta_seconds

            if failure["duration_remaining"] <= 0:
                # Failure has ended
                failure["status"] = "recovered"
                failure["ended_at"] = datetime.now().isoformat()
                self._remove_failure_effect(failure, state)
                recovered.append(failure)
                self.active_failures.remove(failure)
                self.failure_history.append(failure)

                # Notify callbacks
                for callback in self.callbacks:
                    callback("failure_recovered", failure)

        return recovered

    def _apply_failure_effect(self, failure: Dict, state: NetworkState):
        """Apply failure effects to network state"""
        failure_type = failure["type"]
        params = failure["parameters"]
        impact = failure["expected_impact"]

        if failure_type == "cell_failure":
            # Deactivate cells
            num_cells = params.get("num_cells_affected", 1)
            active_cells = [c for c in state.cells if c.active]
            cells_to_fail = random.sample(active_cells, min(num_cells, len(active_cells)))

            for cell in cells_to_fail:
                cell.active = False
                failure["actual_impact"]["failed_cells"] = failure["actual_impact"].get("failed_cells", [])
                failure["actual_impact"]["failed_cells"].append(cell.cell_id)

        elif failure_type == "user_spike":
            multiplier = params.get("user_multiplier", 2.0)
            # Store original values for recovery
            failure["actual_impact"]["original_users"] = state.metrics.connected_users
            state.metrics.connected_users = int(state.metrics.connected_users * multiplier)
            state.metrics.cell_load_percent = min(100, state.metrics.cell_load_percent * multiplier * 0.8)

        elif failure_type == "bandwidth_degradation":
            degradation = params.get("degradation_percent", 20) / 100
            failure["actual_impact"]["original_throughput"] = state.metrics.throughput_mbps
            state.metrics.throughput_mbps *= (1 - degradation)

        elif failure_type == "latency_spike":
            multiplier = params.get("latency_multiplier", 2.0)
            failure["actual_impact"]["original_latency"] = state.metrics.latency_ms
            state.metrics.latency_ms *= multiplier
            state.metrics.jitter_ms *= params.get("jitter_increase_factor", 1.5)

        elif failure_type == "packet_loss_burst":
            loss_increase = params.get("packet_loss_percent", 1.0)
            failure["actual_impact"]["original_packet_loss"] = state.metrics.packet_loss_percent
            state.metrics.packet_loss_percent += loss_increase

        elif failure_type == "interference":
            # Affects throughput and latency
            failure["actual_impact"]["original_throughput"] = state.metrics.throughput_mbps
            failure["actual_impact"]["original_latency"] = state.metrics.latency_ms

            throughput_reduction = impact.get("throughput_decrease_percent", 20) / 100
            latency_factor = impact.get("latency_increase_factor", 1.3)

            state.metrics.throughput_mbps *= (1 - throughput_reduction)
            state.metrics.latency_ms *= latency_factor

        elif failure_type == "power_outage":
            affected_percent = params.get("affected_cells_percent", 20) / 100
            active_cells = [c for c in state.cells if c.active]
            num_to_affect = int(len(active_cells) * affected_percent)
            cells_to_fail = random.sample(active_cells, min(num_to_affect, len(active_cells)))

            failure["actual_impact"]["failed_cells"] = []
            for cell in cells_to_fail:
                cell.active = False
                failure["actual_impact"]["failed_cells"].append(cell.cell_id)

        elif failure_type == "cascading_failure":
            # Start with initial failure type, then cascade
            initial_type = params.get("initial_failure_type", "cell_failure")
            cascade_prob = params.get("cascade_probability", 0.3)
            max_depth = params.get("max_cascade_depth", 3)

            failure["actual_impact"]["cascade_events"] = []

            # Apply initial failure
            self._apply_simple_failure(initial_type, state, failure)

            # Cascade
            for depth in range(max_depth):
                if random.random() < cascade_prob:
                    cascade_type = random.choice(["cell_failure", "latency_spike", "bandwidth_degradation"])
                    self._apply_simple_failure(cascade_type, state, failure)
                    failure["actual_impact"]["cascade_events"].append({
                        "depth": depth + 1,
                        "type": cascade_type
                    })

    def _apply_simple_failure(self, failure_type: str, state: NetworkState, failure: Dict):
        """Apply a simple failure effect (used for cascading)"""
        if failure_type == "cell_failure":
            active_cells = [c for c in state.cells if c.active]
            if active_cells:
                cell = random.choice(active_cells)
                cell.active = False

        elif failure_type == "latency_spike":
            state.metrics.latency_ms *= 1.5

        elif failure_type == "bandwidth_degradation":
            state.metrics.throughput_mbps *= 0.8

    def _remove_failure_effect(self, failure: Dict, state: NetworkState):
        """Remove failure effects from network state (recovery)"""
        failure_type = failure["type"]
        actual = failure.get("actual_impact", {})

        if failure_type == "cell_failure":
            # Reactivate failed cells
            failed_cells = actual.get("failed_cells", [])
            for cell in state.cells:
                if cell.cell_id in failed_cells:
                    cell.active = True

        elif failure_type == "user_spike":
            if "original_users" in actual:
                state.metrics.connected_users = actual["original_users"]
                # Gradually restore load
                state.metrics.cell_load_percent = min(100,
                    state.metrics.cell_load_percent * 0.6)

        elif failure_type == "bandwidth_degradation":
            if "original_throughput" in actual:
                state.metrics.throughput_mbps = actual["original_throughput"]

        elif failure_type == "latency_spike":
            if "original_latency" in actual:
                state.metrics.latency_ms = actual["original_latency"]

        elif failure_type == "packet_loss_burst":
            if "original_packet_loss" in actual:
                state.metrics.packet_loss_percent = actual["original_packet_loss"]

        elif failure_type == "interference":
            if "original_throughput" in actual:
                state.metrics.throughput_mbps = actual["original_throughput"]
            if "original_latency" in actual:
                state.metrics.latency_ms = actual["original_latency"]

        elif failure_type == "power_outage":
            failed_cells = actual.get("failed_cells", [])
            for cell in state.cells:
                if cell.cell_id in failed_cells:
                    cell.active = True

    def get_active_failures(self) -> List[Dict]:
        """Get list of currently active failures"""
        return self.active_failures.copy()

    def get_failure_history(self) -> List[Dict]:
        """Get history of all failures"""
        return self.failure_history.copy()

    def clear_all_failures(self, state: NetworkState):
        """Clear all active failures and restore network"""
        for failure in self.active_failures[:]:
            self._remove_failure_effect(failure, state)
            failure["status"] = "cleared"
            self.failure_history.append(failure)

        self.active_failures.clear()

    def register_callback(self, callback: Callable):
        """Register a callback for failure events"""
        self.callbacks.append(callback)

    def get_scenario_info(self, scenario_name: str) -> Dict:
        """Get information about a specific scenario"""
        return self.scenarios.get(scenario_name, {"error": "Unknown scenario"})

    def list_scenarios(self, severity: str = None) -> List[Dict]:
        """List available scenarios, optionally filtered by severity"""
        scenarios = []
        for name, scenario in self.scenarios.items():
            if severity is None or scenario["severity"] == severity:
                scenarios.append({
                    "name": name,
                    "display_name": scenario["name"],
                    "description": scenario["description"],
                    "type": scenario["type"],
                    "severity": scenario["severity"],
                })
        return scenarios
