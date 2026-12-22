"""Software-side safety monitoring interface.

Monitors communication health, sensor validity, and reported STM32 safety
state. Note: This module is a secondary software safeguard only; the STM32
firmware and hardware E-stop remain the final safety authorities.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SafetyStatus:
    """Snapshot of software-observed safety conditions."""

    comms_ok: bool = False
    sensors_valid: bool = False
    stm32_ready: bool = False
    estop_active: bool = True


class SafetyMonitor:
    """Tracks software safety preconditions before issuing command requests."""

    def __init__(self) -> None:
        self.status = SafetyStatus()

    def is_system_safe(self) -> bool:
        """Return True only when all software safety preconditions pass."""
        return (
            self.status.comms_ok
            and self.status.sensors_valid
            and self.status.stm32_ready
            and not self.status.estop_active
        )
