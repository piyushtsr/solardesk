import asyncio
import json

import httpx

from app.agent.providers.openrouter import OpenRouterProvider
from app.agent.schemas import Observation


def test_engine_selects_openrouter_provider(monkeypatch):
    from app.agent.engine import AgentEngine

    monkeypatch.setattr("app.agent.engine.agent_settings.agent_provider", "openrouter")

    assert isinstance(AgentEngine().provider, OpenRouterProvider)


def test_openrouter_status_reports_missing_key():
    provider = OpenRouterProvider()
    provider.api_key = ""

    result = asyncio.run(provider.check_connection())

    assert result["configured"] is False
    assert result["engine"] == "openrouter"
    assert "not configured" in result["message"].lower()


def test_openrouter_decision_uses_json_schema_and_validates_response(monkeypatch):
    provider = OpenRouterProvider()
    provider.api_key = "test-key"
    provider.model = "openrouter/free"
    provider.base_url = "https://openrouter.test/api/v1"
    response_content = json.dumps({
        "action": "click",
        "target_id": "element_12",
        "value": "",
        "description": "Open Customers",
        "requires_confirmation": False,
    })

    def handle_request(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert request.url.path == "/api/v1/chat/completions"
        assert request.headers["Authorization"] == "Bearer test-key"
        assert body["model"] == "openrouter/free"
        assert body["response_format"]["type"] == "json_schema"
        assert body["response_format"]["json_schema"]["strict"] is True
        assert body["provider"]["require_parameters"] is True
        return httpx.Response(200, json={
            "model": "nvidia/nemotron-3.5-super-vl:free",
            "choices": [{"message": {"content": response_content}}],
        })

    real_async_client = httpx.AsyncClient
    transport = httpx.MockTransport(handle_request)
    monkeypatch.setattr(
        "app.agent.providers.openrouter.httpx.AsyncClient",
        lambda **kwargs: real_async_client(transport=transport, **kwargs),
    )

    observation = Observation(
        route="/",
        title="Dashboard",
        viewport={"width": 1280, "height": 800},
    )
    decision = asyncio.run(provider.decide("Open Customers", observation))

    assert decision.action.value == "click"
    assert decision.target_id == "element_12"
    assert decision.value is None
