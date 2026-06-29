"""
Feature extraction engine.

All feature computations are performed here.
"""

import numpy as np

from scipy.stats import skew
from scipy.stats import kurtosis

from scipy.signal import find_peaks

from src.utils import (
    rms,
    signal_energy,
    shannon_entropy,
    safe_mean,
    safe_std,
)
import json
from src.config import *


# ============================================================
# TIME DOMAIN FEATURES
# ============================================================

def compute_time_features(signal):
    """
    Compute all time-domain statistical features.

    Parameters
    ----------
    signal : np.ndarray

    Returns
    -------
    dict
    """

    signal = np.asarray(signal)

    mean_value = float(np.mean(signal))

    std_value = float(np.std(signal))

    variance_value = float(np.var(signal))

    rms_value = rms(signal)

    peak_value = float(np.max(np.abs(signal)))

    peak_to_peak = float(np.ptp(signal))

    skewness_value = float(skew(signal))

    kurtosis_value = float(
        kurtosis(
            signal,
            fisher=False
        )
    )

    crest_factor = (
        peak_value / rms_value
        if rms_value != 0
        else 0
    )

    mean_absolute = np.mean(np.abs(signal))

    shape_factor = (
        rms_value / mean_absolute
        if mean_absolute != 0
        else 0
    )

    impulse_factor = (
        peak_value / mean_absolute
        if mean_absolute != 0
        else 0
    )

    root_amplitude = (
        np.mean(
            np.sqrt(
                np.abs(signal)
            )
        )
    ) ** 2

    clearance_factor = (
        peak_value / root_amplitude
        if root_amplitude != 0
        else 0
    )

    energy_value = signal_energy(signal)

    entropy_value = shannon_entropy(signal)

    return {

        "mean": mean_value,

        "std": std_value,

        "variance": variance_value,

        "rms": rms_value,

        "peak": peak_value,

        "peak_to_peak": peak_to_peak,

        "skewness": skewness_value,

        "kurtosis": kurtosis_value,

        "crest_factor": crest_factor,

        "shape_factor": shape_factor,

        "impulse_factor": impulse_factor,

        "clearance_factor": clearance_factor,

        "energy": energy_value,

        "entropy": entropy_value,

    }
# ============================================================
# FREQUENCY DOMAIN FEATURES
# ============================================================

def compute_frequency_features(signal, sampling_rate):
    """
    Compute FFT-based spectral features.

    Parameters
    ----------
    signal : np.ndarray

    sampling_rate : int | float

    Returns
    -------
    features : dict
    frequencies : np.ndarray
    magnitude : np.ndarray
    """

    signal = np.asarray(signal)

    # FFT
    fft = np.fft.rfft(signal)

    magnitude = np.abs(fft)

    frequencies = np.fft.rfftfreq(
        len(signal),
        d=1.0 / sampling_rate
    )

    # Remove DC component
    if len(magnitude) > 1:
        magnitude[0] = 0

    total_energy = np.sum(magnitude ** 2)

    # -------------------------------
    # Dominant Frequency
    # -------------------------------

    dominant_index = np.argmax(magnitude)

    dominant_frequency = float(
        frequencies[dominant_index]
    )

    max_fft = float(
        magnitude[dominant_index]
    )

    # -------------------------------
    # Spectral Energy
    # -------------------------------

    spectral_energy = float(
        total_energy
    )

    # -------------------------------
    # Spectral Centroid
    # -------------------------------

    if np.sum(magnitude) == 0:

        spectral_centroid = 0

    else:

        spectral_centroid = float(

            np.sum(

                frequencies * magnitude

            ) / np.sum(magnitude)

        )

    # -------------------------------
    # Spectral Spread
    # -------------------------------

    if np.sum(magnitude) == 0:

        spectral_spread = 0

    else:

        spectral_spread = float(

            np.sqrt(

                np.sum(

                    ((frequencies - spectral_centroid) ** 2)

                    * magnitude

                )

                /

                np.sum(magnitude)

            )

        )

    # -------------------------------
    # Spectral Entropy
    # -------------------------------

    power = magnitude ** 2

    power_sum = np.sum(power)

    if power_sum == 0:

        spectral_entropy = 0

    else:

        probability = power / power_sum

        probability = probability[probability > 0]

        spectral_entropy = float(

            -np.sum(

                probability * np.log2(probability)

            )

        )

    features = {

        "dominant_frequency": dominant_frequency,

        "max_fft": max_fft,

        "spectral_energy": spectral_energy,

        "spectral_centroid": spectral_centroid,

        "spectral_spread": spectral_spread,

        "spectral_entropy": spectral_entropy,

    }

    return (

        features,

        frequencies,

        magnitude

    )
