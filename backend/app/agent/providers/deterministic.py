from app.agent.providers.base import BaseProvider
from app.agent.schemas import ActionDecision, Observation

class DeterministicProvider(BaseProvider):
    """Offline scripted provider used only for protocol/loop tests."""
    async def decide(self, instruction: str, observation: Observation) -> ActionDecision:
        text = instruction.lower()
        if "pending" in text:
            for el in observation.elements:
                if el.tag == "select":
                    return ActionDecision(action="select", target_id=el.id, value="Pending", description="Select the Pending status filter")
        if "customers" in text:
            for el in observation.elements:
                if el.tag == "a" and "customer" in el.name.lower():
                    return ActionDecision(action="click", target_id=el.id, description="Open the Customers page")
        if "reports" in text:
            for el in observation.elements:
                if el.tag == "a" and "report" in el.name.lower():
                    return ActionDecision(action="click", target_id=el.id, description="Open the Reports page")
        return ActionDecision(action="complete", description="Deterministic test task completed")

    async def check_connection(self) -> dict:
        return {"configured": True, "ok": True, "engine": "deterministic", "model": "offline-test-provider"}
