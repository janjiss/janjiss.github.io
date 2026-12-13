#!/usr/bin/env python3
"""Fetch Gaia DR4 catalogue, epoch time series, residual image, and astrophysical
parameters for TIC 219329329 (Gaia DR4 6507925182103208960).

Uses ARI Heidelberg TAP mirror for tabular catalogue queries and ESA Gaia DR4 CDN
VOParquet files with HTTP byte-range row-group pruning for epoch products.
"""
import io
import json
import os
import re
import subprocess
import sys
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pyarrow.compute as pc

SID = 6507925182103208960
HP = "B102201211233"
RA, DEC = 335.349583800419, -55.837437814740497
ARI_TAP = "https://gaia.ari.uni-heidelberg.de/tap/sync"
CDN_BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4"


class CurlRangeFile(io.RawIOBase):
    """Seekable read-only file backed by HTTP Range requests via curl."""

    def __init__(self, url, size):
        self.url = url
        self.size = int(size)
        self.pos = 0
        self.bytes_fetched = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=io.SEEK_SET):
        if whence == io.SEEK_SET:
            self.pos = offset
        elif whence == io.SEEK_CUR:
            self.pos += offset
        elif whence == io.SEEK_END:
            self.pos = self.size + offset
        self.pos = max(0, min(self.pos, self.size))
        return self.pos

    def readinto(self, b):
        data = self.read(len(b))
        n = len(data)
        b[:n] = data
        return n

    def read(self, n=-1):
        if self.pos >= self.size:
            return b""
        if n is None or n < 0:
            end = self.size - 1
        else:
            end = min(self.size - 1, self.pos + n - 1)
        if end < self.pos:
            return b""
        cmd = [
            "curl", "-sL", "--fail", "--retry", "3", "--max-time", "60",
            "-r", f"{self.pos}-{end}", self.url,
        ]
        res = subprocess.run(cmd, capture_output=True)
        if res.returncode != 0:
            raise IOError(f"curl range {self.pos}-{end} failed for {self.url}: {res.stderr.decode()[:200]}")
        data = res.stdout
        self.pos += len(data)
        self.bytes_fetched += len(data)
        return data


