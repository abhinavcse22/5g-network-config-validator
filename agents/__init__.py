import os

# Set placeholder OpenAI key BEFORE importing CrewAI to prevent initialization error
if not os.environ.get("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = "sk-placeholder-not-used"

from .crew import DigitalTwinCrew
from .twin_agent import DigitalTwinAgent
from .analyst_agent import AnalystAgent
from .tools import twin_tools
