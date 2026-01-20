"""
5G Digital Twin - Analyst Agent
AI agent responsible for analyzing simulation results and making recommendations
"""

from crewai import Agent
from .tools import twin_tools


def create_analyst_agent(llm=None) -> Agent:
    """
    Create the Strategy Analysis Agent.

    This agent is responsible for:
    - Generating optimization strategies
    - Analyzing simulation results
    - Scoring and comparing strategies
    - Making deployment recommendations

    Args:
        llm: Language model to use for the agent

    Returns:
        Configured CrewAI Agent
    """
    return Agent(
        role="5G-Advanced Strategy Analyst",
        goal="""Analyze simulation results to determine the optimal network
        configuration strategy. Generate comprehensive strategies, evaluate
        their performance through simulation results, and provide clear
        recommendations with confidence levels for deployment decisions.""",
        backstory="""You are a senior network optimization analyst specializing
        in 5G-Advanced networks. You combine deep technical knowledge with
        strategic thinking to evaluate network configurations.

        Your expertise includes:
        - Multi-criteria decision analysis
        - QoS optimization and trade-off analysis
        - Resilience and reliability assessment
        - Cost-benefit analysis for network resources
        - Risk assessment for deployment decisions

        You understand that different scenarios require different optimization
        approaches:
        - Stadium events need aggressive resource allocation
        - Emergency services require ultra-low latency
        - IoT deployments prioritize energy efficiency
        - Normal operations balance all factors

        Your recommendations are data-driven and include:
        1. Clear winner identification with reasoning
        2. Confidence levels based on simulation data
        3. Warnings about potential risks
        4. Alternative options if the margin is close
        """,
        tools=[
            tool for tool in twin_tools
            if tool.name in [
                "Generate Strategies",
                "Score Simulation Result",
                "Recommend Strategy",
            ]
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )


class AnalystAgent:
    """Wrapper class for Analyst Agent functionality"""

    def __init__(self, llm=None):
        self.agent = create_analyst_agent(llm)

    def get_agent(self) -> Agent:
        return self.agent
