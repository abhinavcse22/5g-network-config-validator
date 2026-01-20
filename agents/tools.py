"""
5G Digital Twin - Agent Tools
Tools available to AI agents for digital twin operations
"""

from crewai.tools import tool
from typing import Dict, List, Any
import json

# Global references - will be set by the crew
_simulator = None
_parallel_executor = None
_strategy_generator = None
_scoring_engine = None
_comparator = None
_failure_injector = None


def set_tools_context(
    simulator=None,
    parallel_executor=None,
    strategy_generator=None,
    scoring_engine=None,
    comparator=None,
    failure_injector=None
):
    """Set the context objects for tools to use"""
    global _simulator, _parallel_executor, _strategy_generator
    global _scoring_engine, _comparator, _failure_injector

    _simulator = simulator
    _parallel_executor = parallel_executor
    _strategy_generator = strategy_generator
    _scoring_engine = scoring_engine
    _comparator = comparator
    _failure_injector = failure_injector


@tool("Run Simulation")
def run_simulation(config: str, duration_minutes: int = 30, event_type: str = "normal") -> Dict[str, Any]:
    """
    Run a network simulation with the given configuration.

    Args:
        config: JSON string of network configuration
        duration_minutes: How long to simulate (in simulated minutes)
        event_type: Type of event to simulate (stadium_event, concert, emergency, etc.)

    Returns:
        Simulation results including metrics and scores
    """
    global _simulator

    if _simulator is None:
        from simulator.simulation_engine import SimulationEngine
        _simulator = SimulationEngine()

    try:
        config_dict = json.loads(config) if isinstance(config, str) else config
    except json.JSONDecodeError:
        return {"error": "Invalid configuration JSON"}

    # Apply configuration
    _simulator.apply_configuration(config_dict)

    # Start event if specified
    if event_type != "normal":
        _simulator.start_event(event_type)

    # Run simulation
    result = _simulator.run_simulation(
        duration_minutes=duration_minutes,
        inject_failures=True
    )

    return result.to_dict()


@tool("Generate Strategies")
def generate_strategies(base_config: str, event_type: str = "normal", num_strategies: int = 3) -> List[Dict[str, Any]]:
    """
    Generate optimization strategies for comparison.

    Args:
        base_config: JSON string of base network configuration
        event_type: Type of event to optimize for
        num_strategies: Number of strategies to generate

    Returns:
        List of strategy configurations
    """
    global _strategy_generator

    if _strategy_generator is None:
        from strategies.strategy_generator import StrategyGenerator
        _strategy_generator = StrategyGenerator()

    try:
        config_dict = json.loads(base_config) if isinstance(base_config, str) else base_config
    except json.JSONDecodeError:
        return [{"error": "Invalid configuration JSON"}]

    strategies = _strategy_generator.generate_strategies(
        base_config=config_dict,
        event_type=event_type,
        num_strategies=num_strategies
    )

    return strategies


@tool("Run Parallel Simulations")
def run_parallel_simulations(
    strategies: str,
    base_config: str,
    event_type: str = "normal",
    duration_minutes: int = 30
) -> Dict[str, Any]:
    """
    Run multiple strategy simulations in parallel and compare results.

    Args:
        strategies: JSON string of list of strategies to test
        base_config: JSON string of base network configuration
        event_type: Type of event to simulate
        duration_minutes: Duration of each simulation

    Returns:
        Comparison results with winner and rankings
    """
    global _parallel_executor, _comparator, _scoring_engine

    if _parallel_executor is None:
        from simulator.parallel_executor import ParallelSimulator
        _parallel_executor = ParallelSimulator()

    if _scoring_engine is None:
        from evaluation.scoring import ScoringEngine
        _scoring_engine = ScoringEngine()

    if _comparator is None:
        from evaluation.comparator import StrategyComparator
        _comparator = StrategyComparator(_scoring_engine)

    try:
        strategies_list = json.loads(strategies) if isinstance(strategies, str) else strategies
        config_dict = json.loads(base_config) if isinstance(base_config, str) else base_config
    except json.JSONDecodeError:
        return {"error": "Invalid JSON input"}

    # Run parallel simulations
    results = _parallel_executor.run_parallel_simulations(
        strategies=strategies_list,
        base_config=config_dict,
        event_type=event_type,
        duration_minutes=duration_minutes,
        inject_failures=True
    )

    # Score results
    scored_results = _scoring_engine.score_multiple(results)

    # Compare and get winner
    comparison = _comparator.compare(scored_results)

    return {
        "winner": comparison.winner.to_dict() if comparison.winner else None,
        "rankings": comparison.rankings,
        "summary": comparison.comparison_summary,
        "recommendation": comparison.recommendation,
        "confidence": comparison.confidence,
        "warnings": comparison.warnings,
    }


