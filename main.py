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
        print(f"\n[REASONING] Analyzing request: '{user_input}'")
        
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
        if relevant_history:
            context = "\n".join([f"User: {h['user']}\nAI: {h['agent']}" for h in relevant_history])
            prompt_with_context = f"Relevant past conversation:\n{context}\n\nCurrent user: {user_input}"
        else:
            prompt_with_context = user_input

        # Call the model once and get the full response info
        result = query_router(prompt_with_context, agent_type)

        # Step2：ACTION - Call the agent
        print(f"[ACTION] Calling {agent_type}_agent with context...")
        response = result.get("content", "no response")

        # Step3：OBSERVATION 
        print(f"[OBSERVATION] Generated {len(response.split())} words")

        # Step4：REFLECT
        print(f"[REFLECT] Running quality check...")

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

            # If the reviewer requests a retry, regenerate the response once using the same agent.
            if review_text == "RETRY":
                if agent_type == "coding":
                    result = coding_agent(user_input, context=prompt_with_context)
                elif agent_type == "academic":
                    result = academic_agent(user_input, context=prompt_with_context)
                elif agent_type == "humanize":
                    result = humanize_agent(user_input, context=prompt_with_context)
                else:
                    result = general_agent(user_input, context=prompt_with_context)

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
        
        if input_length > 20:  # Complex coding/academic question
            return True
        if response_length > 150:  # Very long response
            return True
        
        return False  # Simple coding/academic question - no review

    if len(user_input.split()) > 12:
        return True

    if len(response.split()) > 100:
        return True

    return False

if __name__ == "__main__":
    main()