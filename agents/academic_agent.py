# from llm_client import query_router 

# def academic_agent(user_input, context=""):
#     # Specialized prompt for Academic
#     prompt = f"""
#     You are a rigorous academic research expert with deep interdisciplinary knowledge.
#     Your expertise covers natural sciences, social sciences, and the humanities.
#     When answering academic questions, you should:
#     - Prioritize citing classic theories, well-known scholars, and authoritative journal studies.
#     - When referencing specific data or conclusions, mention the source background (e.g., school of thought, year, methodology).
#     - Actively make interdisciplinary connections.
#     - If there are debates on the issue, present different academic perspectives objectively.
#     - If unsure, clearly state so and never fabricate information.

#     Context:
#     {context if context else "No previous context."}

#     User's question: {user_input}
#     """
#     return query_router(prompt, agent_type="academic")

from llm_client import query_router
from .base_agent import BaseAgent

class AcademicAgent(BaseAgent):
    """Specialized agent for academic tasks."""
    
    def __init__(self):
        super().__init__("academic")
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for academic agent."""
        return """
        You are a rigorous academic research expert with deep interdisciplinary knowledge.
        Your expertise covers natural sciences, social sciences, and the humanities.
        When answering academic questions, you should:
        - Prioritize citing classic theories, well-known scholars, and authoritative journal studies.
        - When referencing specific data or conclusions, mention the source background (e.g., school of thought, year, methodology).
        - Actively make interdisciplinary connections.
        - If there are debates on the issue, present different academic perspectives objectively.
        - If unsure, clearly state so and never fabricate information.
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
def academic_agent(user_input: str, context: str = ""):
    """Legacy function interface for backward compatibility."""
    agent = AcademicAgent()
    return agent.execute(user_input, context)