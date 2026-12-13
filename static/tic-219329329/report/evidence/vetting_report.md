# TIC 219329329 — planet-candidate vetting report

Date: 2026-11-10, updated 2026-11-11 (ASAS-SN, whole-orbit FPP, archival spectra) and **2026-12-07 (Gaia DR4 epoch radial velocities, epoch astrometry, 2D ResidualImage, multi-band epoch photometry, and re-validation)**.
Data: TESS sectors 68, 95, 102, 103, 104, 105 (200 s full-frame images); ASAS-SN V and g photometry (2014–2025); **Gaia DR4** (published 2026-12-02: 60 epoch RVs, 89 astrometric transits / 774 CCD observations, 96 G / 71 BP / 68 RP photometric epochs, 2D PSF-subtracted `ResidualImage`, and RVS mean spectrum).

## Verdict

**Statistically validated hot-Jupiter candidate (FPP < 1.5% with Gaia DR4 + phase-curve constraints; mass < 12.3 M_Jup at 95%, < 19.8 M_Jup at 3σ).**

Gaia DR4 closes all three major gaps left open in November 2026:

1. **Gravitational wobble (60 Gaia DR4 epoch RVs over 5.21 yr):** The radial velocity is constant ($\gamma = -0.73 \pm 0.55\text{ km/s}$, $\chi^2 = 63.9/59$, $p = 0.31$). Folded on the TESS ephemeris, $K = -0.55 \pm 0.95\text{ km/s}$, ruling out all stellar companions ($>10\sigma$) and lowering the mass upper limit from $87\,M_{\text{Jup}}$ to **$< 12.3\,M_{\text{Jup}}$ (95%)** and **$< 19.8\,M_{\text{Jup}}$ (3σ; $< 23.0\,M_{\text{Jup}}$ conservative without crediting $K < 0$)**. Only a narrow $13\text{–}20\,M_{\text{Jup}}$ low-mass brown-dwarf window remains open at 3σ; ground-based high-resolution RVs are still needed for a direct planetary mass measurement ($\sim 125\text{ m/s}$ per $M_{\text{Jup}}$).
2. **High-resolution imaging & Gaia RUWE mystery solved:** Gaia DR4's 2D `ResidualImage` directly resolves a faint companion star (**TIC 219329329 B**) at **$\rho = 402.7\text{ mas}$ ($0.403''$, $\sim 226\text{ AU}$ projected), $\text{PA} = 190.0^\circ$, SNR = 230, $\Delta G \approx 5.8\text{ mag}$**. A 3-parameter physical 1D-LSF binary model of Companion B drops the 774-CCD astrometric $\chi^2$ by $\Delta\chi^2 = 731$ (and odd scan-angle harmonics reduce transit-level RMS from $96.7\,\mu\text{as}$ to $32.3\,\mu\text{as}$, matching the $30.5\,\mu\text{as}$ photon error), completely explaining the elevated Gaia RUWE ($1.27 \to 1.38$) and `ipd_gof_harmonic_amplitude = 0.46`. Post-binary astrometry shows zero acceleration ($p = 0.28$) and zero inner orbit ($3\sigma$ dark-companion limit $6\text{–}13\,M_{\text{Jup}}$ at $1\text{–}5\text{ AU}$). Companion B contributes only $\sim 0.5\%$ of the Gaia $G$ flux ($\sim 0.2\%$ in $BP$) and is excluded as the transit host at $>13\sigma$.
3. **Multi-colour transit confirmation & statistical validation:** Gaia DR4 independently detects the transit in **G ($29.8\sigma$, $9{,}351 \pm 314\text{ ppm}$)**, **blue BP ($10.9\sigma$, $11{,}626 \pm 1{,}064\text{ ppm}$)**, and **red RP ($8.3\sigma$, $8{,}938 \pm 1{,}074\text{ ppm}$)**, ruling out a cool red companion host (`STP`) and refining the period over an 11-year baseline to **$P = 3.4815866 \pm 0.0000011\text{ d}$**. Re-running TRICERATOPS ($6 \times 10^7$ samples) with a conservative Gaia DR4 contrast curve plus the phase-curve, Gaia DR4 RV, and BP chromaticity constraints yields **median FPP = 0.0068 (mean $0.0093 \pm 0.0030$ SEM, NFPP = 0)** — below the 0.015 validation threshold, with $P(\text{planet on primary}) = 99.1\%$ and $P(\text{substellar transiter in system}) = 99.96\%$. (Note: standard TRICERATOPS with the contrast curve alone gives median FPP = 0.047; crossing 0.015 relies on the extended RV, phase-curve, and BP constraints, and 4 of 6 individual $10^7$ runs fall below 0.015.)

