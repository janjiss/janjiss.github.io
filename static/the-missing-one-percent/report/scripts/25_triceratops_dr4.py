"""TRICERATOPS re-validation of TIC 219329329 incorporating Gaia DR4 constraints.

Modes:
  cc   : 100% standard TRICERATOPS 1.1.0 with ONLY the conservative Gaia DR4
         ResidualImage + catalogue contrast curve (filt="Vis").
  full : Adds to `cc`:
           (1) TESS phase-curve limits (secondary eclipse 0 +/- 130 ppm,
               ellipsoidal variation 5 +/- 54 ppm) on EB scenarios;
           (2) Gaia DR4 60-epoch RV constraint (K = -0.55 +/- 0.95 km/s,
               used conservatively as 0 +/- 0.95 km/s) on primary EB/twin scenarios;
           (3) Gaia DR4 BP multi-band chromaticity (A_BP = 1.26 +/- 0.12,
               used conservatively as 1.00 +/- 0.12) on STP (planet on bound companion).

usage: 25_triceratops_dr4.py <out_dir> <mode:cc|full> <n_runs> <N> <tpf.fits> <folded.txt> <tdepth> <tag>
"""
import sys, os, warnings, time as _t; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from triceratops import triceratops as tr
import triceratops.marginal_likelihoods as ml
import triceratops.likelihoods as lk

out, mode, nrun, N, tpf_path, folded, tdepth, tag = (
    sys.argv[1], sys.argv[2], int(sys.argv[3]), int(float(sys.argv[4])),
    sys.argv[5], sys.argv[6], float(sys.argv[7]), sys.argv[8],
)

# Conservative Gaia DR4 ResidualImage + DR4 catalogue contrast curve (filt="Vis" ~ Gaia G).
# Raw 5-sigma ResidualImage contrast is 7.5-9.1 mag (0.15"-1.10"); we downgrade by >=1.5-2.0 mag
# conservatively (accounting for ~0.5 mag DiffuseLightPipe PSF wing oversubtraction and capping at
# 5.5 mag near the detected 0.403" dG=5.76 companion, which is independently excluded as transit host
# at >13 sigma by Gaia G and BP).
cc_path = os.path.join(out, "gaia_dr4_contrast_curve.csv")
cc_data = np.array([
    [0.20, 5.5],
    [0.30, 5.5],
    [0.40, 5.5],
    [0.50, 6.2],
    [0.60, 6.6],
    [0.75, 6.8],
    [0.90, 7.2],
    [1.10, 7.5],
    [1.50, 7.8],
    [2.20, 8.0],
])
np.savetxt(cc_path, cc_data, delimiter=",", fmt="%.2f")

SIG_SEC_05, SIG_SEC_SCAN, BOX_FRACTION = 130e-6, 180e-6, 0.6
A_OBS, SIG_A, ALPHA = 5e-6, 54e-6, 1.0
HALF_BOX_PHASE = 0.0125
SIG_K_RV = 0.95  # km/s (Gaia DR4 60-epoch RV: K = -0.55 +/- 0.95 km/s, used conservatively as 0 +/- 0.95)
SIG_BP_RATIO = 0.12  # Gaia DR4 BP/TESS amplitude ratio: measured 1.26 +/- 0.12, used conservatively as 1.00 +/- 0.12
G_, MSUN, RSUN = ml.G, ml.Msun, ml.Rsun
diag = {}


