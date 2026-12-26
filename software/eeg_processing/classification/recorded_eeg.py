"""Signal features, linear classifier and replay for the Webots demo."""

from dataclasses import dataclass
import math


SAMPLE_HZ = 160
WINDOW_SAMPLES = 320
DECISION_SAMPLES = 40
CHANNELS = ("FC3", "FCZ", "FC4", "C3", "CZ", "C4", "CP3", "CPZ", "CP4")
BANDS = ((8, 10, 12), (14, 16, 18, 20), (22, 24, 26, 28))
TAPER = tuple(0.5 - 0.5 * math.cos(math.tau * i / (WINDOW_SAMPLES - 1)) for i in range(WINDOW_SAMPLES))
COEFFICIENTS = tuple(tuple(2 * math.cos(math.tau * f / SAMPLE_HZ) for f in band) for band in BANDS)


def bandpower_features(channels):
    """Calculate log spectral power over a trailing, tapered two-second window."""
    features = []
    for channel in channels:
        centered = sum(channel) / WINDOW_SAMPLES
        tapered = [(value - centered) * weight for value, weight in zip(channel, TAPER)]
        for coefficients in COEFFICIENTS:
            power = 0.0
            for coefficient in coefficients:
                last = previous = 0.0
                for value in tapered:
                    previous, last = last, value + coefficient * last - previous
                power += max(0.0, last * last + previous * previous - coefficient * last * previous)
            features.append(math.log(max(power, 1e-9)))
    return features


def foot_score(model, features):
    standardized = [(x - mean) / scale for x, mean, scale in zip(features, model["mean"], model["scale"])]
    logits = [
        bias + sum(weight * value for weight, value in zip(weights, standardized))
        for weights, bias in zip(model["weights"], model["bias"])
    ]
    largest = max(logits)
    values = [math.exp(logit - largest) for logit in logits]
    return values[model["classes"].index("feet")] / sum(values)


@dataclass
class DecisionGate:
    on_threshold: float = 0.65
    off_threshold: float = 0.50
    on_windows: int = 2
    off_windows: int = 2
    active: bool = False
    consecutive: int = 0

    def update(self, score):
        qualifies = score < self.off_threshold if self.active else score >= self.on_threshold
        self.consecutive = self.consecutive + 1 if qualifies else 0
        if self.consecutive >= (self.off_windows if self.active else self.on_windows):
            self.active = not self.active
            self.consecutive = 0
        return self.active


class RecordedReplay:
    """Loop raw recorded windows and classify each one as it reaches the controller."""

    def __init__(self, bundle):
        if bundle["sample_hz"] != SAMPLE_HZ or tuple(bundle["channels"]) != CHANNELS:
            raise ValueError("Recorded EEG bundle has incompatible channels or sample rate")
        self.model = bundle["model"]
        self.samples = bundle["samples_uv"]
        self.display = bundle["display_uv"]
        self.recording = bundle["recording"]
        if len(self.samples) != len(CHANNELS) or not self.display or any(
            len(channel) != len(self.display) for channel in self.samples
        ) or len(self.display) < WINDOW_SAMPLES:
            raise ValueError("Recorded EEG channels have inconsistent sample counts")
        self.cycle = 0
        self.reset()

    def reset(self):
        self.gate = DecisionGate(**self.model.get("gate", {}))
        self.index = -1
        self.score = 0.0
        self.first_index = 0

    def restart_at(self, simulation_time):
        """Require a new full window after the stream resumes or the operator re-arms."""
        absolute = int(simulation_time * SAMPLE_HZ + 1e-8)
        self.reset()
        self.cycle, self.first_index = divmod(absolute, len(self.display))
        self.index = self.first_index - 1

    def sample_at(self, simulation_time):
        absolute = int(simulation_time * SAMPLE_HZ + 1e-8)
        cycle, index = divmod(absolute, len(self.display))
        if cycle != self.cycle or index < self.index:
            self.reset()
            self.cycle = cycle
        for sample_index in range(self.index + 1, index + 1):
            start = sample_index + 1 - WINDOW_SAMPLES
            if start >= self.first_index and (start - self.first_index) % DECISION_SAMPLES == 0:
                channels = [channel[start:sample_index + 1] for channel in self.samples]
                projected = [
                    [sum(weight * value for weight, value in zip(weights, column)) for column in zip(*channels)]
                    for weights in self.model.get("spatial", [])
                ]
                features = bandpower_features(channels + projected)
                self.score = foot_score(self.model, features)
                self.gate.update(self.score)
        self.index = index
        return self.display[index], self.score, self.gate.active, index / SAMPLE_HZ
