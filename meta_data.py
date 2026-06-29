import json
from pathlib import Path

import pandas as pd
from tqdm import tqdm

# -----------------------------------------------------
# CHANGE THESE IF NEEDED
# -----------------------------------------------------

RAW_FOLDER = Path("data/raw")

CSV_PATH = Path("output/waveformfinal.csv")

OUTPUT_PATH = Path("output/finalwaveform.csv")

# -----------------------------------------------------


metadata_rows = []

json_files = list(RAW_FOLDER.rglob("*.json"))

print(f"Found {len(json_files)} JSON files.\n")

for json_file in tqdm(json_files):

    try:

        with open(json_file, "r", encoding="utf-8") as f:

            data = json.load(f)

    except Exception:

        continue

    bearing = data.get("bearingLocationId")

    date = data.get("date")

    packets = data.get("packets", [])

    for packet_number, packet in enumerate(packets, start=1):

        metadata_rows.append({

            "bearingLocationId": bearing,

            "packet_number": packet_number,

            "timestamp": packet.get("timestamp"),
            "date":date,
            "epoch_time": packet.get("epoch_time"),
            "analytics_type": packet.get("analytics_type")

        })

metadata = pd.DataFrame(metadata_rows)

print("\nMetadata rows:", len(metadata))

features = pd.read_csv(CSV_PATH)

print("Feature rows :", len(features))

merged = features.merge(

    metadata,

    on=[
        "bearingLocationId",
        "date",
        "analytics_type",
        "packet_number"
    ],

    how="left"

)

# -----------------------------------------------------
# Move metadata columns near the front
# -----------------------------------------------------

front = [

    "bearingLocationId",

    "date",

    "analytics_type",

    "timestamp",

    "epoch_time",

    "packet_number"

]

others = [

    c for c in merged.columns

    if c not in front

]

merged = merged[front + others]

merged.to_csv(

    OUTPUT_PATH,

    index=False

)

print()

print("=" * 50)

print("DONE")

print("=" * 50)

print()

print("Saved to")

print(OUTPUT_PATH)

print()