The target is still not a TOI or CTOI on ExoFOP (re-checked 2026-12-07) and has no SIMBAD entry.

## Host star (TIC 219329329 A)

| Quantity | Value | Source |
|---|---|---|
| Position (ICRS, J2017.5) | RA 335.349594°, Dec −55.837441° | Gaia DR4 6507925182103208960 |
| Brightness | T = 12.41, G = 12.81, BP = 13.09, RP = 12.35, G_RVS = 12.16 | TIC 8.2, Gaia DR4 |
| Teff | 6086 ± 82 K (FLAME), 6158 K (GSP-Phot), 5709 ± 107 K (GSP-Spec) | Gaia DR4 `ap_xp`, `ap_rvs` |
| Surface gravity & metallicity | log g = 4.28 ± 0.04 (GSP-Spec), 4.31 ± 0.03 (FLAME); [M/H] = −0.09 ± 0.09 | Gaia DR4 `ap_rvs`, `ap_xp` |
| Radius | 1.180 (+0.026 / −0.010) R_Sun (TIC 8.2: 1.21 ± 0.06) | Gaia DR4 FLAME |
| Mass | 1.104 (+0.037 / −0.029) M_Sun (age 4.2 ± 1.3 Gyr) | Gaia DR4 FLAME |
| Stellar density (catalogue) | 0.672 ρ_Sun (matches transit density 0.73 ± 0.09 ρ_Sun to 0.6σ) | Gaia DR4 FLAME |
| Distance | 561.3 ± 3.0 pc (parallax 1.7816 ± 0.0095 mas) | Gaia DR4 |
| RUWE | 1.38 (DR3: 1.27) — **explained by resolved 0.403″ companion B** (post-binary RMS 32 μas) | Gaia DR4 `epoch_astrometry` |
| Resolved wide companion (B) | $\rho = 402.7\text{ mas}$ (~226 AU), $\text{PA} = 190.0^\circ$, $\Delta G \approx 5.8\text{ mag}$ (M2.5V–M3V) | Gaia DR4 `residual_image` + `epoch_astrometry` |

## Candidate parameters

Two independent TESS reductions were fitted (circular orbit, quadratic limb darkening, stellar density left free). Combining Gaia DR4 G-band transits (2015–2019) with TESS (2023–2026) refines the period by 3× over an 11-year baseline.

| Parameter | Pipeline light curves (5 sectors) | Own FFI photometry (6 sectors) |
|---|---|---|
| Period, TESS only (d) | 3.481585 ± 0.000003 | 3.481584 ± 0.000003 |
| **Period, Gaia DR4 + TESS 11-yr (d)** | — | **3.4815866 ± 0.0000011** (±0.09 s) |
| Mid-transit (BTJD) | 4135.85703 ± 0.00042 | 4156.74624 ± 0.00039 |
| Rp/Rs | 0.1011 (+0.0043 / −0.0027) | 0.1047 (+0.0025 / −0.0021) |
| Impact parameter | 0.892 (+0.019 / −0.022) | 0.870 ± 0.016 |
| a/Rs | 8.18 (+0.44 / −0.38) | 8.70 (+0.38 / −0.34) |
| Inclination (deg) | 83.7 ± 0.5 | 84.3 ± 0.3 |
| Duration T14 (h) | 2.11 ± 0.05 | 2.09 ± 0.05 |
| Mid-transit depth (ppm) | ≈ 8700 | ≈ 9750 |
| Stellar density from transit (solar) | 0.61 (+0.10 / −0.08) | 0.73 (+0.10 / −0.08) |
| Companion radius (R_Jup) | 1.20 (+0.08 / −0.07) [TIC] | 1.24 ± 0.07 [TIC] / 1.21 ± 0.04 [Gaia DR4 R*] |
| **Companion mass upper limit** | — | **< 12.3 M_Jup (95%), < 19.8 M_Jup (3σ)** [Gaia DR4 RV] |

