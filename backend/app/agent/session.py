import time
import uuid
from app.agent.schemas import AgentStatus

class AgentSession:
    def __init__(self):
        self.id = uuid.uuid4().hex
        self.status = AgentStatus.IDLE
        self.steps = 0
        self.started_at = 0.0
        self.cancelled = False
        self.confirmation_id: str|None = None
        self.awaiting_confirmation = False

class SessionManager:
    def __init__(self):
        self._sessions: dict[str, AgentSession] = {}

    def get(self, session_id: str|None) -> AgentSession:
        if not session_id or session_id not in self._sessions:
            s = AgentSession(); self._sessions[s.id] = s
            return s
        return self._sessions[session_id]

session_manager = SessionManager()
