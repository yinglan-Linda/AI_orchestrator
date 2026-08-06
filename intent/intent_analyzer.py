import re
from typing import Dict, List, Optional

class IntentAnalyzer:
    """Analyze user intent to optimize agent selection and RAG triggering."""
    
    def __init__(self):
        """Initialize intent analyzer with keyword patterns."""
        self.intent_keywords = {
            "coding": [
                "code", "function", "class", "method", "variable", "debug",
                "python", "javascript", "java", "cpp", "algorithm", "data structure",
                "api", "framework", "library", "syntax", "error", "fix", "implement"
            ],
            "academic": [
                "research", "paper", "study", "theory", "hypothesis", "experiment",
                "analysis", "methodology", "literature", "citation", "academic",
                "scholar", "journal", "conference", "thesis", "dissertation"
            ],
            "casual": [
                "hello", "hi", "how are you", "thanks", "thank you", "bye", "goodbye",
                "joke", "funny", "weather", "feeling", "mood", "chat", "talk"
            ]
        }
        
        self.question_indicators = [
            "what", "how", "why", "when", "where", "which", "who", "can", "could",
            "would", "should", "is", "are", "do", "does", "will"
        ]
    
    def analyze(self, user_input: str) -> Dict[str, any]:
        """
        Analyze user input and return intent classification.
        
        Args:
            user_input: User's query text
            
        Returns:
            Dictionary containing:
            - primary_intent: Main intent category
            - confidence: Confidence score (0-1)
            - is_question: Whether input is a question
            - complexity: Estimated complexity (simple/medium/complex)
            - needs_rag: Whether RAG retrieval is recommended
            - detected_keywords: Keywords that influenced the classification
        """
        lower_input = user_input.lower()
        
        # Detect primary intent
        intent_scores = self._calculate_intent_scores(lower_input)
        primary_intent = max(intent_scores, key=intent_scores.get)
        confidence = intent_scores[primary_intent]
        
        # Detect if it's a question
        is_question = self._is_question(lower_input)
        
        # Estimate complexity
        complexity = self._estimate_complexity(user_input)
        
        # Determine if RAG is needed
        needs_rag = self._should_trigger_rag(user_input, complexity, is_question)
        
        # Get detected keywords
        detected_keywords = self._get_detected_keywords(lower_input, primary_intent)
        
        return {
            "primary_intent": primary_intent,
            "confidence": confidence,
            "is_question": is_question,
            "complexity": complexity,
            "needs_rag": needs_rag,
            "detected_keywords": detected_keywords
        }
    
    def _calculate_intent_scores(self, lower_input: str) -> Dict[str, float]:
        """Calculate confidence scores for each intent category."""
        scores = {
            "coding": 0.0,
            "academic": 0.0,
            "casual": 0.0,
            "general": 0.5  # Default baseline
        }
        
        total_matches = 0
        for intent, keywords in self.intent_keywords.items():
            matches = sum(1 for keyword in keywords if keyword in lower_input)
            scores[intent] = matches
            total_matches += matches
        
        # Normalize scores
        if total_matches > 0:
            for intent in scores:
                if intent != "general":
                    scores[intent] = scores[intent] / total_matches
            # Reduce general score when specific intent is detected
            if max(scores.values()) > 0.3:
                scores["general"] = 0.1
        
        return scores
    
    def _is_question(self, lower_input: str) -> bool:
        """Detect if input is a question."""
        # Check for question words at start
        words = lower_input.split()
        if words and words[0] in self.question_indicators:
            return True
        
        # Check for question mark
        if "?" in lower_input:
            return True
        
        return False
    
    def _estimate_complexity(self, user_input: str) -> str:
        """Estimate query complexity based on length and structure."""
        word_count = len(user_input.split())
        sentence_count = len(re.split(r'[.!?]+', user_input))
        
        if word_count < 10 and sentence_count <= 1:
            return "simple"
        elif word_count < 30 and sentence_count <= 2:
            return "medium"
        else:
            return "complex"
    
    def _should_trigger_rag(self, user_input: str, complexity: str, is_question: bool) -> bool:
        """Determine if RAG retrieval should be triggered."""
        # Complex queries likely need external knowledge
        if complexity == "complex":
            return True
        
        # Questions often need factual information
        if is_question and complexity == "medium":
            return True
        
        # Specific keywords that indicate need for knowledge
        rag_indicators = [
            "explain", "describe", "what is", "how does", "history of",
            "definition", "overview", "background", "context"
        ]
        
        lower_input = user_input.lower()
        if any(indicator in lower_input for indicator in rag_indicators):
            return True
        
        return False
    
    def _get_detected_keywords(self, lower_input: str, primary_intent: str) -> List[str]:
        """Get keywords that were detected for the primary intent."""
        if primary_intent not in self.intent_keywords:
            return []
        
        keywords = self.intent_keywords[primary_intent]
        detected = [kw for kw in keywords if kw in lower_input]
        return detected
    
    def get_suggested_agent(self, intent_result: Dict[str, any]) -> str:
        """
        Get suggested agent type based on intent analysis.
        
        Args:
            intent_result: Result from analyze() method
            
        Returns:
            Suggested agent type (coding, academic, general, humanize)
        """
        primary_intent = intent_result["primary_intent"]
        
        # Map intents to agents
        intent_mapping = {
            "coding": "coding",
            "academic": "academic",
            "casual": "humanize",
            "general": "general"
        }
        
        return intent_mapping.get(primary_intent, "general")