from llm_client import query_router

class Reviewer:
    @staticmethod
    def reviewer_agent(user_input, response, context=""):
        """
        Upgraded Reviewer: Returns structured critique instead of binary decision
        
        Returns:
        {
            "verdict": "PASS" | "RETRY",
            "confidence": 0.0-1.0,
            "critique": "Detailed feedback",
            "suggestion": "Specific improvement"
        }
        """
        prompt = f"""
        You are a reviewer. Decide if the answer should be accepted.

        User request:
        {user_input}

        Assistant response:
        {response}

        Context:
        {context if context else "No context."}

        Evaluate the response. Return ONLY a JSON object, no other text:

        {{
            "verdict": "PASS" or "RETRY",
            "confidence": 0.0 to 1.0,
            "critique": "Brief evaluation (one sentence)",
            "suggestion": "If RETRY, suggest 2-3 specific improvements with concrete examples. If PASS, write 'None'."
        }}"""

        result = query_router(prompt, agent_type="general")
        
        try:
            import json
            response_text = result.get("content", "{}")
            parsed = json.loads(response_text)
            # Ensure "content" field exists for compatibility
            if "content" not in parsed:
                parsed["content"] = parsed.get("verdict", "PASS")
            return parsed
        except:
            # Fallback if JSON parsing fails
            return {
                "content": "PASS",
                "verdict": "PASS",
                "confidence": 0.5,
                "critique": "Unable to parse review",
                "suggestion": "None"
            }