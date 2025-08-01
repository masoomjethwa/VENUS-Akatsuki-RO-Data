# 🌌 Akatsuki Radio Occultation (RS) Experiment & Data Analysis

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX)
[![Data Available](https://img.shields.io/badge/Data%20Access-NASA%20PDS%20%26%20JAXA-blue)](https://pds-atmospheres.nmsu.edu/data_and_services/atmospheres_data/Akatsuki/)

This repository documents the **Akatsuki Radio Occultation (RS)** experiment and a detailed atmospheric analysis performed using the `analysis_akatsuki.py` script. It includes mission background, dataset overview, key findings from scientific visualizations, and guidance for further exploration of Venus's atmosphere.

---

## 📡 Akatsuki RS Experiment Summary

The **Akatsuki RS** experiment collected atmospheric and ionospheric measurements using X-band Doppler tracking and an ultra-stable oscillator, spanning **March 3, 2016 – August 11, 2017**. Observations were primarily in the equatorial region due to the spacecraft’s orbit.

### 🔬 Observational Highlights

- **Neutral Atmosphere**:
  - Profiles retrieved down to ~38 km showing vertical structure.
  - Data include bending angle, refractivity, temperature, and pressure.

- **Ionosphere**:
  - Electron density profiles with strong local time dependence.

### 📂 Data Volumes

| Volume | Date Range                | Products |
|--------|---------------------------|----------|
| V1     | 2016-03-03 to 2017-08-11  | 68       |
| V2     | 2018-02-03 to 2019-07-26  | 35       |
| V3     | 2020-02-09 to 2020-08-24  | 48       |
| V4     | 2021-01-04 to 2022-12-13  | 72       |

### 📥 Access & Tools

- **Data format**: CSV and FITS (with JPEG quicklook images)
- **Access**: [NASA PDS - Akatsuki RS Data](https://pds-atmospheres.nmsu.edu/data_and_services/atmospheres_data/Akatsuki/)
- **Processing tools**: Available on [JAXA’s project page](http://www.isas.jaxa.jp/en/missions/spacecraft/current/akatsuki.html)

### 📚 References

- Imamura et al. (2011, 2017): Instrument design & results
- Murakami et al. (2018): Data processing pipeline

---

## 🧪 Akatsuki RS Data Analysis (`analysis_akatsuki.py`)

This script processes and visualizes AE and AI radio occultation data, producing comprehensive scientific insights into Venus's atmospheric structure.

### ✅ Dataset Summary

- **Input**: ~39,185 rows of AE and AI data
- **Output**:
  - 44 `.png` plots
  - Processed `.csv` data (gradients, PCA/t-SNE, correlation matrices)

> ⚠️ Note: All `SIGMA_*` columns were NaN. Uncertainty visualizations were skipped accordingly.

---

## 🔍 Key Scientific Visualizations

### 1. **Vertical & Gradient Structure**
- Ridgeline profiles by event type (AE vs AI)
- Gradient heatmaps (`dT/dR`, `dρ/dR`) and wind shear (`d(log P)/dR`)

### 2. **Correlations & Latent Space Projections**
- Correlation matrices across atmospheric parameters
- PCA and t-SNE showing clear clustering of AE vs AI events

### 3. **Ingress vs. Egress Differences**
- Delta profiles for T/P/ρ reveal solar or hemispheric asymmetries

### 4. **Geospatial Distributions**
- Maps: Latitude/Longitude, Altitude, Local Time, and SZA

### 5. **Zonal Mean Profiles (LT/SZA-Aware)**
- Profiles binned by SZA and local time highlight diurnal variation

### 6. **Time-Resolved Profiles**
- Time-altitude temperature heatmaps and Hovmöller-style plots

### 7. **2D Contour Maps**
- Temperature vs. Altitude × Latitude and Latitude × SZA

---

## ⚠️ Issues & Warnings

- ❌ `SIGMA_*` data columns are all NaN
- ⚠️ **Pandas warning**: Future behavior of `groupby()` may change
- ⚠️ **t-SNE deprecation**: `n_iter` → `max_iter` required for future compatibility

---

## 📦 Output Directory Structure

All generated files are saved to:

