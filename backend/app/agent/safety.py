from app.agent.schemas import ActionDecision, Observation

CONFIRM_NAMES = ('save', 'delete', 'remove', 'create', 'add', 'update', 'edit', 'submit', 'checkout', 'complete', 'export')

class SafetyValidator:
    def validate(self, decision: ActionDecision, observation: Observation) -> tuple[ActionDecision, str|None]:
        if decision.target_id:
            el = next((e for e in observation.elements if e.id == decision.target_id), None)
            if el is None:
                return decision, "target_id is not present in the current observation"
            if el.disabled:
                return decision, "target element is disabled"
        if decision.action.value in ('navigate',):
            route = decision.value or ''
            if route and not (route == '/' or route.startswith('/')):
                return decision, "external or invalid navigation is blocked"
        name = ""
        if decision.target_id:
            el = next((e for e in observation.elements if e.id == decision.target_id), None)
            name = f"{el.name} {el.text}".lower() if el else ""
        risky = any(word in name for word in CONFIRM_NAMES)
        if decision.action.value in ('click','key') and risky:
            decision.requires_confirmation = True
        if decision.requires_confirmation:
            return decision, None
        return decision, None