# ============================================================
# BAND ENERGY FEATURES
# ============================================================

def compute_band_features(frequencies, magnitude):
    """
    Compute energy in predefined frequency bands.

    Parameters
    ----------
    frequencies : np.ndarray

    magnitude : np.ndarray

    Returns
    -------
    dict
    """

    features = {}

    for low, high in FREQUENCY_BANDS:

        if high is None:

            mask = frequencies >= low

            column_name = f"band_{low}_end"

        else:

            mask = (frequencies >= low) & (frequencies < high)

            column_name = f"band_{low}_{high}"

        if np.any(mask):

            band_energy = np.sum(magnitude[mask] ** 2)

        else:

            band_energy = 0.0

        features[column_name] = float(band_energy)

    return features


# ============================================================
# SPECTRAL FLATNESS
# ============================================================

def compute_spectral_flatness(magnitude):
    """
    Spectral Flatness Measure (SFM)

    Healthy signals usually have larger flatness.
    Faulty bearings usually produce sharp peaks,
    reducing spectral flatness.
    """

    magnitude = np.asarray(magnitude)

    magnitude = magnitude[magnitude > 0]

    if len(magnitude) == 0:

        return 0.0

    geometric_mean = np.exp(

        np.mean(

            np.log(magnitude)

        )

    )

    arithmetic_mean = np.mean(magnitude)

    if arithmetic_mean == 0:

        return 0.0

    return float(

        geometric_mean / arithmetic_mean

    )


# ============================================================
# SPECTRAL ROLLOFF
# ============================================================

def compute_rolloff(frequencies, magnitude):
    """
    Compute spectral rolloff frequencies.

    Returns
    -------
    {
        rolloff_85,
        rolloff_95
    }
    """

    power = magnitude ** 2

    cumulative = np.cumsum(power)

    total_power = cumulative[-1]

    features = {}

    if total_power == 0:

        for percentage in ROLLOFF_PERCENTAGES:

            key = f"rolloff_{int(percentage*100)}"

            features[key] = 0.0

        return features

    for percentage in ROLLOFF_PERCENTAGES:

        threshold = percentage * total_power

        index = np.searchsorted(

            cumulative,

            threshold

        )

        index = min(

            index,

            len(frequencies) - 1

        )

        key = f"rolloff_{int(percentage*100)}"

        features[key] = float(

            frequencies[index]

        )

    return features


# ============================================================
# COMPLETE SPECTRAL FEATURES
# ============================================================

def compute_additional_spectral_features(
    frequencies,
    magnitude
):
    """
    Wrapper function that computes all
    additional spectral features.
    """

    features = {}

    # --------------------------
    # Band Energy
    # --------------------------

    features.update(

        compute_band_features(

            frequencies,

            magnitude

        )

    )

    # --------------------------
    # Spectral Flatness
    # --------------------------

    features["spectral_flatness"] = (

        compute_spectral_flatness(

            magnitude

        )

    )

    # --------------------------
    # Spectral Roll-off
    # --------------------------

    features.update(

        compute_rolloff(

            frequencies,

            magnitude

        )

    )

    return features
# ============================================================
# FFT PEAK FEATURES
# ============================================================