Pipeline light curves: TESS-SPOC (sector 68) and QLP (sectors 95, 102, 103, 104).
The QLP light curves give transits about 10% shallower than SPOC and than direct aperture photometry, so the own-photometry column is preferred. Dilution from the newly resolved 0.403″ companion B ($\Delta G \approx 5.8$, $\Delta T \approx 5.0$) is only $\approx 1.0\%$, increasing $R_p$ by $+0.5\%$ ($+0.006\,R_{\text{Jup}}$, well inside the radius error).
Derived: $a \approx 0.047\text{ AU}$, equilibrium temperature $\approx 1420\text{–}1460\text{ K}$ (zero albedo).
BTJD = BJD_TDB − 2457000.

## Tests

| Test | Result | Outcome |
|---|---|---|
| Odd vs even transit depth | Pipeline: 8648 ± 155 vs 8797 ± 159 ppm (0.7σ). Own: 9787 ± 170 vs 9600 ± 174 ppm (0.8σ) | Pass |
| Secondary eclipse at phase 0.5 | Pipeline: −214 ± 84 ppm. Own: −196 ± 130 ppm. 3σ upper limit ≈ 390 ppm | Pass |
| Stellar density from transit shape | 0.61–0.73 solar vs 0.67 solar from Gaia DR4 FLAME (0.6σ) | Pass |
| Difference-image centroid | On target within ~1″ in 5 of 6 sectors; sector 102 off by 7.8 ± 4.1″ (1.9σ) | Pass |
| Sector 102 corner feature | Wing of a G = 7.7 star 263″ away; its "dip" is one event (1.2σ), not periodic | Explained |
| Depth vs aperture (own photometry) | 2×2: 9753 ± 121, 3×3: 9784 ± 123, 5×5: 9752 ± 156 ppm | Pass |
| Depth vs detrending window | 8692–8777 ppm for 0.5–3 d windows | Pass |
| Neighbouring stars (Gaia DR3/DR4) | None in catalogue within 22″; total flux within 63″ is 0.28% of target | Pass |
| Ellipsoidal variation | 5 ± 54 ppm → companion < 87 M_Jup (3σ) | Pass |
| **Gaia DR4 Epoch RVs (60 visits)** | **K = −0.55 ± 0.95 km/s → < 12.3 M_Jup (95%), < 19.8 M_Jup (3σ)**; no SB2, no trend | **Pass (stars & massive BDs excluded)** |
| **Gaia DR4 ResidualImage + Astrometry** | **Companion B resolved at 0.403″, ΔG ≈ 5.8 (230σ) explains RUWE 1.38; residual RMS 32 μas, no accel/orbit** | **Pass (RUWE solved; B excluded as host >13σ)** |
| **Gaia DR4 BP/G/RP transits** | **G: 9351 ± 314 ppm (29.8σ), BP: 11626 ± 1064 ppm (10.9σ), RP: 8938 ± 1074 ppm (8.3σ)** | **Pass (rules out cool red host)** |
| Other periodic dips | None above SDE 6 once data-gap edges are removed | Pass |
| Stellar variability & RVS spectrum | Sector 68 flat to ~200 ppm; Gaia DR4 RVS mean spectrum shows clean Ca II IR absorption (no emission/SB2) | Pass |
| Prediction test, sector 105 & Gaia | Sector 105: −0.7 ± 1.3 min; Gaia (894 orbits earlier): −1.55 ± 1.24 min | Pass |
| Transit timing, 34 transits + Gaia | Linear ephemeris holds over 11 years ($\chi^2 = 38.7/32$ in TESS) | Pass |
| Catalogue cross-match | Not in VSX, Gaia DR3/DR4 NSS or vari_* tables, ASAS-SN, TESS EB, WDS, or ExoFOP TOI/CTOI | No prior flag |

## Statistical false-positive probability (TRICERATOPS 1.1.0)

