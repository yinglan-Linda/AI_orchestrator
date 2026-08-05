import pytest
from agents.coding_agent import CodingAgent
from agents.academic_agent import AcademicAgent
from agents.general_agent import GeneralAgent
from agents.humanize_agent import HumanizeAgent
from agents.base_agent import BaseAgent

def test_base_agent_interface():
    """Test that BaseAgent defines required methods."""
    assert hasattr(BaseAgent, 'get_system_prompt')
    assert hasattr(BaseAgent, 'build_prompt')
    assert hasattr(BaseAgent, 'execute')

def test_coding_agent_instantiation():
    """Test that CodingAgent can be instantiated."""
    agent = CodingAgent()
    assert agent.agent_type == "coding"
    assert callable(agent.get_system_prompt)
    assert callable(agent.build_prompt)

def test_academic_agent_instantiation():
    """Test that AcademicAgent can be instantiated."""
    agent = AcademicAgent()
    assert agent.agent_type == "academic"
    assert callable(agent.get_system_prompt)

def test_general_agent_instantiation():
    """Test that GeneralAgent can be instantiated."""
    agent = GeneralAgent()
    assert agent.agent_type == "general"
    assert callable(agent.get_system_prompt)

def test_humanize_agent_instantiation():
    """Test that HumanizeAgent can be instantiated."""
    agent = HumanizeAgent()
    assert agent.agent_type == "humanize"
    assert callable(agent.get_system_prompt)

def test_agent_system_prompts():
    """Test that agents return system prompts."""
    coding_agent = CodingAgent()
    academic_agent = AcademicAgent()
    general_agent = GeneralAgent()
    
    coding_prompt = coding_agent.get_system_prompt()
    academic_prompt = academic_agent.get_system_prompt()
    general_prompt = general_agent.get_system_prompt()
    
    assert len(coding_prompt) > 0
    assert len(academic_prompt) > 0
    assert len(general_prompt) > 0
    assert "coding" in coding_prompt.lower() or "code" in coding_prompt.lower()
    assert "academic" in academic_prompt.lower() or "research" in academic_prompt.lower()