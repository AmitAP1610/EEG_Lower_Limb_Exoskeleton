"""Select a detector on development runs, then compare on four separate participants."""
import argparse
from itertools import product
import json

import numpy as np
from scipy.linalg import eigh
from scipy.signal import butter, sosfiltfilt
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from scripts.prepare_webots_eeg import OUTPUT, load
from software.eeg_processing.classification.recorded_eeg import (
    BANDS, CHANNELS, DECISION_SAMPLES, SAMPLE_HZ, TAPER, WINDOW_SAMPLES,
    DecisionGate, foot_score,
)


DEVELOPMENT = ("S001", "S002", "S003")
TEST = ("S004", "S005", "S006", "S007")
BASELINE_GATE = {"on_threshold": .65, "off_threshold": .50, "on_windows": 2, "off_windows": 2}


def windows(uv, intervals):
    for left, right, label in intervals:
        for end in range(left + WINDOW_SAMPLES, min(right, uv.shape[1]) + 1, DECISION_SAMPLES):
            yield uv[:, end - WINDOW_SAMPLES:end], label


def spatial_filters(recordings):
    """Fit spatial filters on calibration windows only."""
    sos = butter(4, (8, 29), btype="bandpass", fs=SAMPLE_HZ, output="sos")
    covariance = {}
    for uv, intervals in recordings:
        for window, label in windows(sosfiltfilt(sos, uv), intervals):
            cov = window @ window.T
            covariance.setdefault(label, []).append(cov / max(np.trace(cov), 1e-9))
    means = {label: np.mean(items, axis=0) for label, items in covariance.items()}
    projections = []
    for negative in ("rest", "fists"):
        total = means["feet"] + means[negative]
        total = 0.9 * total + 0.1 * np.trace(total) / len(CHANNELS) * np.eye(len(CHANNELS))
        _, eigenvectors = eigh(means["feet"], total)
        projections.extend(eigenvectors[:, [-2, -1]].T)
    return np.array(projections)


def features(window, spatial):
    if spatial.size:
        window = np.vstack((window, spatial @ window))
    power = abs(np.fft.rfft((window - window.mean(axis=1, keepdims=True)) * TAPER)) ** 2
    bins_per_hz = WINDOW_SAMPLES // SAMPLE_HZ
    bands = [power[:, [f * bins_per_hz for f in band]].sum(axis=1) for band in BANDS]
    return np.log(np.maximum(np.stack(bands, axis=1), 1e-9)).ravel()


def fit(recordings, use_spatial):
    spatial = spatial_filters(recordings) if use_spatial else np.empty((0, len(CHANNELS)))
    x, y = zip(*[(features(window, spatial), label) for uv, spans in recordings for window, label in windows(uv, spans)])
    scaler = StandardScaler().fit(x)
    model = LogisticRegression(class_weight="balanced", max_iter=1000).fit(scaler.transform(x), y)
    return {
        "mean": scaler.mean_.tolist(), "scale": scaler.scale_.tolist(),
        "weights": model.coef_.tolist(), "bias": model.intercept_.tolist(),
        "classes": model.classes_.tolist(), "spatial": spatial.tolist(),
    }


def score_run(recording, model):
    uv, spans = recording
    spatial = np.array(model["spatial"])
    results = []
    for end in range(WINDOW_SAMPLES, uv.shape[1] + 1, DECISION_SAMPLES):
        score = foot_score(model, features(uv[:, end-WINDOW_SAMPLES:end], spatial))
        truth = next((label == "feet" for start, stop, label in spans
                      if start <= end - WINDOW_SAMPLES and end <= stop), None)
        at_onset = next((label == "feet" for start, stop, label in spans if start <= end - 1 < stop), None)
        results.append((score, truth, at_onset))
    return results


def counts(runs, settings):
    outcomes = {"tp": 0, "tn": 0, "fp": 0, "fn": 0, "false_request_onsets": 0, "scored_request_onsets": 0}
    for run in runs:
        gate = DecisionGate(**settings)
        for score, truth, current_label in run:
            previous = gate.active
            active = gate.update(score)
            if active and not previous and current_label is not None:
                outcomes["scored_request_onsets"] += 1
                outcomes["false_request_onsets"] += int(not current_label)
            if truth is not None:
                outcomes[("t" if truth == active else "f") + ("p" if active else "n")] += 1
    return outcomes


def metrics(outcomes):
    tp, tn, fp, fn = (outcomes[key] for key in ("tp", "tn", "fp", "fn"))
    sensitivity = tp / (tp + fn)
    false_positive_rate = fp / (fp + tn)
    return dict(outcomes, sensitivity=sensitivity, false_positive_rate=false_positive_rate,
                balanced_accuracy=(sensitivity + 1 - false_positive_rate) / 2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", choices=TEST, default=TEST[0])
    options = parser.parse_args()
    development = {False: [], True: []}
    for subject in DEVELOPMENT:
        calibration, validation = load(6, subject), load(10, subject)
        for spatial in development:
            development[spatial].append(score_run(validation, fit([calibration], spatial)))
    reference = metrics(counts(development[False], BASELINE_GATE))
    candidates = []
    for spatial, on, gap, votes in product((False, True), (.45, .55, .65, .75, .85), (.08, .16), (2, 3)):
        gate = {"on_threshold": on, "off_threshold": on - gap, "on_windows": votes, "off_windows": 2}
        result = metrics(counts(development[spatial], gate))
        candidates.append((spatial, gate, result))
    eligible = [entry for entry in candidates if entry[2]["false_positive_rate"] < reference["false_positive_rate"]]
    spatial, gate, selected = max(eligible or candidates, key=lambda entry: entry[2]["balanced_accuracy"])

    report = {"development": DEVELOPMENT, "held_out": TEST, "candidate": {
        "spatial_filters": spatial, "gate": gate}, "development_baseline": reference,
        "development_candidate": selected, "participants": {}}
    baseline_runs, candidate_runs = [], []
    for subject in TEST:
        calibration = [load(run, subject) for run in (6, 10)]
        test = load(14, subject)
        baseline = fit(calibration, False)
        candidate = fit(calibration, spatial)
        baseline_scores, candidate_scores = score_run(test, baseline), score_run(test, candidate)
        baseline_runs.append(baseline_scores)
        candidate_runs.append(candidate_scores)
        report["participants"][subject] = {
            "baseline": metrics(counts([baseline_scores], BASELINE_GATE)),
            "candidate": metrics(counts([candidate_scores], gate)),
        }
        if subject == options.demo:
            uv, _ = test
            candidate["gate"] = gate
            display_sos = butter(4, (0.7, 12), btype="bandpass", fs=SAMPLE_HZ, output="sos")
            bundle = {
                "recording": f"PhysioNet EEGMMIDB · {subject}R14 · Cz",
                "detector": "Calibrated feet imagery candidate",
                "sample_hz": SAMPLE_HZ, "channels": CHANNELS, "model": candidate,
                "samples_uv": uv.tolist(),
                "display_uv": sosfiltfilt(display_sos, uv[CHANNELS.index("CZ")]).round(3).tolist(),
            }
    report["pooled"] = {"baseline": metrics(counts(baseline_runs, BASELINE_GATE)),
                        "candidate": metrics(counts(candidate_runs, gate))}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.with_name("webots_eeg_comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"selected": report["candidate"], "pooled": report["pooled"]}, indent=2))


if __name__ == "__main__":
    main()
