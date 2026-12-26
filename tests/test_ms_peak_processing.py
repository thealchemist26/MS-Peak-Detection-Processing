"""Run with `python -m pytest tests`."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import ms_peak_processing as ms

PEAKS = [200.0, 327.14, 450.0]


@pytest.fixture
def spectrum():
    mz = np.linspace(100, 600, 5001)
    baseline = 1000 + 500 * np.exp(-(mz - 100) / 200)
    signal = sum(20000 * np.exp(-((mz - peak) / 0.6) ** 2 / 2) for peak in PEAKS)
    noise = np.random.default_rng(0).normal(0, 20, mz.size)
    return mz, baseline, baseline + signal + noise


def test_baseline_is_removed_and_peaks_are_kept(spectrum):
    mz, baseline, intensity = spectrum
    corrected = ms.baseline_correction(ms.smooth_signal(intensity))
    away = np.all([np.abs(mz - peak) > 6 for peak in PEAKS], axis=0)
    assert np.abs(corrected[away]).max() < 0.1 * baseline.min()
    for peak in PEAKS:
        assert corrected[np.abs(mz - peak) < 1].max() == pytest.approx(20000, rel=0.05)


def test_only_real_peaks_are_detected(spectrum):
    mz, _, intensity = spectrum
    peak_mz, _ = ms.detect_peaks(mz, ms.baseline_correction(ms.smooth_signal(intensity)))
    assert peak_mz == pytest.approx(PEAKS, abs=0.1)


def test_example_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ms.process_mass_spec(ROOT / "example_data.xlsx")
    raw = ms.load_data(ROOT / "example_data.xlsx")
    peaks = pd.read_excel("Detected_Peaks.xlsx")
    strongest = raw["m/z"][raw["Intensity"].idxmax()]
    assert np.abs(peaks["m/z"] - strongest).min() < 3
    assert pd.read_excel("Processed_MS_Data.xlsx")["Corrected Intensity"].max() > 0
