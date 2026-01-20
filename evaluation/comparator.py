"""
5G Digital Twin - Strategy Comparator
Compares and ranks simulation results from different strategies
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

from simulator.network_model import SimulationResult
from .scoring import ScoringEngine
from config.settings import EVALUATION_CONFIG


@dataclass
class ComparisonResult:
    """Result of strategy comparison"""
    winner: SimulationResult
    rankings: List[Dict]
    comparison_summary: Dict
    recommendation: str
    confidence: float
    warnings: List[str]


class StrategyComparator:
    """
    Compares simulation results and determines the best strategy.
    Provides detailed comparison analysis and recommendations.
    """

    def __init__(self, scoring_engine: ScoringEngine = None):
        """Initialize comparator with optional custom scoring engine"""
        self.scoring_engine = scoring_engine or ScoringEngine()
        self.confidence_threshold = EVALUATION_CONFIG["confidence_threshold"]

    def compare(self, results: List[SimulationResult]) -> ComparisonResult:
        """
        Compare simulation results and determine the best strategy.

        Args:
            results: List of simulation results to compare

        Returns:
            ComparisonResult with winner, rankings, and analysis
        """
        if not results:
            return self._empty_result()

        # Score all results
        scored_results = self.scoring_engine.score_multiple(results)

        # Filter successful results
        successful = [r for r in scored_results if r.success]

        if not successful:
            return self._no_success_result(scored_results)

        # Rank by overall score
        ranked = sorted(successful, key=lambda r: r.overall_score, reverse=True)

        # Build rankings
        rankings = self._build_rankings(ranked)

        # Generate comparison summary
        summary = self._generate_summary(ranked)

        # Determine winner and generate recommendation
        winner = ranked[0]
        recommendation = self._generate_recommendation(winner, ranked)

        # Calculate overall confidence
        confidence = self._calculate_comparison_confidence(ranked)

        # Generate warnings
        warnings = self._generate_warnings(ranked, winner)

        return ComparisonResult(
            winner=winner,
            rankings=rankings,
            comparison_summary=summary,
            recommendation=recommendation,
            confidence=confidence,
            warnings=warnings
        )

    def _build_rankings(self, ranked_results: List[SimulationResult]) -> List[Dict]:
        """Build detailed rankings list"""
        rankings = []

        for i, result in enumerate(ranked_results):
            ranking = {
                "rank": i + 1,
                "strategy_id": result.strategy_id,
                "strategy_name": result.strategy_name,
                "overall_score": round(result.overall_score, 2),
                "confidence": round(result.confidence, 2),
                "scores": {
                    "qos": round(result.qos_score, 2),
                    "efficiency": round(result.resource_efficiency_score, 2),
                    "resilience": round(result.resilience_score, 2),
                    "energy": round(result.energy_score, 2),
                },
                "key_metrics": {
                    "latency_ms": round(result.avg_latency_ms, 2),
                    "throughput_mbps": round(result.avg_throughput_mbps, 2),
                    "cell_load_percent": round(result.avg_cell_load_percent, 2),
                },
                "reliability": {
                    "failures": result.failures_encountered,
                    "recovered": result.failures_recovered,
                    "recovery_time_s": round(result.recovery_time_avg_seconds, 2),
                },
            }

            # Add comparison to leader (if not the leader)
            if i > 0:
                leader = ranked_results[0]
                ranking["vs_leader"] = {
                    "score_diff": round(leader.overall_score - result.overall_score, 2),
                    "latency_diff_ms": round(result.avg_latency_ms - leader.avg_latency_ms, 2),
                    "throughput_diff_mbps": round(leader.avg_throughput_mbps - result.avg_throughput_mbps, 2),
                }

            rankings.append(ranking)

        return rankings

    def _generate_summary(self, ranked_results: List[SimulationResult]) -> Dict:
        """Generate comparison summary statistics"""
        if not ranked_results:
            return {}

        scores = [r.overall_score for r in ranked_results]
        latencies = [r.avg_latency_ms for r in ranked_results]
        throughputs = [r.avg_throughput_mbps for r in ranked_results]

        return {
            "total_strategies": len(ranked_results),
            "score_spread": {
                "best": round(max(scores), 2),
                "worst": round(min(scores), 2),
                "range": round(max(scores) - min(scores), 2),
                "average": round(sum(scores) / len(scores), 2),
            },
            "latency_comparison": {
                "best_ms": round(min(latencies), 2),
                "worst_ms": round(max(latencies), 2),
                "improvement_potential_ms": round(max(latencies) - min(latencies), 2),
            },
            "throughput_comparison": {
                "best_mbps": round(max(throughputs), 2),
                "worst_mbps": round(min(throughputs), 2),
                "improvement_potential_mbps": round(max(throughputs) - min(throughputs), 2),
            },
            "resilience_summary": {
                "total_failures_tested": sum(r.failures_encountered for r in ranked_results),
                "total_recoveries": sum(r.failures_recovered for r in ranked_results),
                "best_recovery_strategy": min(
                    ranked_results,
                    key=lambda r: r.recovery_time_avg_seconds if r.recovery_time_avg_seconds > 0 else float('inf')
                ).strategy_name,
            },
        }

    def _generate_recommendation(
        self,
        winner: SimulationResult,
        all_results: List[SimulationResult]
    ) -> str:
        """Generate human-readable recommendation"""
        parts = []

        # Winner announcement
        parts.append(f"**Recommended Strategy: {winner.strategy_name}**")
        parts.append(f"Overall Score: {winner.overall_score:.1f}/100 (Confidence: {winner.confidence:.0%})")

        # Key strengths
        strengths = []
        if winner.qos_score >= 80:
            strengths.append("excellent QoS performance")
        if winner.resilience_score >= 80:
            strengths.append("high resilience")
        if winner.energy_score >= 80:
            strengths.append("energy efficient")
        if winner.resource_efficiency_score >= 80:
            strengths.append("resource efficient")

        if strengths:
            parts.append(f"Key Strengths: {', '.join(strengths)}")

        # Performance highlights
        parts.append(f"Expected Performance: {winner.avg_latency_ms:.1f}ms latency, "
                    f"{winner.avg_throughput_mbps:.1f} Mbps throughput")

        # Comparison context
        if len(all_results) > 1:
            runner_up = all_results[1]
            score_margin = winner.overall_score - runner_up.overall_score
            if score_margin < 5:
                parts.append(f"Note: Close competition with {runner_up.strategy_name} "
                           f"(margin: {score_margin:.1f} points)")
            elif score_margin > 20:
                parts.append(f"Clear winner with {score_margin:.1f} point margin over alternatives")

        # Confidence note
        if winner.confidence < self.confidence_threshold:
            parts.append(f"⚠️ Lower confidence ({winner.confidence:.0%}) - consider additional testing")

        return "\n".join(parts)

    def _calculate_comparison_confidence(self, results: List[SimulationResult]) -> float:
        """Calculate overall confidence in comparison results"""
        if not results:
            return 0.0

        # Average confidence of all results
        avg_confidence = sum(r.confidence for r in results) / len(results)

        # Reduce confidence if results are too close
        if len(results) > 1:
            scores = [r.overall_score for r in results]
            score_spread = max(scores) - min(scores)
            if score_spread < 5:
                avg_confidence *= 0.8  # Results are very close

        # Reduce confidence if too few simulations
        if len(results) < EVALUATION_CONFIG["min_simulation_runs"]:
            avg_confidence *= 0.7

        return min(1.0, avg_confidence)

    def _generate_warnings(
        self,
        results: List[SimulationResult],
        winner: SimulationResult
    ) -> List[str]:
        """Generate warning messages for the comparison"""
        warnings = []

        # Low confidence warning
        if winner.confidence < self.confidence_threshold:
            warnings.append(
                f"Winner confidence ({winner.confidence:.0%}) is below threshold "
                f"({self.confidence_threshold:.0%}). Consider running more simulations."
            )

        # Close competition warning
        if len(results) > 1:
            runner_up = results[1]
            margin = winner.overall_score - runner_up.overall_score
            if margin < 3:
                warnings.append(
                    f"Very close results: only {margin:.1f} point difference with "
                    f"{runner_up.strategy_name}. Results may vary in practice."
                )

        # Performance concern warnings
        if winner.avg_latency_ms > 80:
            warnings.append(
                f"Latency ({winner.avg_latency_ms:.1f}ms) exceeds warning threshold. "
                "May need optimization for latency-sensitive applications."
            )

        if winner.avg_throughput_mbps < 60:
            warnings.append(
                f"Throughput ({winner.avg_throughput_mbps:.1f} Mbps) is below target. "
                "Consider more aggressive resource allocation."
            )

        # Resilience warning
        if winner.failures_encountered > 0 and winner.failures_recovered < winner.failures_encountered:
            unrecovered = winner.failures_encountered - winner.failures_recovered
            warnings.append(
                f"{unrecovered} failure(s) were not recovered during simulation. "
                "Review failure handling configuration."
            )

        return warnings

    def _empty_result(self) -> ComparisonResult:
        """Return empty result when no data available"""
        return ComparisonResult(
            winner=None,
            rankings=[],
            comparison_summary={"error": "No results to compare"},
            recommendation="No strategies were provided for comparison.",
            confidence=0.0,
            warnings=["No simulation results available for comparison."]
        )

    def _no_success_result(self, results: List[SimulationResult]) -> ComparisonResult:
        """Return result when all simulations failed"""
        errors = [r.error_message for r in results if r.error_message]
        return ComparisonResult(
            winner=None,
            rankings=[],
            comparison_summary={"error": "All simulations failed", "errors": errors},
            recommendation="All strategy simulations failed. Review configurations and retry.",
            confidence=0.0,
            warnings=[f"All {len(results)} simulations failed. Errors: {'; '.join(errors[:3])}"]
        )

    def get_detailed_comparison(
        self,
        results: List[SimulationResult],
        metric: str = "all"
    ) -> Dict:
        """
        Get detailed metric-by-metric comparison.

        Args:
            results: Simulation results to compare
            metric: Specific metric to compare or "all"

        Returns:
            Detailed comparison data
        """
        if not results:
            return {"error": "No results"}

        # Score all results first
        scored = self.scoring_engine.score_multiple(results)

        comparison = {
            "strategies": [r.strategy_name for r in scored],
        }

        if metric in ["all", "latency"]:
            comparison["latency"] = {
                "values": [r.avg_latency_ms for r in scored],
                "best": min(r.strategy_name for r in scored
                           if r.avg_latency_ms == min(s.avg_latency_ms for s in scored)),
                "unit": "ms",
            }

        if metric in ["all", "throughput"]:
            comparison["throughput"] = {
                "values": [r.avg_throughput_mbps for r in scored],
                "best": max(r.strategy_name for r in scored
                           if r.avg_throughput_mbps == max(s.avg_throughput_mbps for s in scored)),
                "unit": "Mbps",
            }

        if metric in ["all", "resilience"]:
            comparison["resilience"] = {
                "scores": [r.resilience_score for r in scored],
                "failures": [r.failures_encountered for r in scored],
                "recoveries": [r.failures_recovered for r in scored],
            }

        if metric in ["all", "efficiency"]:
            comparison["efficiency"] = {
                "scores": [r.resource_efficiency_score for r in scored],
                "cell_loads": [r.avg_cell_load_percent for r in scored],
            }

        if metric in ["all", "energy"]:
            comparison["energy"] = {
                "scores": [r.energy_score for r in scored],
            }

        if metric in ["all", "overall"]:
            comparison["overall"] = {
                "scores": [r.overall_score for r in scored],
                "confidences": [r.confidence for r in scored],
            }

        return comparison
