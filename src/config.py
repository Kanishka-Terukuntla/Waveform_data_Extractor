"""
Global configuration for Waveform Feature Extractor
"""

from pathlib import Path
import os

# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

OUTPUT_DIR = PROJECT_ROOT / "output"

OUTPUT_FILE = OUTPUT_DIR / "waveform.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# SIGNAL PROCESSING
# ============================================================

REMOVE_DC = True

NORMALIZE_SIGNAL = False

WINDOW_FUNCTION = "hann"

# ============================================================
# FFT SETTINGS
# ============================================================

USE_RFFT = True

# ============================================================
# PEAK DETECTION
# ============================================================

MAX_PEAKS = 5

# Minimum peak height = 10% of highest FFT amplitude
PEAK_HEIGHT_RATIO = 0.10

# Peak should stand out from neighbours
PEAK_PROMINENCE_RATIO = 0.05

# Minimum separation between peaks (FFT bins)
PEAK_DISTANCE = 20

# ============================================================
# BAND ENERGY
# ============================================================

FREQUENCY_BANDS = [

    (0,500),

    (500,1000),

    (1000,2000),

    (2000,4000),

    (4000,None)

]

# ============================================================
# SPECTRAL ROLLOFF
# ============================================================

ROLLOFF_PERCENTAGES = (

    0.85,

    0.95

)

# ============================================================
# MULTIPROCESSING
# ============================================================

CPU_COUNT = os.cpu_count()

USE_MULTIPROCESSING = True

# None means use all CPUs
NUM_WORKERS = None

# ============================================================
# CSV
# ============================================================

FLOAT_PRECISION = 6

# ============================================================
# DEBUG
# ============================================================

VERBOSE = False

PRINT_SKIPPED_FILES = True

# ============================================================
# FEATURE FLAGS
# ============================================================

ENABLE_ZERO_CROSSING = True

ENABLE_SPECTRAL_FLATNESS = True

ENABLE_PEAK_STATISTICS = True

ENABLE_BAND_ENERGY = True

ENABLE_ROLLOFF = True

ENABLE_TOP_PEAKS = True