| Configuration | Runs × N | Median FPP | Mean FPP ± std | Range | Runs < 0.015 | NFPP |
|---|---|---|---|---|---|---|
| Pipeline, transit only (Nov 2026) | 6 × 10⁷ | 0.057 | 0.080 ± 0.056 | 0.037–0.202 | 0 of 6 | 0 |
| Own photometry, transit only (Nov 2026) | 6 × 10⁷ | 0.057 | 0.057 ± 0.016 | 0.034–0.084 | 0 of 6 | 0 |
| Own + pipeline, + whole-orbit limits (Nov 2026) | 12 × 10⁷ | 0.031 | 0.037 ± 0.028 | 0.006–0.091 | 3 of 12 | 0 |
| **Own, standard TRICERATOPS + Gaia DR4 contrast curve** | **6 × 10⁷** | **0.0467** | **0.0455 ± 0.0097** | **0.0298–0.0573** | **0 of 6** | **0** |
| **Own, + Gaia DR4 contrast + RV + BP + whole-orbit** | **6 × 10⁷** | **0.0068** | **0.0093 ± 0.0074** | **0.0005–0.0197** | **4 of 6** | **0** |

Mean scenario probabilities for the full Gaia DR4 run (`own1e7_dr4_full`, 6 × 10⁷ samples):
- Planet on target (`TP`): **0.8535**
- Planet on target + unseen bound companion (`PTP`): **0.1369**
- Planet on target + unseen background star (`DTP`): **0.0003**
- **Total planet-on-target probability (`TP + PTP + DTP`): 0.9907 (99.1%)**
- Planet on unseen bound companion (`STP`): **0.0090** (down from 0.034; remaining weight is near-twin companions inside 0.20″ with mean $T_{\text{eff}} \approx 5455\text{ K}$)
- Eclipsing binary scenarios (`PEB + EB + SEB + EBx2P`): **0.00036** (`PEB` evidence multiplied by $3.4 \times 10^{-49}$ by the Gaia DR4 RV limit!)

## Gaia DR4 validation update (2026-12-07)

### 1. Epoch radial velocities (`scripts/24_gaia_dr4_analysis.py`, `out/08_gaia_dr4_rv.png`)

Gaia DR4 publishes 60 single-visit RVS radial velocities (`RvsEpochParametersSingle`) spanning 5.21 years (BJD 2456909–2458812, 2014–2019), all valid, with `RvsEpochParametersDouble` returning 0 rows (`fraction_double_lined = 0`).

- **Constant model:** $\gamma = -0.730 \pm 0.548\text{ km/s}$, $\chi^2 = 63.93$ for 59 dof ($p = 0.3076$, `rv_uwe = 1.041`).
- **Phased circular orbit at $P = 3.481584\text{ d}$:** $K = -0.553 \pm 0.947\text{ km/s}$ ($\Delta\chi^2 = 0.34$). Free-phase fit gives $A_{\cos} = -0.084 \pm 0.743\text{ km/s}$, $K_{\sin} = -0.560 \pm 0.949\text{ km/s}$.
- **Mass limits ($M_* = 1.104\,M_\odot$, $i = 84.3^\circ$, $K(1\,M_{\text{Jup}}) = 124.8\text{ m/s}$):**
  - Bayesian flat prior $K \ge 0$: **95% $< 1.53\text{ km/s}$ ($12.3\,M_{\text{Jup}}$)**; **99.7% (3σ) $< 2.45\text{ km/s}$ ($19.8\,M_{\text{Jup}}$)**.
  - Conservative $3\sigma_K$ without crediting $K < 0$: **$< 2.84\text{ km/s}$ ($23.0\,M_{\text{Jup}}$)**.
- **Long-term RV trend & periodogram:** Linear slope $\dot{\gamma} = +0.135 \pm 0.330\text{ km/s/yr}$ ($+0.41\sigma$). A periodogram from $0.5\text{–}4000\text{ d}$ finds max $\Delta\chi^2 = 13.1$ (noise across thousands of trials), ruling out any close spectroscopic binary companion.
- **RVS mean spectrum (`gaiadr4.rvs_mean_spectrum`):** 170 combined CCD spectra (`SNR = 33`, `is_contaminated = 0`, `has_spikes = 0`) show clean, symmetric Ca II infrared triplet absorption cores at 850.05, 854.45, and 866.45 nm (depths 43%, 57%, 53%), confirming an inactive solar-type G0V host with no double lines.

