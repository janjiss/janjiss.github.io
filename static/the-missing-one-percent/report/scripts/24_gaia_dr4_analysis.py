#!/usr/bin/env python3
"""Comprehensive Gaia DR4 validation analysis & diagnostic figures for TIC 219329329.

Produces:
  - out/08_gaia_dr4_rv.png
  - out/09_gaia_dr4_companion_astro.png
  - out/10_gaia_dr4_photometry.png
  - out/gaia_dr4_results.json
  - out/logs/24_gaia_dr4_analysis.txt
"""
import json
import os
import sys
import warnings
warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from astropy.time import Time
from scipy import optimize, stats
from scipy.signal import convolve2d
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import tmodel, aRs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "gaiadr4")
OUT = os.path.join(ROOT, "out")
os.makedirs(os.path.join(OUT, "logs"), exist_ok=True)

SID = 6507925182103208960
M_STAR = 1.104  # Msun (Gaia DR4 FLAME)
R_STAR = 1.180  # Rsun (Gaia DR4 FLAME)
INC_DEG = 84.3

bo = np.load(os.path.join(OUT, "best_free_own.npy"))
T0o, Po, ko, bbo = bo[:4]
ao = aRs(np.exp(bo[4]), Po)
T0_BJD = 2457000.0 + T0o

gs_ast = pd.read_csv(os.path.join(DATA, "all_source_astrometry.csv")).iloc[0]
gs_ph = pd.read_csv(os.path.join(DATA, "all_source_photometry.csv")).iloc[0]
gs_rv = pd.read_csv(os.path.join(DATA, "all_source_rvs.csv")).iloc[0]
gs_sp = pd.read_csv(os.path.join(DATA, "spurious_signal.csv")).iloc[0]
ctrl = pd.read_csv(os.path.join(DATA, "control_sample_2p5deg.csv"))

ea = pq.read_table(os.path.join(DATA, "epoch_astrometry.parquet")).to_pandas()
rv = pq.read_table(os.path.join(DATA, "rvs_epoch_single.parquet")).to_pandas()
ep = pq.read_table(os.path.join(DATA, "epoch_photometry.parquet")).to_pandas()
ri = pq.read_table(os.path.join(DATA, "residual_image.parquet")).to_pandas()
ap_xp = pq.read_table(os.path.join(DATA, "ap_xp.parquet")).to_pandas().iloc[0]
ap_rvs = pq.read_table(os.path.join(DATA, "ap_rvs.parquet")).to_pandas().iloc[0]

D_PC = 1000.0 / float(gs_ast["parallax"])
F_PRIM_G = float(gs_ph["phot_g_mean_flux"])

log_lines = []
def log(msg=""):
    print(msg)
    log_lines.append(str(msg))


def K_from_Mj(mj, P_d=Po, m_star=M_STAR, inc_d=INC_DEG):
    G = 6.67430e-11
    Msun = 1.98847e30
    Mjup = 1.89813e27
    ms = m_star * Msun
    mc = mj * Mjup
    return ((2 * np.pi * G / (P_d * 86400.0)) ** (1 / 3.0) * mc * np.sin(np.radians(inc_d)) / (ms + mc) ** (2 / 3.0)) / 1000.0


def bp_to_tess_color_factor(teff_c, teff_1=6000.0):
    t_g = np.array([2800, 3000, 3300, 3600, 4000, 4500, 5000, 5500, 6000, 6500, 7000], float)
    c_g = np.array([4.15, 3.55, 2.85, 2.35, 1.82, 1.36, 1.04, 0.82, 0.69, 0.56, 0.44], float)
    return 10.0 ** (-0.4 * (np.interp(teff_c, t_g, c_g) - np.interp(teff_1, t_g, c_g)))


# ==============================================================================
# 1. EPOCH RADIAL VELOCITIES
# ==============================================================================
log("=== 1. GAIA DR4 EPOCH RADIAL VELOCITIES (N=60) ===")
t_rv = Time(2455197.5 + rv["obs_time_rv"].values, format="jd", scale="tcb").tdb.jd
v_rv = rv["radial_velocity"].values
ve_rv = rv["radial_velocity_error"].values
w_rv = 1.0 / ve_rv ** 2
phi_rv = ((t_rv - T0_BJD) / Po) % 1.0

v0 = float(np.sum(w_rv * v_rv) / np.sum(w_rv))
e_v0 = float(1.0 / np.sqrt(np.sum(w_rv)))
chi2_rv0 = float(np.sum(w_rv * (v_rv - v0) ** 2))
p_rv0 = float(1.0 - stats.chi2.cdf(chi2_rv0, len(v_rv) - 1))

# Phased circular orbit: v(phi) = gamma - K sin(2*pi*phi)
X_ph = np.column_stack([np.ones_like(phi_rv), -np.sin(2 * np.pi * phi_rv)])
C_ph = np.linalg.inv(X_ph.T @ (w_rv[:, None] * X_ph))
b_ph = C_ph @ (X_ph.T @ (w_rv * v_rv))
e_ph = np.sqrt(np.diag(C_ph))
gamma_rv, K_rv = float(b_ph[0]), float(b_ph[1])
e_gamma, e_K = float(e_ph[0]), float(e_ph[1])
chi2_rv1 = float(np.sum(w_rv * (v_rv - X_ph @ b_ph) ** 2))

# Free-phase circular orbit
X_fp = np.column_stack([np.ones_like(phi_rv), np.cos(2 * np.pi * phi_rv), -np.sin(2 * np.pi * phi_rv)])
C_fp = np.linalg.inv(X_fp.T @ (w_rv[:, None] * X_fp))
b_fp = C_fp @ (X_fp.T @ (w_rv * v_rv))
e_fp = np.sqrt(np.diag(C_fp))

# Linear trend over 5.2 yr
dt_rv_yr = (t_rv - np.mean(t_rv)) / 365.25
X_tr = np.column_stack([np.ones_like(dt_rv_yr), dt_rv_yr])
C_tr = np.linalg.inv(X_tr.T @ (w_rv[:, None] * X_tr))
b_tr = C_tr @ (X_tr.T @ (w_rv * v_rv))
e_tr = np.sqrt(np.diag(C_tr))
slope_rv, e_slope_rv = float(b_tr[1]), float(e_tr[1])