def tap_csv(sql):
    cmd = [
        "curl", "-sG", "--max-time", "30", ARI_TAP,
        "--data-urlencode", "REQUEST=doQuery",
        "--data-urlencode", "LANG=ADQL",
        "--data-urlencode", "FORMAT=csv",
        "--data-urlencode", f"QUERY={sql}",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or r.stdout.lstrip().startswith("<"):
        raise RuntimeError(f"TAP query failed: {r.stdout[:300]}")
    return pd.read_csv(io.StringIO(r.stdout))


def find_region_files(prod):
    url = f"{CDN_BASE}/{prod}/_data_file_sizes.txt"
    txt = subprocess.run(["curl", "-sL", "--max-time", "20", url], capture_output=True, text=True).stdout
    files = []
    for line in txt.splitlines():
        m = re.search(r"region=([0-9A-B]+)/", line)
        if m and HP.startswith(m.group(1)):
            parts = line.strip().split()
            rel = parts[0].lstrip("./")
            size = int(parts[1])
            files.append((f"{CDN_BASE}/{prod}/{rel}", size, os.path.basename(rel)))
    return files


def fetch_source_from_product(prod, sid=SID):
    files = find_region_files(prod)
    if not files:
        print(f"  [{prod}] no matching region files")
        return None
    total_bytes = 0
    for url, size, fname in files:
        f = CurlRangeFile(url, size)
        try:
            pf = pq.ParquetFile(io.BufferedReader(f, buffer_size=256 * 1024))
        except Exception as e:
            print(f"  [{prod}] failed opening {fname}: {e}")
            continue
        meta = pf.metadata
        # Find source_id column index
        names = pf.schema_arrow.names
        if "source_id" not in names:
            print(f"  [{prod}] no source_id col in {fname}, cols={names[:8]}")
            continue
        col_idx = names.index("source_id")
        candidate_rgs = []
        for rg in range(meta.num_row_groups):
            st = meta.row_group(rg).column(col_idx).statistics
            if st is None or not st.has_min_max:
                candidate_rgs.append(rg)
            elif st.min <= sid <= st.max:
                candidate_rgs.append(rg)
        total_bytes += f.bytes_fetched
        if not candidate_rgs:
            continue
        for rg in candidate_rgs:
            tbl = pf.read_row_group(rg)
            mask = pc.equal(tbl["source_id"], sid)
            sub = tbl.filter(mask)
            if sub.num_rows > 0:
                print(
                    f"  [{prod}] FOUND {sub.num_rows} row(s) in {fname} "
                    f"(rg {rg}/{meta.num_row_groups}, fetched {f.bytes_fetched/1e6:.2f} MB / {size/1e6:.1f} MB)"
                )
                return sub
    print(f"  [{prod}] 0 rows for source_id={sid} across {len(files)} file(s) (metadata fetched {total_bytes/1e6:.2f} MB)")
    return None


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "data/gaiadr4"
    os.makedirs(outdir, exist_ok=True)

    print("=== 1. Querying ARI TAP for target summary tables ===")
    summary = {}
    for tbl in [
        "gaiadr4.gaia_source",
        "gaiadr4.all_source_astrometry",
        "gaiadr4.all_source_photometry",
        "gaiadr4.all_source_rvs",
        "gaiadr4.all_source_flags",
        "gaiadr4.spurious_signal",
        "gaiadr4.dr3_neighbourhood",
    ]:
        col = "dr4_source_id" if tbl.endswith("dr3_neighbourhood") else "source_id"
        try:
            df = tap_csv(f"SELECT * FROM {tbl} WHERE {col} = {SID}")
            short = tbl.split(".")[1]
            df.to_csv(os.path.join(outdir, f"{short}.csv"), index=False)
            summary[short] = len(df)
            print(f"  {tbl}: {len(df)} row(s)")
        except Exception as e:
            print(f"  {tbl}: ERROR {e}")

    print("\n=== 2. Querying ARI TAP for local G~12.8 control sample (radius 2.5 deg) ===")
    try:
        q_ctrl = f"""
        SELECT TOP 250 source_id, ra, dec, parallax, parallax_error, pmra, pmdec,
               phot_g_mean_mag, bp_rp, ruwe, astrometric_gof_al, astrometric_excess_noise,
               ipd_gof_harmonic_amplitude, ipd_gof_harmonic_phase, ipd_frac_multi_peak,
               radial_velocity, radial_velocity_error, rv_nb_transits, phot_variable_flag
        FROM gaiadr4.gaia_source
        WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, 2.5))
          AND phot_g_mean_mag BETWEEN 12.3 AND 13.3
        """
        df_ctrl = tap_csv(q_ctrl)
        sids = ",".join(str(int(x)) for x in df_ctrl["source_id"])
        df_sp = tap_csv(
            f"SELECT source_id, astro_scanangle_ampl3, astro_scanangle_ampl35, "
            f"astro_scanangle_ampl35_over_error, astro_scanangle_sig35, astro_scanangle_f2, "
            f"astro_circ_freq, astro_circ_freq_fap, phot_g_corr_ipd, "
            f"phot_g_scanangle_ampl2, phot_g_scanangle_sig2 "
            f"FROM gaiadr4.spurious_signal WHERE source_id IN ({sids})"
        )
        df_rv = tap_csv(
            f"SELECT source_id, rv_uwe, rv_chisq_pvalue, rv_std_dev, rv_mean_of_errors "
            f"FROM gaiadr4.all_source_rvs WHERE source_id IN ({sids})"
        )
        df_ctrl = df_ctrl.merge(df_sp, on="source_id", how="left").merge(df_rv, on="source_id", how="left")
        df_ctrl.to_csv(os.path.join(outdir, "control_sample_2p5deg.csv"), index=False)
        print(f"  control sample: {len(df_ctrl)} stars (G in 12.3-13.3 within 2.5 deg)")
    except Exception as e:
        print(f"  control sample ERROR: {e}")

    print("\n=== 3. Fetching Gaia DR4 VOParquet products via HTTP Range requests ===")
    products = [
        ("epoch_astrometry", "Golden_sample/EpochAstrometryGoldenSample"),
        ("rvs_epoch_single", "Spectroscopy/RvsEpochParametersSingle"),
        ("rvs_epoch_double", "Spectroscopy/RvsEpochParametersDouble"),
        ("epoch_photometry", "Photometry/EpochPhotometry"),
        ("residual_image", "Source_environment/ResidualImage"),
        ("source_environment", "Source_environment/GaiaSourceEnvironment"),
        ("ap_xp", "Astrophysical_parameters/ApXp"),
        ("ap_xp_supp", "Astrophysical_parameters/ApXpSupp"),
        ("ap_rvs", "Astrophysical_parameters/ApRvs"),
        ("ap_chem", "Astrophysical_parameters/ApChem"),
        ("nss_accel_astro", "Non-single_stars/NssAccelerationAstro"),
        ("nss_accel_astro_supp", "Non-single_stars/NssAccelerationAstroSupp"),
    ]
    for name, prod in products:
        tbl = fetch_source_from_product(prod)
        if tbl is not None:
            pq.write_table(tbl, os.path.join(outdir, f"{name}.parquet"))
            # Also export flat CSV if no nested list columns
            try:
                df = tbl.to_pandas()
                has_arr = any(df[c].apply(lambda x: isinstance(x, (list, np.ndarray))).any() for c in df.columns)
                if not has_arr:
                    df.to_csv(os.path.join(outdir, f"{name}.csv"), index=False)
            except Exception:
                pass

    print("\nDone! Files saved in", outdir)


if __name__ == "__main__":
    main()