### 2. Resolved 0.403″ companion B, RUWE resolution, and astrometric limits (`out/09_gaia_dr4_companion_astro.png`)

In Gaia DR4, `ruwe` increased from 1.27 (DR3) to 1.38 (`astrometric_chi2_al = 1675.0` for 774 obs), accompanied by `ipd_gof_harmonic_amplitude = 0.460` at `PA = 7.9°`, `astro_scanangle_sig35 = 13.2` (94th percentile of a 250-star local $G \approx 12.8$ control sample), and `phot_g_corr_ipd = -0.599`. Three independent DR4 products identify the exact cause:

- **2D `ResidualImage` (`102 × 102`, 30 mas/px):** Directly resolves a compact companion (**TIC 219329329 B**) at $\Delta\alpha^* = -69.6\text{ mas}$, $\Delta\delta = -396.7\text{ mas}$ (**$\rho = 402.7\text{ mas} = 0.403''$, $\text{PA} = 189.96^\circ$**) with peak **SNR = 230.5** and 500 flagged `segregation_mask` pixels. At $d = 561.3\text{ pc}$, the projected separation is **226 AU**; chance-alignment probability from the local $G \le 20.5$ star density is $\approx 2 \times 10^{-4}$, so B is almost certainly physically bound.
- **Epoch astrometry (`EpochAstrometryGoldenSample`, 89 transits / 774 CCD obs):** Fitting a 3-parameter physical 1D Gaussian LSF binary model ($\Delta w(\psi) = q\,d\exp(-d^2/4\sigma_{\text{LSF}}^2)$ with $d = \rho\cos(\psi - \text{PA})$ and $\rho = 402.7\text{ mas}$ fixed) drops $\chi^2$ from `1674.7` to `944.0` (**$\Delta\chi^2 = 730.7$ for 3 parameters!**), recovering $\text{PA} = 190.90^\circ$ (matching `ResidualImage` to $0.9^\circ$), $\text{FWHM}_{\text{LSF}} = 128.2\text{ mas}$, and flux ratio **$q = 0.00495$ ($\Delta G = 5.76\text{ mag}$, $M_{G,B} \approx +9.7 \implies$ M2.5V–M3V, $\sim 0.36\,M_\odot$)**. Removing nonparametric odd scan-angle harmonics ($k = 3\text{–}13$) drops transit-level RMS from $96.7\,\mu\text{as}$ to **$32.3\,\mu\text{as}$** (matching the $30.5\,\mu\text{as}$ median photon error).
- **No residual acceleration or inner orbit:** After removing Companion B's scan-angle curve, the apparent raw acceleration vanishes ($a_\alpha = -0.0095 \pm 0.0073$, $a_\delta = -0.0013 \pm 0.0082\text{ mas/yr}^2$, $p = 0.28$), and a residual orbit search ($15\text{–}4000\text{ d}$) finds no signal (95th-percentile photocenter amplitude $28.4\,\mu\text{as}$). Fisher-matrix $3\sigma$ dark-companion sensitivity from the 89 transits excludes companions $> 13.1\,M_{\text{Jup}}$ at 1 AU, $> 8.0\,M_{\text{Jup}}$ at 2 AU, $> 5.9\,M_{\text{Jup}}$ at 3 AU, and $> 10.8\,M_{\text{Jup}}$ at 5 AU.
- **Companion B cannot host the transit:** Even at $q_G = 0.0050$ ($\Delta G = 5.76\text{ mag}$), a 100% total eclipse of B could produce at most $5{,}000\text{ ppm}$ in Gaia G and $\sim 1{,}900\text{ ppm}$ in Gaia BP — ruled out at $13.8\sigma$ in G and $9.1\sigma$ in BP.
- **Contrast curve:** Outside Companion B's wedge, `ResidualImage` achieves an empirical $5\sigma$ contrast of $\Delta G = 7.5\text{–}9.1\text{ mag}$ from $0.15''\text{–}1.10''$. For TRICERATOPS (`out/gaia_dr4_contrast_curve.csv`), we conservatively downgrade this by $1.5\text{–}2.0\text{ mag}$ to $\Delta G = 5.5\text{ mag}$ at $0.20''\text{–}0.40''$, rising to $7.5\text{ mag}$ at $1.10''$ and $8.0\text{ mag}$ at $2.20''$.

