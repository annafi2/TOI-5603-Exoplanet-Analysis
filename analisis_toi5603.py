import os
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt

# =============================================================
# KONFIGURASI TARGET: TOI-5603.01 (TIC 224293782)
# =============================================================
TARGET = "TIC 224293782"
PERIOD = 0.5736183          # Periode orbit [hari]
T0 = 2635.46355             # Epoch transit tengah [BTJD = BJD - 2457000]
MASK_DURATION = 0.14        # Lebar masker transit saat detrending [hari] (~3.36 jam)
IN_TRANSIT_HALF_WIN = 0.012 # Jendela pengukuran dasar transit [+/- hari] (~1.2 jam total)
OOT_MIN = 0.08              # Batas dalam baseline out-of-transit [hari]
OOT_MAX = 0.18              # Batas luar baseline out-of-transit [hari]
FLATTEN_WINDOW_DAYS = 0.50  # Lebar jendela Savitzky-Golay fisik [hari] (~12 jam)
BIN_SIZE = 0.004            # Ukuran bin untuk visualisasi [hari] (~5.8 menit)
OUTPUT_PLOT = "plots/multi_sector_phase_fold.png"


def detrend_per_sector(lc_collection, period, t0, mask_duration, window_days):
    """
    Membersihkan outlier dan melakukan flattening per sektor menggunakan transit mask
    dengan lebar jendela fisik yang seragam (menyesuaikan cadence 30m, 10m, dan 200s).
    """
    flat_sectors = []
    for lc in lc_collection:
        lc_clean = lc.remove_nans().normalize()
        flux_val = lc_clean.flux.value
        lc_clean = lc_clean[(flux_val > 0.95) & (flux_val < 1.05)]
        lc_clean = lc_clean.remove_outliers(sigma_lower=5, sigma_upper=3)

        if len(lc_clean) < 15:
            continue

        # Hitung cadence median sektor untuk menentukan window_length (harus ganjil >= 11)
        dt = np.nanmedian(np.diff(lc_clean.time.value))
        win_len = int(round(window_days / dt))
        if win_len % 2 == 0:
            win_len += 1
        win_len = max(win_len, 11)

        # Pastikan window_length tidak melebihi jumlah titik data
        if win_len >= len(lc_clean):
            win_len = len(lc_clean) - 1 if len(lc_clean) % 2 == 0 else len(lc_clean) - 2

        # Buat masker transit agar profil transit tidak ikut terpotong saat flattening
        transit_mask = lc_clean.create_transit_mask(
            period=period,
            transit_time=t0,
            duration=mask_duration,
        )
        lc_flat = lc_clean.flatten(window_length=win_len, mask=transit_mask)
        flat_sectors.append(lc_flat)

    return lk.LightCurveCollection(flat_sectors).stitch().remove_nans()


def robust_median_stats(values):
    """
    Menghitung median dan standard error of the median berbasis MAD (tahan outlier):
    sigma_robust = 1.4826 * MAD
    SE_median    = 1.2533 * sigma_robust / sqrt(N)
    """
    vals = np.asarray(values, dtype=float)
    vals = vals[np.isfinite(vals)]
    n = len(vals)
    if n == 0:
        return np.nan, np.nan, 0
    med = np.median(vals)
    mad = np.median(np.abs(vals - med))
    sigma = 1.4826 * mad
    se_med = 1.2533 * sigma / np.sqrt(n)
    return med, se_med, n


def measure_transit_depth(folded_lc, in_half_win, oot_min, oot_max):
    """
    Mengukur kedalaman transit gabungan berbasis median fluks in-transit terhadap
    baseline out-of-transit beserta error bar dan SNR-nya.
    """
    t = folded_lc.time.value
    f = folded_lc.flux.value

    in_mask = np.abs(t) <= in_half_win
    oot_mask = (np.abs(t) >= oot_min) & (np.abs(t) <= oot_max)

    med_in, err_in, n_in = robust_median_stats(f[in_mask])
    med_oot, err_oot, n_oot = robust_median_stats(f[oot_mask])

    depth = med_oot - med_in
    depth_err = np.sqrt(err_in**2 + err_oot**2)
    snr = depth / depth_err if depth_err > 0 else np.nan
    return depth, depth_err, snr, med_oot, n_in, n_oot


