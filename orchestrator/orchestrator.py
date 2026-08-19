from retrieval.context_builder import ContextBuilder
from intent.intent_analyzer import IntentAnalyzer
from retrieval.rag import search_knowledge
from review.reviewer import Reviewer
from memory.memory import SimpleMemory
from router.router import SimpleRouter
from llm_client import query_router
from config.config import config
import logging
logger = logging.getLogger(__name__)

class Orchestrator:
    """Main orchestrator class that manages the AI agent workflow."""
    
    def __init__(self, user_id="default_user"):
        """Initialize orchestrator with memory, router, and logger."""
        self.memory = SimpleMemory(user_id=user_id)
        self.router = SimpleRouter()
        self.intent_analyzer = IntentAnalyzer()
        self.logger = logging.getLogger(__name__) 
        # Load from config
        self.preference_keywords = config.get("preferences.keywords", {})
        self.rag_config = config.get_section("rag")
        self.reviewer_thresholds = config.get("reviewer.thresholds", {})
        self.context_builder = ContextBuilder(self.rag_config) 
    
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
        thresholds = self.reviewer_thresholds.get(agent_type, self.reviewer_thresholds.get("general", {}))
        
        input_length = len(user_input.split())
        response_length = len(response.split())
        
        input_threshold = thresholds.get("input_length", 25)
        response_threshold = thresholds.get("response_length", 200)
        
        return input_length > input_threshold or response_length > response_threshold
    
    def _handle_review(self, user_input, response, agent_type, prompt_with_context):
        """Handle reviewer logic including retry if needed."""
        review_result = Reviewer.reviewer_agent(user_input, response, context=prompt_with_context)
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
        
        # Analyze intent
        intent_result = self.intent_analyzer.analyze(user_input)
        self.logger.info(f"[INTENT] {intent_result['primary_intent']} (confidence: {intent_result['confidence']:.2f})")
        
        # Conditional RAG based on intent analysis
        knowledge_chunks = []
        if intent_result['needs_rag']:
            knowledge_chunks = search_knowledge(
                user_input, 
                file_path=self.rag_config.get("knowledge_file", "Notebook.md"),
                top_k=self.rag_config.get("top_k", 3)
            )
            self.logger.info(f"[RAG] Retrieved {len(knowledge_chunks)} knowledge chunks")
        
        # Route to appropriate agent (use intent-based suggestion as hint)
        suggested_agent = self.intent_analyzer.get_suggested_agent(intent_result)
        agent_type = self.router.route(user_input, suggested_agent)
        agent_type = self._apply_preference_override(user_input, agent_type)
        
        # Log agent selection
        if agent_type != suggested_agent:
            self.logger.info(f"[ROUTER] Overrode intent suggestion: {suggested_agent} -> {agent_type}")
        
        # Retrieve relevant history
        relevant_history = self.memory.retrieve_relevant(user_input, top_k=3)
        
        # Build prompt with context
        prompt_with_context = self.context_builder.build_context(user_input, knowledge_chunks, relevant_history)
        
        # Call the model
        result = query_router(prompt_with_context, agent_type)
        
        # Step2: ACTION - Call the agent
        self.logger.info(f"[ACTION] Calling {agent_type}_agent with context...")
        response = result.get("content", "no response")
        
        # Step3: OBSERVATION
        self.logger.info(f"[OBSERVATION] Generated {len(response.split())} words")
        
        # Step4: REFLECT
        self.logger.info(f"[REFLECT] Running quality check...")

        # Run reviewer if needed
        if self._should_review(user_input, agent_type, response):
            response = self._handle_review(user_input, response, agent_type, prompt_with_context)
            self._collect_feedback(user_input, agent_type)
        
        # Print result
        model_used = result.get("model", "unknown")
        source = result.get("source", "unknown")
        print(f"AI ({source}: {model_used}): {response}")
        
        # Save conversation
        self.memory.save_conversation(user_input, response)
    
    def run(self):
        """Main run loop for the orchestrator."""
        print("AI Orchestrator Started (type 'exit' to quit)")
        while True:
            user_input = input("\nYou: ")
            if user_input.lower() == 'exit':
                break
            self.process_single_turn(user_input)