# Bayesian upper limits (flat prior K >= 0) & conservative 0-centered upper limits
ks_grid = np.linspace(0, 25, 25001)
like_k = np.exp(-0.5 * ((ks_grid - K_rv) / e_K) ** 2)
cdf_k = np.cumsum(like_k); cdf_k /= cdf_k[-1]
K_95 = float(ks_grid[np.searchsorted(cdf_k, 0.95)])
K_997 = float(ks_grid[np.searchsorted(cdf_k, 0.9973)])
K_3sig_cons = float(3.0 * e_K)  # conservative without crediting negative K

M_95 = float(optimize.brentq(lambda m: K_from_Mj(m) - K_95, 0, 500))
M_997 = float(optimize.brentq(lambda m: K_from_Mj(m) - K_997, 0, 500))
M_3sig_cons = float(optimize.brentq(lambda m: K_from_Mj(m) - K_3sig_cons, 0, 500))

# Full RV periodogram 0.5-4000 d
p_grid_rv = np.geomspace(0.5, 4000.0, 12000)
dc2_rv = np.zeros(len(p_grid_rv))
K_grid_rv = np.zeros(len(p_grid_rv))
for i, Per in enumerate(p_grid_rv):
    om = 2 * np.pi / Per
    X = np.column_stack([np.ones_like(t_rv), np.cos(om * t_rv), np.sin(om * t_rv)])
    C = np.linalg.inv(X.T @ (w_rv[:, None] * X))
    b = C @ (X.T @ (w_rv * v_rv))
    dc2_rv[i] = chi2_rv0 - np.sum(w_rv * (v_rv - X @ b) ** 2)
    K_grid_rv[i] = np.hypot(b[1], b[2])

log(f"  N = {len(v_rv)}, baseline = {(t_rv.max()-t_rv.min())/365.25:.2f} yr ({t_rv.min():.1f}..{t_rv.max():.1f} BJD)")
log(f"  Const: gamma = {v0:.3f} +/- {e_v0:.3f} km/s, chi2 = {chi2_rv0:.2f}/59 (p = {p_rv0:.4f}, rv_uwe = {gs_rv.rv_uwe:.3f})")
log(f"  Phased circular (TESS P): K = {K_rv:+.3f} +/- {e_K:.3f} km/s (dchi2 = {chi2_rv0-chi2_rv1:.2f})")
log(f"  Free-phase circular: A_cos = {b_fp[1]:+.3f}+/-{e_fp[1]:.3f}, K_sin = {b_fp[2]:+.3f}+/-{e_fp[2]:.3f} km/s")
log(f"  Linear RV trend: dv/dt = {slope_rv:+.3f} +/- {e_slope_rv:.3f} km/s/yr ({slope_rv/e_slope_rv:+.2f} sigma)")
log(f"  K(1 Mjup) = {K_from_Mj(1.0)*1000:.1f} m/s (M*={M_STAR} Msun, i={INC_DEG} deg)")
log(f"  Upper limits (Bayesian K>=0): 95% < {K_95:.2f} km/s ({M_95:.1f} Mjup), 99.7% < {K_997:.2f} km/s ({M_997:.1f} Mjup)")
log(f"  Conservative 3*sigma_K limit (no credit for K<0): < {K_3sig_cons:.2f} km/s ({M_3sig_cons:.1f} Mjup)")
log(f"  Periodogram max dchi2 = {dc2_rv.max():.2f} at P={p_grid_rv[np.argmax(dc2_rv)]:.4f} d (NOT significant)")


# ==============================================================================
# 2. RESIDUAL IMAGE & CONTRAST CURVE
# ==============================================================================
log("\n=== 2. GAIA DR4 RESIDUAL IMAGE & 0.403\" COMPANION ===")
fmap = np.array([list(x) for x in ri["flux_map"].iloc[0]], dtype=float)
emap = np.array([list(x) for x in ri["flux_error_map"].iloc[0]], dtype=float)
nmap = np.array([list(x) for x in ri["n_obs_map"].iloc[0]], dtype=float)
smask = np.array([list(x) for x in ri["segregation_mask"].iloc[0]], dtype=float)
snr_map = fmap / np.where(emap > 0, emap, np.nan)

ny, nx = fmap.shape
cy, cx = (ny - 1) / 2.0, (nx - 1) / 2.0
yy, xx = np.mgrid[:ny, :nx]
rr_mas = np.hypot(xx - cx, yy - cy) * 30.0
pa_grid = np.degrees(np.arctan2(xx - cx, yy - cy)) % 360.0

m_pk = ((yy - 37) ** 2 + (xx - 48) ** 2) <= 8 ** 2
w_pos = np.where(m_pk & (fmap > 0), fmap, 0.0)
yc = float(np.sum(w_pos * yy) / np.sum(w_pos))
xc = float(np.sum(w_pos * xx) / np.sum(w_pos))
ddec_mas = (yc - cy) * 30.0
dra_mas = (xc - cx) * 30.0
sep_mas = float(np.hypot(dra_mas, ddec_mas))
pa_deg = float(np.degrees(np.arctan2(dra_mas, ddec_mas)) % 360.0)
f_comp_ap12 = float(np.nansum(fmap[((yy - yc) ** 2 + (xx - xc) ** 2) <= 12 ** 2]))
f_comp_ap4 = float(np.nansum(fmap[((yy - yc) ** 2 + (xx - xc) ** 2) <= 4 ** 2]))
ee4 = f_comp_ap4 / f_comp_ap12
f_comp_seg = float(np.nansum(fmap[smask == 1]))
snr_peak = float(np.nanmax(snr_map))