@tool("Inject Failure")
def inject_failure(scenario_name: str) -> Dict[str, Any]:
    """
    Inject a failure scenario into the current simulation.

    Args:
        scenario_name: Name of the failure scenario to inject

    Returns:
        Failure details and expected impact
    """
    global _failure_injector, _simulator

    if _failure_injector is None:
        from chaos.failure_injector import FailureInjector
        _failure_injector = FailureInjector()

    if _simulator is None:
        from simulator.simulation_engine import SimulationEngine
        _simulator = SimulationEngine()

    state = _simulator.get_state()
    failure = _failure_injector.inject_failure(scenario_name, state)

    return failure


@tool("List Failure Scenarios")
def list_failure_scenarios(severity: str = None) -> List[Dict[str, Any]]:
    """
    List available failure scenarios for testing.

    Args:
        severity: Optional filter by severity (low, medium, high, critical)

    Returns:
        List of available scenarios
    """
    global _failure_injector

    if _failure_injector is None:
        from chaos.failure_injector import FailureInjector
        _failure_injector = FailureInjector()

    return _failure_injector.list_scenarios(severity)


@tool("Get Network Status")
def get_network_status() -> Dict[str, Any]:
    """
    Get current network status and metrics.

    Returns:
        Current network state including metrics and health score
    """
    global _simulator

    if _simulator is None:
        from simulator.simulation_engine import SimulationEngine
        _simulator = SimulationEngine()

    state = _simulator.get_state()
    return state.to_dict()


@tool("Score Simulation Result")
def score_result(result: str) -> Dict[str, Any]:
    """
    Calculate comprehensive scores for a simulation result.

    Args:
        result: JSON string of simulation result

    Returns:
        Detailed score breakdown
    """
    global _scoring_engine

    if _scoring_engine is None:
        from evaluation.scoring import ScoringEngine
        _scoring_engine = ScoringEngine()

    try:
        result_dict = json.loads(result) if isinstance(result, str) else result
    except json.JSONDecodeError:
        return {"error": "Invalid result JSON"}

    # Convert dict to SimulationResult
    from simulator.network_model import SimulationResult
    sim_result = SimulationResult(**result_dict)

    scored = _scoring_engine.score_result(sim_result)
    return _scoring_engine.get_score_breakdown(scored)


@tool("Recommend Strategy")
def recommend_strategy(intent_data: str) -> List[Dict[str, Any]]:
    """
    Get strategy recommendations based on intent data.

    Args:
        intent_data: JSON string of parsed intent from intent-based system

    Returns:
        List of recommended strategies with reasoning
    """
    global _strategy_generator

    if _strategy_generator is None:
        from strategies.strategy_generator import StrategyGenerator
        _strategy_generator = StrategyGenerator()

    try:
        intent_dict = json.loads(intent_data) if isinstance(intent_data, str) else intent_data
    except json.JSONDecodeError:
        return [{"error": "Invalid intent JSON"}]

    return _strategy_generator.recommend_strategies(intent_dict)


# Export all tools
twin_tools = [
    run_simulation,
    generate_strategies,
    run_parallel_simulations,
    inject_failure,
    list_failure_scenarios,
    get_network_status,
    score_result,
    recommend_strategy,
]
