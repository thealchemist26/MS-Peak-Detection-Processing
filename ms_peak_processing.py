"""MS Peak Detection & Processing v1.1

Smooths a mass spectrum, subtracts its baseline and detects peaks.

Usage: python ms_peak_processing.py example_data.xlsx
"""
import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import find_peaks, savgol_filter

__version__ = "1.1"


def load_data(file_path):
    """Load m/z (first column) and intensity (second column) from an Excel file."""
    df = pd.read_excel(file_path).iloc[:, :2]
    df.columns = ['m/z', 'Intensity']
    return df.astype(float)


def smooth_signal(intensity, window=11, poly=3):
    """Apply Savitzky-Golay smoothing to reduce noise.

    window is in data points. Keep it narrower than the peaks: a wider window
    lowers them and adds small ripples beside them.
    """
    return savgol_filter(intensity, window, poly)


def estimate_baseline(intensity, half_window=50):
    """Estimate the slowly changing background with the SNIP algorithm.

    half_window is in data points. It must be larger than the width of the widest
    peak, because broader features are treated as background.
    """
    # The log-log-square-root transform stops intense peaks from dominating.
    values = np.log(np.log(np.sqrt(np.clip(intensity, 0, None) + 1) + 1) + 1)
    for step in range(min(half_window, (len(values) - 1) // 2), 0, -1):
        neighbours = (values[:-2 * step] + values[2 * step:]) / 2
        values[step:-step] = np.minimum(values[step:-step], neighbours)
    return (np.exp(np.exp(values) - 1) - 1) ** 2 - 1


def baseline_correction(intensity, half_window=50):
    """Subtract the estimated baseline from the signal."""
    return intensity - estimate_baseline(intensity, half_window)


def detect_peaks(mz, intensity, snr=5.0):
    """Detect peaks that rise above the noise by at least snr times the noise level."""
    centre = np.median(intensity)
    noise = 1.4826 * np.median(np.abs(intensity - centre))
    threshold = max(snr * noise, 1e-12)
    peaks, _ = find_peaks(intensity, height=centre + threshold, prominence=threshold)
    return mz[peaks], intensity[peaks]


def plot_spectrum(mz, intensity, smoothed, corrected, peak_mz, peak_intensity, mz_min=None, mz_max=None):
    """Plot the raw, smoothed and baseline-corrected spectra with the detected peaks."""
    plt.figure(figsize=(12, 6))
    plt.plot(mz, intensity, 'gray', alpha=0.5, label='Raw Signal')
    plt.plot(mz, smoothed, 'blue', label='Smoothed Signal')
    plt.plot(mz, corrected, 'red', label='Baseline Corrected')
    plt.scatter(peak_mz, peak_intensity, color='green', marker='^', label='Detected Peaks', zorder=5)
    plt.xlim(mz_min, mz_max)
    plt.xlabel("m/z")
    plt.ylabel("Intensity")
    plt.title(f"Mass Spectrometry Data Analysis (v{__version__})")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


def process_mass_spec(file_path, snr=5.0, half_window=50, smooth_window=11, mz_min=None, mz_max=None):
    """Process a spectrum, save the results to Excel files and plot them."""
    df = load_data(file_path)
    mz, intensity = df['m/z'].to_numpy(), df['Intensity'].to_numpy()

    smoothed = smooth_signal(intensity, smooth_window)
    corrected = baseline_correction(smoothed, half_window)
    peak_mz, peak_intensity = detect_peaks(mz, corrected, snr)

    pd.DataFrame({'m/z': mz, 'Raw Intensity': intensity, 'Smoothed Intensity': smoothed,
                  'Corrected Intensity': corrected}).to_excel("Processed_MS_Data.xlsx", index=False)
    print("Processed data saved to 'Processed_MS_Data.xlsx'")

    pd.DataFrame({'m/z': peak_mz, 'Intensity': peak_intensity}).to_excel("Detected_Peaks.xlsx", index=False)
    print(f"{len(peak_mz)} detected peaks saved to 'Detected_Peaks.xlsx'")

    plot_spectrum(mz, intensity, smoothed, corrected, peak_mz, peak_intensity, mz_min, mz_max)


def main():
    parser = argparse.ArgumentParser(description="Smooth a mass spectrum, subtract its baseline and detect peaks.")
    parser.add_argument("file_path", nargs="?", default="example_data.xlsx",
                        help="Excel file with m/z and intensity columns (default: %(default)s)")
    parser.add_argument("--snr", type=float, default=5.0,
                        help="how far a peak must rise above the noise (default: %(default)s)")
    parser.add_argument("--half-window", type=int, default=50,
                        help="baseline window in data points, wider than the widest peak (default: %(default)s)")
    parser.add_argument("--smooth-window", type=int, default=11,
                        help="smoothing window in data points, an odd number (default: %(default)s)")
    parser.add_argument("--mz-min", type=float, help="lowest m/z to plot")
    parser.add_argument("--mz-max", type=float, help="highest m/z to plot")
    args = parser.parse_args()
    process_mass_spec(args.file_path, args.snr, args.half_window, args.smooth_window, args.mz_min, args.mz_max)


if __name__ == "__main__":
    main()
