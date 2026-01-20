"""
5G Digital Twin - Digital Twin Agent
AI agent responsible for running and managing digital twin simulations
"""

from crewai import Agent
from .tools import twin_tools


def create_digital_twin_agent(llm=None) -> Agent:
    """
    Create the Digital Twin Simulation Agent.

    This agent is responsible for:
    - Running network simulations
    - Managing simulation parameters
    - Executing what-if analyses
    - Injecting failure scenarios

    Args:
        llm: Language model to use for the agent

    Returns:
        Configured CrewAI Agent
    """
    return Agent(
        role="5G-Advanced Digital Twin Simulator",
        goal="""Execute accurate network simulations to test and validate
        different optimization strategies before deployment. Run parallel
        simulations with various configurations and failure scenarios to
        determine the best approach for the given network requirements.""",
        backstory="""You are an expert digital twin simulation specialist
        for 5G-Advanced networks. You understand the intricacies of network
        behavior including:

        - Network slicing dynamics (eMBB, URLLC, mMTC)
        - QoS parameter interactions
        - Resource allocation strategies
        - Failure modes and recovery patterns
        - Load balancing and traffic management

        You have deep knowledge of 3GPP Release 18 specifications and can
        accurately model how different configurations will perform under
        various conditions. Your simulations are trusted for making
        deployment decisions.

        Your primary responsibilities:
        1. Run simulations with different strategy configurations
        2. Inject realistic failure scenarios to test resilience
        3. Execute parallel simulations for strategy comparison
        4. Analyze simulation results for patterns and insights
        """,
        tools=[
            tool for tool in twin_tools
            if tool.name in [
                "Run Simulation",
                "Run Parallel Simulations",
                "Inject Failure",
                "Get Network Status",
                "List Failure Scenarios",
            ]
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )


class DigitalTwinAgent:
    """Wrapper class for Digital Twin Agent functionality"""

    def __init__(self, llm=None):
        self.agent = create_digital_twin_agent(llm)

    def get_agent(self) -> Agent:
        return self.agent