def bp_to_tess_flux_ratio_factor(teff_comp, teff_prim=6000.0):
    """Planck-calibrated ratio (F_c/F_1)_BP / (F_c/F_1)_TESS for companion vs primary.
    Cross-checked against Pecaut & Mamajek (2013) main-sequence BP-T colors:
      6000K: BP-T=0.69; 5000K: 1.06; 4000K: 1.85; 3500K: 2.55; 3000K: 3.60.
    """
    # Empirical main-sequence (BP - T) color vs Teff (K) from Pecaut & Mamajek / Gaia DR3
    t_grid = np.array([2800, 3000, 3300, 3600, 4000, 4500, 5000, 5500, 6000, 6500, 7000], float)
    c_grid = np.array([4.15, 3.55, 2.85, 2.35, 1.82, 1.36, 1.04, 0.82, 0.69, 0.56, 0.44], float)
    c_prim = float(np.interp(teff_prim, t_grid, c_grid))
    c_comp = np.interp(np.clip(teff_comp, 2800, 7000), t_grid, c_grid)
    # Delta(BP - T) = (BP_c - T_c) - (BP_1 - T_1) > 0 for cooler companion
    # So (F_c/F_1)_BP / (F_c/F_1)_T = 10^(-0.4 * Delta(BP - T))
    return 10.0 ** (-0.4 * (c_comp - c_prim))


