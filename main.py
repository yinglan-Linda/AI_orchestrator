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

def main():
    # Entry point for the AI Orchestrator.
    memory = SimpleMemory()
    router = SimpleRouter()

    print("AI Orchestrator Started (type 'exit' to quit)")
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() == 'exit':
            break

        # Step1：REASONING - Analyze user input
        logger.info(f"[REASONING] Analyzing request: '{user_input}'")

        # Build a simple RAG context
        knowledge_chunks = search_knowledge(user_input, file_path="Notebook.md", top_k=3)

        # Add RAG context to the conversation
        if knowledge_chunks:
            logger.info(f"[RAG] Found {len(knowledge_chunks)} relevant knowledge chunks")
        else:
            logger.info("[RAG] No relevant knowledge found")
        
        agent_type = router.route(user_input)
        preferred_agent = memory.get_preferred_agent()

        # Use the saved preference as a simple tie-breaker.
        # Only apply it when the router chose the general agent.
        if preferred_agent and agent_type == "general":
            preference_keywords = {
                "coding": ["python", "code", "function", "script", "debug", "error", "program"],
                "academic": ["paper", "research", "study", "theory", "citation", "literature"],
                "humanize": ["rewrite", "polish", "essay", "paragraph", "improve", "sentence"],
            }

            if preferred_agent in preference_keywords:
                lower_input = user_input.lower()
                if any(keyword in lower_input for keyword in preference_keywords[preferred_agent]):
                    agent_type = preferred_agent
                    print(f"  (Preference override: using '{agent_type}' agent)")

        # Retrieve recent conversation relevant history for context
        relevant_history = memory.retrieve_relevant(user_input, top_k=3)
        context = ""

        if knowledge_chunks and relevant_history:
            knowledge_text = "\n\n".join(knowledge_chunks)
            context = "\n".join([f"User: {h['user']}\nAI: {h['agent']}" for h in relevant_history])
            prompt_with_context = (
                f"Relevant knowledge:\n{knowledge_text}\n\n"
                f"Relevant past conversation:\n{context}\n\n"
                f"Current user: {user_input}"
            )
        elif knowledge_chunks:
            knowledge_text = "\n\n".join(knowledge_chunks)
            prompt_with_context = f"Relevant knowledge:\n{knowledge_text}\n\nCurrent user: {user_input}"
        elif relevant_history:
            context = "\n".join([f"User: {h['user']}\nAI: {h['agent']}" for h in relevant_history])
            prompt_with_context = f"Relevant past conversation:\n{context}\n\nCurrent user: {user_input}"
        else:
            prompt_with_context = user_input

        # Call the model once and get the full response info
        result = query_router(prompt_with_context, agent_type)

        # Step2：ACTION - Call the agent
        logger.info(f"[ACTION] Calling {agent_type}_agent with context...")
        response = result.get("content", "no response")

        # Step3：OBSERVATION 
        logger.info(f"[OBSERVATION] Generated {len(response.split())} words")

        # Step4：REFLECT
        logger.info(f"[REFLECT] Running quality check...")

        # Get model info first (for output)
        model_used = result.get("model", "unknown")
        source = result.get("source", "unknown")

        # Print the result with model and source
        print(f"AI ({source}: {model_used}): {response}")

        # Save the conversation to memory
        memory.save_conversation(user_input, response)

        # Run the reviewer only when the request is complex enough to justify an extra check.
        if should_review(user_input, agent_type, response):
            review_result = reviewer_agent(user_input, response, context=prompt_with_context)
            review_text = review_result.get("content", "").strip().upper()
            logger.info(f"[REVIEWER] Verdict: {review_text}, Confidence: {review_result.get('confidence', 'N/A')}")

            # If the reviewer requests a retry, regenerate the response once using the same agent.
            if review_text == "RETRY":
                logger.info(f"[REVIEWER] Critique: {review_result.get('critique', 'N/A')}") # add result to log
                logger.info(f"[REVIEWER] Suggestion: {review_result.get('suggestion', 'N/A')}") # add result to log

                critique = review_result.get("critique", "")
                suggestion = review_result.get("suggestion", "")

                retry_prompt = (
                    f"{prompt_with_context}\n\n"
                    f"Please improve the answer using this reviewer feedback:\n"
                    f"Critique: {critique}\n"
                    f"Suggestion: {suggestion}"
                )

                result = query_router(retry_prompt, agent_type)
                response = result.get("content", response)
        
            # Only ask for feedback on complex tasks
            try:
                feedback = input("\nWas this response helpful? (1-5, or press Enter to skip): ").strip()
                if feedback and feedback.isdigit():
                    satisfaction = int(feedback)
                    if 1 <= satisfaction <= 5:
                        memory.save_preference(agent_type, satisfaction)
                        print(f"✓ Feedback recorded. Agent '{agent_type}' score updated.")
            except:
                pass

def should_review(user_input, agent_type, response):
    """
    Determine if the AI's response should be reviewed.
    Strategy: Review complex tasks to maintain quality.
    """
    # For coding and academic tasks, check complexity level
    if agent_type in ["coding", "academic"]:
        # Only review if input is long (complex) or response is very long
        input_length = len(user_input.split())
        response_length = len(response.split())
        
        # Only review if input is very long (complex) or response is very long
        if input_length > 50:  # Complex coding/academic question
            return True
        if response_length > 300:  # Very long response
            return True
        
        return False  # Simple coding/academic question - no review

    # General tasks: only review if very complex
    if len(user_input.split()) > 25:
        return True

    if len(response.split()) > 200:
        return True

    return False

if __name__ == "__main__":
    main()