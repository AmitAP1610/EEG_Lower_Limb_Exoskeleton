"""Placeholder unit test for software.control.safety_monitor."""

from software.control.safety_monitor import SafetyMonitor


def test_safety_monitor_defaults_to_unsafe() -> None:
    """System must default to an unsafe/inhibited state until verified."""
    monitor = SafetyMonitor()
    assert monitor.is_system_safe() is False