def compute_peak_features(frequencies, magnitude):
    """
    Detect significant FFT peaks and compute peak-based features.
    Stores:
        - Top N peaks (for EDA)
        - ALL significant peaks (for fault search later)
    """

    features = {}

    if len(magnitude) == 0:
        return features

    max_amp = np.max(magnitude)

    if max_amp == 0:
        max_amp = 1e-12

    height_threshold = PEAK_HEIGHT_RATIO * max_amp
    prominence_threshold = PEAK_PROMINENCE_RATIO * max_amp

    peaks, properties = find_peaks(
        magnitude,
        height=height_threshold,
        prominence=prominence_threshold,
        distance=PEAK_DISTANCE
    )

    peak_freqs = frequencies[peaks]
    peak_amps = magnitude[peaks]
    peak_proms = properties["prominences"]

    # ======================================================
    # Sort ALL peaks by amplitude (largest first)
    # ======================================================

    if len(peak_amps):

        order = np.argsort(peak_amps)[::-1]

        peak_freqs = peak_freqs[order]
        peak_amps = peak_amps[order]
        peak_proms = peak_proms[order]

    # ======================================================
    # NEW: STORE ALL SIGNIFICANT PEAKS
    # ======================================================

    features["all_peak_frequencies"] = json.dumps(
        peak_freqs.tolist()
    )

    features["all_peak_amplitudes"] = json.dumps(
        peak_amps.tolist()
    )

    features["all_peak_prominences"] = json.dumps(
        peak_proms.tolist()
    )

    # ======================================================
    # Number of peaks
    # ======================================================

    features["num_fft_peaks"] = int(len(peak_amps))

    # ======================================================
    # Keep Top-5 peaks for visualization/debugging
    # ======================================================

    for i in range(MAX_PEAKS):

        idx = i + 1

        if i < len(peak_amps):

            features[f"peak{idx}_frequency"] = float(peak_freqs[i])
            features[f"peak{idx}_amplitude"] = float(peak_amps[i])
            features[f"peak{idx}_prominence"] = float(peak_proms[i])

        else:

            features[f"peak{idx}_frequency"] = np.nan
            features[f"peak{idx}_amplitude"] = np.nan
            features[f"peak{idx}_prominence"] = np.nan

    # ======================================================
    # Peak statistics
    # ======================================================

    if len(peak_amps):

        features["mean_peak_height"] = float(np.mean(peak_amps))
        features["std_peak_height"] = float(np.std(peak_amps))

        features["mean_peak_prominence"] = float(np.mean(peak_proms))
        features["std_peak_prominence"] = float(np.std(peak_proms))

    else:

        features["mean_peak_height"] = 0.0
        features["std_peak_height"] = 0.0

        features["mean_peak_prominence"] = 0.0
        features["std_peak_prominence"] = 0.0

    # ======================================================
    # Peak spacing
    # ======================================================

    if len(peak_freqs) >= 2:

        ordered = np.sort(peak_freqs)

        spacing = np.diff(ordered)

        features["peak_spacing_mean"] = float(np.mean(spacing))
        features["peak_spacing_std"] = float(np.std(spacing))

    else:

        features["peak_spacing_mean"] = 0.0
        features["peak_spacing_std"] = 0.0

    return features


# ============================================================
# COMPLETE FEATURE EXTRACTION
# ============================================================

def extract_all_features(signal, sampling_rate):
    """
    Complete feature extraction pipeline.

    Returns one dictionary containing every feature.
    """

    features = {}

    # ----------------------------------------
    # Time-domain
    # ----------------------------------------

    features.update(
        compute_time_features(signal)
    )

    # ----------------------------------------
    # Frequency-domain
    # ----------------------------------------

    fft_features, frequencies, magnitude = \
        compute_frequency_features(
            signal,
            sampling_rate
        )

    features.update(fft_features)

    # ----------------------------------------
    # Additional Spectral Features
    # ----------------------------------------

    features.update(
        compute_additional_spectral_features(
            frequencies,
            magnitude
        )
    )

    # ----------------------------------------
    # Peak Features
    # ----------------------------------------

    features.update(
        compute_peak_features(
            frequencies,
            magnitude
        )
    )

    return features