### 3. Multi-band Gaia DR4 epoch photometry & 11-year ephemeris (`out/10_gaia_dr4_photometry.png`)

Out-of-transit Gaia G flux shows a textbook $-2{,}000\text{ ppm}$ step when the scan direction aligns within $60^\circ$ of Companion B ($\text{AL} > 200\text{ mas}$), independently confirming B's faint flux ratio. Removing that step and fitting the TESS transit template with Gaia limb-darkening coefficients yields independent detections in all three bands:

| Band | Effective λ (nm) | Measurements (in transit) | Measured depth (ppm) | Significance | Expected on primary A (ppm) | Ratio |
|---|---|---|---|---|---|---|
| ASAS-SN g | 475 | 2290 (60) | 7645 ± 2041 | 3.7σ | 9027 | 0.85 ± 0.23 |
| **Gaia BP** | **505** | **71 (7)** | **11626 ± 1064** | **10.9σ** | **9236** | **1.26 ± 0.12** |
| ASAS-SN V | 540 | 575 (16) | 9863 ± 4922 | 2.0σ | 9349 | 1.05 ± 0.53 |
| **Gaia G** | **622** | **96 (8)** | **9351 ± 314** | **29.8σ** | **9584** | **0.98 ± 0.03** |
| **Gaia RP** | **773** | **68 (6)** | **8938 ± 1074** | **8.3σ** | **9908** | **0.90 ± 0.11** |
| TESS (own) | 786 | 51810 (~35 tr) | 9750 ± 120 | >80σ | 9750 | 1.00 ± 0.01 |

- **Chromaticity excludes cool bound hosts:** A planet transiting a cooler bound companion ($T_{\text{eff}} \le 4800\text{ K}$) predicts a much shallower blue BP transit ($\le 6{,}500\text{ ppm}$), excluded at $>4.8\sigma$ by Gaia BP ($11{,}626 \pm 1{,}064\text{ ppm}$).
- **11-year ephemeris:** Gaia G core transits (mean epoch JD 2458043.04, 894 orbits / 8.52 years before TESS $T_0$) arrive at $-1.55 \pm 1.24\text{ min}$ from the TESS prediction, refining the period to **$P = 3.4815866 \pm 0.0000011\text{ d}$** (precision $\pm 0.09\text{ s}$) with no sign of orbital decay.

## Additional checks (2026-11-11, retained for completeness)

- **ASAS-SN Sky Patrol v2** (`scripts/22_asassn_fold.py`, `out/07_asassn.png`): 2865 good V+g measurements (2014–2025, 76 in transit) independently detect the transit at $8072 \pm 1928\text{ ppm}$ ($4.2\sigma$; g: $3.7\sigma$, V: $2.0\sigma$), with a 5.0σ phase-scan peak at the predicted phase.
- **Archival spectra** (re-checked 2026-12-07): Still no high-resolution ground-based spectra in ESO, GALAH DR4, APOGEE DR17, SDSS-V DR19, or RAVE DR6; Gaia DR4 RVS provides the first spectroscopic time series (60 visits + mean spectrum).

## Still open / caveats

