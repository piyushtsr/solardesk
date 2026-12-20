import asyncio
from google import genai
from google.genai import types
from app.agent.config import agent_settings
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.schemas import ActionDecision, Observation
from app.agent.providers.base import BaseProvider

class GeminiProvider(BaseProvider):
    def __init__(self):
        self.api_key = agent_settings.gemini_api_key
        self.model = agent_settings.agent_model
        self.client = genai.Client(api_key=self.api_key) if self.api_key else None

    async def check_connection(self) -> dict:
        if not self.api_key or not self.client:
            return {"configured": False, "ok": False, "engine": "gemini", "message": "LLM provider not configured"}
        try:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, lambda: self.client.models.generate_content(
                model=self.model,
                contents="Reply with exactly: OK",
                config=types.GenerateContentConfig(max_output_tokens=8)
            ))
            return {"configured": True, "ok": True, "engine": "gemini", "model": self.model}
        except Exception as exc:
            return {"configured": True, "ok": False, "engine": "gemini", "model": self.model, "message": str(exc)}

    async def decide(self, instruction: str, observation: Observation) -> ActionDecision:
        if not self.client:
            raise RuntimeError("LLM provider not configured")
        schema = {
            "type": "object",
            "required": ["action", "description"],
            "properties": {
                "action": {"type": "string", "enum": ["click","type","clear","select","check","uncheck","scroll","focus","key","navigate","wait","highlight","complete","ask","confirm","fail"]},
                "target_id": {"type": "string"},
                "value": {"type": "string"},
                "description": {"type": "string"},
                "requires_confirmation": {"type":"boolean"}
            }
        }
        prompt = f"{SYSTEM_PROMPT}\n\nUSER INSTRUCTION:\n{instruction}\n\nCURRENT OBSERVATION:\n{observation.model_dump_json(indent=2)}"
        loop = asyncio.get_running_loop()
        response = await loop.run_in_executor(None, lambda: self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema,
                temperature=0
            )
        ))
        text = response.text or "{}"
        return ActionDecision.model_validate_json(text)