def bin_folded_median(folded_lc, bin_size, xlim=(-0.14, 0.14)):
    """
    Melakukan binning berbasis median dan error bar tiap bin untuk plotting.
    """
    t = folded_lc.time.value
    f = folded_lc.flux.value
    edges = np.arange(xlim[0], xlim[1] + bin_size, bin_size)
    centers, meds, errs = [], [], []

    for i in range(len(edges) - 1):
        m = (t >= edges[i]) & (t < edges[i + 1])
        if np.sum(m) >= 3:
            med, err, _ = robust_median_stats(f[m])
            centers.append(0.5 * (edges[i] + edges[i + 1]))
            meds.append(med)
            errs.append(err)

    return np.array(centers), np.array(meds), np.array(errs)


def main():
    print(f"1. Mengunduh semua sektor observasi {TARGET} (QLP)...")
    search = lk.search_lightcurve(TARGET, mission="TESS", author="QLP")
    print(search)
    lc_collection = search.download_all()

    print("2. Membersihkan noise dan detrending per sektor dengan transit mask...")
    lc_flat = detrend_per_sector(
        lc_collection,
        period=PERIOD,
        t0=T0,
        mask_duration=MASK_DURATION,
        window_days=FLATTEN_WINDOW_DAYS,
    )

    print("3. Melipat seluruh data gabungan (phase folding)...")
    folded_lc = lc_flat.fold(period=PERIOD, epoch_time=T0)

    # 4. Pengukuran kedalaman transit keseluruhan
    depth, depth_err, snr, base_flux, n_in, n_oot = measure_transit_depth(
        folded_lc, IN_TRANSIT_HALF_WIN, OOT_MIN, OOT_MAX
    )
    rp_over_rstar = np.sqrt(depth) if depth > 0 else np.nan

    print("\n--- RINGKASAN TRANSIT MULTI-SEKTOR TOI-5603.01 ---")
    print(f"Jumlah Titik In-Transit  : {n_in} (Baseline OOT: {n_oot})")
    print(f"Kedalaman Transit (Med)  : {depth*100:.4f}% +/- {depth_err*100:.4f}%  ({depth*1e6:.1f} +/- {depth_err*1e6:.1f} ppm)")
    print(f"Signal-to-Noise Ratio    : {snr:.2f} sigma")
    print(f"Estimasi Rp / R*         : {rp_over_rstar:.5f}")

    # 5. Plot kurva phase-folded dan profil binned median + error bar
    xlim = (-0.14, 0.14)
    t_bin, f_bin, err_bin = bin_folded_median(folded_lc, BIN_SIZE, xlim=xlim)

    plt.figure(figsize=(11, 5.5))
    plt.scatter(
        folded_lc.time.value,
        folded_lc.flux.value,
        c="silver",
        alpha=0.22,
        s=7,
        label="Data Semua Sektor TESS (QLP)",
    )
    plt.axhline(base_flux, color="gray", linestyle="-", alpha=0.4, lw=1)
    plt.axvline(0.0, color="blue", linestyle=":", alpha=0.7, lw=1.2, label="Transit Center (Fase 0)")
    plt.errorbar(
        t_bin,
        f_bin,
        yerr=err_bin,
        fmt="o-",
        color="crimson",
        lw=2.0,
        ms=4.2,
        capsize=2.5,
        label=f"Binned Median ({depth*1e6:.0f} +/- {depth_err*1e6:.0f} ppm, SNR {snr:.1f}σ)",
    )

    plt.xlim(xlim)
    plt.ylim(0.9975, 1.0020)
    plt.title(
        f"TOI-5603.01 Multi-Sector Phase Fold (P = {PERIOD:.5f} d, Depth = {depth*100:.4f}% +/- {depth_err*100:.4f}%)"
    )
    plt.xlabel("Waktu Relatif terhadap Transit Tengah (Hari)")
    plt.ylabel("Normalized Flux")
    plt.legend(loc="lower right", fontsize=9)
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()

    os.makedirs(os.path.dirname(OUTPUT_PLOT), exist_ok=True)
    plt.savefig(OUTPUT_PLOT, dpi=200)
    print(f"\n[v] Plot multi-sektor disimpan ke: {OUTPUT_PLOT}")
    plt.show()


if __name__ == "__main__":
    main()