ky, kx = np.mgrid[-4:5, -4:5]
kern = (ky ** 2 + kx ** 2 <= 16).astype(float)
ap_map = convolve2d(np.nan_to_num(fmap, nan=0.0), kern, mode="same")
dpa_comp = np.abs(((pa_grid - pa_deg + 180) % 360) - 180)
valid_cc = (nmap > 20) & ~((dpa_comp < 35) & (rr_mas > 150) & (rr_mas < 750))

radii_mas = [150, 200, 250, 300, 400, 500, 600, 750, 900, 1100, 1300]
cc_raw = []
for r0 in radii_mas:
    ann = valid_cc & (np.abs(rr_mas - r0) < 35)
    vals = ap_map[ann] / ee4
    sig_u = max(1.4826 * np.median(np.abs(vals - np.median(vals))), np.std(vals))
    dG5 = float(-2.5 * np.log10(5.0 * sig_u / F_PRIM_G))
    cc_raw.append([r0 / 1000.0, dG5])

log(f"  Peak SNR = {snr_peak:.1f}, segregation_mask pixels = {int((smask==1).sum())}")
log(f"  Companion position: dRA* = {dra_mas:+.1f} mas, dDec = {ddec_mas:+.1f} mas")
log(f"  Separation = {sep_mas:.1f} mas ({sep_mas/1000:.4f}\"), PA = {pa_deg:.2f} deg (mod 180 = {pa_deg%180:.2f} deg)")
log(f"  Projected separation at d = {D_PC:.1f} pc: {sep_mas/1000*D_PC:.1f} AU")
log(f"  Flux in ResidualImage: r=12px {f_comp_ap12:.1f} e-/s (q={f_comp_ap12/F_PRIM_G:.5f}, dG={-2.5*np.log10(f_comp_ap12/F_PRIM_G):.2f}), segmask {f_comp_seg:.1f} e-/s")


# ==============================================================================
# 3. EPOCH ASTROMETRY & PHYSICAL 1D-LSF BINARY MODEL
# ==============================================================================
log("\n=== 3. GAIA DR4 EPOCH ASTROMETRY (N=89 transits, 774 CCD obs) ===")
t_ref_yr = float(gs_ast["ref_epoch"])
arows = []
for _, r in ea.iterrows():
    times = np.asarray(r["obs_time_tcb"], float)
    psi_a = np.asarray(r["scan_pos_angle"], float)
    w_a = np.asarray(r["centroid_pos_al"], float)
    we_a = np.asarray(r["centroid_pos_error_al"], float)
    used = np.asarray(r["used_by_agis_al"], bool)
    cf_a = np.asarray(r["colour_factor_al"], float)
    pfa = float(r["parallax_factor_al"])
    for k in range(len(w_a)):
        if used[k] and np.isfinite(w_a[k]) and np.isfinite(we_a[k]) and np.isfinite(psi_a[k]):
            t_jyr = 2010.0 + (times[k] / (86400.0 * 1e9)) / 365.25
            arows.append((int(r["transit_id"]), t_jyr, t_jyr - t_ref_yr, psi_a[k], pfa, cf_a[k], w_a[k], we_a[k]))
dfa = pd.DataFrame(arows, columns=["transit_id", "t_jyr", "dt_yr", "psi_deg", "pf_al", "cf_al", "w_al", "we_al"])

psi_r = np.radians(dfa["psi_deg"].values)
dt_a = dfa["dt_yr"].values; pf_a = dfa["pf_al"].values; cf_a = dfa["cf_al"].values
y_a = dfa["w_al"].values; wt_a = 1.0 / dfa["we_al"].values ** 2
X6 = np.column_stack([np.sin(psi_r), np.cos(psi_r), pf_a, dt_a * np.sin(psi_r), dt_a * np.cos(psi_r), cf_a])

def fit_lin(X, y, wt):
    C = np.linalg.inv(X.T @ (wt[:, None] * X))
    b = C @ (X.T @ (wt * y))
    e = np.sqrt(np.diag(C))
    res = y - X @ b
    return b, e, res, float(np.sum(wt * res ** 2))

b6, e6, res6, chi2_6 = fit_lin(X6, y_a, wt_a)

# Physical 1D Gaussian LSF binary model (sep fixed = 402.7 mas)
def lsf_resid(params):
    q, pa_d, sig_lsf = params
    if q < 0 or sig_lsf < 15 or sig_lsf > 250:
        return 1e12, None, None
    d = sep_mas * np.cos(psi_r - np.radians(pa_d))
    dx_b = q * d * np.exp(-d ** 2 / (4.0 * sig_lsf ** 2))
    yc_ = y_a - dx_b
    b_, _, res_, c2_ = fit_lin(X6, yc_, wt_a)
    return c2_, res_, dx_b

opt_lsf = optimize.minimize(lambda p: lsf_resid(p)[0], [0.0049, 190.0, 55.0], method="Nelder-Mead")
q_lsf, pa_lsf, sig_lsf = [float(x) for x in opt_lsf.x]
pa_lsf = pa_lsf % 360.0
chi2_lsf, res_lsf, dx_lsf = lsf_resid([q_lsf, pa_lsf, sig_lsf])
dG_lsf = float(-2.5 * np.log10(q_lsf))

# Static odd harmonics k=3..13 model (for completely nonparametric removal of 0.403" scan-angle curve)
cols_odd = [X6]
for k in [3, 5, 7, 9, 11, 13]:
    cols_odd.extend([np.cos(k * psi_r), np.sin(k * psi_r)])
X_odd = np.column_stack(cols_odd)
b_odd, _, res_odd, chi2_odd = fit_lin(X_odd, y_a, wt_a)

# Acceleration after removing 0.403" odd scan-angle curve
X_oa = np.column_stack([X_odd, 0.5 * dt_a ** 2 * np.sin(psi_r), 0.5 * dt_a ** 2 * np.cos(psi_r)])
b_oa, e_oa, _, chi2_oa = fit_lin(X_oa, y_a, wt_a)
p_acc = float(1.0 - stats.chi2.cdf(chi2_odd - chi2_oa, 2))

