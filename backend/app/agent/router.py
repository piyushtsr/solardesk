import asyncio
import time
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.agent.config import agent_settings
from app.agent.engine import agent_engine
from app.agent.safety import SafetyValidator
from app.agent.schemas import Observation, AgentStatus
from app.agent.session import session_manager

router = APIRouter()
safety = SafetyValidator()

@router.get('/agent/health')
async def agent_health():
    provider_status = await agent_engine.status()
    return {"status":"ok", **provider_status}

@router.get('/agent/status')
async def agent_status():
    provider_status = await agent_engine.status()
    return {"engine": agent_settings.agent_engine, "provider": agent_settings.agent_provider, "configured": provider_status.get("configured", False), **provider_status}

@router.websocket('/agent/session')
async def agent_session(ws: WebSocket):
    await ws.accept()
    session = session_manager.get(None)
    await ws.send_json({"type":"session","session_id":session.id,"status":session.status.value})
    instruction = ""
    try:
        while True:
            msg = await ws.receive_json()
            kind = msg.get('type')
            if kind == 'cancel':
                session.cancelled = True; session.status = AgentStatus.STOPPED
                await ws.send_json({"type":"status","status":session.status.value,"message":"Task stopped"})
                continue
            if kind in ('task','observation','confirm_reply','task_update'):
                if kind == 'task':
                    instruction = msg.get('instruction','')
                    session.cancelled = False; session.status = AgentStatus.RUNNING
                    session.started_at = time.monotonic(); session.steps = 0
                if kind == 'confirm_reply':
                    if not msg.get('approved'):
                        session.status = AgentStatus.WAITING_USER
                        await ws.send_json({"type":"status","status":session.status.value,"message":"Confirmation declined"})
                        continue
                    session.status = AgentStatus.RUNNING
                if session.cancelled:
                    await ws.send_json({"type":"status","status":"stopped","message":"Task stopped"}); continue
                if time.monotonic() - session.started_at > agent_settings.agent_timeout_seconds:
                    session.status = AgentStatus.FAILED
                    await ws.send_json({"type":"status","status":"failed","message":"Task timeout"}); continue
                if session.steps >= agent_settings.agent_max_steps:
                    session.status = AgentStatus.FAILED
                    await ws.send_json({"type":"status","status":"failed","message":"Maximum step limit reached"}); continue
                try:
                    observation = Observation.model_validate(msg.get('observation', {}))
                except Exception as exc:
                    await ws.send_json({"type":"error","message":f"Invalid observation: {exc}"}); continue
                session.steps += 1
                await ws.send_json({"type":"activity","message":"Observing and deciding next action"})
                try:
                    decision = await asyncio.wait_for(agent_engine.decide(instruction, observation), timeout=agent_settings.agent_timeout_seconds)
                except asyncio.TimeoutError:
                    session.status = AgentStatus.FAILED
                    await ws.send_json({"type":"status","status":"failed","message":"Provider timeout"}); continue
                except Exception as exc:
                    session.status = AgentStatus.FAILED
                    await ws.send_json({"type":"status","status":"failed","message":str(exc)}); continue
                decision, safety_error = safety.validate(decision, observation)
                if safety_error:
                    await ws.send_json({"type":"error","message":safety_error}); continue
                if decision.action.value == 'confirm':
                    session.status = AgentStatus.WAITING_CONFIRMATION
                    await ws.send_json({"type":"confirmation","id":f"confirm-{session.steps}","decision":decision.model_dump(),"message":decision.description or "Approve this action?","status":session.status.value})
                elif decision.action.value in ('ask',):
                    session.status = AgentStatus.WAITING_USER
                    await ws.send_json({"type":"status","status":session.status.value,"message":decision.description or "Additional information is required","decision":decision.model_dump()})
                elif decision.action.value == 'complete':
                    session.status = AgentStatus.COMPLETED
                    await ws.send_json({"type":"status","status":session.status.value,"message":decision.description or "Task completed","decision":decision.model_dump()})
                elif decision.action.value == 'fail':
                    session.status = AgentStatus.FAILED
                    await ws.send_json({"type":"status","status":"failed","message":decision.description or "Task could not be completed"})
                else:
                    await ws.send_json({"type":"action","decision":decision.model_dump(),"step":session.steps})
    except WebSocketDisconnect:
        session.cancelled = True
