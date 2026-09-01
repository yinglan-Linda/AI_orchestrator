import pytest
import json
import tempfile
import os
import uuid
from pathlib import Path
from memory.memory import SimpleMemory

@pytest.fixture
def temp_memory_file():
    """Create a temporary memory file for testing."""
    memory_data = {
        "conversations": [],
        "preferences": {
            "preferred_agents": {},
            "feedback_count": 0
        }
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(memory_data, f)
        temp_path = f.name
    
    yield temp_path
    
    # Cleanup
    Path(temp_path).unlink(missing_ok=True)

def test_memory_save_conversation():
    """Test saving conversation to memory."""
    # Use unique user_id to avoid conflicts with existing files
    unique_id = str(uuid.uuid4())
    memory = SimpleMemory(user_id=f"test_user_{unique_id}")
    memory.save_conversation("Hello", "Hi there")
    
    conversations = memory.conversations
    assert len(conversations) == 1
    assert conversations[0]["user"] == "Hello"
    assert conversations[0]["agent"] == "Hi there"
    
    # Cleanup
    if os.path.exists(memory.memory_file):
        os.remove(memory.memory_file)

def test_memory_save_preference():
    """Test saving user preference."""
    # Use unique user_id to avoid conflicts with existing files
    unique_id = str(uuid.uuid4())
    memory = SimpleMemory(user_id=f"test_user_{unique_id}")
    memory.save_preference("coding", 5)
    
    preferences = memory.preferences
    assert "coding" in preferences["preferred_agents"]
    assert preferences["preferred_agents"]["coding"] == 5.0
    assert preferences["feedback_count"] == 1
    
    # Cleanup
    pref_file = f"preferences_{memory.user_id}.json"
    if os.path.exists(pref_file):
        os.remove(pref_file)
    if os.path.exists(memory.memory_file):
        os.remove(memory.memory_file)

def test_memory_retrieve_relevant():
    """Test retrieving relevant conversation history."""
    # Use unique user_id to avoid conflicts with existing files
    unique_id = str(uuid.uuid4())
    memory = SimpleMemory(user_id=f"test_user_{unique_id}")

    memory.save_conversation("Tell me about memory retrieval.", "Memory retrieval finds useful past context.")
    memory.save_conversation("Explain memory retrieval again.", "Memory retrieval can use scoring.")
    
    relevant = memory.retrieve_relevant("memory retrieval", top_k=2)
    assert relevant[0]["user"] == "Explain memory retrieval again."
    
    # Cleanup
    if os.path.exists(memory.memory_file):
        os.remove(memory.memory_file)

def test_memory_save_style_preference():
    """Test saving user style preference."""
    unique_id = str(uuid.uuid4())
    memory = SimpleMemory(user_id=f"test_user_{unique_id}")

    memory.save_style_preference("concise")

    assert memory.preferences["style_scores"]["concise"] == 1
    assert memory.preferences["preferred_style"] == "concise"

    # Cleanup
    pref_file = f"preferences_{memory.user_id}.json"
    if os.path.exists(pref_file):
        os.remove(pref_file)
    if os.path.exists(memory.memory_file):
        os.remove(memory.memory_file)