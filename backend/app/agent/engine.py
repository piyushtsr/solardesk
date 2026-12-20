from app.agent.config import agent_settings
from app.agent.providers.gemini import GeminiProvider
from app.agent.providers.deterministic import DeterministicProvider

class AgentEngine:
    def __init__(self):
        provider_name = agent_settings.agent_provider.lower()
        self.provider = DeterministicProvider() if provider_name == "deterministic" else GeminiProvider()

    async def decide(self, instruction: str, observation):
        return await self.provider.decide(instruction, observation)

    async def status(self):
        return await self.provider.check_connection()

agent_engine = AgentEngine()
