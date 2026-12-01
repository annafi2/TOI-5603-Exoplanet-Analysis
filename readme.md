# Photometric Vetting & Physical Characterization of USP Candidate TOI-5603.01 (TIC 224293782)

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Library-Lightkurve](https://img.shields.io/badge/Library-Lightkurve-orange.svg)](https://docs.lightkurve.org/)
[![Mission-TESS](https://img.shields.io/badge/Mission-NASA%20TESS-red.svg)](https://tess.mit.edu/)
[![Status-Planet%20Candidate](https://img.shields.io/badge/Disposition-Planet%20Candidate-yellow.svg)](https://exofop.ipac.caltech.edu/tess/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A Python pipeline that reduces multi-sector TESS QLP photometry (Sectors 15, 21, 22, 41, 48, and 75; 2019–2024) of the ultra-short-period (USP) exoplanet candidate **TOI-5603.01** (**TIC 224293782**), runs quantitative photometric vetting tests, and derives its physical, orbital, and tidal stability parameters.

---

## Target Overview

**TOI-5603.01** is a USP sub-Saturn/Neptunian candidate orbiting an F-type star every $13.77\text{ hours}$ ($P = 0.5736183\text{ days}$). At an orbital separation of $a = 0.01522\text{ AU}$ ($a/R_* = 1.546$), the candidate sits near the fluid Roche limit and experiences extreme irradiation ($S \approx 35,237\ S_\oplus$), making it a compelling target for transit modeling, statistical validation, and tidal stability studies.

### Stellar & Planetary Parameters Summary

| Parameter | Symbol | Value | Unit | Source / Note |
| :--- | :---: | :---: | :---: | :--- |
| **Target Identifier** | - | TIC 224293782 | - | ExoFOP-TESS / MAST |
| **Effective Temperature** | $T_{\text{eff}}$ | $6711.93 \pm 144$ | $\text{K}$ | TIC v8.2 / FITS Header |
| **Surface Gravity** | $\log g$ | $3.94 \pm 0.09$ | $\text{cgs}$ | TIC v8.2 (`3.94174`) |
| **Stellar Radius** | $R_*$ | $2.11755 \pm 0.12$ | $R_\odot$ | TIC v8.2 / FITS Header |
| **Stellar Mass** | $M_*$ | $1.43$ | $M_\odot$ | TIC v8.2 / FITS Header |
| **Orbital Period** | $P$ | $0.5736183$ | $\text{days}$ | 6-Sector Phase Folding |
| **Transit Epoch** | $T_0$ | $2459635.46355$ | $\text{BJD}$ | `2635.46355 BTJD` (SPOC/QLP) |
| **Transit Depth (Measured Core)** | $\delta$ | $0.0727 \pm 0.0071$ | $\%$ | $727.0 \pm 70.7\text{ ppm}$ ($\text{SNR} = 10.3\sigma$) |
| **Planetary Radius** | $R_p$ | $6.23 \pm 0.30$ | $R_\oplus$ | $5.98\ R_\oplus$ from $0.067\%$ catalog baseline |
| **Theoretical Mass** | $M_p$ | $\approx 29.89$ | $M_\oplus$ | Chen & Kipping (2017) Inversion ($0.0940\ M_{\text{Jup}}$) |
| **Semi-Major Axis** | $a$ | $0.01522$ | $\text{AU}$ | Exact Kepler III ($\approx 2,277,197\text{ km}$) |
| **Scaled Semi-Major Axis** | $a / R_*$ | $1.546$ | - | Ultra-close orbit |
| **Fluid Roche Limit** | $a_{\text{Roche}}$ | $2,341,119$ | $\text{km}$ | $1.59\ R_*$ ($a/a_{\text{Roche}} = 0.973$, $\rho_{\min} = 0.84\text{ g/cm}^3$) |
| **RV Semi-Amplitude** | $K$ | $\approx 18.12$ | $\text{m/s}$ | Exact Circular Orbit ($\sin i = 1$) |
| **Insolation Flux** | $S$ | $35,237$ | $S_\oplus$ | Relative to Earth |
| **Equilibrium Temp ($A_B=0$)** | $T_{\text{eq}}$ | $\approx 3817$ | $\text{K}$ | $3492\text{ K}$ for $A_B = 0.3$ |

> **Tidal Stability Note:** Assuming the empirical Chen & Kipping (2017) mass-radius scaling ($\rho_p \approx 0.77\text{ g/cm}^3$), the candidate lies slightly inside the fluid Roche limit ($a / a_{\text{Roche}} = 0.973$; $\rho_{\min} = 0.84\text{ g/cm}^3$). If planetary in nature, its true bulk density must exceed $0.84\text{ g/cm}^3$, or its actual radius/host stellar radius is smaller than the catalog estimate.

---

##  Photometric Vetting & Diagnostic Tests

All light curves across **6 TESS QLP sectors** (Sectors 15, 21, 22 at 1800 s; Sectors 41, 48 at 600 s; Sector 75 at 200 s) are cleaned and flattened **per sector** using a cadence-adaptive Savitzky-Golay filter ($\sim 0.50\text{ d}$ physical window) with transit masking ($\pm 0.07\text{ d}$ around transit centers) to prevent transit distortion. Flux depths and uncertainties are quantified via MAD-based robust medians.

### 1. Multi-Sector Phase Folding & Transit Profile
Folding all 6 sectors at $P = 0.5736183\text{ d}$ recovers a clear periodic transit signal with a core depth of **$727.0 \pm 70.7\text{ ppm}$ ($\text{SNR} = 10.3\sigma$)**, corresponding to $R_p / R_* = 0.0270 \pm 0.0013$ ($R_p \approx 6.23 \pm 0.30\ R_\oplus$). The observed transit duration ($\sim 1.3\text{ hr}$) is notably shorter than the equatorial maximum ($T_{14,\max} = 3.18\text{ hr}$ for $b = 0$), pointing toward a high impact parameter ($b \sim 0.95$) that warrants formal Mandel–Agol transit modeling.

![Multi-Sector Phase-Folded Light Curve](plots/multi_sector_phase_fold.png)

### 2. Odd–Even Transit Depth Test
Transits are separated into even ($N = 0, 2, 4, \dots$) and odd ($N = 1, 3, 5, \dots$) orbital cycles to test for eclipsing binaries folded at half their true period ($2P$):
- **Odd / Even Depth Ratio:** `1.004`
- **Statistical Verdict:** Consistent within **$< 3\sigma$** — no alternating primary/secondary eclipse depths indicative of an asymmetric eclipsing binary.

![Odd-Even Transit Depth Test](plots/odd_even_test.png)

### 3. Secondary Eclipse Search (Phase 0.5)
Using dual-masked detrending (masking both phase $0.0$ and phase $0.5$ to preserve shallow occultations), the circular-orbit occultation window at phase $0.5$ yields:
- **Primary Transit (Phase 0.0, $N = 841$):** $727.0 \pm 70.7\text{ ppm}$ ($\text{SNR} = 10.3\sigma$)
- **Secondary Eclipse (Phase 0.5, $N = 825$):** $-11.4 \pm 71.6\text{ ppm}$ ($\text{SNR} = -0.16\sigma$)
- **$3\sigma$ Upper Limit:** **$< 214.7\text{ ppm}$** ($< 0.0215\%$)

No optical or near-IR occultation is detected, ruling out a bright self-luminous low-mass stellar companion (e.g., an M dwarf). The $3\sigma$ upper limit bounds the dayside brightness temperature to $T_{\text{day}} < 4694\text{ K}$ in the TESS band ($\sim 786\text{ nm}$, pure thermal limit) or geometric albedo $A_g < 0.71$ (pure reflection limit), consistent with full heat redistribution ($\sim 79\text{ ppm}$ expected thermal signal).

![Secondary Eclipse Check](plots/secondary_eclipse_test.png)

### 4. Centroid Offset & Ground-Based Follow-up (TFOP / MuSCAT2)
- **TIC Contamination Ratio:** $0.001157$ ($< 0.12\%$), indicating an uncrowded photometric aperture.
- **Multi-Band Photometry:** MuSCAT2 on the 1.52 m Telescopio Carlos Sánchez observed the target in $g, r, i, z_s$. The transit remains on-target, ruling out nearby eclipsing binaries (NEBs).

---

## Repository Structure

```text
TOI-5603-Exoplanet-Analysis/
├── analisis_toi5603.py             # 6-sector masked detrending & phase-folded transit profile
├── odd_even_test.py                # Odd-Even transit depth consistency test (median + MAD error)
├── secondary_eclipse_test.py       # Dual-masked phase 0.5 check & 3-sigma upper limit diagnostics
├── kalkulator_parameter_toi5603.py # Exact physical, orbital, RV, and Roche limit calculator
├── parameter_fisis_toi5603.csv     # Exported astrophysical parameter table
├── catatan_parameter_toi5603.md    # Generated characterization report
├── plots/                          # Saved diagnostic figures (200 dpi)
│   ├── multi_sector_phase_fold.png
│   ├── odd_even_test.png
│   └── secondary_eclipse_test.png
├── .gitignore                      # Git tracking exclusions (excludes *.fits)
└── README.md                       # Project documentation and summary
```

---

## Getting Started

### Prerequisites

Install Python 3.9 or newer, then install the required packages:

```bash
pip install lightkurve astropy matplotlib numpy
```

### Running the Pipeline

1. **Physical parameters, Roche limit, and CSV/Markdown export:**
   ```bash
   python kalkulator_parameter_toi5603.py
   ```
2. **Multi-sector phase-folded transit profile:**
   ```bash
   python analisis_toi5603.py
   ```
3. **Odd–even depth consistency test:**
   ```bash
   python odd_even_test.py
   ```
4. **Secondary eclipse check & $3\sigma$ upper limit:**
   ```bash
   python secondary_eclipse_test.py
   ```

---

## Key Equations

### Transit Depth & Planetary Radius ($R_p$)
Neglecting limb darkening, the planet-to-star radius ratio follows from the transit depth:

$$\frac{R_p}{R_*} = \sqrt{\delta}$$

### Semi-Major Axis ($a$)
From Kepler's Third Law:

$$a = \left( \frac{G (M_* + M_p) P^2}{4\pi^2} \right)^{1/3}$$

### Fluid Roche Limit ($a_{\text{Roche}}$) & Minimum Density ($\rho_{\min}$)
For tidal stability of a fluid body orbiting a host star:

$$a_{\text{Roche}} = 2.44\, R_p \left(\frac{M_*}{M_p}\right)^{1/3}, \qquad \rho_{\min} = \frac{3\pi (2.44)^3}{G P^2}$$

### Radial Velocity Semi-Amplitude ($K$)
For a circular orbit ($e = 0$):

$$K = \left(\frac{2\pi G}{P}\right)^{1/3} \frac{M_p \sin i}{(M_* + M_p)^{2/3}} \approx 203.1\text{ m/s} \times \left( \frac{P}{1\text{ d}} \right)^{-1/3} \left( \frac{M_p \sin i}{M_{\text{Jup}}} \right) \left( \frac{M_*}{M_\odot} \right)^{-2/3}$$

### Equilibrium Temperature ($T_{\text{eq}}$)
Assuming Bond albedo $A_B$ and uniform heat redistribution:

$$T_{\text{eq}} = T_{\text{eff}} (1 - A_B)^{1/4} \sqrt{\frac{R_*}{2a}}$$

---

## Roadmap

- [x] 6-sector QLP light curve extraction and cadence-adaptive masked detrending.
- [x] Quantitative odd–even depth consistency test (`O/E = 1.004`, $< 3\sigma$).
- [x] Dual-masked secondary eclipse search at phase $0.5$ ($3\sigma < 214.7\text{ ppm}$).
- [x] Exact physical, orbital, RV, and fluid Roche limit characterization.
- [ ] Transit light curve modeling (`batman` + `emcee`) to constrain $R_p/R_*$, impact parameter $b$, $a/R_*$, and limb darkening.
- [ ] Statistical validation with the Bayesian framework `TRICERATOPS` ($FPP < 0.01$, $NFPP < 0.001$).
- [ ] Transit Timing Variations (TTV) and tidal orbital decay ($\dot{P}$) analysis across the 2019–2024 baseline.
- [ ] Radial Velocity (RV) spectroscopic follow-up proposal.

---

## References & Acknowledgments

- **TESS:** NASA's Transiting Exoplanet Survey Satellite mission.
- **Lightkurve Collaboration:** *Lightkurve: Kepler and TESS Time Series Analysis in Python* (Lightkurve Collaboration, 2018).
- **Mass–Radius Scaling:** Chen, J., & Kipping, D. (2017). *Probabilistic Forecasting of the Masses and Radii of Other Worlds*. The Astrophysical Journal, 834(1), 17.
- **Roche Stability:** Rappaport, S., et al. (2013). *The Roche Limit for Close-Orbiting Planets: Minimum Density, Composition Constraints, and Application to the 4.2 hr Planet KOI 1843.03*. The Astrophysical Journal Letters, 773(1), L15.
- **ExoFOP-TESS:** Data provided by the TESS Follow-up Observing Program Working Group.