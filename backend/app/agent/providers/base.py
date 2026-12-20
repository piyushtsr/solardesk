from abc import ABC, abstractmethod
from app.agent.schemas import ActionDecision, Observation

class BaseProvider(ABC):
    @abstractmethod
    async def decide(self, instruction: str, observation: Observation) -> ActionDecision: ...

    @abstractmethod
    async def check_connection(self) -> dict: ...