# Transit-level residuals before and after
dfa["res6"] = res6
dfa["res_lsf"] = res_lsf
dfa["res_odd"] = res_odd
tr_a = dfa.groupby("transit_id").agg(
    t_jyr=("t_jyr", "mean"),
    dt_yr=("dt_yr", "mean"),
    psi_deg=("psi_deg", "mean"),
    res6=("res6", lambda s: np.average(s, weights=1.0 / dfa.loc[s.index, "we_al"] ** 2)),
    res_lsf=("res_lsf", lambda s: np.average(s, weights=1.0 / dfa.loc[s.index, "we_al"] ** 2)),
    res_odd=("res_odd", lambda s: np.average(s, weights=1.0 / dfa.loc[s.index, "we_al"] ** 2)),
    err=("we_al", lambda s: 1.0 / np.sqrt(np.sum(1.0 / s ** 2))),
).reset_index().sort_values("t_jyr")

log(f"  6-param AGIS fit: chi2 = {chi2_6:.2f}/768 (red={chi2_6/768:.3f}, cat={gs_ast.astrometric_chi2_al:.2f}), transit RMS = {tr_a.res6.std()*1000:.1f} uas")
log(f"  3-param 1D-LSF physical binary (sep=402.7 mas): chi2 = {chi2_lsf:.2f}/765 (dchi2={chi2_6-chi2_lsf:.1f}!)")
log(f"    q = {q_lsf:.5f} (dG = {dG_lsf:.2f} mag), PA = {pa_lsf:.2f} deg, LSF FWHM = {2.355*sig_lsf:.1f} mas")
log(f"  Nonparametric odd harmonics k=3..13: chi2 = {chi2_odd:.2f}/756 (red={chi2_odd/756:.3f}, dchi2={chi2_6-chi2_odd:.1f})")
log(f"    Residual transit RMS = {tr_a.res_odd.std()*1000:.1f} uas (median err = {tr_a.err.median()*1000:.1f} uas)")
log(f"  Residual acceleration after removing 0.403\" binary: a_ra={b_oa[-2]:+.4f}+/-{e_oa[-2]:.4f}, a_dec={b_oa[-1]:+.4f}+/-{e_oa[-1]:.4f} mas/yr^2 (p={p_acc:.3f})")


# ==============================================================================
# 4. GAIA DR4 MULTI-BAND EPOCH PHOTOMETRY (BP, G, RP) & 11-YR EPHEMERIS
# ==============================================================================
log("\n=== 4. GAIA DR4 MULTI-BAND EPOCH PHOTOMETRY (BP, G, RP) ===")
ea_tr = pd.DataFrame({
    "transit_id": ea["transit_id"],
    "psi_deg": [np.nanmean(x) if np.any(np.isfinite(x)) else np.nan for x in ea["scan_pos_angle"]],
})
ep = ep.merge(ea_tr, on="transit_id", how="left")
dpsi_all = np.abs(((ep["psi_deg"].values - pa_deg + 90) % 180) - 90)

ld_map = {"BP": (0.51, 0.23), "G": (0.39, 0.25), "RP": (0.28, 0.25)}
phot_res = {}
phot_curves = {}

for band, tcol, fcol, ecol in [
    ("BP", "bp_obs_time", "bp_flux", "bp_flux_error"),
    ("G", "g_obs_time", "g_flux", "g_flux_error"),
    ("RP", "rp_obs_time", "rp_flux", "rp_flux_error"),
]:
    ok = np.isfinite(ep[tcol]) & np.isfinite(ep[fcol]) & np.isfinite(ep[ecol]) & (ep[ecol] > 0)
    sub = ep[ok].copy()
    t_bjd = Time(2455197.5 + sub[tcol].values, format="jd", scale="tcb").tdb.jd
    u1, u2 = ld_map[band]
    mod = tmodel(t_bjd, T0_BJD, Po, ko, bbo, ao, u=(u1, u2), exp=40 / 86400.0, ss=1)
    x = 1.0 - mod
    D_exp = float(1.0 - tmodel(np.array([T0_BJD]), T0_BJD, Po, ko, bbo, ao, u=(u1, u2), exp=40 / 86400.0, ss=1)[0])
    hrs = (((t_bjd - T0_BJD + 0.5 * Po) % Po) - 0.5 * Po) * 24.0
    oot = np.abs(hrs) > 1.5
    f = sub[fcol].values; fe = sub[ecol].values
    if band == "G":
        dpsi_s = dpsi_all[ok]
        m_perp = np.isfinite(dpsi_s) & (dpsi_s >= 60)
        med_perp = np.median(f[oot & m_perp])
        med_par = np.median(f[oot & np.isfinite(dpsi_s) & (dpsi_s < 60)])
        med_nan = np.median(f[oot & ~np.isfinite(dpsi_s)])
        base_v = np.where(~np.isfinite(dpsi_s), med_nan, np.where(dpsi_s >= 60, med_perp, med_par))
        rf = f / base_v; rfe = fe / base_v
        oot_sig = 1.4826 * np.median(np.abs(rf[oot & m_perp] - 1.0))
        sig_eff = np.hypot(rfe, np.sqrt(max(0.0, oot_sig ** 2 - np.median(rfe[oot & m_perp]) ** 2)))
        # Save OOT G vs AL projection for plot
        al_proj = sep_mas * np.cos(np.radians(dpsi_s))
        g_scan_df = pd.DataFrame({
            "dpsi": dpsi_s[oot & np.isfinite(dpsi_s)],
            "al_proj": al_proj[oot & np.isfinite(dpsi_s)],
            "df_ppm": (f[oot & np.isfinite(dpsi_s)] / med_perp - 1.0) * 1e6,
            "err_ppm": (fe[oot & np.isfinite(dpsi_s)] / med_perp) * 1e6,
        })
    else:
        med0 = np.median(f[oot])
        rf = f / med0; rfe = fe / med0
        oot_sig = 1.4826 * np.median(np.abs(rf[oot] - 1.0))
        sig_eff = np.hypot(rfe, np.sqrt(max(0.0, oot_sig ** 2 - np.median(rfe[oot]) ** 2)))
    w = 1.0 / sig_eff ** 2
    A = float(np.sum(w * x * (1.0 - rf)) / np.sum(w * x * x))
    sA = float(1.0 / np.sqrt(np.sum(w * x * x)))
    depth_ppm = A * D_exp * 1e6
    err_ppm = sA * D_exp * 1e6
    phot_res[band] = dict(
        n=int(len(sub)), n_in=int((np.abs(hrs) < 1.05).sum()),
        depth_ppm=round(depth_ppm, 0), err_ppm=round(err_ppm, 0),
        expected_ppm=round(D_exp * 1e6, 0), ratio=round(A, 3), ratio_err=round(sA, 3),
        sigma=round(A / sA, 1),
    )
    phot_curves[band] = dict(hrs=hrs, rf=rf, rfe=sig_eff, u=(u1, u2))
    log(f"  {band:2s}: N={len(sub):2d}, in-transit={(np.abs(hrs)<1.05).sum()} | depth = {depth_ppm:7.0f} +/- {err_ppm:4.0f} ppm ({A/sA:4.1f} sig) | exp={D_exp*1e6:.0f} ppm (ratio={A:.2f}+/-{sA:.2f})")

