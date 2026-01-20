"""
5G Digital Twin - Parallel Simulation Executor
Runs multiple strategy simulations in parallel for comparison
"""

import concurrent.futures
import copy
from datetime import datetime
from typing import Dict, List, Optional, Callable
import threading

from .simulation_engine import SimulationEngine
from .network_model import SimulationResult, NetworkState
from config.settings import SIMULATION_CONFIG


class ParallelSimulator:
    """
    Executes multiple network simulations in parallel to compare
    different configuration strategies.
    """

    def __init__(self, max_workers: int = None):
        """
        Initialize parallel simulator.

        Args:
            max_workers: Maximum number of parallel simulations.
                        Defaults to SIMULATION_CONFIG setting.
        """
        self.max_workers = max_workers or SIMULATION_CONFIG["parallel_simulations"]
        self.results: List[SimulationResult] = []
        self.lock = threading.Lock()
        self.progress_callbacks: List[Callable] = []

    def run_parallel_simulations(
        self,
        strategies: List[Dict],
        base_config: Dict,
        event_type: str = "normal",
        duration_minutes: float = 60,
        inject_failures: bool = True,
        progress_callback: Callable = None
    ) -> List[SimulationResult]:
        """
        Run multiple strategy simulations in parallel.

        Args:
            strategies: List of strategy configurations to test
            base_config: Base network configuration (from intent-based system)
            event_type: Type of event to simulate
            duration_minutes: Duration of each simulation
            inject_failures: Whether to inject random failures
            progress_callback: Function to call with progress updates

        Returns:
            List of SimulationResult objects, one per strategy
        """
        self.results = []

        if progress_callback:
            self.progress_callbacks.append(progress_callback)

        # Create simulation tasks
        tasks = []
        for i, strategy in enumerate(strategies):
            # Merge strategy with base config
            merged_config = self._merge_configs(base_config, strategy)
            merged_config["strategy_id"] = strategy.get("id", f"strategy_{i}")
            merged_config["strategy_name"] = strategy.get("name", f"Strategy {i+1}")

            tasks.append({
                "config": merged_config,
                "event_type": event_type,
                "duration_minutes": duration_minutes,
                "inject_failures": inject_failures,
                "strategy_index": i,
                "total_strategies": len(strategies),
            })

        # Execute in parallel
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(self._run_single_simulation, task): task
                for task in tasks
            }

            for future in concurrent.futures.as_completed(futures):
                task = futures[future]
                try:
                    result = future.result()
                    with self.lock:
                        self.results.append(result)
                except Exception as e:
                    # Create failed result
                    result = SimulationResult(
                        strategy_id=task["config"].get("strategy_id", ""),
                        strategy_name=task["config"].get("strategy_name", ""),
                        completed=True,
                        success=False,
                        error_message=str(e),
                    )
                    with self.lock:
                        self.results.append(result)

        # Sort by strategy index to maintain order
        self.results.sort(key=lambda r: r.strategy_id)

        return self.results

    def _run_single_simulation(self, task: Dict) -> SimulationResult:
        """Run a single simulation with the given configuration"""
        config = task["config"]
        strategy_index = task["strategy_index"]
        total_strategies = task["total_strategies"]

        # Create fresh simulation engine with unique seed
        engine = SimulationEngine(seed=None)

        # Apply configuration
        engine.apply_configuration(config)

        # Start event
        if task["event_type"] != "normal":
            engine.start_event(task["event_type"])

        # Progress callback wrapper
        def internal_progress(progress, metrics):
            overall_progress = (strategy_index + progress / 100) / total_strategies * 100
            for callback in self.progress_callbacks:
                callback(
                    overall_progress,
                    config.get("strategy_name", ""),
                    metrics.to_dict() if hasattr(metrics, 'to_dict') else metrics
                )

        # Run simulation
        result = engine.run_simulation(
            duration_minutes=task["duration_minutes"],
            inject_failures=task["inject_failures"],
            callback=internal_progress if self.progress_callbacks else None
        )

        # Add strategy info to result
        result.strategy_id = config.get("strategy_id", "")
        result.strategy_name = config.get("strategy_name", "")

        return result

    def _merge_configs(self, base_config: Dict, strategy: Dict) -> Dict:
        """Merge strategy overrides with base configuration"""
        merged = copy.deepcopy(base_config)

        # Deep merge strategy settings
        for key, value in strategy.items():
            if key in ["id", "name", "type"]:
                continue  # Skip metadata

            if isinstance(value, dict) and key in merged:
                merged[key] = {**merged.get(key, {}), **value}
            else:
                merged[key] = value

        return merged

    def run_what_if_analysis(
        self,
        base_config: Dict,
        scenarios: List[Dict],
        duration_minutes: float = 30
    ) -> Dict[str, List[SimulationResult]]:
        """
        Run what-if analysis across multiple scenarios.

        Args:
            base_config: Base configuration to test
            scenarios: List of scenario definitions (event types, failure patterns)
            duration_minutes: Duration per scenario

        Returns:
            Dictionary mapping scenario names to results
        """
        results = {}

        for scenario in scenarios:
            scenario_name = scenario.get("name", "Unknown")

            # Create a single strategy from base config
            strategies = [{
                "id": "base_strategy",
                "name": "Current Configuration",
                **scenario.get("modifications", {})
            }]

            # Run simulation for this scenario
            scenario_results = self.run_parallel_simulations(
                strategies=strategies,
                base_config=base_config,
                event_type=scenario.get("event_type", "normal"),
                duration_minutes=duration_minutes,
                inject_failures=scenario.get("inject_failures", True),
            )

            results[scenario_name] = scenario_results

        return results

    def compare_results(self, results: List[SimulationResult] = None) -> Dict:
        """
        Compare simulation results and determine the best strategy.

        Returns:
            Comparison summary with rankings
        """
        results = results or self.results

        if not results:
            return {"error": "No results to compare"}

        successful_results = [r for r in results if r.success]

        if not successful_results:
            return {"error": "No successful simulations"}

        # Rank by overall score
        ranked = sorted(successful_results, key=lambda r: r.overall_score, reverse=True)

        comparison = {
            "total_simulations": len(results),
            "successful_simulations": len(successful_results),
            "winner": ranked[0].to_dict() if ranked else None,
            "rankings": [
                {
                    "rank": i + 1,
                    "strategy_id": r.strategy_id,
                    "strategy_name": r.strategy_name,
                    "overall_score": r.overall_score,
                    "confidence": r.confidence,
                    "avg_latency_ms": r.avg_latency_ms,
                    "avg_throughput_mbps": r.avg_throughput_mbps,
                    "failures_encountered": r.failures_encountered,
                }
                for i, r in enumerate(ranked)
            ],
            "comparison_metrics": self._calculate_comparison_metrics(successful_results),
        }

        return comparison

    def _calculate_comparison_metrics(self, results: List[SimulationResult]) -> Dict:
        """Calculate comparative metrics across results"""
        if not results:
            return {}

        return {
            "latency": {
                "best": min(r.avg_latency_ms for r in results),
                "worst": max(r.avg_latency_ms for r in results),
                "spread": max(r.avg_latency_ms for r in results) - min(r.avg_latency_ms for r in results),
            },
            "throughput": {
                "best": max(r.avg_throughput_mbps for r in results),
                "worst": min(r.avg_throughput_mbps for r in results),
                "spread": max(r.avg_throughput_mbps for r in results) - min(r.avg_throughput_mbps for r in results),
            },
            "resilience": {
                "most_failures": max(r.failures_encountered for r in results),
                "least_failures": min(r.failures_encountered for r in results),
                "best_recovery": min((r.recovery_time_avg_seconds for r in results if r.recovery_time_avg_seconds > 0), default=0),
            },
        }

    def get_results(self) -> List[SimulationResult]:
        """Get all simulation results"""
        return self.results

    def clear_results(self):
        """Clear stored results"""
        self.results = []
        self.progress_callbacks = []
