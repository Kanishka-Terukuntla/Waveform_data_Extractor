# Bearing Fault Detection Waveform Extractor

A robust signal processing pipeline designed for industrial predictive maintenance. This tool ingests raw time-series vibration samples from an API, computes the **Fast Fourier Transform (FFT)**, and extracts critical frequency-domain features to diagnose rolling element bearing defects (inner race, outer race, ball, and cage faults).

## 🌟 Key Features

* **API Ingestion:** Seamless streaming or batch fetching of raw vibration data from sensor APIs,which is done in another repo just created this to simply the process of extracting information

* **Spectral Transformation:** High-performance acceleration of FFT computation.
* **Feature Extraction:** Extracts vital fault indicators including **Kurtosis, Crest Factor, Skewness, RMS, and Peak-to-Peak**.
* **Defect Band Isolation:** Targets specific defect frequencies like BPFI, BPFO, BSF, and FTF.
* **ML-Ready Output:** Formats structural data into JSON/CSV arrays ready for classification algorithms.


## 🚀 Quick Start

Get up and running by executing the main extraction pipeline.

```
python
from bearing_extractor import BearingDataClient, FeatureExtractor

# 1. Fetch raw vibration sample data from the sensor API which is done in another repo just created this to simply the process of extracting information

# 2. Initialize the extractor and process the waveform
extractor = FeatureExtractor(raw_signal, sampling_rate)
fft_data = extractor.compute_fft()
features = extractor.extract_features()

print("Extracted Features for Fault Diagnosis:", features)
```

## 📊 Extracted Features

The pipeline extracts the following key metrics from the time and frequency domains:

| Feature Name | Domain | Diagnostic Target |
| :--- | :--- | :--- |
| **Root Mean Square (RMS)** | Time | Overall vibration energy and degradation severity |
| **Crest Factor** | Time | Early-stage spalling and impulsive impacts |
| **Kurtosis** | Time | Peak sharpness; sensitive to surface fatigue faults |
| **Spectral Peak Amplitude** | Frequency | Fault frequency alignment (BPFI, BPFO) |
| **Spectral Energy** | Frequency | Energy shifts within specific bearing defect bands |

## 🛠️ Configuration

Configure your sensor specifications and API endpoints in `config.yaml`:

```yaml
api:
  base_url: "https://factory-sensors.local"
  timeout_seconds: 30

bearing_geometry:
  pitch_diameter_mm: 52.0
  roller_diameter_mm: 7.94
  number_of_balls: 9
  contact_angle_deg: 0.0
```

## 🤝 Contributing

We welcome contributions to optimize signal processing speeds or add new feature algorithms!
1. Fork the project repository.
2. Create your feature branch (`git checkout -b feature/NewFeature`).
3. Commit your changes (`git commit -m 'Add some NewFeature'`).
4. Push to the branch (`git push origin feature/NewFeature`).
5. Open a Pull Request.

