"""Shared-control logic coordinating EEG intent and exoskeleton state.

Translates classified movement intention into bounded, rate-limited high-level
command *requests* for the STM32 controller. Never commands actuators directly.
"""

from __future__ import annotations

from software.communication.protocol import CommandType
from software.control.safety_monitor import SafetyMonitor


class SharedController:
    """Placeholder shared-control coordinator."""

    def __init__(self, safety_monitor: SafetyMonitor) -> None:
        self._safety_monitor = safety_monitor

    def evaluate_intent(self, intent: str, confidence: float) -> CommandType:
        """Convert an EEG intent prediction into a safe high-level request.

        Returns ``CommandType.INHIBIT`` whenever safety preconditions fail.
        """
        if not self._safety_monitor.is_system_safe():
            return CommandType.INHIBIT
        # TODO: Implement confidence gating, state transitions, and mode checks.
        return CommandType.INHIBIT
