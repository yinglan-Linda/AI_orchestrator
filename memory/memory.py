import json
import os
import re
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class SimpleMemory:
    """Simple memory module using a JSON file to store conversation history."""
    def __init__(self, user_id="default_user"):
        self.user_id = user_id
        self.memory_file = f"memory_{user_id}.json"
        self.conversations = self._load_memory()
        self.preferences = self._load_preferences()

    def _load_memory(self):
        """Load conversations from the JSON file."""
        if os.path.exists(self.memory_file):
            with open(self.memory_file, 'r') as f:
                return json.load(f)
        return []
    
    def _load_preferences(self):
        """Load user preferences from preferences file"""
        preferences_file = f"preferences_{self.user_id}.json"

        if os.path.exists(preferences_file):
            with open(preferences_file, 'r') as f:
                preferences = json.load(f)
        else:
            preferences = {
                "preferred_agents": {},
                "feedback_count": 0,
            }
        
        # Ensure older preference files still have the latest fields.
        preferences.setdefault("preferred_agents", {})
        preferences.setdefault("feedback_count", 0)
        preferences.setdefault("style_scores", {})
        preferences.setdefault("preferred_style", None)

        return preferences

    def save_conversation(self, user_input, agent_response):
        """Save a user-agent exchange to the memory."""
        self.conversations.append({
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "agent": agent_response
        })
        with open(self.memory_file, 'w') as f:
            json.dump(self.conversations, f, indent=2)
        logger.info("[MEMORY] Saved conversation for user '%s'.", self.user_id)

    def save_preference(self, agent_type, satisfaction_level):
        """
        Record user satisfaction with an agent response.
        
        Args:
            agent_type (str): Type of agent used (e.g., "coding", "academic")
            satisfaction_level (int): User's satisfaction (1-5, where 5 is most satisfied)
        """
        if agent_type not in self.preferences["preferred_agents"]:
            self.preferences["preferred_agents"][agent_type] = 0
        
        # Update score (weighted moving average)
        current_score = self.preferences["preferred_agents"][agent_type]
        new_score = (current_score * self.preferences["feedback_count"] + satisfaction_level) / (self.preferences["feedback_count"] + 1)
        self.preferences["preferred_agents"][agent_type] = round(new_score, 2)
        
        self.preferences["feedback_count"] += 1
        
        # Save preferences to file
        preferences_file = f"preferences_{self.user_id}.json"
        with open(preferences_file, 'w') as f:
            json.dump(self.preferences, f, indent=2)
        logger.info("[MEMORY] Saved agent preference for user '%s'.", self.user_id)

    def save_style_preference(self, style):
        """Save user style preference."""
        if style not in self.preferences["style_scores"]:
            self.preferences["style_scores"][style] = 0

        self.preferences["style_scores"][style] += 1
        self.preferences["preferred_style"] = style
            
        # Save preferences to file
        preferences_file = f"preferences_{self.user_id}.json"
        with open(preferences_file, 'w') as f:
            json.dump(self.preferences, f, indent=2)
        logger.info("[MEMORY] Saved style preference for user '%s'.", self.user_id)

    def get_preferred_agent(self):
        """
        Get the most preferred agent based on user feedback.
        
        Returns:
            str: Agent type with highest satisfaction score, or None if no preference data
        """
        if not self.preferences["preferred_agents"]:
            return None
        
        # Return agent with highest satisfaction score
        return max(self.preferences["preferred_agents"].items(), key=lambda x: x[1])[0]

    def get_recent_history(self, n=5):
        """Retrieve the last 'n' conversation records."""
        return self.conversations[-n:]
    
    def retrieve_relevant(self, query, top_k=3):
        """
        Return the top_k most relevant historical records based on keyword matching.
        User messages are weighted higher than agent responses.
        """
        if not self.conversations:
            logger.info("[MEMORY] No conversation history available for retrieval.")
            return []

        # simplified query: split by non-word characters
        query_words = set(re.findall(r'\w+', query.lower()))
        

        if not query_words:
            logger.info("[MEMORY] Empty query words. Returning recent history.")
            return self.get_recent_history(top_k)

        # calculate a match score for each record (the number of overlapping words with the query)
        scored = []
        total_conversations = len(self.conversations)

        for index, conv in enumerate(self.conversations):
            user_text = conv.get('user', '').lower()
            agent_text = conv.get('agent', '').lower()

            user_match_count = sum(1 for word in query_words if word in user_text)
            agent_match_count = sum(1 for word in query_words if word in agent_text)
            # calculate the number of matching words
            relevance_score = user_match_count * 2 + agent_match_count
            recency_bonus = (index + 1) / total_conversations * 0.1
            score = relevance_score + recency_bonus
            if relevance_score > 0:
                scored.append((score, conv))

        # sort by match score in descending order and take top_k
        scored.sort(key=lambda x: x[0], reverse=True)
        top_convs = [conv for _, conv in scored[:top_k]]

        # If not enough records matched, supplement with recent records
        if len(top_convs) < top_k:
            recent = self.get_recent_history(top_k)
            # Remove duplicates
            existing = set(id(conv) for conv in top_convs)
            for conv in recent:
                if id(conv) not in existing:
                    top_convs.append(conv)
                    if len(top_convs) >= top_k:
                        break

        logger.info("[MEMORY] Retrieved %s relevant conversations.", len(top_convs))
        return top_convs
    
