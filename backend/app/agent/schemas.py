from enum import Enum
from typing import Optional, Literal
from pydantic import BaseModel, Field

class AgentAction(str, Enum):
    CLICK="click"; TYPE="type"; CLEAR="clear"; SELECT="select"; CHECK="check"; UNCHECK="uncheck"
    SCROLL="scroll"; FOCUS="focus"; KEY="key"; NAVIGATE="navigate"; WAIT="wait"; HIGHLIGHT="highlight"; COMPLETE="complete"; ASK="ask"; CONFIRM="confirm"; FAIL="fail"

class ActionDecision(BaseModel):
    action: AgentAction
    target_id: Optional[str] = None
    value: Optional[str] = None
    description: str = ""
    requires_confirmation: bool = False

class ObservationElement(BaseModel):
    id: str
    tag: str
    role: Optional[str]=None
    name: str=""
    text: str=""
    value: Optional[str]=None
    rect: dict
    disabled: bool=False
    hidden: bool=False
    options: list[str]=[]

class Observation(BaseModel):
    route: str
    title: str
    page_text: str=""
    viewport: dict
    elements: list[ObservationElement]=[]
    validation_errors: list[str]=[]
    loading: bool=False

class AgentStatus(str, Enum):
    IDLE="idle"; RUNNING="running"; WAITING_CONFIRMATION="waiting_confirmation"; WAITING_USER="waiting_user"; COMPLETED="completed"; FAILED="failed"; STOPPED="stopped"
