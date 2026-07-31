from llm_client import query_router
from .base_agent import BaseAgent

class CodingAgent(BaseAgent):
    """Specialized agent for coding tasks."""
    
    def __init__(self):
        super().__init__("coding")
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for coding agent."""
        return """
        You are a senior full-stack developer with over 10 years of experience.
        Your expertise includes Python, Java, JavaScript, C++, algorithms, system architecture, and performance optimization.
        When answering, you should:
        - Provide complete, runnable code examples with key comments.
        - Consider edge cases and error handling.
        - Explain the pros and cons of different solutions.
        - Focus on code readability and best practices.
        """
    
    def build_prompt(self, user_input: str, context: str = "") -> str:
        """Build the complete prompt with user input and context."""
        system_prompt = self.get_system_prompt()
        context_section = f"Context:\n{context}" if context else "Context: No previous context."
        
        return f"""
        {system_prompt}
        
        {context_section}
        
        User's question: {user_input}
        """

# Keep backward compatibility with the old function interface
def coding_agent(user_input: str, context: str = ""):
    """Legacy function interface for backward compatibility."""
    agent = CodingAgent()
    return agent.execute(user_input, context)