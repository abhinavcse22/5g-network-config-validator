"""
5G Digital Twin - Network Model
Data classes representing the 5G-Advanced network state
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime
import uuid


@dataclass
class NetworkSlice:
    """Represents a 5G network slice"""
    slice_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    slice_type: str = "eMBB"  # eMBB, URLLC, mMTC
    sst: int = 1  # Slice/Service Type
    allocated_bandwidth_mbps: float = 100.0
    latency_target_ms: float = 50.0
    priority: int = 5
    reliability_target: float = 0.99
    max_users: int = 1000
    current_users: int = 0
    active: bool = True
    created_at: datetime = field(default_factory=datetime.now)

    def utilization(self) -> float:
        """Calculate slice utilization percentage"""
        if self.max_users == 0:
            return 0.0
        return (self.current_users / self.max_users) * 100

    def to_dict(self) -> Dict:
        return {
            "slice_id": self.slice_id,
            "slice_type": self.slice_type,
            "sst": self.sst,
            "allocated_bandwidth_mbps": self.allocated_bandwidth_mbps,
            "latency_target_ms": self.latency_target_ms,
            "priority": self.priority,
            "reliability_target": self.reliability_target,
            "max_users": self.max_users,
            "current_users": self.current_users,
            "active": self.active,
            "utilization_percent": self.utilization(),
        }


@dataclass
class NetworkMetrics:
    """Real-time network performance metrics"""
    timestamp: datetime = field(default_factory=datetime.now)

    # Performance metrics
    throughput_mbps: float = 100.0
    latency_ms: float = 20.0
    jitter_ms: float = 2.0
    packet_loss_percent: float = 0.01

    # Capacity metrics
    connected_users: int = 500
    cell_load_percent: float = 50.0
    active_cells: int = 20
    active_slices: int = 3

    # Resource metrics
    bandwidth_utilization_percent: float = 60.0
    spectrum_efficiency: float = 5.0  # bits/Hz

    # Energy metrics
    energy_consumption_kwh: float = 100.0
    energy_efficiency: float = 0.8  # performance per watt

    # Quality metrics
    handover_success_rate: float = 0.99
    call_drop_rate: float = 0.001

    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "throughput_mbps": self.throughput_mbps,
            "latency_ms": self.latency_ms,
            "jitter_ms": self.jitter_ms,
            "packet_loss_percent": self.packet_loss_percent,
            "connected_users": self.connected_users,
            "cell_load_percent": self.cell_load_percent,
            "active_cells": self.active_cells,
            "active_slices": self.active_slices,
            "bandwidth_utilization_percent": self.bandwidth_utilization_percent,
            "spectrum_efficiency": self.spectrum_efficiency,
            "energy_consumption_kwh": self.energy_consumption_kwh,
            "energy_efficiency": self.energy_efficiency,
            "handover_success_rate": self.handover_success_rate,
            "call_drop_rate": self.call_drop_rate,
        }

    def health_score(self) -> float:
        """Calculate overall network health score (0-100)"""
        score = 100.0

        # Latency penalties
        if self.latency_ms > 100:
            score -= 30
        elif self.latency_ms > 80:
            score -= 20
        elif self.latency_ms > 50:
            score -= 10

        # Throughput penalties
        if self.throughput_mbps < 30:
            score -= 30
        elif self.throughput_mbps < 60:
            score -= 20
        elif self.throughput_mbps < 80:
            score -= 10

        # Cell load penalties
        if self.cell_load_percent > 95:
            score -= 25
        elif self.cell_load_percent > 85:
            score -= 15
        elif self.cell_load_percent > 70:
            score -= 5

        # Packet loss penalties
        if self.packet_loss_percent > 1.0:
            score -= 20
        elif self.packet_loss_percent > 0.1:
            score -= 10

        return max(0, min(100, score))


@dataclass
class CellState:
    """Represents a single cell/base station state"""
    cell_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    location: tuple = (0.0, 0.0)  # (latitude, longitude)
    active: bool = True
    load_percent: float = 50.0
    connected_users: int = 100
    max_capacity: int = 200
    power_level_dbm: float = 43.0
    frequency_band: str = "n78"
    bandwidth_mhz: float = 100.0

    def to_dict(self) -> Dict:
        return {
            "cell_id": self.cell_id,
            "location": self.location,
            "active": self.active,
            "load_percent": self.load_percent,
            "connected_users": self.connected_users,
            "max_capacity": self.max_capacity,
            "power_level_dbm": self.power_level_dbm,
            "frequency_band": self.frequency_band,
            "bandwidth_mhz": self.bandwidth_mhz,
        }


@dataclass
class NetworkState:
    """Complete network state at a point in time"""
    timestamp: datetime = field(default_factory=datetime.now)
    simulation_time_seconds: float = 0.0

    # Network components
    slices: List[NetworkSlice] = field(default_factory=list)
    cells: List[CellState] = field(default_factory=list)
    metrics: NetworkMetrics = field(default_factory=NetworkMetrics)

    # Configuration applied
    configuration_id: str = ""
    strategy_id: str = ""

    # Event state
    active_event: Optional[str] = None
    event_start_time: Optional[datetime] = None

    # Failure state
    active_failures: List[Dict] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "simulation_time_seconds": self.simulation_time_seconds,
            "slices": [s.to_dict() for s in self.slices],
            "cells": [c.to_dict() for c in self.cells],
            "metrics": self.metrics.to_dict(),
            "configuration_id": self.configuration_id,
            "strategy_id": self.strategy_id,
            "active_event": self.active_event,
            "active_failures": self.active_failures,
            "health_score": self.metrics.health_score(),
        }

    def clone(self) -> 'NetworkState':
        """Create a deep copy of the network state for parallel simulation"""
        import copy
        return copy.deepcopy(self)


@dataclass
class SimulationResult:
    """Results from a single simulation run"""
    simulation_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    strategy_id: str = ""
    strategy_name: str = ""

    # Time tracking
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    duration_seconds: float = 0.0
    simulated_time_minutes: float = 0.0

    # Metrics history
    metrics_history: List[Dict] = field(default_factory=list)

    # Aggregated results
    avg_throughput_mbps: float = 0.0
    avg_latency_ms: float = 0.0
    avg_cell_load_percent: float = 0.0
    max_latency_ms: float = 0.0
    min_throughput_mbps: float = 0.0
    packet_loss_total: float = 0.0

    # Failure handling
    failures_encountered: int = 0
    failures_recovered: int = 0
    recovery_time_avg_seconds: float = 0.0

    # Scores
    qos_score: float = 0.0
    resource_efficiency_score: float = 0.0
    resilience_score: float = 0.0
    energy_score: float = 0.0
    overall_score: float = 0.0
    confidence: float = 0.0

    # Status
    completed: bool = False
    success: bool = False
    error_message: str = ""

    def to_dict(self) -> Dict:
        return {
            "simulation_id": self.simulation_id,
            "strategy_id": self.strategy_id,
            "strategy_name": self.strategy_name,
            "duration_seconds": self.duration_seconds,
            "simulated_time_minutes": self.simulated_time_minutes,
            "avg_throughput_mbps": self.avg_throughput_mbps,
            "avg_latency_ms": self.avg_latency_ms,
            "avg_cell_load_percent": self.avg_cell_load_percent,
            "max_latency_ms": self.max_latency_ms,
            "min_throughput_mbps": self.min_throughput_mbps,
            "failures_encountered": self.failures_encountered,
            "failures_recovered": self.failures_recovered,
            "recovery_time_avg_seconds": self.recovery_time_avg_seconds,
            "qos_score": self.qos_score,
            "resource_efficiency_score": self.resource_efficiency_score,
            "resilience_score": self.resilience_score,
            "energy_score": self.energy_score,
            "overall_score": self.overall_score,
            "confidence": self.confidence,
            "completed": self.completed,
            "success": self.success,
            "error_message": self.error_message,
        }