if mode == "full":
    _orig_lnL_EB_p = ml.lnL_EB_p
    _orig_lnL_EB_twin_p = ml.lnL_EB_twin_p
    _orig_lnL_TP_p = ml.lnL_TP_p

    def lnL_EB_p_dr4(time, flux, sigma, R_EB, EB_fluxratio, P_orb, inc, a, R_s, u1, u2, ecc, argp,
                     companion_fluxratio, companion_is_host=False, exptime=0.00139, nsamples=20):
        caller = sys._getframe(1); name = caller.f_code.co_name.replace("lnZ_", "")
        inc_deg = np.array(inc, dtype=float)
        model, secdepth = lk.simulate_EB_transit_p(time, R_EB, EB_fluxratio, P_orb, inc, a, R_s, u1, u2, ecc, argp,
                                                   companion_fluxratio, companion_is_host, exptime, nsamples)
        sec = secdepth[:, 0]
        n = R_EB.shape[0]
        res = np.full(n, np.inf)
        ok = sec < 1.5 * sigma
        chi = 0.5 * np.sum((flux - model[ok]) ** 2 / sigma ** 2, axis=1)
        # 1. Secondary eclipse penalty
        dphi = np.abs(2 / np.pi * ecc[ok] * np.cos(np.radians(argp[ok])))
        sig_sec = np.where(dphi <= HALF_BOX_PHASE, SIG_SEC_05, SIG_SEC_SCAN)
        pen_sec = 0.5 * (BOX_FRACTION * sec[ok] / sig_sec) ** 2
        pen_sec[dphi > 0.4] = 0.0
        # 2. Ellipsoidal + Gaia DR4 RV penalty
        m_eb = None
        loc = caller.f_locals
        if "masses" in loc and "mask" in loc and np.count_nonzero(loc["mask"]) == n:
            m_eb = np.asarray(loc["masses"])[loc["mask"]][ok]
        pen_ell = np.zeros(ok.sum())
        pen_rv = np.zeros(ok.sum())
        if m_eb is not None:
            m_tot = 4 * np.pi ** 2 * a[ok] ** 3 / (G_ * (P_orb[ok] * 86400.0) ** 2) / MSUN
            m_host = np.clip(m_tot - m_eb, 0.05, None)
            f_comp = companion_fluxratio[ok] / (1 - companion_fluxratio[ok])
            f_eb = EB_fluxratio[ok] / (1 - EB_fluxratio[ok])
            share = (f_comp if companion_is_host else 1.0) / (1.0 + f_comp + f_eb)
            a_pred = ALPHA * (m_eb / m_host) * (R_s[ok] * RSUN / a[ok]) ** 3 * np.sin(np.radians(inc_deg[ok])) ** 2 * share
            pen_ell = 0.5 * ((a_pred - A_OBS) / SIG_A) ** 2 - 0.5 * (A_OBS / SIG_A) ** 2
            # Gaia DR4 RV applies directly when the PRIMARY star is the EB host (EB, PEB)!
            if not companion_is_host and name in ("EB", "PEB"):
                # K_pred in km/s (converting G_ from cgs -> SI: G_cgs = 6.674e-8, Msun in g -> cm/s / 1e5 = km/s)
                k_cms = (2 * np.pi * G_ / (P_orb[ok] * 86400.0)) ** (1 / 3.0) * (m_eb * MSUN) * np.sin(np.radians(inc_deg[ok])) / (m_tot * MSUN) ** (2 / 3.0) / np.sqrt(np.clip(1.0 - ecc[ok] ** 2, 0.05, 1.0))
                k_kms = k_cms / 1e5
                pen_rv = 0.5 * (k_kms / SIG_K_RV) ** 2
        res[ok] = chi + pen_sec + pen_ell + pen_rv
        if ok.sum():
            w = np.exp(-(chi - chi.min()))
            d = diag.setdefault(name, dict(factor=[], rv_med=[]))
            d["factor"].append(float(np.sum(w * np.exp(-(pen_sec + pen_ell + pen_rv))) / np.sum(w)))
        return res

    def lnL_EB_twin_p_dr4(time, flux, sigma, R_EB, EB_fluxratio, P_orb, inc, a, R_s, u1, u2, ecc, argp,
                          companion_fluxratio, companion_is_host=False, exptime=0.00139, nsamples=20):
        caller = sys._getframe(1); name = caller.f_code.co_name.replace("lnZ_", "")
        inc_deg = np.array(inc, dtype=float)
        res = _orig_lnL_EB_twin_p(time, flux, sigma, R_EB, EB_fluxratio, P_orb, inc, a, R_s, u1, u2, ecc, argp,
                                  companion_fluxratio, companion_is_host, exptime, nsamples)
        # Twin EB at 2*P_orb on primary star has K ~ 65 km/s -> ruled out by Gaia DR4 RVs & no SB2!
        if not companion_is_host and name in ("EB", "PEB"):
            ok = np.isfinite(res)
            if ok.sum():
                # 2*P_orb equal-mass twin around 1.1 Msun: K > 55 km/s!
                res[ok] = res[ok] + 0.5 * (55.0 / SIG_K_RV) ** 2
        return res

    def lnL_TP_p_dr4(time, flux, sigma, R_p, P_orb, inc, a, R_s, u1, u2, ecc, argp,
                     companion_fluxratio, companion_is_host=False, exptime=0.00139, nsamples=20):
        caller = sys._getframe(1); name = caller.f_code.co_name.replace("lnZ_", "")
        res = _orig_lnL_TP_p(time, flux, sigma, R_p, P_orb, inc, a, R_s, u1, u2, ecc, argp,
                             companion_fluxratio, companion_is_host, exptime, nsamples)
        # Gaia DR4 BP chromaticity constraint on STP (planet transiting bound cooler companion)
        if companion_is_host and name == "STP":
            loc = caller.f_locals
            if "Teffs_comp" in loc and "mask" in loc:
                mask = loc["mask"]
                teff_c = np.asarray(loc["Teffs_comp"])[mask]
                teff_1 = float(loc.get("Teff", 6000.0))
                f_t = np.asarray(companion_fluxratio)  # F_c,T / (F_1,T + F_c,T)
                ratio_c_to_1_T = f_t / np.clip(1.0 - f_t, 1e-6, 1.0)
                color_fac = bp_to_tess_flux_ratio_factor(teff_c, teff_1)
                ratio_c_to_1_BP = ratio_c_to_1_T * color_fac
                f_bp = ratio_c_to_1_BP / (1.0 + ratio_c_to_1_BP)
                # Predicted BP/TESS transit depth ratio relative to primary star
                pred_ratio = f_bp / np.clip(f_t, 1e-6, 1.0)
                # Conservative: measured A_BP = 1.26 +/- 0.12, cap observation at 1.00 +/- 0.12 (no credit for >1)
                pen_bp = 0.5 * ((np.minimum(pred_ratio, 1.0) - 1.0) / SIG_BP_RATIO) ** 2
                ok = np.isfinite(res)
                if ok.sum():
                    w = np.exp(-(res[ok] - res[ok].min()))
                    d = diag.setdefault("STP_BP", dict(factor=[], pred_ratio=[], teff_c=[]))
                    d["factor"].append(float(np.sum(w * np.exp(-pen_bp[ok])) / np.sum(w)))
                    d["pred_ratio"].append(float(np.sum(w * pred_ratio[ok]) / np.sum(w)))
                    d["teff_c"].append(float(np.sum(w * teff_c[ok]) / np.sum(w)))
                res = res + pen_bp
        return res

    ml.lnL_EB_p = lnL_EB_p_dr4
    ml.lnL_EB_twin_p = lnL_EB_twin_p_dr4
    ml.lnL_TP_p = lnL_TP_p_dr4