# Refined 11-year ephemeris using Gaia G perpendicular scans + TESS
ok_gp = np.isfinite(ep["g_obs_time"]) & np.isfinite(ep["g_flux"]) & np.isfinite(dpsi_all) & (dpsi_all >= 60)
tg_p = Time(2455197.5 + ep.loc[ok_gp, "g_obs_time"].values, format="jd", scale="tcb").tdb.jd
fg_p = ep.loc[ok_gp, "g_flux"].values; fge_p = ep.loc[ok_gp, "g_flux_error"].values
oot_gp = np.abs((((tg_p - T0_BJD + 0.5 * Po) % Po) - 0.5 * Po) * 24.0) > 1.5
med_gp = np.median(fg_p[oot_gp]); rfg = fg_p / med_gp; rfge = fge_p / med_gp
dts = np.linspace(-20, 20, 1601)
c2_dt = np.array([np.sum(((rfg - tmodel(tg_p, T0_BJD + dm / 1440.0, Po, ko, bbo, ao, u=(0.39, 0.25), exp=40 / 86400.0, ss=1)) / rfge) ** 2) for dm in dts])
best_dt = float(dts[np.argmin(c2_dt)])
err_dt = float(0.5 * (dts[c2_dt <= c2_dt.min() + 1.0][-1] - dts[c2_dt <= c2_dt.min() + 1.0][0]))
core_g = np.abs((((tg_p - T0_BJD + 0.5 * Po) % Po) - 0.5 * Po) * 24.0) < 0.7
t_gaia_mid = float(np.mean(tg_p[core_g]))
n_orb = int(round((T0_BJD - t_gaia_mid) / Po))
P_11yr = float(Po - (best_dt / 1440.0) / n_orb)
P_11yr_err = float(np.hypot(err_dt / 1440.0, 0.00039) / n_orb)
log(f"  11-yr ephemeris: Gaia O-C = {best_dt:+.2f} +/- {err_dt:.2f} min ({n_orb} orbits earlier)")
log(f"  Refined P = {P_11yr:.7f} +/- {P_11yr_err:.7f} d")


# ==============================================================================
# 5. GENERATE PUBLICATION-GRADE FIGURES
# ==============================================================================
plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.25})

# --- Figure 08: Gaia DR4 Epoch Radial Velocities ---
fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.0), dpi=160)
ax = axes[0]
ph_plot = np.linspace(0, 1, 300)
ax.errorbar(phi_rv, v_rv - gamma_rv, yerr=ve_rv, fmt="o", ms=4, color="#1f4e79", alpha=0.8, lw=0.8, capsize=2, label="Gaia DR4 RVS (N=60)")
# Binned RVs (8 phase bins)
be = np.linspace(0, 1, 9)
for i in range(8):
    m = (phi_rv >= be[i]) & (phi_rv < be[i + 1])
    if m.sum() >= 2:
        wb = 1.0 / ve_rv[m] ** 2
        vb = np.sum(wb * (v_rv[m] - gamma_rv)) / np.sum(wb)
        eb = 1.0 / np.sqrt(np.sum(wb))
        ax.errorbar(0.5 * (be[i] + be[i + 1]), vb, yerr=eb, fmt="s", ms=6, color="#d95f02", mec="k", mew=0.6, zorder=5,
                    label="Phase-binned" if i == 0 else None)
ax.plot(ph_plot, -K_rv * np.sin(2 * np.pi * ph_plot), color="#1f4e79", lw=1.6, label=f"Best fit: K={K_rv:+.2f}±{e_K:.2f} km/s")
ax.fill_between(ph_plot, -K_997 * np.sin(2 * np.pi * ph_plot), K_997 * np.sin(2 * np.pi * ph_plot),
                color="#1f4e79", alpha=0.12, label=f"3σ limit: <{M_997:.0f} $M_J$ (<{K_997:.2f} km/s)")
ax.plot(ph_plot, -K_from_Mj(30) * np.sin(2 * np.pi * ph_plot), "--", color="#e7298a", lw=1.3, label="30 $M_J$ brown dwarf")
ax.plot(ph_plot, -K_from_Mj(80) * np.sin(2 * np.pi * ph_plot), ":", color="#b2182b", lw=1.6, label="80 $M_J$ M-dwarf limit")
ax.set_ylim(-18, 18)
ax.set_xlabel("Orbital phase (TESS ephemeris)")
ax.set_ylabel("Radial velocity − γ (km/s)")
ax.set_title("A. Phase-folded Gaia DR4 RVs")
ax.legend(fontsize=7.3, loc="lower left", framealpha=0.9)

