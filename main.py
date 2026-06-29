"""
===========================================================
Waveform Feature Extraction Pipeline

Author : Kanishka

Reads all waveform JSON files from

    data/raw/

Extracts

    • Time-domain features
    • Frequency-domain features
    • FFT Peak features
    • Spectral features
    • Band energies

Outputs

    output/waveform_features.csv

===========================================================
"""

import time

from src.processor import process_dataset
from src.exporter import export_to_csv


def banner():

    print()

    print("=" * 60)
    print("      Waveform Feature Extraction Pipeline")
    print("=" * 60)
    print()


def main():

    banner()

    start = time.time()

    # ---------------------------------------
    # Process all JSON files
    # ---------------------------------------

    rows = process_dataset()

    # ---------------------------------------
    # Export CSV
    # ---------------------------------------

    export_to_csv(rows)

    # ---------------------------------------
    # Statistics
    # ---------------------------------------

    elapsed = time.time() - start

    print(f"\nExecution Time : {elapsed:.2f} seconds")

    print("\nDone.\n")


if __name__ == "__main__":

    main()