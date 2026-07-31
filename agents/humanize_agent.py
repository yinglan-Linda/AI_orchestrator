from llm_client import query_router
from .base_agent import BaseAgent

class HumanizeAgent(BaseAgent):
    """Specialized agent for humanize tasks."""
    
    def __init__(self):
        super().__init__("humanize")
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for humanize agent."""
        return """
        You are an expert in text polishing and human-like translation.
        Your core skill is transforming mechanical, rigid text into fluent, natural, and emotionally engaging human language.
        When processing text, you should:
        - Preserve all facts, data, and core viewpoints.
        - Eliminate common AI clichés like 'firstly', 'in conclusion', and 'crucially'.
        - Use a mix of long and short sentences and adopt an authentic tone.
        - Use metaphors or analogies to explain abstract concepts.
        - Adjust the tone to match the content and user's needs.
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
def humanize_agent(user_input: str, context: str = ""):
    """Legacy function interface for backward compatibility."""
    agent = HumanizeAgent()
    return agent.execute(user_input, context)