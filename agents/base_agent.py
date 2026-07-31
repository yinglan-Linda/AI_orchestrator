from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAgent(ABC):
    """Base class for all specialized agents."""
    
    def __init__(self, agent_type: str):
        """Initialize agent with its type identifier."""
        self.agent_type = agent_type
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        pass
    
    @abstractmethod
    def build_prompt(self, user_input: str, context: str = "") -> str:
        """Build the complete prompt with user input and context."""
        pass
    
    def execute(self, user_input: str, context: str = "") -> Dict[str, Any]:
        """Execute the agent with given input and context."""
        from llm_client import query_router
        
        prompt = self.build_prompt(user_input, context)
        result = query_router(prompt, agent_type=self.agent_type)
        return result
    
    def __call__(self, user_input: str, context: str = "") -> Dict[str, Any]:
        """Allow agent to be called like a function."""
        return self.execute(user_input, context)