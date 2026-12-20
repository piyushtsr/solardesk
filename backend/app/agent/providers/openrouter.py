import httpx
from app.agent.config import agent_settings
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.schemas import ActionDecision, Observation
from app.agent.providers.base import BaseProvider


ACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "action": {
            "type": "string",
            "enum": [
                "click", "type", "clear", "select", "check", "uncheck",
                "scroll", "focus", "key", "navigate", "wait", "highlight",
                "complete", "ask", "confirm", "fail",
            ],
        },
        "target_id": {"type": "string"},
        "value": {"type": "string"},
        "description": {"type": "string"},
        "requires_confirmation": {"type": "boolean"},
    },
    "required": [
        "action", "target_id", "value", "description", "requires_confirmation",
    ],
    "additionalProperties": False,
}


class OpenRouterProvider(BaseProvider):
    def __init__(self):
        self.api_key = agent_settings.openrouter_api_key
        self.model = agent_settings.openrouter_model
        self.base_url = agent_settings.openrouter_base_url.rstrip("/")

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def _chat_completion(self, payload: dict, timeout: float = 45) -> dict:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=payload,
            )
        if response.is_error:
            try:
                body = response.json()
                error = body.get("error", {})
                message = error.get("message") or body.get("message") or response.reason_phrase
            except (ValueError, AttributeError):
                message = response.reason_phrase
            raise RuntimeError(f"OpenRouter request failed ({response.status_code}): {str(message)[:500]}")
        return response.json()

    async def check_connection(self) -> dict:
        if not self.api_key:
            return {
                "configured": False,
                "ok": False,
                "engine": "openrouter",
                "model": self.model,
                "message": "OpenRouter API key not configured",
            }
        try:
            result = await self._chat_completion({
                "model": self.model,
                "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
                "max_tokens": 8,
                "temperature": 0,
            }, timeout=20)
            content = result["choices"][0]["message"].get("content")
            if not content:
                raise RuntimeError("OpenRouter returned an empty health-check response")
            return {
                "configured": True,
                "ok": True,
                "engine": "openrouter",
                "model": result.get("model", self.model),
            }
        except Exception as exc:
            return {
                "configured": True,
                "ok": False,
                "engine": "openrouter",
                "model": self.model,
                "message": str(exc),
            }

    async def decide(self, instruction: str, observation: Observation) -> ActionDecision:
        if not self.api_key:
            raise RuntimeError("OpenRouter API key not configured")
        user_content = (
            f"USER INSTRUCTION:\n{instruction}\n\n"
            f"CURRENT OBSERVATION:\n{observation.model_dump_json(indent=2)}"
        )
        result = await self._chat_completion({
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            "temperature": 0,
            "max_tokens": 512,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "solardesk_agent_action",
                    "strict": True,
                    "schema": ACTION_SCHEMA,
                },
            },
            "provider": {"require_parameters": True},
        }, timeout=agent_settings.agent_timeout_seconds)
        try:
            content = result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("OpenRouter response did not contain a chat completion") from exc
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("OpenRouter returned an empty action")
        decision = ActionDecision.model_validate_json(content)
        if decision.target_id == "":
            decision.target_id = None
        if decision.value == "":
            decision.value = None
        return decision
