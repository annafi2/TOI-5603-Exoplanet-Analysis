# Photometric Vetting & Physical Characterization of USP Candidate TOI-5603.01 (TIC 224293782)
 
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Library-Lightkurve](https://img.shields.io/badge/Library-Lightkurve-orange.svg)](https://docs.lightkurve.org/)
[![Mission-TESS](https://img.shields.io/badge/Mission-NASA%20TESS-red.svg)](https://tess.mit.edu/)
[![Status-Planet%20Candidate](https://img.shields.io/badge/Disposition-Planet%20Candidate-yellow.svg)](https://exofop.ipac.caltech.edu/tess/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
 
A Python pipeline that reduces multi-sector TESS QLP photometry (Sectors 15, 21, 22, 41, 48, and 75; 2019–2024) of the ultra-short-period (USP) planet candidate **TOI-5603.01** (**TIC 224293782**). It runs photometric vetting tests and derives physical, orbital, and tidal-stability parameters.
 
---
 
## Target Overview
 
TOI-5603.01 is a sub-Saturn candidate ($R_p \approx 6.2\ R_\oplus$) on a 13.77 h orbit ($P = 0.5736183\text{ d}$) around an F-type star. The orbit has $a = 0.01522\text{ AU}$ ($a/R_* = 1.546$), and the planet receives $S \approx 35{,}237\ S_\oplus$. With catalog stellar parameters, the planet sits inside the fluid Roche limit ($a/a_{\text{Roche}} = 0.956$). See [Known Limitations](#known-limitations).
 
### Stellar & Planetary Parameters Summary
 
| Parameter | Symbol | Value | Unit | Source / Note |
| :--- | :---: | :---: | :---: | :--- |
| **Target Identifier** | - | TIC 224293782 | - | ExoFOP-TESS / MAST |
| **Effective Temperature** | $T_{\text{eff}}$ | $6711.93 \pm 144$ | $\text{K}$ | TIC v8.2 / FITS header |
| **Surface Gravity** | $\log g$ | $3.94 \pm 0.09$ | $\text{cgs}$ | TIC v8.2 (`3.94174`) |
| **Stellar Radius** | $R_*$ | $2.11755 \pm 0.12$ | $R_\odot$ | TIC v8.2 / FITS header |
| **Stellar Mass** | $M_*$ | $1.43$ | $M_\odot$ | TIC v8.2 / FITS header |
| **Orbital Period** | $P$ | $0.5736183$ | $\text{days}$ | 6-sector phase folding |
| **Transit Epoch** | $T_0$ | $2459635.46355$ | $\text{BJD}_{\text{TDB}}$ | `2635.46355 BTJD` (SPOC/QLP) |
| **Transit Depth (measured core)** | $\delta$ | $0.0727 \pm 0.0071$ | $\%$ | $727.0 \pm 70.7\text{ ppm}$ ($\text{SNR} = 10.3\sigma$) |
| **Radius Ratio** | $R_p/R_*$ | $0.0270 \pm 0.0013$ | - | $\sqrt{\delta}$, no limb-darkening correction |
| **Planetary Radius** | $R_p$ | $6.23 \pm 0.46$ | $R_\oplus$ | Depth and $R_*$ errors combined (depth alone: $\pm 0.30$) |
| **Estimated Mass** | $M_p$ | $\approx 32.0$ | $M_\oplus$ | Chen & Kipping (2017) inversion ($0.101\ M_{\text{Jup}}$) |
| **Estimated Bulk Density** | $\rho_p$ | $\approx 0.73$ | $\text{g/cm}^3$ | From $R_p$ and the estimated $M_p$ |
| **Semi-Major Axis** | $a$ | $0.01522$ | $\text{AU}$ | Kepler III ($\approx 2.277 \times 10^6\text{ km}$) |
| **Scaled Semi-Major Axis** | $a / R_*$ | $1.546$ | - | Ultra-close orbit |
| **Transit Duration** | $T_{14}$ | $\sim 1.3$ observed | $\text{hr}$ | $T_{14,\max} = 3.18\text{ hr}$ for $b = 0$ |
| **Fluid Roche Limit** | $a_{\text{Roche}}$ | $2.383 \times 10^6$ | $\text{km}$ | $1.62\ R_*$; $a/a_{\text{Roche}} = 0.956$; $\rho_{\min} = 0.84\text{ g/cm}^3$ |
| **RV Semi-Amplitude** | $K$ | $\approx 19.4$ | $\text{m/s}$ | Circular orbit, $\sin i = 1$, predicted from the estimated $M_p$ |
| **Insolation Flux** | $S$ | $35{,}237$ | $S_\oplus$ | Relative to Earth |
| **Equilibrium Temp ($A_B=0$)** | $T_{\text{eq}}$ | $\approx 3817$ | $\text{K}$ | $3492\text{ K}$ for $A_B = 0.3$ |
 
The derived values from $R_p$ through $K$ use the measured core depth. The catalog baseline ($\delta = 0.067\%$) gives $R_p = 5.98\ R_\oplus$, $M_p = 29.9\ M_\oplus$, $a/a_{\text{Roche}} = 0.973$, and $K = 18.1\text{ m/s}$.
 
---
 
## Photometric Vetting & Diagnostic Tests
 
The pipeline flattens each of the six QLP sectors separately with a cadence-adaptive Savitzky-Golay filter (physical window $\approx 0.50\text{ d}$) and masks $\pm 0.07\text{ d}$ around each transit center, so the filter leaves the transit intact. Cadences are 1800 s (Sectors 15, 21, 22), 600 s (Sectors 41, 48), and 200 s (Sector 75). Depths and uncertainties come from MAD-based robust medians.
 
### 1. Multi-Sector Phase Folding & Transit Profile
Folding the six sectors at $P = 0.5736183\text{ d}$ gives a core depth of **$727.0 \pm 70.7\text{ ppm}$ ($\text{SNR} = 10.3\sigma$)**, so $R_p / R_* = 0.0270 \pm 0.0013$. The folded transit lasts $\sim 1.3\text{ hr}$, against a maximum of $3.18\text{ hr}$ for $b = 0$. A high impact parameter ($b \sim 0.95$) explains the gap, and so does a denser star than the catalog assumes (see [Known Limitations](#known-limitations)).
 
![Multi-Sector Phase-Folded Light Curve](plots/multi_sector_phase_fold.png)
 
### 2. Odd–Even Transit Depth Test
The test splits transits into even ($N = 0, 2, 4, \dots$) and odd ($N = 1, 3, 5, \dots$) cycles. An eclipsing binary folded at half its true period would show alternating depths.
- **Odd / Even Depth Ratio:** `1.004`
- **Difference:** below $3\sigma$. The test shows no sign of an asymmetric eclipsing binary.
 
![Odd-Even Transit Depth Test](plots/odd_even_test.png)
 
### 3. Secondary Eclipse Search (Phase 0.5)
Dual-masked detrending protects both phase $0.0$ and phase $0.5$ from the filter, which preserves shallow occultations.
- **Primary Transit (Phase 0.0, $N = 841$):** $727.0 \pm 70.7\text{ ppm}$ ($\text{SNR} = 10.3\sigma$)
- **Secondary Eclipse (Phase 0.5, $N = 825$):** $-11.4 \pm 71.6\text{ ppm}$ ($\text{SNR} = -0.16\sigma$)
- **$3\sigma$ Upper Limit:** **$< 214.7\text{ ppm}$** ($< 0.0215\%$)
 
The limit excludes a luminous low-mass stellar companion such as an M dwarf. It corresponds to $T_{\text{day}} < 4694\text{ K}$ in the TESS band ($\sim 786\text{ nm}$, pure thermal emission) or $A_g < 0.71$ (pure reflection). Full heat redistribution at $T_{\text{eq}} = 3817\text{ K}$ predicts $\sim 87\text{ ppm}$, so the limit sits 2.5 times above the expected planetary signal and does not constrain the planet's atmosphere.

## 4. Transit Light Curve Modeling (`batman` + `emcee`)

We fit the QLP light curves at ~200 s, 600 s, and 1800 s cadence together in `batman`, supersampling each cadence to match its exposure time. `emcee` MCMC sampled the posterior with a stellar-density prior ($\rho_\ast = 0.214 \pm 0.039\text{ g cm}^{-3}$) and Claret (2017) TESS-band quadratic limb-darkening priors ($u_1 = 0.25 \pm 0.05$, $u_2 = 0.30 \pm 0.05$).

| Parameter | Symbol | Posterior Median ($\pm 1\sigma$) | Note |
| :--- | :---: | :---: | :--- |
| **Radius Ratio** | $R_p/R_\ast$ | $0.0323^{+0.0560}_{-0.0040}$ | Long upper tail from grazing geometry |
| **Impact Parameter** | $b$ | $0.9742^{+0.0788}_{-0.0195}$ | Grazing geometry |
| **Scaled Semi-Major Axis** | $a/R_\ast$ | $1.4768^{+0.1276}_{-0.1073}$ | Set by the $\rho_\ast$ prior |
| **Limb Darkening 1** | $u_1$ | $0.2534^{+0.0502}_{-0.0499}$ | Quadratic (TESS band) |
| **Limb Darkening 2** | $u_2$ | $0.3041^{+0.0479}_{-0.0494}$ | Quadratic (TESS band) |
| **Derived Radius** | $R_p$ | $7.48^{+12.96}_{-0.93}\ R_\oplus$ | From $R_\ast = 2.12\ R_\odot$ |

**Key Finding:** The posterior favors a grazing transit ($b \approx 0.97$). At this impact parameter, $b$ and $R_p/R_\ast$ trade off against each other, which stretches the radius posterior upward until the $+1\sigma$ bound reaches about $20\ R_\oplus$. `TRICERATOPS` validation needs to test whether a grazing eclipsing binary produces this signal.

![BATMAN MCMC Transit Fit](plots/transit_mcmc_fit.png)
![MCMC Posterior Corner Plot](plots/transit_corner_plot_clean.png)
 
![Secondary Eclipse Check](plots/secondary_eclipse_test.png)

## Statistical Validation (`TRICERATOPS`)

I ran five Monte Carlo iterations in `TRICERATOPS` using the Sector 75 9-pixel aperture, 80 binned transit points (median uncertainty 140.6 ppm), and a 1140 ppm transit depth, with surrounding Gaia stars mapped out to 200 arcsec.

- **FPP:** $0.6008 \pm 0.0273$
- **NFPP:** $0.0000 \pm 0.0000$

TIC 224293782 supplies 99.91% of the light inside the aperture, and all 30 nearby cataloged stars return zero predicted transit depth. Nearby eclipsing binaries are out. What pushes the FPP to 60.1% sits inside the target star's own PSF:

| Scenario | Meaning | Impact Parameter ($b$) | Derived $R_p$ ($R_\oplus$) | Probability (Run 5) |
| :--- | :--- | :---: | :---: | :---: |
| `TP` | Planet around primary star | 0.839 | 11.55 | 33.2% |
| `STP` | Planet around unresolved bound companion | 0.510 | 18.23 | 21.7% |
| `SEBx2P` | Eclipsing binary on bound companion ($2P$) | 1.436 | N/A | 19.7% |
| `SEB` | Eclipsing binary on bound companion ($1P$) | 0.504 | N/A | 12.5% |
| `PTP` | Planet around primary (with bound companion) | 0.767 | 10.13 | 8.0% |
| `EBx2P` | Direct eclipsing binary on primary ($2P$) | 1.651 | N/A | 2.4% |

Direct eclipsing binary fits at $1P$ (`EB` and `DEB`) flatline at normalized flux 1.0000, so a straightforward primary-star binary doesn't match this light curve. A true planet on the primary remains the single highest-probability outcome (`TP` + `PTP` = 41.2%), yet unresolved bound-companion scenarios (`STP`, `SEB`, `SEBx2P`) absorb 54.0% of the posterior.

![TRICERATOPS Aperture and Gaia Field](plots/triceratops_field.png)
![TRICERATOPS Scenario Fits](plots/triceratops_fits.png)

## Optical Field Check (DSS2 Red)

To inspect the neighborhood at higher angular resolution than TESS's 21 arcsec pixels, I pulled a 4' x 4' DSS2 Red cutout centered on TIC 224293782 (RA 12h 16m 42s, Dec +57° 38.5'). The host star sits isolated in the frame without bright optical contaminants crowding the aperture, matching the zero NFPP result.

![DSS2 Red Optical Field](plots/toi5603_optical_bw.png)

## Physical Interpretation

TESS photometry leaves TOI-5603.01 split right down the middle. Because the MCMC posterior pins the transit near the stellar limb ($b = 0.9742^{+0.0788}_{-0.0195}$, $a/R_\ast = 1.4768^{+0.1276}_{-0.1073}$), the radius ratio carries a long upper tail: the median sits at $7.48\ R_\oplus$, while the $+1\sigma$ bound stretches past $20\ R_\oplus$.

Two physical pictures survive the data. Either TIC 224293782 hosts an extreme ultra-short-period giant planet skimming its limb every 13.77 hours, or a faint, unresolved bound companion undergoes a deeper eclipse that the bright F-type primary dilutes down to 0.11%. Photometry alone can't break that tie; high-resolution speckle or AO imaging (to supply a contrast curve) and radial velocity measurements will settle it.
 
### 4. Contamination & Ground-Based Follow-up
- **TIC Contamination Ratio:** $0.001157$ ($< 0.12\%$) from TIC v8.2, which indicates an uncrowded aperture.
- **Multi-Band Photometry:** ExoFOP-TESS lists TFOP observations with MuSCAT2 on the 1.52 m Telescopio Carlos Sánchez in $g, r, i, z_s$. The transit stays on target, which excludes nearby eclipsing binaries (NEBs).
 
This repository does not reproduce the follow-up photometry and does not include a centroid test. The QLP light curves carry no centroid information.
 
---
 
## Known Limitations
 
1. **The candidate sits inside the fluid Roche limit.** With catalog parameters, $a/a_{\text{Roche}} = 0.956$ ($0.973$ with the catalog depth). The planet needs a bulk density above $0.84\text{ g/cm}^3$, and the Chen & Kipping relation gives $0.73\text{ g/cm}^3$. Two routes remove the tension: a denser planet than the relation predicts, or a stellar radius at or below $\approx 1.9\ R_\odot$ ($1.8\sigma$ under the TIC value). A smaller star lowers $R_p$, which lowers $a_{\text{Roche}}$ and raises $a/R_*$.
 
2. **The short duration and the radius estimate share a cause.** The folded transit lasts 41% of $T_{14,\max}$. A high impact parameter and a denser star both shorten the transit, and the two stay degenerate without a stellar-density prior. At $b \sim 0.95$ the planet crosses the dim stellar limb, so limb darkening makes $\delta$ smaller than $(R_p/R_*)^2$ and $\sqrt{\delta}$ probably underestimates $R_p$. At fixed $R_*$, a larger $R_p$ lowers $a/a_{\text{Roche}}$ further.
 
Transit modeling with a stellar-density prior (see [Roadmap](#roadmap)) tests both points.
 
---
 
## Repository Structure
 
```text
TOI-5603-Exoplanet-Analysis/
├── analisis_toi5603.py             # 6-sector masked detrending & phase-folded transit profile
├── odd_even_test.py                # Odd-even transit depth consistency test (median + MAD error)
├── secondary_eclipse_test.py       # Dual-masked phase 0.5 check & 3-sigma upper limit
├── kalkulator_parameter_toi5603.py # Physical, orbital, RV, and Roche limit calculator
├── parameter_fisis_toi5603.csv     # Exported astrophysical parameter table
├── catatan_parameter_toi5603.md    # Generated characterization report
├── plots/                          # Diagnostic figures (200 dpi)
│   ├── multi_sector_phase_fold.png
│   ├── odd_even_test.png
│   └── secondary_eclipse_test.png
├── .gitignore                      # Git exclusions (excludes *.fits)
├── LICENSE                         # MIT
└── README.md                       # Project documentation
```
 
---
 
## Getting Started
 
### Prerequisites
 
Install Python 3.9 or newer, then install the packages:
 
```bash
pip install lightkurve astropy matplotlib numpy
```
 
The repository excludes FITS files. Download the QLP light curves for TIC 224293782 from MAST before you run the scripts.
 
### Running the Pipeline
 
1. **Physical parameters, Roche limit, and CSV/Markdown export.** Set `depth_fraction=0.000727` in the `__main__` block first.
```bash
python kalkulator_parameter_toi5603.py
```
2. **Multi-sector phase-folded transit profile:**
```bash
python analisis_toi5603.py
```
3. **Odd–even depth test:**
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
Neglecting limb darkening, the transit depth gives the radius ratio:
 
$$\frac{R_p}{R_*} = \sqrt{\delta}$$
 
### Semi-Major Axis ($a$) & Maximum Duration ($T_{14,\max}$)
Kepler's Third Law gives the orbit. The duration assumes a circular orbit and $b = 0$:
 
$$a = \left( \frac{G (M_* + M_p) P^2}{4\pi^2} \right)^{1/3}, \qquad T_{14,\max} = \frac{P}{\pi} \arcsin\!\left(\frac{R_* + R_p}{a}\right)$$
 
### Fluid Roche Limit ($a_{\text{Roche}}$) & Minimum Density ($\rho_{\min}$)
Tidal stability of a fluid body around its host star requires $a \geq a_{\text{Roche}}$:
 
$$a_{\text{Roche}} = 2.44\, R_p \left(\frac{M_*}{M_p}\right)^{1/3}, \qquad \rho_{\min} = \frac{3\pi (2.44)^3}{G P^2}$$
 
### Radial Velocity Semi-Amplitude ($K$)
For a circular orbit ($e = 0$), with $P$ in days in the approximation (use $28.43\text{ m/s}$ if $P$ is in years):
 
$$K = \left(\frac{2\pi G}{P}\right)^{1/3} \frac{M_p \sin i}{(M_* + M_p)^{2/3}} \approx 203.1\text{ m/s} \times \left( \frac{P}{1\text{ d}} \right)^{-1/3} \left( \frac{M_p \sin i}{M_{\text{Jup}}} \right) \left( \frac{M_*}{M_\odot} \right)^{-2/3}$$
 
### Equilibrium Temperature ($T_{\text{eq}}$)
With Bond albedo $A_B$ and full heat redistribution:
 
$$T_{\text{eq}} = T_{\text{eff}} (1 - A_B)^{1/4} \sqrt{\frac{R_*}{2a}}$$
 
---
 
## Roadmap
 
- [x] 6-sector QLP light curve extraction and cadence-adaptive masked detrending.
- [x] Odd–even depth test (`O/E = 1.004`, $< 3\sigma$).
- [x] Dual-masked secondary eclipse search at phase $0.5$ ($3\sigma < 214.7\text{ ppm}$).
- [x] Physical, orbital, RV, and fluid Roche limit characterization.
- [ ] Transit light curve modeling (`batman` + `emcee`) with a stellar-density prior to constrain $R_p/R_\ast$, $a/R_\ast$ and limb darkening.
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
 
