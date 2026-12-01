import os
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt

# =============================================================
# KONFIGURASI TARGET: TOI-5603.01 (TIC 224293782)
# =============================================================
TARGET = "TIC 224293782"
PERIOD = 0.5736183          # Periode orbit [hari]
T0 = 2635.46355             # Epoch transit primer [BTJD = BJD - 2457000]
T_SEC = T0 + 0.5 * PERIOD   # Epoch gerhana sekunder (orbit sirkular, fase 0.5)
MASK_DURATION = 0.14        # Lebar masker transit/okultasi saat detrending [hari]
IN_ECLIPSE_HALF_WIN = 0.012 # Jendela pengukuran pusat transit/sekunder [+/- hari]
OOT_MIN = 0.08              # Batas dalam baseline out-of-eclipse [hari]
OOT_MAX = 0.18              # Batas luar baseline out-of-eclipse [hari]
FLATTEN_WINDOW_DAYS = 0.50  # Lebar jendela Savitzky-Golay fisik [hari] (~12 jam)
BIN_SIZE = 0.004            # Ukuran bin untuk visualisasi [hari] (~5.8 menit)
OUTPUT_PLOT = "plots/secondary_eclipse_test.png"


def detrend_per_sector_dual_mask(lc_collection, period, t0, t_sec, mask_duration, window_days):
    """
    Detrending per sektor dengan memasker BAIK transit primer (fase 0.0)
    MAUPUN jendela gerhana sekunder (fase 0.5) agar sinyal okultasi dangkal
    tidak ikut terhapus oleh filter Savitzky-Golay.
    """
    flat_sectors = []
    for lc in lc_collection:
        lc_clean = lc.remove_nans().normalize()
        flux_val = lc_clean.flux.value
        lc_clean = lc_clean[(flux_val > 0.95) & (flux_val < 1.05)]
        lc_clean = lc_clean.remove_outliers(sigma_lower=5, sigma_upper=3)

        if len(lc_clean) < 15:
            continue

        dt = np.nanmedian(np.diff(lc_clean.time.value))
        win_len = int(round(window_days / dt))
        if win_len % 2 == 0:
            win_len += 1
        win_len = max(win_len, 11)
        if win_len >= len(lc_clean):
            win_len = len(lc_clean) - 1 if len(lc_clean) % 2 == 0 else len(lc_clean) - 2

        mask_primary = lc_clean.create_transit_mask(
            period=period, transit_time=t0, duration=mask_duration
        )
        mask_secondary = lc_clean.create_transit_mask(
            period=period, transit_time=t_sec, duration=mask_duration
        )
        combined_mask = mask_primary | mask_secondary

        lc_flat = lc_clean.flatten(window_length=win_len, mask=combined_mask)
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