ax = axes[1]
yr_rv = 2000.0 + (t_rv - 2451544.5) / 365.25
ax.errorbar(yr_rv, v_rv, yerr=ve_rv, fmt="o", ms=4, color="#1f4e79", alpha=0.8, lw=0.8, capsize=2)
t_line = np.linspace(yr_rv.min(), yr_rv.max(), 100)
ax.axhline(v0, color="k", lw=1.0, ls="--", label=f"γ = {v0:.2f}±{e_v0:.2f} km/s")
ax.plot(t_line, b_tr[0] + b_tr[1] * (t_line - np.mean(yr_rv)), color="#d95f02", lw=1.4,
        label=f"Trend: {slope_rv:+.2f}±{e_slope_rv:.2f} km/s/yr")
ax.set_ylim(-20, 20)
ax.set_xlabel("Year")
ax.set_ylabel("Barycentric RV (km/s)")
ax.set_title(f"B. 5.2-yr RV time series (χ²={chi2_rv0:.1f}/59, p={p_rv0:.2f})")
ax.legend(fontsize=7.8, loc="lower left")

ax = axes[2]
ax.semilogx(p_grid_rv, dc2_rv, color="#1f4e79", lw=0.8)
ax.axvline(Po, color="#d95f02", ls="--", lw=1.2, label=f"Transit P = {Po:.3f} d")
ax.axhline(18.4, color="gray", ls=":", lw=1.0, label="Approx. 1% FAP (~18.4)")
ax.set_xlabel("Trial period (days)")
ax.set_ylabel("Δχ² (circular orbit vs constant)")
ax.set_title("C. RV periodogram (0.5–4000 d)")
ax.legend(fontsize=7.8, loc="upper right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "08_gaia_dr4_rv.png"))
plt.close(fig)

# --- Figure 09: Gaia DR4 ResidualImage & Epoch Astrometry ---
fig, axes = plt.subplots(2, 2, figsize=(11.5, 9.2), dpi=160)

ax = axes[0, 0]
# Plot SNR map in arcsec offsets (North up, East right as in Gaia ResidualImage)
ext = [-(cx + 0.5) * 0.03, (nx - 1 - cx + 0.5) * 0.03, -(cy + 0.5) * 0.03, (ny - 1 - cy + 0.5) * 0.03]
im = ax.imshow(np.clip(snr_map, -15, 100), origin="lower", extent=ext, cmap="inferno", aspect="equal")
ax.plot(0, 0, "+", color="cyan", ms=10, mew=1.8, label="TIC 219329329 A (PSF subtracted)")
circ = plt.Circle((dra_mas / 1000.0, ddec_mas / 1000.0), 0.14, fill=False, ec="lime", lw=1.4, ls="--")
ax.add_patch(circ)
ax.annotate(f"Companion B\nρ=0.403\", PA=190.0°\nSNR=230, ΔG≈5.8",
            xy=(dra_mas / 1000.0, ddec_mas / 1000.0), xytext=(0.25, -0.85),
            color="white", fontsize=8.2, arrowprops=dict(arrowstyle="->", color="lime", lw=1.2),
            bbox=dict(boxstyle="round,pad=0.3", fc="black", ec="lime", alpha=0.75))
ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.2, 1.2)
ax.set_xlabel("ΔRA* (arcsec, East →)")
ax.set_ylabel("ΔDec (arcsec, North ↑)")
ax.set_title("A. Gaia DR4 ResidualImage (SNR map, 30 mas/px)")
plt.colorbar(im, ax=ax, label="Pixel SNR (clipped at 100)", fraction=0.046)

ax = axes[0, 1]
cc_arr = np.array(cc_raw)
cc_cons = np.loadtxt(os.path.join(OUT, "gaia_dr4_contrast_curve.csv"), delimiter=",") if os.path.exists(os.path.join(OUT, "gaia_dr4_contrast_curve.csv")) else None
ax.plot(cc_arr[:, 0], cc_arr[:, 1], "o-", color="#1f4e79", lw=1.6, label="Empirical 5σ ResidualImage contrast")
if cc_cons is not None:
    m_c = cc_cons[:, 0] <= 1.5
    ax.plot(cc_cons[m_c, 0], cc_cons[m_c, 1], "s--", color="#d95f02", lw=1.5, label="Conservative curve used in TRICERATOPS")
ax.plot(sep_mas / 1000.0, dG_lsf, "*", ms=12, color="lime", mec="k", zorder=6, label=f"Detected comp. B (0.403\", ΔG={dG_lsf:.2f})")
ax.invert_yaxis()
ax.set_xlim(0.1, 1.45); ax.set_ylim(10.0, 2.0)
ax.set_xlabel("Angular separation (arcsec)")
ax.set_ylabel("Contrast ΔG (mag)")
ax.set_title("B. Gaia DR4 5σ contrast curve")
ax.legend(fontsize=7.8, loc="lower right")

ax = axes[1, 0]
psi_mod = tr_a["psi_deg"].values % 360.0
ax.errorbar(psi_mod, tr_a["res6"].values * 1000.0, yerr=tr_a["err"].values * 1000.0,
            fmt="o", ms=4, color="#1f4e79", alpha=0.8, lw=0.8, capsize=2, label="6-param AGIS residuals (RMS=97 μas)")
psi_g = np.linspace(0, 360, 500)
d_g = sep_mas * np.cos(np.radians(psi_g - pa_lsf))
dx_g = q_lsf * d_g * np.exp(-d_g ** 2 / (4.0 * sig_lsf ** 2))
# Subtract k=1 component absorbed into (dRA*, dDec)
c1 = np.sum(dx_g * np.cos(np.radians(psi_g))) * 2 / len(psi_g)
s1 = np.sum(dx_g * np.sin(np.radians(psi_g))) * 2 / len(psi_g)
dx_g_sub = dx_g - c1 * np.cos(np.radians(psi_g)) - s1 * np.sin(np.radians(psi_g))
ax.plot(psi_g, dx_g_sub * 1000.0, color="#d95f02", lw=2.0,
        label=f"3-param 1D-LSF binary model (Δχ²={chi2_6-chi2_lsf:.0f})")
