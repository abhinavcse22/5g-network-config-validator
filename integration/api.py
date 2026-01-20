"""
5G Digital Twin - API Interface
Programmatic interface for integration with Intent-Based System
"""

from typing import Dict, List, Any, Optional
import json

from .config_adapter import ConfigAdapter


class DigitalTwinAPI:
    """
    API interface for the Digital Twin Simulator.

    This class provides a clean programmatic interface for:
    - The Intent-Based System to submit configurations for validation
    - External systems to run simulations and get results

    Usage:
        # From Intent-Based System
        api = DigitalTwinAPI()

        # Validate a configuration
        result = api.validate_configuration(config_from_intent_system)

        # Compare strategies
        comparison = api.compare_strategies(base_config, event_type="stadium_event")

        # Get recommendation
        recommendation = api.get_recommendation(intent_data)
    """

    def __init__(self, llm_provider: str = None):
        """
        Initialize the Digital Twin API.

        Args:
            llm_provider: Optional LLM provider (groq, openai, gemini)
        """
        self.adapter = ConfigAdapter()
        self._crew = None
        self._llm_provider = llm_provider

    def _get_crew(self):
        """Lazy initialization of the crew"""
        if self._crew is None:
            from agents.crew import DigitalTwinCrew
            self._crew = DigitalTwinCrew(llm_provider=self._llm_provider)
        return self._crew

    def validate_configuration(
        self,
        config: Dict,
        event_type: str = "normal",
        duration_minutes: float = 10,
        run_chaos_test: bool = False
    ) -> Dict[str, Any]:
        """
        Validate a network configuration through simulation.

        This is the primary integration point for the Intent-Based System.

        Args:
            config: Network configuration (can be in Intent System format)
            event_type: Type of event to simulate
            duration_minutes: Simulation duration
            run_chaos_test: Whether to include failure injection

        Returns:
            Validation results with predicted performance
        """
        # Adapt configuration if needed
        twin_config = self.adapter.from_intent_system(config)

        # Validate configuration completeness
        validation = self.adapter.validate_config(twin_config)
        if not validation["valid"]:
            return {
                "status": "invalid",
                "errors": validation["issues"],
                "config": twin_config,
            }

        # Merge with defaults
        complete_config = self.adapter.merge_with_defaults(twin_config)

        # Run simulation
        crew = self._get_crew()
        result = crew.run_quick_simulation(
            config=complete_config,
            event_type=event_type,
            duration_minutes=duration_minutes
        )

        # Convert result for Intent System
        intent_result = self.adapter.to_intent_system(result["result"])
        intent_result["score_breakdown"] = result["score_breakdown"]
        intent_result["status"] = "validated"

        return intent_result

    def compare_strategies(
        self,
        base_config: Dict,
        event_type: str = "normal",
        num_strategies: int = 3,
        duration_minutes: float = 15
    ) -> Dict[str, Any]:
        """
        Compare multiple optimization strategies.

        Args:
            base_config: Base configuration to optimize
            event_type: Type of event to simulate
            num_strategies: Number of strategies to compare
            duration_minutes: Duration per simulation

        Returns:
            Comparison results with winner and rankings
        """
        # Adapt configuration
        twin_config = self.adapter.from_intent_system(base_config)
        complete_config = self.adapter.merge_with_defaults(twin_config)

        # Run comparison
        crew = self._get_crew()
        result = crew.run_quick_comparison(
            base_config=complete_config,
            event_type=event_type,
            num_strategies=num_strategies,
            duration_minutes=duration_minutes
        )

        return result

    def get_recommendation(
        self,
        intent_data: Dict,
        num_recommendations: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Get strategy recommendations based on intent data.

        This allows the Intent-Based System to get strategy
        suggestions before running full simulations.

        Args:
            intent_data: Parsed intent from Intent-Based System
            num_recommendations: Number of recommendations to return

        Returns:
            List of recommended strategies with reasoning
        """
        crew = self._get_crew()
        return crew.strategy_generator.recommend_strategies(
            intent_data=intent_data,
            num_recommendations=num_recommendations
        )

    def run_what_if(
        self,
        config: Dict,
        scenario: str,
        duration_minutes: float = 10
    ) -> Dict[str, Any]:
        """
        Run a what-if analysis for a specific scenario.

        Args:
            config: Configuration to test
            scenario: Scenario name (e.g., "stadium_event", "emergency")
            duration_minutes: Simulation duration

        Returns:
            Simulation results for the scenario
        """
        return self.validate_configuration(
            config=config,
            event_type=scenario,
            duration_minutes=duration_minutes,
            run_chaos_test=True
        )

    def run_resilience_test(
        self,
        config: Dict,
        failure_suite: str = "standard"
    ) -> Dict[str, Any]:
        """
        Run resilience testing with chaos engineering.

        Args:
            config: Configuration to test
            failure_suite: Failure suite to use (basic, standard, comprehensive)

        Returns:
            Resilience test results
        """
        twin_config = self.adapter.from_intent_system(config)
        complete_config = self.adapter.merge_with_defaults(twin_config)

        crew = self._get_crew()
        return crew.run_resilience_test(
            config=complete_config,
            failure_suite=failure_suite
        )

    def get_network_status(self) -> Dict[str, Any]:
        """
        Get current simulated network status.

        Returns:
            Current network state and metrics
        """
        crew = self._get_crew()
        return crew.simulator.get_state().to_dict()

    def list_failure_scenarios(self, severity: str = None) -> List[Dict]:
        """
        List available failure scenarios for testing.

        Args:
            severity: Optional filter by severity

        Returns:
            List of available scenarios
        """
        crew = self._get_crew()
        return crew.failure_injector.list_scenarios(severity)

    def export_results(self, results: Dict, format: str = "json") -> str:
        """
        Export results in specified format.

        Args:
            results: Results to export
            format: Export format (json, summary)

        Returns:
            Formatted results string
        """
        if format == "json":
            return json.dumps(results, indent=2, default=str)
        elif format == "summary":
            return self._format_summary(results)
        else:
            return json.dumps(results, indent=2, default=str)

    def _format_summary(self, results: Dict) -> str:
        """Format results as human-readable summary"""
        lines = [
            "=" * 60,
            "DIGITAL TWIN SIMULATION RESULTS",
            "=" * 60,
        ]

        if "winner" in results and results["winner"]:
            winner = results["winner"]
            lines.extend([
                f"\nWINNER: {winner.get('strategy_name', 'Unknown')}",
                f"Overall Score: {winner.get('overall_score', 0):.1f}/100",
                f"Confidence: {results.get('confidence', 0):.0%}",
                "",
                "Predicted Performance:",
                f"  - Latency: {winner.get('avg_latency_ms', 0):.1f} ms",
                f"  - Throughput: {winner.get('avg_throughput_mbps', 0):.1f} Mbps",
                f"  - Cell Load: {winner.get('avg_cell_load_percent', 0):.1f}%",
            ])

        if "recommendation" in results:
            lines.extend([
                "",
                "RECOMMENDATION:",
                results["recommendation"],
            ])

        if "warnings" in results and results["warnings"]:
            lines.extend([
                "",
                "WARNINGS:",
            ])
            for warning in results["warnings"]:
                lines.append(f"  ⚠️ {warning}")

        lines.append("=" * 60)
        return "\n".join(lines)


# Convenience function for quick validation
def validate_config(config: Dict, event_type: str = "normal") -> Dict:
    """
    Quick validation of a configuration.

    Args:
        config: Configuration to validate
        event_type: Event type to simulate

    Returns:
        Validation results
    """
    api = DigitalTwinAPI()
    return api.validate_configuration(config, event_type)


# Convenience function for quick comparison
def compare_configs(
    base_config: Dict,
    event_type: str = "normal",
    num_strategies: int = 3
) -> Dict:
    """
    Quick strategy comparison.

    Args:
        base_config: Base configuration
        event_type: Event type
        num_strategies: Number of strategies

    Returns:
        Comparison results
    """
    api = DigitalTwinAPI()
    return api.compare_strategies(base_config, event_type, num_strategies)