- **No direct planetary mass measurement:** Gaia DR4 RVs rule out stars and brown dwarfs $> 19.8\,M_{\text{Jup}}$ ($3\sigma$; $> 12.3\,M_{\text{Jup}}$ at 95%), but cannot measure a $0.5\text{–}5\,M_{\text{Jup}}$ hot Jupiter ($K \sim 60\text{–}600\text{ m/s}$) or exclude a rare $13\text{–}20\,M_{\text{Jup}}$ brown dwarf at $3\sigma$.
- **Extended TRICERATOPS methodology:** Standard TRICERATOPS with the conservative Gaia DR4 contrast curve alone gives median FPP = 0.047; reaching FPP = 0.0068 (mean 0.0093) uses our added phase-curve, Gaia DR4 RV, and BP chromaticity likelihood terms (`scripts/25_triceratops_dr4.py`).
- **Inner $< 0.20''$ near-twin companion:** Although Gaia DR4 RV + astrometry + BP chromaticity squeeze `STP` down to $0.90\%$, an equal-mass twin at $\sim 10\text{–}110\text{ AU}$ has minimal astrometric photocenter offset and little colour contrast (though Gaia DR4 FLAME $L = 1.83\,L_\odot$ and GSP-Spec $\log g = 4.28$ disfavour an equal-luminosity twin).
- **Remaining TESS systematics:** QLP small-aperture depth anomaly, Sector 1 CCD gap, Sector 105 $\le 1.5\text{ min}$ barycentric timestamp offset, and VizieR all-catalogue timeout remain unchanged from November.

## Recommended follow-up

1. **High-resolution radial velocities (2–4 epochs near quadrature, e.g., HARPS / CORALIE / CHIRON / PFS / MINERVA-Australis):** At $G = 12.8$, $20\text{–}50\text{ m/s}$ precision will directly measure the planet's mass ($K \approx 125\text{ m/s}$ per $M_{\text{Jup}}$) and close the remaining $13\text{–}20\,M_{\text{Jup}}$ brown-dwarf window.
2. **Submit as a CTOI on ExoFOP** with the refined 11-year ephemeris and Gaia DR4 validation package (including the newly resolved 0.403″ companion B).
3. **Optional AO / speckle confirmation of Companion B** at $\rho = 0.403''$, $\text{PA} = 190.0^\circ$, $\Delta G \approx 5.8\text{ mag}$ to measure its $K$-band contrast and confirm common proper motion.

Upcoming mid-transit times (from refined 11-yr ephemeris $T_0 = \text{BJD}_{\text{TDB}}\,2461156.74624 \pm 0.00039$, $P = 3.4815866 \pm 0.0000011\text{ d}$, uncertainty $\pm 0.6\text{ min}$):
- 2026-12-08 13:09 UTC (`BJD 2461383.0494`)
- 2026-12-12 00:43 UTC (`BJD 2461386.5310`)
- 2026-12-15 12:16 UTC (`BJD 2461390.0125`)
- 2026-12-18 23:50 UTC (`BJD 2461393.4941`)
- 2026-12-22 11:23 UTC (`BJD 2461396.9757`)

## Files

- `out/01_raw_lightcurves.png` — pipeline light curves per sector
- `out/02_bls.png` — period search and folded transit
- `out/03_vetting_lc.png` — odd/even, secondary, per-transit depth and timing (pipeline light curves)
- `out/04_centroid.png` — out-of-transit and difference images per sector
- `out/05_extra_signals.png` — residual period search and stellar variability
- `out/06_independent_photometry.png` — own photometry: folded transit, odd/even, timing, full orbit
- `out/07_asassn.png` — ASAS-SN g and V folded on the TESS ephemeris, and the phase scan
- `out/08_gaia_dr4_rv.png` — **Gaia DR4 60 epoch RVs folded on TESS ephemeris, 5.2-yr time series, and periodogram**
- `out/09_gaia_dr4_companion_astro.png` — **Gaia DR4 ResidualImage (0.403″ companion B), contrast curve, 1D-LSF astrometric fit, and post-binary residuals**
- `out/10_gaia_dr4_photometry.png` — **Gaia DR4 BP/G/RP folded transits, G-band scan-angle flux step, and 6-band chromaticity**
- `out/gaia_dr4_results.json`, `out/gaia_dr4_contrast_curve.csv`, `data/gaiadr4/` — Gaia DR4 summary, contrast curve, and downloaded DR4 epoch products
- `out/logs/24_gaia_dr4_analysis.txt`, `out/logs/25_triceratops_dr4_cc.txt`, `out/logs/25_triceratops_dr4_full.txt` — Gaia DR4 analysis and re-validation logs
- `out/triceratops_runs_own1e7_dr4_*.txt`, `out/triceratops_scenarios_own1e7_dr4_*.csv` — updated TRICERATOPS run probabilities
- `scripts/` — analysis code (`01`–`25`), numbered in the order run
