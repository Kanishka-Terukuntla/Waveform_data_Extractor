"""
Exports extracted waveform features to CSV.
"""

from pathlib import Path
import pandas as pd

from src.config import OUTPUT_FILE, FLOAT_PRECISION


# ============================================================
# COLUMN ORDER
# ============================================================

COLUMN_ORDER = [

    # -------------------------------
    # Metadata
    # -------------------------------

    "bearingLocationId",
    "date",
    "axis",
    "status",
    "rpm",
    "sampling_rate",
    "num_samples",
    "analytics_type",
    "packet_number",

    # -------------------------------
    # Time Domain
    # -------------------------------

    "mean",
    "std",
    "variance",
    "rms",
    "peak",
    "peak_to_peak",
    "skewness",
    "kurtosis",
    "crest_factor",
    "shape_factor",
    "impulse_factor",
    "clearance_factor",
    "energy",
    "entropy",

    # -------------------------------
    # Frequency Domain
    # -------------------------------

    "dominant_frequency",
    "max_fft",
    "spectral_energy",
    "spectral_centroid",
    "spectral_spread",
    "spectral_entropy",

    # -------------------------------
    # Spectral Features
    # -------------------------------

    "spectral_flatness",
    "rolloff_85",
    "rolloff_95",

    "band_0_500",
    "band_500_1000",
    "band_1000_2000",
    "band_2000_4000",
    "band_4000_end",

    # -------------------------------
    # Peak Features
    # -------------------------------

    "num_fft_peaks",

    "peak1_frequency",
    "peak1_amplitude",
    "peak1_prominence",

    "peak2_frequency",
    "peak2_amplitude",
    "peak2_prominence",

    "peak3_frequency",
    "peak3_amplitude",
    "peak3_prominence",

    "peak4_frequency",
    "peak4_amplitude",
    "peak4_prominence",

    "peak5_frequency",
    "peak5_amplitude",
    "peak5_prominence",

    # -------------------------------
    # Peak Statistics
    # -------------------------------

    "mean_peak_height",
    "std_peak_height",
    "mean_peak_prominence",
    "std_peak_prominence",
    "peak_spacing_mean",
    "peak_spacing_std"

]


# ============================================================
# EXPORT
# ============================================================

def export_to_csv(rows):
    """
    Export extracted rows to CSV.
    """

    if len(rows) == 0:

        print("\nNo rows extracted.\n")

        return

    df = pd.DataFrame(rows)

    existing_columns = [
        c for c in COLUMN_ORDER
        if c in df.columns
    ]

    remaining_columns = [
        c for c in df.columns
        if c not in existing_columns
    ]

    df = df[
        existing_columns +
        remaining_columns
    ]

    df.to_csv(

        OUTPUT_FILE,

        index=False,

        float_format=f"%.{FLOAT_PRECISION}f"

    )

    print("\n===================================")
    print(" Waveform Extraction Complete")
    print("===================================\n")

    print(f"Packets Processed : {len(df)}")
    print(f"Features Extracted: {len(df.columns)}")
    print(f"Saved To          : {OUTPUT_FILE}")

    print("\n===================================\n")