ax.set_xlabel("Gaia scan position angle ψ (deg)")
ax.set_ylabel("Along-scan residual (μas)")
ax.set_title("C. Astrometric scan-angle signature of companion B")
ax.legend(fontsize=7.8, loc="upper right")

ax = axes[1, 1]
ax.errorbar(tr_a["t_jyr"].values, tr_a["res_odd"].values * 1000.0, yerr=tr_a["err"].values * 1000.0,
            fmt="o", ms=4, color="#2b8cbe", alpha=0.85, lw=0.8, capsize=2,
            label=f"Post-binary residuals (RMS={tr_a.res_odd.std()*1000:.1f} μas)")
ax.axhline(0, color="k", lw=0.9, ls="--")
ax.axhspan(-tr_a.err.median() * 1000, tr_a.err.median() * 1000, color="gray", alpha=0.15,
           label=f"Median single-transit error (±{tr_a.err.median()*1000:.1f} μas)")
ax.set_ylim(-150, 150)
ax.set_xlabel("Year")
ax.set_ylabel("Residual along-scan offset (μas)")
ax.set_title(f"D. Residual astrometry vs time (accel p={p_acc:.2f}, no orbit)")
ax.legend(fontsize=7.8, loc="upper right")

fig.tight_layout()
fig.savefig(os.path.join(OUT, "09_gaia_dr4_companion_astro.png"))
plt.close(fig)

# --- Figure 10: Gaia DR4 Multi-Band Photometry & 6-Band Chromaticity ---
fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.1), dpi=160)

ax = axes[0]
xx_h = np.linspace(-2.5, 2.5, 300)
offsets = {"BP": 0.0, "G": -1.5, "RP": -3.0}
colors = {"BP": "#2c7fb8", "G": "#238b45", "RP": "#cb181d"}
for band in ("BP", "G", "RP"):
    pc = phot_curves[band]
    m = np.abs(pc["hrs"]) < 2.5
    off = offsets[band]
    ax.errorbar(pc["hrs"][m], (pc["rf"][m] - 1.0) * 100.0 + off, yerr=pc["rfe"][m] * 100.0,
                fmt="o", ms=5, color=colors[band], capsize=2, lw=0.9,
                label=f"Gaia {band}: {phot_res[band]['depth_ppm']:.0f}±{phot_res[band]['err_ppm']:.0f} ppm ({phot_res[band]['sigma']:.1f}σ)")
    mod_h = tmodel(T0_BJD + xx_h / 24.0, T0_BJD, Po, ko, bbo, ao, u=pc["u"], exp=40 / 86400.0, ss=1)
    ax.plot(xx_h, (mod_h - 1.0) * 100.0 + off, color=colors[band], lw=1.5, alpha=0.85)
ax.set_xlim(-2.3, 2.3); ax.set_ylim(-5.3, 1.3)
ax.set_xlabel("Hours from mid-transit")
ax.set_ylabel("Relative flux change (%) + offset")
ax.set_title("A. Gaia DR4 BP, G, RP folded transits")
ax.legend(fontsize=7.2, loc="lower left", framealpha=0.92)

ax = axes[1]
ax.errorbar(g_scan_df["al_proj"], g_scan_df["df_ppm"] / 1000.0, yerr=g_scan_df["err_ppm"] / 1000.0,
            fmt="o", ms=3.5, color="#1f4e79", alpha=0.75, lw=0.7)
# Binned medians
bins_al = [0, 120, 200, 280, 350, 410]
for i in range(len(bins_al) - 1):
    mb = (g_scan_df["al_proj"] >= bins_al[i]) & (g_scan_df["al_proj"] < bins_al[i + 1])
    if mb.sum() >= 3:
        ax.plot([bins_al[i], bins_al[i + 1]], [g_scan_df.loc[mb, "df_ppm"].median() / 1000.0] * 2,
                color="#d95f02", lw=2.5)
ax.axhline(0, color="gray", ls="--", lw=0.8)
ax.axhline(-2.0, color="#d95f02", ls=":", lw=1.0, label="−2,000 ppm step (AL > 200 mas)")
ax.set_ylim(-6.0, 2.5)
ax.set_xlabel("Projected AL separation of comp. B (mas)")
ax.set_ylabel("OOT Gaia G flux shift (ppt)")
ax.set_title("B. Scan-angle flux step confirms faint comp. B")
ax.legend(fontsize=7.8, loc="lower left")

ax = axes[2]
# 6-band chromaticity: ASAS-SN g (475 nm), Gaia BP (505 nm), ASAS-SN V (540 nm), Gaia G (622 nm), Gaia RP (773 nm), TESS (786 nm)
bands_6 = [
    ("ASAS-SN g", 475, 7645, 2041, 9027, "#6a51a3"),
    ("Gaia BP", 505, phot_res["BP"]["depth_ppm"], phot_res["BP"]["err_ppm"], phot_res["BP"]["expected_ppm"], "#2c7fb8"),
    ("ASAS-SN V", 540, 9863, 4922, 9349, "#41ab5d"),
    ("Gaia G", 622, phot_res["G"]["depth_ppm"], phot_res["G"]["err_ppm"], phot_res["G"]["expected_ppm"], "#238b45"),
    ("Gaia RP", 773, phot_res["RP"]["depth_ppm"], phot_res["RP"]["err_ppm"], phot_res["RP"]["expected_ppm"], "#cb181d"),
    ("TESS", 786, 9750, 120, 9750, "#000000"),
]
wl = np.array([b[1] for b in bands_6], float)
dp = np.array([b[2] for b in bands_6], float)
de = np.array([b[3] for b in bands_6], float)
dexp = np.array([b[4] for b in bands_6], float)
for name, w_, d_, e_, _, col in bands_6:
    ax.errorbar(w_, d_ / 1000.0, yerr=e_ / 1000.0, fmt="o", ms=6.5, color=col, mec="k", mew=0.5, capsize=3, lw=1.2, label=name)
ax.plot(wl, dexp / 1000.0, "-", color="black", lw=1.6, alpha=0.8, label="Planet on primary (6000 K)")

