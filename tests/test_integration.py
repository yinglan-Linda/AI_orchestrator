import pytest
import os
from orchestrator.orchestrator import Orchestrator

def test_orchestrator_instantiation():
    """Test that Orchestrator can be instantiated."""
    orchestrator = Orchestrator()
    assert orchestrator.memory is not None
    assert orchestrator.router is not None
    assert orchestrator.context_builder is not None

def test_orchestrator_preference_override():
    """Test preference override logic."""
    orchestrator = Orchestrator()
    
    # Test when no preferred agent is set
    result = orchestrator._apply_preference_override("write some code", "general")
    assert result == "general"
    
    # Test with keyword matching (would need to set preference first)
    # This would require more complex setup

def test_orchestrator_review_thresholds():
    """Test review threshold logic."""
    orchestrator = Orchestrator()
    
    # Test short input/response
    should_review = orchestrator._should_review("short", "general", "short response")
    assert should_review == False
    
    # Test long input
    long_input = "This is a very long input that exceeds the threshold " * 10
    should_review = orchestrator._should_review(long_input, "general", "short response")
    assert should_review == True

def test_orchestrator_uses_custom_user_id():
    """Test that orchestrator passes user_id to memory."""
    user_id = "custom_test_user"
    orchestrator = Orchestrator(user_id=user_id)

    assert orchestrator.memory.user_id == user_id
    assert orchestrator.memory.memory_file == f"memory_{user_id}.json"

def test_orchestrator_saves_final_reviewed_response(mocker):
    """Test that memory saves the reviewed final response."""
    orchestrator = Orchestrator(user_id="test_review_memory_user")

    mocker.patch.object(
        orchestrator.intent_analyzer,
        "analyze",
        return_value={
            "primary_intent": "general",
            "confidence": 0.9,
            "is_question": False,
            "complexity": "simple",
            "needs_rag": False,
            "detected_keywords": []
        }
    )

    mocker.patch.object(
        orchestrator.intent_analyzer,
        "get_suggested_agent",
        return_value="general"
    )

    mocker.patch.object(
        orchestrator.router,
        "route",
        return_value="general"
    )

    mocker.patch.object(
        orchestrator.memory,
        "retrieve_relevant",
        return_value=[]
    )

    mocker.patch(
        "orchestrator.orchestrator.query_router",
        return_value={
            "content": "first draft response",
            "model": "test-model",
            "source": "test"
        }
    )

    mocker.patch.object(
        orchestrator,
        "_should_review",
        return_value=True
    )

    mocker.patch.object(
        orchestrator,
        "_handle_review",
        return_value="final reviewed response"
    )

    mocker.patch.object(
        orchestrator,
        "_collect_feedback"
    )

    orchestrator.process_single_turn("Please answer this test question")

    assert orchestrator.memory.conversations[-1]["agent"] == "final reviewed response"

    if os.path.exists(orchestrator.memory.memory_file):
        os.remove(orchestrator.memory.memory_file)