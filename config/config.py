import json
import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

class Config:
    """Configuration manager for the AI Orchestrator."""
    
    def __init__(self, config_path: str = None):
        """Initialize configuration from file and environment variables."""
        load_dotenv()
        
        if config_path is None:
            config_path = Path(__file__).resolve().parent / "default_config.json"
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self._apply_env_overrides()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        if self.config_path.exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _apply_env_overrides(self):
        """Apply environment variable overrides to configuration."""
        # OpenRouter settings
        if os.getenv("OPENROUTER_API_KEY"):
            self.config["openrouter"]["api_key"] = os.getenv("OPENROUTER_API_KEY")
        
        # Ollama settings
        if os.getenv("OLLAMA_BASE_URL"):
            self.config["ollama"]["base_url"] = os.getenv("OLLAMA_BASE_URL")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (supports nested keys with dot notation)."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """Get entire configuration section."""
        return self.config.get(section, {})
    
    def __getitem__(self, key: str) -> Any:
        """Allow dictionary-style access."""
        return self.get(key)

# Global configuration instance
config = Config()