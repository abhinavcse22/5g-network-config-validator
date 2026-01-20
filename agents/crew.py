"""
5G Digital Twin - Crew Configuration
Orchestrates multiple AI agents for digital twin simulation and analysis
"""

import os

# Set placeholder OpenAI key BEFORE importing CrewAI to prevent initialization error
# CrewAI checks for this even when using other providers like Groq
if not os.environ.get("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = "sk-placeholder-not-used"

from crewai import Agent, Task, Crew, Process
from typing import Dict, List, Optional, Any

from .twin_agent import create_digital_twin_agent
from .analyst_agent import create_analyst_agent
from .tools import set_tools_context

from config.settings import LLM_PROVIDER, LLM_MODELS, LLM_TEMPERATURE
from config.settings import GROQ_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY


class DigitalTwinCrew:
    """
    Orchestrates the Digital Twin simulation and analysis workflow.

    This crew manages two specialized agents:
    1. Digital Twin Agent - Runs simulations and injects failures
    2. Analyst Agent - Generates strategies and analyzes results
    """

    def __init__(self, llm_provider: str = None):
        """
        Initialize the Digital Twin Crew.

        Args:
            llm_provider: LLM provider to use (groq, openai, gemini)
        """
        self.llm_provider = llm_provider or LLM_PROVIDER
        self.llm = self._setup_llm()

        # Initialize components
        self._setup_components()

        # Create agents
        self.twin_agent = create_digital_twin_agent(self.llm)
        self.analyst_agent = create_analyst_agent(self.llm)

    def _setup_llm(self):
        """Configure the LLM based on provider"""
        if self.llm_provider == "groq":
            from langchain_groq import ChatGroq
            return ChatGroq(
                api_key=GROQ_API_KEY,
                model=LLM_MODELS["groq"],
                temperature=LLM_TEMPERATURE,
            )
        elif self.llm_provider == "openai":
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                api_key=OPENAI_API_KEY,
                model=LLM_MODELS["openai"],
                temperature=LLM_TEMPERATURE,
            )
        elif self.llm_provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                api_key=GOOGLE_API_KEY,
                model=LLM_MODELS["gemini"],
                temperature=LLM_TEMPERATURE,
            )
        else:
            # Default to Groq
            from langchain_groq import ChatGroq
            return ChatGroq(
                api_key=GROQ_API_KEY,
                model=LLM_MODELS["groq"],
                temperature=LLM_TEMPERATURE,
            )

    def _setup_components(self):
        """Initialize simulation and evaluation components"""
        from simulator.simulation_engine import SimulationEngine
        from simulator.parallel_executor import ParallelSimulator
        from strategies.strategy_generator import StrategyGenerator
        from evaluation.scoring import ScoringEngine
        from evaluation.comparator import StrategyComparator
        from chaos.failure_injector import FailureInjector

        self.simulator = SimulationEngine()
        self.parallel_executor = ParallelSimulator()
        self.strategy_generator = StrategyGenerator()
        self.scoring_engine = ScoringEngine()
        self.comparator = StrategyComparator(self.scoring_engine)
        self.failure_injector = FailureInjector()

        # Set tools context
        set_tools_context(
            simulator=self.simulator,
            parallel_executor=self.parallel_executor,
            strategy_generator=self.strategy_generator,
            scoring_engine=self.scoring_engine,
            comparator=self.comparator,
            failure_injector=self.failure_injector,
        )

    def run_strategy_comparison(
        self,
        base_config: Dict,
        event_type: str = "normal",
        num_strategies: int = 3,
        duration_minutes: float = 30
    ) -> Dict[str, Any]:
        """
        Run a complete strategy comparison workflow.

        This is the main entry point for comparing optimization strategies.

        Args:
            base_config: Base network configuration (from intent-based system)
            event_type: Type of event to simulate
            num_strategies: Number of strategies to compare
            duration_minutes: Duration of each simulation

        Returns:
            Complete comparison results with recommendation
        """
        # Create tasks
        strategy_task = Task(
            description=f"""Generate {num_strategies} optimization strategies for
            testing. The base configuration is:
            {base_config}

            Event type: {event_type}

            Generate diverse strategies including conservative, balanced, and
            aggressive approaches. Consider the specific requirements of the
            {event_type} scenario.""",
            expected_output="""A list of strategy configurations, each with:
            - Strategy ID and name
            - Parameter modifications
            - Expected trade-offs
            - Reasoning for the approach""",
            agent=self.analyst_agent,
        )

        simulation_task = Task(
            description=f"""Run parallel simulations for all generated strategies.

            Use the base configuration: {base_config}
            Event type: {event_type}
            Duration: {duration_minutes} minutes per simulation

            Execute simulations with failure injection enabled to test resilience.
            Collect comprehensive metrics for each strategy.""",
            expected_output="""Simulation results for each strategy including:
            - Performance metrics (latency, throughput, load)
            - Failure handling statistics
            - Resource utilization
            - Raw metrics history""",
            agent=self.twin_agent,
            context=[strategy_task],
        )

        analysis_task = Task(
            description="""Analyze the simulation results and determine the best
            strategy for deployment.

            Evaluate each strategy on:
            - QoS performance (latency, throughput)
            - Resource efficiency
            - Resilience to failures
            - Energy efficiency

            Provide a clear recommendation with confidence level.""",
            expected_output="""Complete analysis including:
            - Winner selection with reasoning
            - Ranked list of all strategies
            - Score breakdown for each
            - Confidence level
            - Warnings or caveats
            - Deployment recommendation""",
            agent=self.analyst_agent,
            context=[simulation_task],
        )

        # Create and run crew
        crew = Crew(
            agents=[self.analyst_agent, self.twin_agent],
            tasks=[strategy_task, simulation_task, analysis_task],
            process=Process.sequential,
            verbose=True,
            manager_llm=self.llm,
        )

        result = crew.kickoff()

        return {
            "crew_output": str(result),
            "strategies_tested": num_strategies,
            "event_type": event_type,
            "duration_minutes": duration_minutes,
        }

    def run_what_if_analysis(
        self,
        base_config: Dict,
        scenarios: List[Dict]
    ) -> Dict[str, Any]:
        """
        Run what-if analysis across multiple scenarios.

        Tests the same configuration under different conditions.

        Args:
            base_config: Configuration to test
            scenarios: List of scenarios to test against

        Returns:
            Results for each scenario
        """
        analysis_task = Task(
            description=f"""Run what-if analysis on the configuration:
            {base_config}

            Test against these scenarios:
            {scenarios}

            For each scenario, evaluate:
            - How the configuration performs
            - Key risks identified
            - Recommended adjustments""",
            expected_output="""What-if analysis results showing:
            - Performance under each scenario
            - Risk assessment
            - Recommendations per scenario""",
            agent=self.twin_agent,
        )

        crew = Crew(
            agents=[self.twin_agent],
            tasks=[analysis_task],
            process=Process.sequential,
            verbose=True,
        )

        result = crew.kickoff()

        return {
            "crew_output": str(result),
            "scenarios_tested": len(scenarios),
        }

    def run_resilience_test(
        self,
        config: Dict,
        failure_suite: str = "standard"
    ) -> Dict[str, Any]:
        """
        Run resilience testing with chaos engineering scenarios.

        Args:
            config: Network configuration to test
            failure_suite: Which failure suite to use (basic, standard, comprehensive, stress_test)

        Returns:
            Resilience test results
        """
        from chaos.scenarios import SCENARIO_SUITES

        scenarios = SCENARIO_SUITES.get(failure_suite, SCENARIO_SUITES["standard"])

        resilience_task = Task(
            description=f"""Test the network configuration for resilience:
            {config}

            Inject these failure scenarios: {scenarios}

            For each failure:
            1. Inject the failure
            2. Monitor network response
            3. Measure recovery time
            4. Assess impact on QoS

            Provide overall resilience assessment.""",
            expected_output="""Resilience test report including:
            - Results for each failure scenario
            - Recovery times
            - QoS impact during failures
            - Overall resilience score
            - Recommendations for improvement""",
            agent=self.twin_agent,
        )

        crew = Crew(
            agents=[self.twin_agent],
            tasks=[resilience_task],
            process=Process.sequential,
            verbose=True,
        )

        result = crew.kickoff()

        return {
            "crew_output": str(result),
            "failure_suite": failure_suite,
            "scenarios_tested": len(scenarios),
        }

    def run_quick_simulation(
        self,
        config: Dict,
        event_type: str = "normal",
        duration_minutes: float = 10
    ) -> Dict[str, Any]:
        """
        Run a quick single simulation without agent orchestration.

        Faster than full crew workflow, useful for quick tests.

        Args:
            config: Network configuration
            event_type: Event type to simulate
            duration_minutes: Simulation duration

        Returns:
            Simulation result with scores
        """
        # Reset and configure simulator
        self.simulator.reset()
        self.simulator.apply_configuration(config)

        if event_type != "normal":
            self.simulator.start_event(event_type)

        # Run simulation
        result = self.simulator.run_simulation(
            duration_minutes=duration_minutes,
            inject_failures=True
        )

        # Score result
        scored_result = self.scoring_engine.score_result(result)

        return {
            "result": scored_result.to_dict(),
            "score_breakdown": self.scoring_engine.get_score_breakdown(scored_result),
        }

    def run_quick_comparison(
        self,
        base_config: Dict,
        event_type: str = "normal",
        num_strategies: int = 3,
        duration_minutes: float = 10
    ) -> Dict[str, Any]:
        """
        Run a quick strategy comparison without full agent workflow.

        Faster than crew-based comparison, useful for quick decisions.

        Args:
            base_config: Base configuration
            event_type: Event type
            num_strategies: Number of strategies
            duration_minutes: Duration per simulation

        Returns:
            Comparison results
        """
        # Generate strategies
        strategies = self.strategy_generator.generate_strategies(
            base_config=base_config,
            event_type=event_type,
            num_strategies=num_strategies
        )

        # Run parallel simulations
        results = self.parallel_executor.run_parallel_simulations(
            strategies=strategies,
            base_config=base_config,
            event_type=event_type,
            duration_minutes=duration_minutes,
            inject_failures=True
        )

        # Score and compare
        scored_results = self.scoring_engine.score_multiple(results)
        comparison = self.comparator.compare(scored_results)

        return {
            "winner": comparison.winner.to_dict() if comparison.winner else None,
            "rankings": comparison.rankings,
            "summary": comparison.comparison_summary,
            "recommendation": comparison.recommendation,
            "confidence": comparison.confidence,
            "warnings": comparison.warnings,
        }
