# MS Peak Detection & Processing v1.1

## What's new in v1.1

- **Baseline correction fixed.** v1.0 returned the smooth background itself and removed the peaks. v1.1 estimates the background with the SNIP algorithm and subtracts it. Please reprocess any results made with v1.0.
- **Peak detection uses the noise level.** Peaks must rise above the noise by a chosen factor (`--snr`, default 5). v1.0 used a fixed prominence of 0.01, whatever the intensity scale.
- The file name and settings are now command-line options, so the script no longer needs editing.
- The script and requirements file now have the names used in this README, and tests are in `tests`.

## Version history

| Version | Files | Changes |
| --- | --- | --- |
| v1.1 | `ms_peak_processing.py` | Fixes listed above |
| v1.0 | [`older_versions/v1.0`](older_versions/v1.0) | First version |

This Python script processes mass spectrometry (MS) data by applying smoothing, baseline correction, and peak detection. The results are exported as Excel files for further analysis.

## Features
- Loads MS data from an Excel file.
- Applies Savitzky-Golay smoothing to reduce noise.
- Subtracts the baseline, estimated with the SNIP algorithm.
- Detects peaks based on their height above the noise.
- Saves processed data and detected peaks to separate Excel files.
- Visualizes the raw, smoothed, and baseline-corrected spectra with detected peaks.

## Installation

Ensure you have Python installed (>=3.7). Install the required dependencies using:

```sh
pip install -r requirements.txt
```

## Usage

1. Place your MS data file (Excel format) in the same directory as the script.
2. Run the script with the name of your file:

```sh
python ms_peak_processing.py example_data.xlsx
```

Useful options:

| Option | Default | Meaning |
| --- | --- | --- |
| `--snr` | 5 | How far a peak must rise above the noise |
| `--half-window` | 50 | Baseline window in data points. It must be larger than the width of your widest peak |
| `--smooth-window` | 11 | Smoothing window in data points. Keep it narrower than your peaks |
| `--mz-min`, `--mz-max` | full range | m/z range to plot |

## Output

- `Processed_MS_Data.xlsx`: Contains raw, smoothed, and baseline-corrected intensity values.
- `Detected_Peaks.xlsx`: Contains detected peak m/z values and their corresponding intensities.

## Example Data
An example dataset (`example_data.xlsx`) is provided for testing purposes.

## Dependencies

- pandas
- numpy
- matplotlib
- scipy
- openpyxl

## License
This project is open-source under the MIT License.

---

Feel free to modify the script to suit your specific needs!


