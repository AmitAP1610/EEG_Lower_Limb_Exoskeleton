"""Motion interlock and local command inbox for the Webots fault demonstration."""

from dataclasses import dataclass
import json
from pathlib import Path
import time
from uuid import uuid4


COMMAND_ROOT = Path(__file__).resolve().parents[2] / "logs" / "webots_fault_commands"
EEG_STALE_AFTER_S = 0.25
ESTOP_REASON = "Emergency stop pressed"


def send_fault_command(run_id: str, action: str) -> None:
    """Publish a complete command to one simulator run."""
    if len(run_id) != 32 or any(char not in "0123456789abcdef" for char in run_id):
        raise ValueError("Invalid simulator run identifier")
    run = COMMAND_ROOT / run_id
    token = f"{time.time_ns():020}-{uuid4().hex}"
    temporary = run / f"{token}.tmp"
    try:
        temporary.write_text(json.dumps({"action": action, "sent_at": time.time()}), encoding="utf-8")
        temporary.replace(run / f"{token}.json")
    finally:
        temporary.unlink(missing_ok=True)


@dataclass
class SimulatedEegInterlock:
    armed: bool = True
    eeg_available: bool = True
    fault_latched: bool = False
    pending_fault: str | None = None
    latched_reason: str = ""
    hold_deg: float | None = None
    estop_pressed: bool = False

    def command(self, action: str, measured_deg: float) -> str:
        if action in {"interrupt", "stale", "estop_on_flexion"}:
            if self.armed and self.eeg_available and self.pending_fault is None:
                self.pending_fault = action
                label = {"interrupt": "Interrupt", "stale": "Stale EEG injection", "estop_on_flexion": "Emergency stop"}[action]
                return f"{label} scheduled for the next knee flexion."
            return "Fault injection rejected. Arm the controller with EEG available and no fault pending."
        if action == "estop":
            return self.press_estop(measured_deg)
        if action == "release_estop":
            if not self.estop_pressed:
                return "Release rejected. The emergency stop button is already released."
            self.estop_pressed = False
            return "Emergency stop released. Stop remains latched."
        if action == "restore":
            if not self.eeg_available:
                self.eeg_available = True
                return "EEG restored. Stop remains latched."
            return "Restore rejected. EEG is already available."
        if action == "reset":
            if self.estop_pressed:
                return "Reset rejected. Release the emergency stop first."
            if not self.eeg_available:
                return "Reset rejected. Restore EEG first."
            if self.fault_latched:
                self.fault_latched = False
                self.armed = False
                return "Reset accepted. Controller disarmed. Re-arm required."
            return "Reset rejected. No stop is latched."
        if action == "arm":
            if self.estop_pressed:
                return "Re-arm rejected. Release the emergency stop and reset first."
            if self.fault_latched and self.latched_reason == ESTOP_REASON:
                return "Re-arm rejected. Reset the emergency stop latch first."
            if self.fault_latched or not self.eeg_available:
                return "Re-arm rejected. Restore EEG and reset the latched stop first."
            if self.armed:
                return "Re-arm rejected. Controller is already armed."
            self.hold_deg = measured_deg
            self.armed = True
            return "Re-arm accepted. Waiting for a fresh EEG movement request."
        return "Unknown command rejected."

    def stop(self, measured_deg: float, reason: str) -> None:
        self.eeg_available = False
        if not self.fault_latched:
            self.latch(measured_deg, reason)

    def press_estop(self, measured_deg: float) -> str:
        if self.estop_pressed:
            return "Emergency stop is already pressed."
        self.estop_pressed = True
        self.latch(measured_deg, ESTOP_REASON)
        return ESTOP_REASON

    def latch(self, measured_deg: float, reason: str) -> None:
        self.pending_fault = None
        self.fault_latched = True
        self.latched_reason = reason
        self.armed = False
        self.hold_deg = measured_deg

    @property
    def state(self) -> str:
        if self.fault_latched:
            return "Stop latched"
        if not self.armed:
            return "Disarmed"
        return "Armed"

    @property
    def stop_reason(self) -> str:
        if self.fault_latched:
            return self.latched_reason
        if not self.armed:
            return "Reset complete. Re-arm required."
        return ""
