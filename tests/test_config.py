import pytest
import json
import tempfile
from pathlib import Path
from config.config import Config

@pytest.fixture
def temp_config_file():
    """Create a temporary config file for testing."""
    config_data = {
        "openrouter": {
            "url": "https://test.com",
            "retries": 3,
            "timeout": 60
        },
        "ollama": {
            "base_url": "http://localhost:11434",
            "model": "test-model"
        },
        "test_section": {
            "key1": "value1",
            "key2": 42
        }
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config_data, f)
        temp_path = f.name
    
    yield temp_path
    
    # Cleanup
    Path(temp_path).unlink(missing_ok=True)

def test_config_load(temp_config_file):
    """Test that Config loads from file correctly."""
    config = Config(temp_config_file)
    assert config.get("openrouter.url") == "https://test.com"
    assert config.get("openrouter.retries") == 3
    assert config.get("test_section.key1") == "value1"

def test_config_get_with_default():
    """Test that get returns default value for missing keys."""
    config = Config()
    assert config.get("nonexistent.key", "default") == "default"
    assert config.get("nonexistent.key") is None

def test_config_get_section(temp_config_file):
    """Test that get_section returns entire section."""
    config = Config(temp_config_file)
    section = config.get_section("test_section")
    assert section["key1"] == "value1"
    assert section["key2"] == 42

def test_config_dot_notation(temp_config_file):
    """Test that dot notation works for nested keys."""
    config = Config(temp_config_file)
    assert config.get("openrouter.url") == "https://test.com"
    assert config.get("ollama.model") == "test-model"