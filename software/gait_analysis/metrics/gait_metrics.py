"""Simple summaries from timestamped heel-strike, toe-off, and knee-angle events."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Optional


@dataclass(frozen=True)
class GaitMetricsSummary:
    """Gait summary values; unavailable values are None."""

    cadence_spm: Optional[float] = None
    stride_time_sec: Optional[float] = None
    knee_rom_deg: Optional[float] = None
    stance_ratio: Optional[float] = None


def calculate_gait_metrics(events: list[dict[str, object]]) -> GaitMetricsSummary:
    """Summarize events with type, time_sec, and angle_deg for knee samples.

    Event types are ``heel_strike``, ``toe_off``, and ``knee_angle``. Stance
    ratio is the average heel-strike-to-toe-off duration divided by stride
    duration. Invalid records are ignored; these values are not clinical advice.
    """
    heel_strikes: list[float] = []
    toe_offs: list[float] = []
    knee_angles: list[float] = []
    for event in events:
        kind = event.get("type")
        time_sec = event.get("time_sec")
        if not isinstance(time_sec, (int, float)) or not isfinite(time_sec):
            continue
        if kind == "heel_strike":
            heel_strikes.append(float(time_sec))
        elif kind == "toe_off":
            toe_offs.append(float(time_sec))
        elif kind == "knee_angle":
            angle = event.get("angle_deg")
            if isinstance(angle, (int, float)) and isfinite(angle):
                knee_angles.append(float(angle))

    heel_strikes.sort()
    toe_offs.sort()
    intervals = [
        later - earlier
        for earlier, later in zip(heel_strikes, heel_strikes[1:])
        if later > earlier
    ]
    stride_time = sum(intervals) / len(intervals) if intervals else None
    stance_ratios: list[float] = []
    for heel, next_heel in zip(heel_strikes, heel_strikes[1:]):
        stride = next_heel - heel
        toe = next((value for value in toe_offs if heel < value < next_heel), None)
        if stride > 0 and toe is not None:
            stance_ratios.append((toe - heel) / stride)

    return GaitMetricsSummary(
        cadence_spm=60.0 / stride_time if stride_time else None,
        stride_time_sec=stride_time,
        knee_rom_deg=max(knee_angles) - min(knee_angles) if knee_angles else None,
        stance_ratio=sum(stance_ratios) / len(stance_ratios) if stance_ratios else None,
    )
