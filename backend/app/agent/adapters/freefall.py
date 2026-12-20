"""Optional Freefall brain adapter.

Freefall protocol v1 uses ws://127.0.0.1:8765/v1/session and exposes
session.create/input.text.append/computer.commands events. The native app and OS
capture are not used; the SolarDesk browser client owns DOM observation and
execution. This adapter is reserved for a future protocol bridge.
"""

class FreefallAdapter:
    def __init__(self, url: str):
        self.url = url

    def status(self) -> dict:
        return {"available": False, "reason": "SolarDesk uses browser-owned observation/execution; native Freefall bridge not enabled", "url": self.url}
