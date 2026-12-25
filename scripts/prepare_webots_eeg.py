"""Train on PhysioNet S001 runs 06/10, export and evaluate a replay of run 14.

Run from the repo root with: python -m scripts.prepare_webots_eeg
Dataset: Schalk et al., EEG Motor Movement/Imagery Dataset, PhysioNet v1.0.0.
https://doi.org/10.13026/C28G6P (Open Data Commons Attribution License v1.0).
"""

import json
from pathlib import Path

import mne
import numpy as np
from scipy.signal import butter, sosfiltfilt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, confusion_matrix
from sklearn.preprocessing import StandardScaler

from software.eeg_processing.classification.recorded_eeg import (
    CHANNELS, DECISION_SAMPLES, SAMPLE_HZ, WINDOW_SAMPLES,
    RecordedReplay, bandpower_features, foot_score,
)


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "eeg" / "eegmmidb" / "S001"
OUTPUT = ROOT / "data" / "processed" / "webots_recorded_eeg.json"
LABELS = {"T0": "rest", "T1": "fists", "T2": "feet"}


def load(run, subject="S001"):
    raw = mne.io.read_raw_edf(RAW.parent / subject / f"{subject}R{run:02d}.edf", preload=False, verbose="ERROR")
    if raw.info["sfreq"] != SAMPLE_HZ:
        raise ValueError("Unexpected recording sample rate")
    channel_map = {channel.rstrip(".").upper(): channel for channel in raw.ch_names}
    uv = raw.get_data(picks=[channel_map[name] for name in CHANNELS]) * 1e6
    # Common average across the chosen central electrodes; stored at full rate for replay.
    uv -= uv.mean(axis=0)
    uv = uv.round(3)
    intervals = []
    for onset, duration, code in zip(raw.annotations.onset, raw.annotations.duration, raw.annotations.description):
        if code in LABELS:
            intervals.append((round(onset * SAMPLE_HZ), round((onset + duration) * SAMPLE_HZ), LABELS[code]))
    return uv, intervals


def labelled_windows(uv, intervals):
    for start, end, label in intervals:
        for right in range(start + WINDOW_SAMPLES, min(end, uv.shape[1]) + 1, DECISION_SAMPLES):
            yield bandpower_features(uv[:, right - WINDOW_SAMPLES:right].tolist()), label


def main():
    training = []
    for run in (6, 10):
        training.extend(labelled_windows(*load(run)))
    train_x, train_y = zip(*training)
    scaler = StandardScaler().fit(train_x)
    estimator = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=0)
    estimator.fit(scaler.transform(train_x), train_y)
    model = {
        "mean": scaler.mean_.tolist(), "scale": scaler.scale_.tolist(),
        "weights": estimator.coef_.tolist(), "bias": estimator.intercept_.tolist(),
        "classes": estimator.classes_.tolist(),
    }
    uv, intervals = load(14)
    heldout = list(labelled_windows(uv, intervals))
    truth = [label == "feet" for _, label in heldout]
    predictions = [foot_score(model, features) >= 0.65 for features, _ in heldout]
    display_sos = butter(4, (0.7, 12), btype="bandpass", fs=SAMPLE_HZ, output="sos")
    display = sosfiltfilt(display_sos, uv[CHANNELS.index("CZ")]).round(3)
    bundle = {
        "recording": "PhysioNet EEGMMIDB · S001R14 · Cz",
        "sample_hz": SAMPLE_HZ, "channels": CHANNELS, "model": model,
        "samples_uv": uv.tolist(), "display_uv": display.tolist(),
    }
    # Score the actual request gate on the continuous held-out stream.
    replay = RecordedReplay(bundle)
    gate_truth, gate_predictions = [], []
    for endpoint in range(WINDOW_SAMPLES - 1, uv.shape[1], DECISION_SAMPLES):
        _, _, request, _ = replay.sample_at(endpoint / SAMPLE_HZ)
        label = next((label for left, right, label in intervals
                      if left <= endpoint + 1 - WINDOW_SAMPLES and endpoint < right), None)
        if label is not None:
            gate_truth.append(label == "feet")
            gate_predictions.append(request)
    metrics = {}
    for name, labels, decisions in (("score_at_0_65", truth, predictions),
                                    ("continuous_request_gate", gate_truth, gate_predictions)):
        tn, fp, fn, tp = confusion_matrix(labels, decisions, labels=[False, True]).ravel()
        metrics[name] = {
            "balanced_accuracy": balanced_accuracy_score(labels, decisions),
            "true_negative": int(tn), "false_positive": int(fp), "false_negative": int(fn), "true_positive": int(tp),
        }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False), encoding="utf-8")
    OUTPUT.with_name("webots_recorded_eeg_evaluation.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