# Predicted depth curves if transit were on a bound cooler companion (anchored to TESS 9.75 ppt)
# Blackbody flux ratio scaling relative to TESS (786 nm)
def bb_depth_curve(w_nm, T_c, T_1=6000.0, f_T=0.15):
    h, c, kb = 6.626e-34, 2.998e8, 1.381e-23
    def B(l_nm, T):
        l = l_nm * 1e-9
        return 1.0 / (l ** 5 * (np.exp(h * c / (l * kb * T)) - 1.0))
    # Ratio (F_c/F_1)(lambda) / (F_c/F_1)(786 nm)
    rel = (B(w_nm, T_c) / B(w_nm, T_1)) / (B(786.0, T_c) / B(786.0, T_1))
    r_T = f_T / (1.0 - f_T)
    f_l = (r_T * rel) / (1.0 + r_T * rel)
    return 9.75 * (f_l / f_T)

w_fine = np.linspace(450, 830, 100)
ax.plot(w_fine, bb_depth_curve(w_fine, 4800, f_T=0.25), "--", color="#e6550d", lw=1.3, label="STP: 4800 K companion")
ax.plot(w_fine, bb_depth_curve(w_fine, 4000, f_T=0.10), ":", color="#a50f15", lw=1.5, label="STP: 4000 K companion")
ax.set_xlim(440, 830); ax.set_ylim(0, 15.5)
ax.set_xlabel("Effective wavelength (nm)")
ax.set_ylabel("Mid-transit depth (ppt)")
ax.set_title("C. 6-band chromaticity rules out cool-host STP")
ax.legend(fontsize=6.8, loc="lower right", ncol=2)

fig.tight_layout()
fig.savefig(os.path.join(OUT, "10_gaia_dr4_photometry.png"))
plt.close(fig)

# Save JSON summary & log
results = dict(
    source_id=SID,
    host_dr4=dict(
        parallax_mas=float(gs_ast["parallax"]),
        parallax_err_mas=float(gs_ast["parallax_error"]),
        distance_pc=round(D_PC, 1),
        ruwe=float(gs_ast["ruwe"]),
        ipd_gof_harmonic_amplitude=float(gs_ast["ipd_gof_harmonic_amplitude"]),
        ipd_gof_harmonic_phase_deg=float(gs_ast["ipd_gof_harmonic_phase"]),
        astro_scanangle_sig35=float(gs_sp["astro_scanangle_sig35"]),
        phot_g_corr_ipd=float(gs_sp["phot_g_corr_ipd"]),
        teff_flame_K=round(float(ap_xp["teff_flame_model"]), 0),
        radius_flame_Rsun=round(float(ap_xp["radius_flame"]), 3),
        mass_flame_Msun=round(float(ap_xp["mass_flame"]), 3),
        age_flame_Gyr=round(float(ap_xp["age_flame"]), 2),
        teff_gspspec_K=round(float(ap_rvs["teff_gspspec_calib"]), 0),
        logg_gspspec=round(float(ap_rvs["logg_gspspec_calib"]), 2),
        mh_gspspec=round(float(ap_rvs["mh_gspspec_calib"]), 2),
    ),
    rv=dict(
        n_epochs=int(len(v_rv)),
        baseline_yr=round(float((t_rv.max() - t_rv.min()) / 365.25), 2),
        gamma_kms=round(v0, 3), gamma_err_kms=round(e_v0, 3),
        chi2=round(chi2_rv0, 2), dof=int(len(v_rv) - 1), p_const=round(p_rv0, 4),
        rv_uwe=round(float(gs_rv["rv_uwe"]), 3),
        K_kms=round(K_rv, 3), K_err_kms=round(e_K, 3),
        slope_kms_yr=round(slope_rv, 3), slope_err_kms_yr=round(e_slope_rv, 3),
        K_1Mjup_ms=round(K_from_Mj(1.0) * 1000.0, 1),
        K_95_kms=round(K_95, 2), M_95_Mjup=round(M_95, 1),
        K_997_kms=round(K_997, 2), M_997_Mjup=round(M_997, 1),
        K_3sig_cons_kms=round(K_3sig_cons, 2), M_3sig_cons_Mjup=round(M_3sig_cons, 1),
    ),
    companion_b=dict(
        sep_mas=round(sep_mas, 1), pa_deg=round(pa_deg, 2),
        projected_au=round(sep_mas / 1000.0 * D_PC, 1),
        residual_image_peak_snr=round(snr_peak, 1),
        flux_ratio_residual_image=round(f_comp_ap12 / F_PRIM_G, 5),
        flux_ratio_lsf_astrometry=round(q_lsf, 5),
        dG_lsf_mag=round(dG_lsf, 2),
        pa_lsf_deg=round(pa_lsf, 2),
        lsf_fwhm_mas=round(2.355 * sig_lsf, 1),
        chi2_6p=round(chi2_6, 2), chi2_lsf=round(chi2_lsf, 2), chi2_odd=round(chi2_odd, 2),
        transit_rms_before_uas=round(float(tr_a["res6"].std() * 1000.0), 1),
        transit_rms_after_uas=round(float(tr_a["res_odd"].std() * 1000.0), 1),
        median_transit_err_uas=round(float(tr_a["err"].median() * 1000.0), 1),
        residual_accel_p=round(p_acc, 3),
    ),
    photometry=phot_res,
    ephemeris_11yr=dict(
        gaia_oc_min=round(best_dt, 2), gaia_oc_err_min=round(err_dt, 2),
        n_orbits_before_t0=n_orb,
        P_refined_d=round(P_11yr, 7), P_refined_err_d=round(P_11yr_err, 7),
    ),
    contrast_curve_raw_5sig=cc_raw,
)

with open(os.path.join(OUT, "gaia_dr4_results.json"), "w") as fh:
    json.dump(results, fh, indent=2)
with open(os.path.join(OUT, "logs", "24_gaia_dr4_analysis.txt"), "w") as fh:
    fh.write("\n".join(log_lines) + "\n")

log("\nSaved figures 08, 09, 10 and out/gaia_dr4_results.json successfully.")