def measure_dip(folded_lc, in_half_win, oot_min, oot_max):
    """
    Mengukur kedalaman penurunan fluks (baseline - in_window) berbasis median + error bar.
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
    return depth, depth_err, snr, med_oot, n_in


def bin_folded_median(folded_lc, bin_size, xlim=(-0.15, 0.15)):
    """
    Binning berbasis median dan error bar tiap bin untuk visualisasi.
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
    print(f"1. Mengunduh data multi-sektor {TARGET} (QLP)...")
    search = lk.search_lightcurve(TARGET, mission="TESS", author="QLP")
    lc_collection = search.download_all()

    print("2. Detrending per sektor dengan dual mask (fase 0.0 & fase 0.5)...")
    lc_flat = detrend_per_sector_dual_mask(
        lc_collection,
        period=PERIOD,
        t0=T0,
        t_sec=T_SEC,
        mask_duration=MASK_DURATION,
        window_days=FLATTEN_WINDOW_DAYS,
    )

    # 3. Phase folding untuk Primary Transit (fase 0.0) dan Secondary Eclipse (fase 0.5)
    folded_primary = lc_flat.fold(period=PERIOD, epoch_time=T0)
    folded_secondary = lc_flat.fold(period=PERIOD, epoch_time=T_SEC)

    # 4. Pengukuran kuantitatif + batas atas 3-sigma
    d_pri, e_pri, snr_pri, base_pri, n_pri = measure_dip(
        folded_primary, IN_ECLIPSE_HALF_WIN, OOT_MIN, OOT_MAX
    )
    d_sec, e_sec, snr_sec, base_sec, n_sec = measure_dip(
        folded_secondary, IN_ECLIPSE_HALF_WIN, OOT_MIN, OOT_MAX
    )

    # Batas atas 3-sigma kedalaman gerhana sekunder (konservatif: max(d_sec, 0) + 3 * sigma)
    upper_limit_3sig = max(d_sec, 0.0) + 3.0 * e_sec
    pure_3sig_sensitivity = 3.0 * e_sec

    print("\n--- HASIL PEMERIKSAAN GERHANA SEKUNDER (FASE 0.5) ---")
    print(f"Primary Transit (Fase 0.0, N={n_pri:4d})   : {d_pri*100:.4f}% +/- {e_pri*100:.4f}%  ({d_pri*1e6:.1f} +/- {e_pri*1e6:.1f} ppm, SNR = {snr_pri:.1f} sigma)")
    print(f"Secondary Eclipse (Fase 0.5, N={n_sec:4d}) : {d_sec*100:+.4f}% +/- {e_sec*100:.4f}%  ({d_sec*1e6:+.1f} +/- {e_sec*1e6:.1f} ppm, SNR = {snr_sec:+.2f} sigma)")
    print(f"Sensitivitas 3-sigma (3 * err)        : {pure_3sig_sensitivity*100:.4f}% ({pure_3sig_sensitivity*1e6:.1f} ppm)")
    print(f"Batas Atas 3-sigma (Konservatif)      : < {upper_limit_3sig*100:.4f}% (< {upper_limit_3sig*1e6:.1f} ppm)")
    print("Referensi Emisi Termal TESS (~786 nm) : ~79 ppm (redistribusi penuh) s.d. ~229 ppm (tanpa redistribusi)")

    if snr_sec < 3.0:
        print("Kesimpulan Vetting                    : TIDAK TERDETEKSI (< 3 sigma) - menyingkirkan pendamping bintang bermassa rendah yang terang.")
    else:
        print("Kesimpulan Vetting                    : TERDETEKSI PENURUNAN (>= 3 sigma) - perlu evaluasi emisi termal vs eclipsing binary!")

    # 5. Visualisasi berdampingan dengan error bar dan garis batas 3-sigma
    xlim = (-0.14, 0.14)
    t_p, f_p, err_p = bin_folded_median(folded_primary, BIN_SIZE, xlim=xlim)
    t_s, f_s, err_s = bin_folded_median(folded_secondary, BIN_SIZE, xlim=xlim)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), sharey=True)

    # Panel Kiri: Primary Transit
    ax1.scatter(folded_primary.time.value, folded_primary.flux.value, c="lightgray", alpha=0.22, s=6)
    ax1.axhline(base_pri, color="gray", linestyle="-", alpha=0.4, lw=1)
    ax1.axvline(0.0, color="blue", linestyle=":", alpha=0.7, lw=1.2, label="Transit Center (Phase 0.0)")
    ax1.errorbar(
        t_p, f_p, yerr=err_p, fmt="o-", color="crimson", lw=1.8, ms=4, capsize=2.5,
        label=f"Binned Median ({d_pri*1e6:.0f} +/- {e_pri*1e6:.0f} ppm)"
    )
    ax1.set_xlim(xlim)
    ax1.set_ylim(0.9975, 1.0020)
    ax1.set_title("Primary Transit (Phase 0.0)")
    ax1.set_xlabel("Waktu Relatif (Hari)")
    ax1.set_ylabel("Normalized Flux")
    ax1.legend(loc="lower right", fontsize=9)
    ax1.grid(True, linestyle="--", alpha=0.35)

    # Panel Kanan: Secondary Eclipse + Garis Batas 3-Sigma
    ax2.scatter(folded_secondary.time.value, folded_secondary.flux.value, c="lightgray", alpha=0.22, s=6)
    ax2.axhline(base_sec, color="gray", linestyle="-", alpha=0.4, lw=1)
    ax2.axhline(
        base_sec - upper_limit_3sig, color="darkorange", linestyle="--", lw=1.6,
        label=f"3-sigma Upper Limit (< {upper_limit_3sig*1e6:.0f} ppm)"
    )
    ax2.axvline(0.0, color="purple", linestyle=":", alpha=0.7, lw=1.2, label="Secondary Center (Phase 0.5)")
    ax2.errorbar(
        t_s, f_s, yerr=err_s, fmt="o-", color="forestgreen", lw=1.8, ms=4, capsize=2.5,
        label=f"Binned Median ({d_sec*1e6:+.0f} +/- {e_sec*1e6:.0f} ppm)"
    )
    ax2.set_xlim(xlim)
    ax2.set_title("Secondary Eclipse Check (Phase 0.5)")
    ax2.set_xlabel("Waktu Relatif (Hari)")
    ax2.legend(loc="lower right", fontsize=9)
    ax2.grid(True, linestyle="--", alpha=0.35)

    plt.suptitle(
        f"Secondary Eclipse Vetting - TOI-5603.01 (3-sigma Limit < {upper_limit_3sig*1e6:.0f} ppm)",
        fontsize=12.5,
    )
    plt.tight_layout()

    os.makedirs(os.path.dirname(OUTPUT_PLOT), exist_ok=True)
    plt.savefig(OUTPUT_PLOT, dpi=200)
    print(f"\n[v] Plot disimpan ke: {OUTPUT_PLOT}")
    plt.show()


if __name__ == "__main__":
    main()
