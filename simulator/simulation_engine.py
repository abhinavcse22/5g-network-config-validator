"""
5G Digital Twin - Simulation Engine
Core engine that simulates 5G-Advanced network behavior over time
"""

import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import copy

from .network_model import (
    NetworkState, NetworkSlice, NetworkMetrics,
    CellState, SimulationResult
)
from config.settings import (
    NETWORK_CONFIG, SLICE_PROFILES, KPI_THRESHOLDS,
    EVENT_PROFILES, CHAOS_CONFIG, SIMULATION_CONFIG
)


class SimulationEngine:
    """
    Core simulation engine for 5G-Advanced network digital twin.
    Simulates network behavior based on configuration and events.
    """

    def __init__(self, seed: Optional[int] = None):
        """Initialize simulation engine with optional random seed"""
        if seed is not None:
            random.seed(seed)

        self.state = NetworkState()
        self.time_step_ms = SIMULATION_CONFIG["time_step_ms"]
        self.acceleration_factor = SIMULATION_CONFIG["acceleration_factor"]

        # Initialize default network
        self._initialize_network()

        # Tracking
        self.metrics_history: List[Dict] = []
        self.failure_history: List[Dict] = []
        self.current_failures: List[Dict] = []

    def _initialize_network(self):
        """Set up initial network state with default configuration"""
        # Create default cells
        num_cells = 20
        for i in range(num_cells):
            cell = CellState(
                cell_id=f"cell_{i:03d}",
                location=(40.7128 + random.uniform(-0.1, 0.1),
                          -74.0060 + random.uniform(-0.1, 0.1)),
                active=True,
                load_percent=random.uniform(30, 60),
                connected_users=random.randint(50, 150),
                max_capacity=NETWORK_CONFIG["max_users_per_cell"],
                frequency_band=random.choice(NETWORK_CONFIG["frequency_bands"]),
            )
            self.state.cells.append(cell)

        # Create default slices
        for slice_type, profile in SLICE_PROFILES.items():
            slice_obj = NetworkSlice(
                slice_type=slice_type,
                sst=profile["sst"],
                allocated_bandwidth_mbps=profile["default_bandwidth_mbps"],
                latency_target_ms=profile["latency_target_ms"],
                priority=profile["priority"],
                reliability_target=profile["reliability"],
                current_users=random.randint(100, 500),
            )
            self.state.slices.append(slice_obj)

        # Initialize metrics
        self.state.metrics = self._calculate_metrics()

    def apply_configuration(self, config: Dict) -> bool:
        """
        Apply a network configuration to the simulation.
        This is the entry point for testing different strategies.
        """
        try:
            self.state.configuration_id = config.get("config_id", "")
            self.state.strategy_id = config.get("strategy_id", "")

            # Apply slice configuration
            if "network_slice" in config:
                slice_config = config["network_slice"]
                slice_type = slice_config.get("type", "eMBB")

                # Find or create the slice
                target_slice = None
                for s in self.state.slices:
                    if s.slice_type == slice_type:
                        target_slice = s
                        break

                if target_slice:
                    target_slice.allocated_bandwidth_mbps = slice_config.get(
                        "allocated_bandwidth", target_slice.allocated_bandwidth_mbps
                    )
                    target_slice.latency_target_ms = slice_config.get(
                        "latency_target", target_slice.latency_target_ms
                    )
                    target_slice.priority = slice_config.get(
                        "priority", target_slice.priority
                    )

            # Apply RAN configuration
            if "ran_configuration" in config:
                ran_config = config["ran_configuration"]
                active_cells = ran_config.get("active_cells", len(self.state.cells))

                # Activate/deactivate cells
                for i, cell in enumerate(self.state.cells):
                    cell.active = i < active_cells

            # Apply resource allocation
            if "resource_allocation" in config:
                res_config = config["resource_allocation"]
                # Adjust bandwidth distribution
                total_bw = res_config.get("total_bandwidth_mbps",
                                          NETWORK_CONFIG["total_bandwidth_mhz"])

            return True

        except Exception as e:
            print(f"Error applying configuration: {e}")
            return False

    def start_event(self, event_type: str):
        """Start simulating a specific event scenario"""
        if event_type in EVENT_PROFILES:
            self.state.active_event = event_type
            self.state.event_start_time = datetime.now()

    def stop_event(self):
        """Stop the current event simulation"""
        self.state.active_event = None
        self.state.event_start_time = None

    def step(self, inject_failures: bool = True) -> NetworkMetrics:
        """
        Advance simulation by one time step.
        Returns updated network metrics.
        """
        # Advance simulation time
        self.state.simulation_time_seconds += self.time_step_ms / 1000.0

        # Apply event effects
        event_modifiers = self._get_event_modifiers()

        # Handle failures
        if inject_failures and CHAOS_CONFIG["enabled"]:
            self._process_failures()

        # Update cell states
        self._update_cells(event_modifiers)

        # Update slice states
        self._update_slices(event_modifiers)

        # Calculate new metrics
        self.state.metrics = self._calculate_metrics()

        # Apply failure effects to metrics
        self._apply_failure_effects()

        # Store in history
        self.metrics_history.append(self.state.metrics.to_dict())

        return self.state.metrics

    def run_simulation(
        self,
        duration_minutes: float = 60,
        inject_failures: bool = True,
        callback=None
    ) -> SimulationResult:
        """
        Run a complete simulation for the specified duration.
        Returns aggregated results.
        """
        result = SimulationResult(
            strategy_id=self.state.strategy_id,
            start_time=datetime.now(),
            simulated_time_minutes=duration_minutes,
        )

        # Calculate number of steps
        duration_seconds = duration_minutes * 60
        num_steps = int(duration_seconds * 1000 / self.time_step_ms)

        # Accelerated simulation - we don't wait real time
        metrics_samples = []

        try:
            for step_num in range(num_steps):
                metrics = self.step(inject_failures=inject_failures)
                metrics_samples.append(metrics.to_dict())

                # Callback for progress updates
                if callback and step_num % 100 == 0:
                    progress = (step_num / num_steps) * 100
                    callback(progress, metrics)

            # Aggregate results
            result = self._aggregate_results(metrics_samples, result)
            result.completed = True
            result.success = True

        except Exception as e:
            result.error_message = str(e)
            result.completed = True
            result.success = False

        result.end_time = datetime.now()
        result.duration_seconds = (result.end_time - result.start_time).total_seconds()

        return result

    def _get_event_modifiers(self) -> Dict:
        """Get modifiers based on active event"""
        if not self.state.active_event:
            return EVENT_PROFILES["normal"]
        return EVENT_PROFILES.get(self.state.active_event, EVENT_PROFILES["normal"])

    def _process_failures(self):
        """Handle failure injection and recovery"""
        # Check for new failures
        if random.random() < CHAOS_CONFIG["failure_probability"] / 10:  # Per step probability
            self._inject_failure()

        # Process existing failures (recovery)
        recovered = []
        for failure in self.current_failures:
            failure["duration_remaining"] -= self.time_step_ms / 1000.0
            if failure["duration_remaining"] <= 0:
                recovered.append(failure)

        for failure in recovered:
            self.current_failures.remove(failure)
            self.failure_history.append({
                **failure,
                "recovered_at": datetime.now().isoformat(),
                "status": "recovered"
            })

        self.state.active_failures = self.current_failures.copy()

    def _inject_failure(self):
        """Inject a random failure into the network"""
        failure_type = random.choice(CHAOS_CONFIG["failure_types"])
        duration = random.uniform(*CHAOS_CONFIG["failure_duration_range"])

        failure = {
            "id": f"failure_{len(self.failure_history):04d}",
            "type": failure_type,
            "started_at": datetime.now().isoformat(),
            "duration_remaining": duration,
            "severity": random.choice(["low", "medium", "high"]),
            "affected_component": self._get_affected_component(failure_type),
        }

        self.current_failures.append(failure)

        # Check for cascade
        if random.random() < CHAOS_CONFIG["cascade_probability"]:
            self._inject_failure()  # Recursive cascade

    def _get_affected_component(self, failure_type: str) -> str:
        """Determine which component is affected by the failure"""
        if failure_type == "cell_failure":
            if self.state.cells:
                return random.choice(self.state.cells).cell_id
        elif failure_type in ["bandwidth_degradation", "latency_spike"]:
            if self.state.slices:
                return random.choice(self.state.slices).slice_id
        return "network_wide"

    def _update_cells(self, event_modifiers: Dict):
        """Update cell states based on event and configuration"""
        user_multiplier = event_modifiers.get("user_multiplier", 1.0)
        load_increase = event_modifiers.get("load_increase", 0.0)

        for cell in self.state.cells:
            if not cell.active:
                cell.load_percent = 0
                cell.connected_users = 0
                continue

            # Base variation
            variation = random.uniform(-0.05, 0.05)

            # Apply event effects
            base_users = cell.max_capacity * 0.5
            cell.connected_users = int(
                min(
                    cell.max_capacity,
                    base_users * user_multiplier * (1 + variation)
                )
            )

            cell.load_percent = min(
                100,
                (cell.connected_users / cell.max_capacity * 100) +
                (load_increase * 100) +
                variation * 10
            )

    def _update_slices(self, event_modifiers: Dict):
        """Update slice states based on event and configuration"""
        user_multiplier = event_modifiers.get("user_multiplier", 1.0)

        for slice_obj in self.state.slices:
            if not slice_obj.active:
                slice_obj.current_users = 0
                continue

            variation = random.uniform(-0.05, 0.05)
            base_users = slice_obj.max_users * 0.4

            slice_obj.current_users = int(
                min(
                    slice_obj.max_users,
                    base_users * user_multiplier * (1 + variation)
                )
            )

    def _calculate_metrics(self) -> NetworkMetrics:
        """Calculate network-wide metrics from component states"""
        metrics = NetworkMetrics(timestamp=datetime.now())

        # Aggregate from cells
        active_cells = [c for c in self.state.cells if c.active]
        if active_cells:
            metrics.active_cells = len(active_cells)
            metrics.cell_load_percent = sum(c.load_percent for c in active_cells) / len(active_cells)
            metrics.connected_users = sum(c.connected_users for c in active_cells)

        # Aggregate from slices
        active_slices = [s for s in self.state.slices if s.active]
        metrics.active_slices = len(active_slices)

        # Calculate throughput (inversely related to load)
        load_factor = metrics.cell_load_percent / 100
        base_throughput = NETWORK_CONFIG["base_throughput_mbps"]
        metrics.throughput_mbps = base_throughput * (1 - load_factor * 0.5) * random.uniform(0.95, 1.05)

        # Calculate latency (increases with load)
        base_latency = NETWORK_CONFIG["base_latency_ms"]
        event_mods = self._get_event_modifiers()
        latency_factor = event_mods.get("latency_factor", 1.0)
        metrics.latency_ms = base_latency * (1 + load_factor) * latency_factor * random.uniform(0.95, 1.05)

        # Packet loss increases with load
        metrics.packet_loss_percent = 0.01 * (1 + load_factor * 2) * random.uniform(0.8, 1.2)

        # Jitter
        metrics.jitter_ms = metrics.latency_ms * 0.1 * random.uniform(0.8, 1.2)

        # Energy consumption
        metrics.energy_consumption_kwh = (
            50 + metrics.active_cells * 2 +
            metrics.cell_load_percent * 0.5
        ) * random.uniform(0.95, 1.05)

        # Energy efficiency
        if metrics.energy_consumption_kwh > 0:
            metrics.energy_efficiency = metrics.throughput_mbps / metrics.energy_consumption_kwh

        # Bandwidth utilization
        total_slice_bw = sum(s.allocated_bandwidth_mbps for s in active_slices)
        if total_slice_bw > 0:
            metrics.bandwidth_utilization_percent = (
                metrics.throughput_mbps / total_slice_bw * 100
            ) * random.uniform(0.9, 1.1)

        return metrics

    def _apply_failure_effects(self):
        """Apply effects of active failures to metrics"""
        for failure in self.current_failures:
            severity_multiplier = {"low": 0.1, "medium": 0.3, "high": 0.5}.get(
                failure["severity"], 0.2
            )

            if failure["type"] == "cell_failure":
                # Reduce capacity and increase load on remaining cells
                self.state.metrics.cell_load_percent *= (1 + severity_multiplier)
                self.state.metrics.throughput_mbps *= (1 - severity_multiplier * 0.5)

            elif failure["type"] == "latency_spike":
                self.state.metrics.latency_ms *= (1 + severity_multiplier * 2)

            elif failure["type"] == "bandwidth_degradation":
                self.state.metrics.throughput_mbps *= (1 - severity_multiplier)

            elif failure["type"] == "packet_loss_burst":
                self.state.metrics.packet_loss_percent += severity_multiplier * 2

            elif failure["type"] == "user_spike":
                self.state.metrics.connected_users = int(
                    self.state.metrics.connected_users * (1 + severity_multiplier * 3)
                )
                self.state.metrics.cell_load_percent *= (1 + severity_multiplier)

            elif failure["type"] == "interference":
                self.state.metrics.throughput_mbps *= (1 - severity_multiplier * 0.3)
                self.state.metrics.latency_ms *= (1 + severity_multiplier * 0.5)

        # Clamp values
        self.state.metrics.cell_load_percent = min(100, self.state.metrics.cell_load_percent)
        self.state.metrics.throughput_mbps = max(1, self.state.metrics.throughput_mbps)
        self.state.metrics.packet_loss_percent = min(10, self.state.metrics.packet_loss_percent)

    def _aggregate_results(
        self,
        metrics_samples: List[Dict],
        result: SimulationResult
    ) -> SimulationResult:
        """Aggregate metrics samples into simulation result"""
        if not metrics_samples:
            return result

        result.metrics_history = metrics_samples

        # Calculate averages
        result.avg_throughput_mbps = sum(m["throughput_mbps"] for m in metrics_samples) / len(metrics_samples)
        result.avg_latency_ms = sum(m["latency_ms"] for m in metrics_samples) / len(metrics_samples)
        result.avg_cell_load_percent = sum(m["cell_load_percent"] for m in metrics_samples) / len(metrics_samples)

        # Calculate extremes
        result.max_latency_ms = max(m["latency_ms"] for m in metrics_samples)
        result.min_throughput_mbps = min(m["throughput_mbps"] for m in metrics_samples)
        result.packet_loss_total = sum(m["packet_loss_percent"] for m in metrics_samples)

        # Failure statistics
        result.failures_encountered = len(self.failure_history) + len(self.current_failures)
        result.failures_recovered = len([f for f in self.failure_history if f.get("status") == "recovered"])

        if result.failures_recovered > 0:
            # Estimate average recovery time
            result.recovery_time_avg_seconds = sum(
                CHAOS_CONFIG["failure_duration_range"][1] - f.get("duration_remaining", 0)
                for f in self.failure_history
            ) / result.failures_recovered

        return result

    def get_state(self) -> NetworkState:
        """Get current network state"""
        return self.state

    def reset(self):
        """Reset simulation to initial state"""
        self.state = NetworkState()
        self.metrics_history = []
        self.failure_history = []
        self.current_failures = []
        self._initialize_network()
