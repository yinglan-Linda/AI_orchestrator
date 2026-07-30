from pathlib import Path
from dotenv import load_dotenv
# load environment variables from .env file first
load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from memory.memory import SimpleMemory
from router.router import SimpleRouter
from llm_client import query_router
from agents.coding_agent import coding_agent
from agents.academic_agent import academic_agent
from agents.humanize_agent import humanize_agent
from agents.general_agent import general_agent
from agents.reviewer import reviewer_agent
from agents.rag import search_knowledge

import logging
from datetime import datetime
 
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename=f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log',
    filemode='a'
)
logger = logging.getLogger(__name__)

class Orchestrator:
    """Main orchestrator class that manages the AI agent workflow."""
    
    def __init__(self, user_id="default_user"):
        """Initialize orchestrator with memory, router, and logger."""
        self.memory = SimpleMemory()
        self.router = SimpleRouter()
        self.logger = logger
        self.preference_keywords = {
            "coding": ["python", "code", "function", "script", "debug", "error", "program"],
            "academic": ["paper", "research", "study", "theory", "citation", "literature"],
            "humanize": ["rewrite", "polish", "essay", "paragraph", "improve", "sentence"],
        }
    
    def _build_prompt_with_context(self, user_input, knowledge_chunks, relevant_history):
        """Build prompt with RAG knowledge and conversation history."""
        if knowledge_chunks and relevant_history:
            knowledge_text = "\n\n".join(knowledge_chunks)
            context = "\n".join([f"User: {h['user']}\nAI: {h['agent']}" for h in relevant_history])
            return (
                f"Relevant knowledge:\n{knowledge_text}\n\n"
                f"Relevant past conversation:\n{context}\n\n"
                f"Current user: {user_input}"
            )
        elif knowledge_chunks:
            knowledge_text = "\n\n".join(knowledge_chunks)
            return f"Relevant knowledge:\n{knowledge_text}\n\nCurrent user: {user_input}"
        elif relevant_history:
            context = "\n".join([f"User: {h['user']}\nAI: {h['agent']}" for h in relevant_history])
            return f"Relevant past conversation:\n{context}\n\nCurrent user: {user_input}"
        else:
            return user_input
    
    def _apply_preference_override(self, user_input, agent_type):
        """Apply user preference as a tie-breaker for agent selection."""
        preferred_agent = self.memory.get_preferred_agent()
        if preferred_agent and agent_type == "general":
            if preferred_agent in self.preference_keywords:
                lower_input = user_input.lower()
                if any(keyword in lower_input for keyword in self.preference_keywords[preferred_agent]):
                    print(f"  (Preference override: using '{preferred_agent}' agent)")
                    return preferred_agent
        return agent_type
    
    def _should_review(self, user_input, agent_type, response):
        """Determine if the AI's response should be reviewed."""
        if agent_type in ["coding", "academic"]:
            input_length = len(user_input.split())
            response_length = len(response.split())
            if input_length > 50 or response_length > 300:
                return True
            return False
        
        if len(user_input.split()) > 25 or len(response.split()) > 200:
            return True
        return False
    
    def _handle_review(self, user_input, response, agent_type, prompt_with_context):
        """Handle reviewer logic including retry if needed."""
        review_result = reviewer_agent(user_input, response, context=prompt_with_context)
        review_text = review_result.get("content", "").strip().upper()
        self.logger.info(f"[REVIEWER] Verdict: {review_text}, Confidence: {review_result.get('confidence', 'N/A')}")
        
        if review_text == "RETRY":
            self.logger.info(f"[REVIEWER] Critique: {review_result.get('critique', 'N/A')}")
            self.logger.info(f"[REVIEWER] Suggestion: {review_result.get('suggestion', 'N/A')}")
            
            critique = review_result.get("critique", "")
            suggestion = review_result.get("suggestion", "")
            
            retry_prompt = (
                f"{prompt_with_context}\n\n"
                f"Please improve the answer using this reviewer feedback:\n"
                f"Critique: {critique}\n"
                f"Suggestion: {suggestion}"
            )
            
            result = query_router(retry_prompt, agent_type)
            return result.get("content", response)
        
        return response
    
    def _collect_feedback(self, user_input, agent_type):
        """Collect user feedback for preference learning."""
        try:
            feedback = input("\nWas this response helpful? (1-5, or press Enter to skip): ").strip()
            if feedback and feedback.isdigit():
                satisfaction = int(feedback)
                if 1 <= satisfaction <= 5:
                    self.memory.save_preference(agent_type, satisfaction)
                    print(f"✓ Feedback recorded. Agent '{agent_type}' score updated.")
        except:
            pass
    
    def process_single_turn(self, user_input):
        """Process a single user interaction turn."""
        # Step1: REASONING - Analyze user input
        self.logger.info(f"[REASONING] Analyzing request: '{user_input}'")
        
        # Build RAG context
        knowledge_chunks = search_knowledge(user_input, file_path="Notebook.md", top_k=3)
        if knowledge_chunks:
            self.logger.info(f"[RAG] Found {len(knowledge_chunks)} relevant knowledge chunks")
        else:
            self.logger.info("[RAG] No relevant knowledge found")
        
        # Route to appropriate agent
        agent_type = self.router.route(user_input)
        agent_type = self._apply_preference_override(user_input, agent_type)
        
        # Retrieve relevant history
        relevant_history = self.memory.retrieve_relevant(user_input, top_k=3)
        
        # Build prompt with context
        prompt_with_context = self._build_prompt_with_context(user_input, knowledge_chunks, relevant_history)
        
        # Call the model
        result = query_router(prompt_with_context, agent_type)
        
        # Step2: ACTION - Call the agent
        self.logger.info(f"[ACTION] Calling {agent_type}_agent with context...")
        response = result.get("content", "no response")
        
        # Step3: OBSERVATION
        self.logger.info(f"[OBSERVATION] Generated {len(response.split())} words")
        
        # Step4: REFLECT
        self.logger.info(f"[REFLECT] Running quality check...")
        
        # Print result
        model_used = result.get("model", "unknown")
        source = result.get("source", "unknown")
        print(f"AI ({source}: {model_used}): {response}")
        
        # Save conversation
        self.memory.save_conversation(user_input, response)
        
        # Run reviewer if needed
        if self._should_review(user_input, agent_type, response):
            response = self._handle_review(user_input, response, agent_type, prompt_with_context)
            self._collect_feedback(user_input, agent_type)
    
    def run(self):
        """Main run loop for the orchestrator."""
        print("AI Orchestrator Started (type 'exit' to quit)")
        while True:
            user_input = input("\nYou: ")
            if user_input.lower() == 'exit':
                break
            self.process_single_turn(user_input)

def main():
    """Entry point for the AI Orchestrator."""
    orchestrator = Orchestrator()
    orchestrator.run()

if __name__ == "__main__":
    main()