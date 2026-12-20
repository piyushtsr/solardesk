from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[3]

class AgentSettings(BaseSettings):
    agent_engine: str = "auto"
    agent_provider: str = "gemini"
    gemini_api_key: str = ""
    agent_model: str = "gemini-3.5-flash-lite"
    openrouter_api_key: str = ""
    openrouter_model: str = "openrouter/free"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    agent_max_steps: int = 25
    agent_timeout_seconds: int = 180
    freefall_brain_url: str = "ws://127.0.0.1:8765/v1/session"

    model_config = SettingsConfigDict(env_file=BASE_DIR / '.env', extra='ignore', env_prefix='')

agent_settings = AgentSettings()
