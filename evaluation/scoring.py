"""
5G Digital Twin - Scoring Engine
Calculates comprehensive scores for simulation results
"""

from typing import Dict, List, Optional
import math

from simulator.network_model import SimulationResult
from config.settings import KPI_THRESHOLDS, STRATEGY_CONFIG, EVALUATION_CONFIG


class ScoringEngine:
    """
    Calculates multi-dimensional scores for simulation results.
    Evaluates QoS, resource efficiency, resilience, energy, and cost.
    """

    def __init__(self, custom_weights: Dict[str, float] = None):
        """
        Initialize scoring engine with optional custom weights.

        Args:
            custom_weights: Custom metric weights (overrides defaults)
        """
        self.weights = custom_weights or STRATEGY_CONFIG["metric_weights"]
        self.thresholds = KPI_THRESHOLDS

    def score_result(self, result: SimulationResult) -> SimulationResult:
        """
        Calculate all scores for a simulation result.

        Args:
            result: SimulationResult to score

        Returns:
            SimulationResult with scores populated
        """
        # Calculate individual scores
        result.qos_score = self._calculate_qos_score(result)
        result.resource_efficiency_score = self._calculate_resource_efficiency(result)
        result.resilience_score = self._calculate_resilience_score(result)
        result.energy_score = self._calculate_energy_score(result)

        # Calculate cost score (placeholder - would need cost data)
        cost_score = self._calculate_cost_score(result)

        # Calculate weighted overall score
        result.overall_score = (
            self.weights["qos_score"] * result.qos_score +
            self.weights["resource_efficiency"] * result.resource_efficiency_score +
            self.weights["resilience_score"] * result.resilience_score +
            self.weights["energy_score"] * result.energy_score +
            self.weights["cost_score"] * cost_score
        )

        # Calculate confidence
        result.confidence = self._calculate_confidence(result)

        return result

    def _calculate_qos_score(self, result: SimulationResult) -> float:
        """
        Calculate QoS score based on latency, throughput, and packet loss.
        Score range: 0-100
        """
        score = 100.0

        # Latency scoring (40% of QoS)
        latency_target = self.thresholds["latency_ms"]["target"]
        latency_critical = self.thresholds["latency_ms"]["critical"]

        if result.avg_latency_ms <= latency_target:
            latency_score = 100
        elif result.avg_latency_ms >= latency_critical:
            latency_score = 0
        else:
            # Linear interpolation
            latency_score = 100 * (1 - (result.avg_latency_ms - latency_target) /
                                   (latency_critical - latency_target))

        # Throughput scoring (40% of QoS)
        throughput_target = self.thresholds["throughput_mbps"]["target"]
        throughput_critical = self.thresholds["throughput_mbps"]["critical"]

        if result.avg_throughput_mbps >= throughput_target:
            throughput_score = 100
        elif result.avg_throughput_mbps <= throughput_critical:
            throughput_score = 0
        else:
            throughput_score = 100 * (result.avg_throughput_mbps - throughput_critical) / \
                              (throughput_target - throughput_critical)

        # Packet loss scoring (20% of QoS)
        packet_loss_target = self.thresholds["packet_loss_percent"]["target"]
        packet_loss_critical = self.thresholds["packet_loss_percent"]["critical"]

        avg_packet_loss = result.packet_loss_total / max(1, len(result.metrics_history))
        if avg_packet_loss <= packet_loss_target:
            packet_loss_score = 100
        elif avg_packet_loss >= packet_loss_critical:
            packet_loss_score = 0
        else:
            packet_loss_score = 100 * (1 - (avg_packet_loss - packet_loss_target) /
                                       (packet_loss_critical - packet_loss_target))

        # Weighted QoS score
        qos_score = (
            0.4 * latency_score +
            0.4 * throughput_score +
            0.2 * packet_loss_score
        )

        # Penalty for max latency spikes
        if result.max_latency_ms > latency_critical * 1.5:
            qos_score *= 0.9  # 10% penalty for severe spikes

        # Penalty for throughput drops
        if result.min_throughput_mbps < throughput_critical:
            qos_score *= 0.9

        return max(0, min(100, qos_score))

    def _calculate_resource_efficiency(self, result: SimulationResult) -> float:
        """
        Calculate resource efficiency score.
        Measures how effectively resources are utilized.
        Score range: 0-100
        """
        if not result.metrics_history:
            return 50.0

        # Calculate average cell load
        avg_load = result.avg_cell_load_percent

        # Optimal load is around 70-80%
        # Too low = wasted resources, too high = risk of overload
        optimal_load = 75
        load_tolerance = 15

        if abs(avg_load - optimal_load) <= load_tolerance:
            load_score = 100
        else:
            deviation = abs(avg_load - optimal_load) - load_tolerance
            load_score = max(0, 100 - deviation * 2)

        # Bandwidth utilization (from metrics if available)
        bandwidth_scores = []
        for m in result.metrics_history:
            bw_util = m.get("bandwidth_utilization_percent", 70)
            # Optimal utilization is 60-80%
            if 60 <= bw_util <= 80:
                bandwidth_scores.append(100)
            elif bw_util < 60:
                bandwidth_scores.append(max(0, bw_util / 60 * 100))
            else:
                bandwidth_scores.append(max(0, 100 - (bw_util - 80) * 2))

        avg_bw_score = sum(bandwidth_scores) / len(bandwidth_scores) if bandwidth_scores else 70

        # Combined efficiency score
        efficiency_score = 0.6 * load_score + 0.4 * avg_bw_score

        return max(0, min(100, efficiency_score))

    def _calculate_resilience_score(self, result: SimulationResult) -> float:
        """
        Calculate resilience score based on failure handling.
        Score range: 0-100
        """
        base_score = 100.0

        # No failures encountered = good baseline
        if result.failures_encountered == 0:
            return 90.0  # Can't prove resilience without failures

        # Recovery rate
        if result.failures_encountered > 0:
            recovery_rate = result.failures_recovered / result.failures_encountered
            recovery_score = recovery_rate * 100
        else:
            recovery_score = 100

        # Recovery time scoring
        if result.recovery_time_avg_seconds > 0:
            # Target recovery time: 10 seconds
            target_recovery = 10
            max_acceptable = 60

            if result.recovery_time_avg_seconds <= target_recovery:
                time_score = 100
            elif result.recovery_time_avg_seconds >= max_acceptable:
                time_score = 0
            else:
                time_score = 100 * (1 - (result.recovery_time_avg_seconds - target_recovery) /
                                    (max_acceptable - target_recovery))
        else:
            time_score = 80  # No recovery needed

        # Impact during failures (measured by metric degradation)
        # Check if metrics stayed within acceptable range during failures
        stability_score = self._calculate_stability_during_failures(result)

        # Combined resilience score
        resilience_score = (
            0.3 * recovery_score +
            0.3 * time_score +
            0.4 * stability_score
        )

        return max(0, min(100, resilience_score))

    def _calculate_stability_during_failures(self, result: SimulationResult) -> float:
        """Calculate how stable the network remained during failures"""
        if not result.metrics_history:
            return 70.0

        # Calculate variance in key metrics
        latencies = [m["latency_ms"] for m in result.metrics_history]
        throughputs = [m["throughput_mbps"] for m in result.metrics_history]

        if len(latencies) < 2:
            return 70.0

        # Calculate coefficient of variation (lower is more stable)
        def cv(values):
            mean = sum(values) / len(values)
            if mean == 0:
                return 0
            variance = sum((x - mean) ** 2 for x in values) / len(values)
            return math.sqrt(variance) / mean

        latency_cv = cv(latencies)
        throughput_cv = cv(throughputs)

        # Target CV is < 0.2 (20% variation)
        # Score decreases as variation increases
        latency_stability = max(0, 100 - latency_cv * 200)
        throughput_stability = max(0, 100 - throughput_cv * 200)

        return (latency_stability + throughput_stability) / 2

    def _calculate_energy_score(self, result: SimulationResult) -> float:
        """
        Calculate energy efficiency score.
        Score range: 0-100
        """
        if not result.metrics_history:
            return 70.0

        # Calculate average energy efficiency
        energy_efficiencies = [
            m.get("energy_efficiency", 0.8)
            for m in result.metrics_history
        ]
        avg_efficiency = sum(energy_efficiencies) / len(energy_efficiencies)

        # Target efficiency is 0.8 or higher
        target = self.thresholds["energy_efficiency"]["target"]
        warning = self.thresholds["energy_efficiency"]["warning"]
        critical = self.thresholds["energy_efficiency"]["critical"]

        if avg_efficiency >= target:
            score = 100
        elif avg_efficiency <= critical:
            score = 0
        else:
            score = 100 * (avg_efficiency - critical) / (target - critical)

        # Bonus for consistent efficiency
        if len(energy_efficiencies) > 1:
            efficiency_variance = sum(
                (e - avg_efficiency) ** 2 for e in energy_efficiencies
            ) / len(energy_efficiencies)

            if efficiency_variance < 0.01:  # Very stable
                score = min(100, score + 5)

        return max(0, min(100, score))

    def _calculate_cost_score(self, result: SimulationResult) -> float:
        """
        Calculate cost efficiency score.
        This is a placeholder - would need actual cost data in production.
        Score range: 0-100
        """
        # Estimate cost based on resource usage
        if not result.metrics_history:
            return 70.0

        # Factors that increase cost:
        # - High cell load (more active cells)
        # - High bandwidth utilization
        # - High energy consumption

        avg_load = result.avg_cell_load_percent
        avg_energy = sum(
            m.get("energy_consumption_kwh", 100)
            for m in result.metrics_history
        ) / len(result.metrics_history)

        # Lower usage = higher cost efficiency score
        load_score = max(0, 100 - avg_load * 0.5)

        # Energy cost component
        energy_baseline = 100  # kWh
        energy_score = max(0, 100 - (avg_energy - energy_baseline) / energy_baseline * 50)

        return (load_score + energy_score) / 2

    def _calculate_confidence(self, result: SimulationResult) -> float:
        """
        Calculate confidence level in the simulation result.
        Based on data quality, consistency, and completeness.
        """
        confidence = 1.0

        # Data completeness
        if len(result.metrics_history) < 100:
            confidence *= 0.8  # Less data = less confidence

        # Result success
        if not result.success:
            confidence *= 0.5

        # Score consistency (if scores are extreme, lower confidence)
        scores = [
            result.qos_score,
            result.resource_efficiency_score,
            result.resilience_score,
            result.energy_score
        ]
        score_variance = sum((s - sum(scores)/4) ** 2 for s in scores) / 4

        if score_variance > 500:  # High variance in scores
            confidence *= 0.9

        # Failure handling
        if result.failures_encountered > 0 and result.failures_recovered == 0:
            confidence *= 0.7

        return min(1.0, max(0.0, confidence))

    def score_multiple(self, results: List[SimulationResult]) -> List[SimulationResult]:
        """Score multiple simulation results"""
        return [self.score_result(result) for result in results]

    def get_score_breakdown(self, result: SimulationResult) -> Dict:
        """Get detailed breakdown of scores"""
        return {
            "overall_score": result.overall_score,
            "confidence": result.confidence,
            "components": {
                "qos_score": {
                    "value": result.qos_score,
                    "weight": self.weights["qos_score"],
                    "weighted_contribution": result.qos_score * self.weights["qos_score"],
                },
                "resource_efficiency": {
                    "value": result.resource_efficiency_score,
                    "weight": self.weights["resource_efficiency"],
                    "weighted_contribution": result.resource_efficiency_score * self.weights["resource_efficiency"],
                },
                "resilience": {
                    "value": result.resilience_score,
                    "weight": self.weights["resilience_score"],
                    "weighted_contribution": result.resilience_score * self.weights["resilience_score"],
                },
                "energy": {
                    "value": result.energy_score,
                    "weight": self.weights["energy_score"],
                    "weighted_contribution": result.energy_score * self.weights["energy_score"],
                },
            },
            "key_metrics": {
                "avg_latency_ms": result.avg_latency_ms,
                "avg_throughput_mbps": result.avg_throughput_mbps,
                "max_latency_ms": result.max_latency_ms,
                "min_throughput_mbps": result.min_throughput_mbps,
                "failures_encountered": result.failures_encountered,
                "failures_recovered": result.failures_recovered,
            },
        }
