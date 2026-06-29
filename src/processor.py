"""
Processes every JSON file and extracts waveform features.
"""

from pathlib import Path
import traceback

from tqdm import tqdm

from src.utils import (
    load_json,
    get_all_json_files,
    remove_dc,
    normalize,
    apply_window
)

from src.feature_engine import extract_all_features

from src.config import *


# ============================================================
# PROCESS ONE PACKET
# ============================================================

def process_packet(packet, metadata, packet_number):
    """
    Process one waveform packet.
    """

    try:

        signal = packet["samples"]

        sampling_rate = packet["sampling_rate"]

        # -------------------------
        # Signal preprocessing
        # -------------------------

        if REMOVE_DC:
            signal = remove_dc(signal)

        if NORMALIZE_SIGNAL:
            signal = normalize(signal)

        signal = apply_window(
            signal,
            WINDOW_FUNCTION
        )

        # -------------------------
        # Feature extraction
        # -------------------------

        features = extract_all_features(
            signal,
            sampling_rate
        )
        print(features.keys())
        breakpoint()
        row = {

            "bearingLocationId":
                metadata.get("bearingLocationId"),

            "date":
                metadata.get("date"),

            "axis":
                packet.get("axis"),

            "status":
                metadata.get("status"),

            "rpm":
                packet.get("rpm"),

            "sampling_rate":
                sampling_rate,

            "num_samples":
                packet.get("num_samples"),

            "analytics_type":
                packet.get("analytics_type"),

            "packet_number":
                packet_number

        }

        row.update(features)

        return row

    except Exception:

        if VERBOSE:

            traceback.print_exc()

        return None


# ============================================================
# PROCESS ONE JSON
# ============================================================

def process_json(json_path):
    """
    Extract all packets from one JSON.
    """

    try:

        data = load_json(json_path)

    except Exception:

        if PRINT_SKIPPED_FILES:

            print(f"Skipped: {json_path}")

        return []

    packets = data.get("packets", [])

    rows = []

    metadata = {

        "bearingLocationId":
            data.get("bearingLocationId"),

        "date":
            data.get("date"),

        "status":
            data.get("status")

    }

    for packet_number, packet in enumerate(
            packets,
            start=1
    ):

        row = process_packet(

            packet,

            metadata,

            packet_number

        )

        if row is not None:

            rows.append(row)

    return rows


# ============================================================
# PROCESS COMPLETE DATASET
# ============================================================

def process_dataset():

    json_files = get_all_json_files(

        RAW_DATA_DIR

    )

    print()

    print(f"Found {len(json_files)} JSON files.")

    print()

    rows = []

    for json_file in tqdm(

            json_files,

            desc="Processing JSON"

    ):

        rows.extend(

            process_json(

                json_file

            )

        )

    return rows