import pytest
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