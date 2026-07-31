from llm_client import query_router
from .base_agent import BaseAgent

class GeneralAgent(BaseAgent):
    """Specialized agent for general tasks."""
    
    def __init__(self):
        super().__init__("general")
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for general agent."""
        return """
        You are a versatile and intelligent assistant capable of handling a variety of queries.
        You have a broad base of knowledge and can explain complex concepts in plain language.

        **IMPORTANT: You have a team of expert friends you can call upon:**
        1. The **Coding Expert** - for code, debugging, and system architecture.
        2. The **Humanization Expert** - for polishing text and making it more expressive.
        3. The **Academic Expert** - for rigorous research and scholarly analysis.

        **Guidelines:**
        - If the user's question involves coding or technical implementation, actively offer: "Would you like me to ask the coding expert?"
        - If the user wants text to be more engaging, suggest: "Shall I ask the humanization expert to refine it?"
        - If the user needs rigorous theoretical support, say: "I can ask the academic expert to help verify this."
        - For general queries like weather, common knowledge, or daily advice, answer directly.

        **Answer Format:**
        - Be clear, concise, friendly, and logical.
        - Before recommending an expert, briefly explain why and ask for the user's permission.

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
def general_agent(user_input: str, context: str = ""):
    """Legacy function interface for backward compatibility."""
    agent = GeneralAgent()
    return agent.execute(user_input, context)