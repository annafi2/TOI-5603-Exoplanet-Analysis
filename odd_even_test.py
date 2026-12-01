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
OUTPUT_PLOT = "plots/odd_even_test.png"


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
    Mengukur kedalaman transit berbasis median fluks in-transit terhadap baseline
    out-of-transit beserta ketidakpastiannya (error bar).
    """
    t = folded_lc.time.value
    f = folded_lc.flux.value

    in_mask = np.abs(t) <= in_half_win
    oot_mask = (np.abs(t) >= oot_min) & (np.abs(t) <= oot_max)

    med_in, err_in, n_in = robust_median_stats(f[in_mask])
    med_oot, err_oot, n_oot = robust_median_stats(f[oot_mask])

    depth = med_oot - med_in
    depth_err = np.sqrt(err_in**2 + err_oot**2)
    return depth, depth_err, med_in, med_oot, n_in, n_oot


def bin_folded_median(folded_lc, bin_size, xlim=(-0.15, 0.15)):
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
    print(f"1. Mengunduh data multi-sektor {TARGET} (QLP)...")
    search = lk.search_lightcurve(TARGET, mission="TESS", author="QLP")
    lc_collection = search.download_all()

    print("2. Detrending per sektor dengan transit mask (adaptif cadence)...")
    lc_flat = detrend_per_sector(
        lc_collection,
        period=PERIOD,
        t0=T0,
        mask_duration=MASK_DURATION,
        window_days=FLATTEN_WINDOW_DAYS,
    )

    # 3. Pisahkan transit genap (Even) dan ganjil (Odd) berdasarkan indeks siklus N
    time_val = lc_flat.time.value
    transit_number = np.round((time_val - T0) / PERIOD).astype(int)

    lc_even = lc_flat[transit_number % 2 == 0]
    lc_odd = lc_flat[transit_number % 2 != 0]

    print("3. Melipat kurva cahaya (phase folding) kelompok genap dan ganjil...")
    folded_even = lc_even.fold(period=PERIOD, epoch_time=T0)
    folded_odd = lc_odd.fold(period=PERIOD, epoch_time=T0)

    # 4. Pengukuran kedalaman transit berbasis median + error bar
    d_even, e_even, _, _, n_in_e, _ = measure_transit_depth(
        folded_even, IN_TRANSIT_HALF_WIN, OOT_MIN, OOT_MAX
    )
    d_odd, e_odd, _, _, n_in_o, _ = measure_transit_depth(
        folded_odd, IN_TRANSIT_HALF_WIN, OOT_MIN, OOT_MAX
    )

    diff_depth = d_even - d_odd
    diff_err = np.sqrt(e_even**2 + e_odd**2)
    sigma_diff = abs(diff_depth) / diff_err if diff_err > 0 else np.nan
    ratio_depth = (d_odd / d_even) if d_even > 0 else np.nan

    print("\n--- HASIL ODD-EVEN TRANSIT DEPTH TEST (MEDIAN + ERROR BAR) ---")
    print(f"Even Transits (N_in={n_in_e:4d}) : {d_even*100:.4f}% +/- {e_even*100:.4f}%  ({d_even*1e6:.1f} +/- {e_even*1e6:.1f} ppm)")
    print(f"Odd  Transits (N_in={n_in_o:4d}) : {d_odd*100:.4f}% +/- {e_odd*100:.4f}%  ({d_odd*1e6:.1f} +/- {e_odd*1e6:.1f} ppm)")
    print(f"Selisih (Even - Odd)     : {diff_depth*100:+.4f}% +/- {diff_err*100:.4f}%  ({diff_depth*1e6:+.1f} +/- {diff_err*1e6:.1f} ppm)")
    print(f"Signifikansi Perbedaan   : {sigma_diff:.2f} sigma")
    print(f"Rasio Kedalaman (O / E)  : {ratio_depth:.3f}")
    if sigma_diff < 3.0:
        print("Kesimpulan Vetting       : KONSISTEN (< 3 sigma) - tidak ada indikasi bintang ganda tak simetris.")
    else:
        print("Kesimpulan Vetting       : PERBEDAAN SIGNIFIKAN (>= 3 sigma) - indikasi potensi eclipsing binary!")

    # 5. Binning berbasis median + error bar untuk plot
    xlim = (-0.14, 0.14)
    t_e, f_e, err_e = bin_folded_median(folded_even, BIN_SIZE, xlim=xlim)
    t_o, f_o, err_o = bin_folded_median(folded_odd, BIN_SIZE, xlim=xlim)

    plt.figure(figsize=(11, 5.5))
    plt.axhline(1.0, color="gray", linestyle="-", alpha=0.35, lw=1)
    plt.axvline(0.0, color="gray", linestyle=":", alpha=0.7, lw=1.2)
    plt.axvspan(
        -IN_TRANSIT_HALF_WIN, IN_TRANSIT_HALF_WIN, color="gold", alpha=0.12,
        label=f"Jendela Ukur Median (+/- {IN_TRANSIT_HALF_WIN} d)"
    )

    plt.errorbar(
        t_e, f_e, yerr=err_e, fmt="o-", color="dodgerblue", lw=1.8, ms=4, capsize=2.5, alpha=0.9,
        label=f"Even Transits: {d_even*1e6:.0f} +/- {e_even*1e6:.0f} ppm"
    )
    plt.errorbar(
        t_o, f_o, yerr=err_o, fmt="s--", color="crimson", lw=1.8, ms=4, capsize=2.5, alpha=0.85,
        label=f"Odd Transits: {d_odd*1e6:.0f} +/- {e_odd*1e6:.0f} ppm"
    )

    plt.xlim(xlim)
    plt.ylim(0.9975, 1.0020)
    plt.title(
        f"Odd-Even Transit Depth Test - TOI-5603.01 (Delta = {abs(diff_depth)*1e6:.0f} +/- {diff_err*1e6:.0f} ppm, {sigma_diff:.2f} sigma)"
    )
    plt.xlabel("Waktu Relatif terhadap Transit Tengah (Hari)")
    plt.ylabel("Normalized Flux")
    plt.legend(loc="lower right", fontsize=9)
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()

    os.makedirs(os.path.dirname(OUTPUT_PLOT), exist_ok=True)
    plt.savefig(OUTPUT_PLOT, dpi=200)
    print(f"\n[v] Plot disimpan ke: {OUTPUT_PLOT}")
    plt.show()


if __name__ == "__main__":
    main()
