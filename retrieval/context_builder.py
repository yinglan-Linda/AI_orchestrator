class ContextBuilder:
    """Build context from RAG knowledge and conversation history."""
    
    def __init__(self, rag_config):
        self.rag_config = rag_config
    
    def build_context(self, user_input, knowledge_chunks, relevant_history):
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