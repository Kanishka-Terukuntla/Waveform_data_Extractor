"""
Utility functions used throughout the project.
"""

import json
import numpy as np
from pathlib import Path
from scipy.signal import windows


# ==========================================================
# JSON FUNCTIONS
# ==========================================================

def load_json(json_path: Path):
    """
    Safely load a JSON file.
    """
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_all_json_files(root_folder: Path):
    """
    Recursively collect all JSON files.
    """
    return sorted(root_folder.rglob("*.json"))


# ==========================================================
# SIGNAL FUNCTIONS
# ==========================================================

def remove_dc(signal):
    """
    Remove DC component.
    """
    signal = np.asarray(signal, dtype=np.float64)
    return signal - np.mean(signal)


def normalize(signal):
    """
    Normalize signal between -1 and 1.
    """
    signal = np.asarray(signal, dtype=np.float64)

    maximum = np.max(np.abs(signal))

    if maximum == 0:
        return signal

    return signal / maximum


def apply_window(signal, window_type="hann"):
    """
    Apply window before FFT.
    """

    if window_type == "hann":
        window = windows.hann(len(signal))

    elif window_type == "hamming":
        window = windows.hamming(len(signal))

    elif window_type == "blackman":
        window = windows.blackman(len(signal))

    else:
        return signal

    return signal * window


# ==========================================================
# FFT HELPERS
# ==========================================================

def compute_fft(signal, sampling_rate):
    """
    Compute positive FFT spectrum.
    """

    fft = np.fft.rfft(signal)

    magnitude = np.abs(fft)

    frequency = np.fft.rfftfreq(
        len(signal),
        d=1.0 / sampling_rate
    )

    return frequency, magnitude


# ==========================================================
# SAFE STATISTICS
# ==========================================================

def safe_mean(x):

    if len(x) == 0:
        return np.nan

    return float(np.mean(x))


def safe_std(x):

    if len(x) == 0:
        return np.nan

    return float(np.std(x))


def safe_max(x):

    if len(x) == 0:
        return np.nan

    return float(np.max(x))


# ==========================================================
# ZERO CROSSING
# ==========================================================

def zero_crossing_rate(signal):
    """
    Number of zero crossings divided by signal length.
    """

    signal = np.asarray(signal)

    crossings = np.where(
        np.diff(np.signbit(signal))
    )[0]

    return len(crossings) / len(signal)


# ==========================================================
# SHANNON ENTROPY
# ==========================================================

def shannon_entropy(values, bins=100):

    hist, _ = np.histogram(
        values,
        bins=bins,
        density=True
    )

    hist = hist[hist > 0]

    probability = hist / np.sum(hist)

    return float(
        -np.sum(
            probability * np.log2(probability)
        )
    )


# ==========================================================
# ENERGY
# ==========================================================

def signal_energy(signal):

    signal = np.asarray(signal)

    return float(np.sum(signal ** 2))


# ==========================================================
# RMS
# ==========================================================

def rms(signal):

    signal = np.asarray(signal)

    return float(
        np.sqrt(
            np.mean(signal ** 2)
        )
    )