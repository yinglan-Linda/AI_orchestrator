import pytest
import tempfile
from pathlib import Path
from retrieval.rag import search_knowledge
from retrieval.context_builder import ContextBuilder

@pytest.fixture
def temp_knowledge_file():
    """Create a temporary knowledge file for testing."""
    knowledge_content = """
Python is a programming language.
JavaScript is used for web development.
Machine learning is a subset of artificial intelligence.
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(knowledge_content)
        temp_path = f.name
    
    yield temp_path
    
    # Cleanup
    Path(temp_path).unlink(missing_ok=True)

def test_search_knowledge(temp_knowledge_file):
    """Test RAG knowledge retrieval."""
    results = search_knowledge("Python programming", file_path=temp_knowledge_file, top_k=2)
    assert len(results) > 0
    assert any("Python" in result for result in results)

def test_context_builder():
    """Test context building with RAG and history."""
    builder = ContextBuilder({"knowledge_file": "test.md", "top_k": 3})
    
    knowledge_chunks = ["Knowledge chunk 1", "Knowledge chunk 2"]
    relevant_history = [
        {"user": "Question 1", "agent": "Answer 1"},
        {"user": "Question 2", "agent": "Answer 2"}
    ]
    
    context = builder.build_context("Test question", knowledge_chunks, relevant_history)
    assert "Knowledge chunk 1" in context
    assert "Question 1" in context
    assert "Test question" in context