ph, fb, eb = np.loadtxt(os.path.join(out, folded)).T
ap = np.loadtxt(os.path.join(out, "tri_aperture_s68.txt")).astype(int)
P = 3.4815866
tg = tr.target(ID=219329329, sectors=np.array([68]), search_radius=10)
with fits.open(tpf_path) as h:
    w = WCS(h[2].header); c0, r0 = h[2].header["CRVAL1P"], h[2].header["CRVAL2P"]
xy = np.array(w.all_world2pix(np.c_[tg.stars["ra"].values, tg.stars["dec"].values], 0))
tg.pix_coords = [np.c_[xy[:, 0] + c0, xy[:, 1] + r0]]
tg.calc_depths(tdepth=tdepth, all_ap_pixels=[ap])

res = []; allp = []
for i in range(nrun):
    t0 = _t.time()
    tg.calc_probs(
        time=ph, flux_0=fb, flux_err_0=float(np.median(eb)), P_orb=P,
        contrast_curve_file=cc_path, filt="Vis",
        N=N, exptime=0.4 / 120, nsamples=5, verbose=0, parallel=True,
    )
    res.append((tg.FPP, tg.NFPP)); pp = tg.probs.sort_values("prob", ascending=False)
    allp.append(dict(zip(tg.probs["scenario"], tg.probs["prob"])))
    print("run %2d: FPP=%.5f NFPP=%.1e (%.0f s) | " % (i + 1, tg.FPP, tg.NFPP, _t.time() - t0)
          + "  ".join("%s=%.4f" % (a_, b_) for a_, b_ in zip(pp["scenario"], pp["prob"]) if b_ > 5e-4), flush=True)
    if i == 0:
        tg.probs.to_csv(os.path.join(out, "triceratops_probs_%s.csv" % tag), index=False)

r = np.array(res)
np.savetxt(os.path.join(out, "triceratops_runs_%s.txt" % tag), r)
dfp = pd.DataFrame(allp); dfp.to_csv(os.path.join(out, "triceratops_scenarios_%s.csv" % tag), index=False)
print("mean scenario probabilities over runs:")
print(dfp.mean().sort_values(ascending=False).round(5).to_string())
if diag:
    print("diagnostics:")
    for k, d in diag.items():
        extra = ""
        if "pred_ratio" in d:
            extra = " ; mean pred BP/TESS=%.3f ; mean Teff_comp=%.0f K" % (np.mean(d["pred_ratio"]), np.mean(d["teff_c"]))
        print("  %-8s mean evidence factor = %.3g%s" % (k, np.mean(d["factor"]), extra))
print("median FPP = %.5f ; 16-84%% = %.5f - %.5f ; mean = %.5f +/- %.5f ; NFPP = %.1e"
      % (np.median(r[:, 0]), *np.percentile(r[:, 0], [16, 84]), r[:, 0].mean(), r[:, 0].std(), r[:, 1].mean()))
