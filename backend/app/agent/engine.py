from app.agent.config import agent_settings
from app.agent.providers.gemini import GeminiProvider
from app.agent.providers.deterministic import DeterministicProvider
from app.agent.providers.openrouter import OpenRouterProvider

class AgentEngine:
    def __init__(self):
        provider_name = agent_settings.agent_provider.lower()
        providers = {
            "deterministic": DeterministicProvider,
            "gemini": GeminiProvider,
            "openrouter": OpenRouterProvider,
        }
        try:
            provider_class = providers[provider_name]
        except KeyError as exc:
            raise ValueError(f"Unsupported agent provider: {provider_name}") from exc
        self.provider = provider_class()

    async def decide(self, instruction: str, observation):
        return await self.provider.decide(instruction, observation)

    async def status(self):
        return await self.provider.check_connection()

agent_engine = AgentEngine()
