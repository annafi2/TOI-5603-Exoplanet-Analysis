import math
import csv

# =============================================================
# KONSTANTA ASTROFISIKA (IAU 2015 / CODATA)
# =============================================================
G = 6.67430e-11          # Konstanta gravitasi [m^3 kg^-1 s^-2]
M_SUN = 1.98847e30       # Massa Matahari [kg]
R_SUN_KM = 695700.0      # Radius nominal Matahari [km]
M_EARTH = 5.9722e24      # Massa Bumi [kg]
R_EARTH_KM = 6378.1      # Radius ekuatorial nominal Bumi [km]
M_JUP = 1.89813e27       # Massa Jupiter [kg]
R_JUP_KM = 71492.0       # Radius ekuatorial nominal Jupiter [km]
AU_KM = 149597870.7      # 1 Astronomical Unit [km]
SEC_PER_DAY = 86400.0    # Detik dalam 1 hari
DAYS_PER_YEAR = 365.25   # Hari dalam 1 tahun Julian
T_SUN = 5778.0           # Temperatur efektif Matahari [K]


def hitung_dan_ekspor_eksoplanet(
    nama_planet,
    tic_id,
    period_hari,
    depth_fraction,
    r_star_surya,
    teff_star,
    m_star_surya,
    sin_i=1.0,
    export_dir="."
):
    """
    Menghitung parameter fisis, orbital, kecepatan radial (RV), dan stabilitas
    pasang surut (batas Roche) eksoplanet, lalu mengekspor hasilnya ke CSV dan Markdown.
    """
    # ---------------------------------------------------------
    # 1. GEOMETRI TRANSIT & RADIUS PLANET
    # ---------------------------------------------------------
    rp_over_rstar = math.sqrt(depth_fraction)
    rp_surya = r_star_surya * rp_over_rstar
    rp_km = rp_surya * R_SUN_KM
    rp_bumi = rp_km / R_EARTH_KM
    rp_jupiter = rp_km / R_JUP_KM

    # ---------------------------------------------------------
    # 2. ESTIMASI MASSA TEORETIS & DENSITAS
    #    Inversi rezim Neptunian Chen & Kipping (2017):
    #    R / 1.23 R_Earth = (M / 2.04 M_Earth)^0.589
    # ---------------------------------------------------------
    mp_bumi = 2.04 * ((rp_bumi / 1.23) ** (1.0 / 0.589))
    mp_kg = mp_bumi * M_EARTH
    mp_jupiter = mp_kg / M_JUP

    # Densitas rata-rata planet [g/cm^3]
    rp_cm = rp_km * 1e5
    mp_g = mp_kg * 1e3
    rho_planet_cgs = mp_g / ((4.0 / 3.0) * math.pi * (rp_cm ** 3))

    # ---------------------------------------------------------
    # 3. PARAMETER ORBIT (HUKUM III KEPLER EKSAK) & a / R*
    # ---------------------------------------------------------
    p_sec = period_hari * SEC_PER_DAY
    period_tahun = period_hari / DAYS_PER_YEAR
    m_star_kg = m_star_surya * M_SUN

    a_m = ((G * (m_star_kg + mp_kg) * (p_sec ** 2)) / (4.0 * (math.pi ** 2))) ** (1.0 / 3.0)
    a_km = a_m / 1000.0
    a_au = a_km / AU_KM

    r_star_km = r_star_surya * R_SUN_KM
    a_over_rstar = a_km / r_star_km

    # Durasi transit maksimum (orbit sirkular, impact parameter b = 0)
    sin_arg = min((r_star_km + rp_km) / a_km, 1.0)
    t_dur_max_hari = (period_hari / math.pi) * math.asin(sin_arg)
    t_dur_max_jam = t_dur_max_hari * 24.0

    # ---------------------------------------------------------
    # 4. STABILITAS PASANG SURUT (BATAS ROCHE FLUIDA)
    #    a_Roche = 2.44 * R_p * (M_* / M_p)^(1/3)
    # ---------------------------------------------------------
    a_roche_km = 2.44 * rp_km * ((m_star_kg / mp_kg) ** (1.0 / 3.0))
    a_roche_au = a_roche_km / AU_KM
    a_roche_over_rstar = a_roche_km / r_star_km
    rasio_a_roche = a_km / a_roche_km

    # Densitas minimum agar planet bertahan di luar batas Roche fluida pada periode P
    # (Rappaport et al. 2013): rho_min = 3 * pi * (2.44)^3 / (G * P^2)
    rho_min_kg_m3 = (3.0 * math.pi * (2.44 ** 3)) / (G * (p_sec ** 2))
    rho_min_cgs = rho_min_kg_m3 / 1000.0

    status_roche = (
        "Stabil (a >= a_Roche)"
        if rasio_a_roche >= 1.0
        else "Di dalam batas Roche fluida (a < a_Roche)"
    )

    # ---------------------------------------------------------
    # 5. SEMI-AMPLITUDO KECEPATAN RADIAL (RV, e = 0)
    #    Prinsip pertama: K = (2*pi*G / P)^(1/3) * (Mp*sin i) / (M* + Mp)^(2/3)
    #    Setara dengan ~203.1 m/s * (P/1 d)^(-1/3) * (Mp/Mjup) * (M*/Msun)^(-2/3)
    # ---------------------------------------------------------
    k_rv = ((2.0 * math.pi * G / p_sec) ** (1.0 / 3.0)) * (
        (mp_kg * sin_i) / ((m_star_kg + mp_kg) ** (2.0 / 3.0))
    )

    # Verifikasi dengan rumus aproksimasi (P dalam tahun, konstanta 28.4 m/s)
    k_rv_approx = (
        28.4
        * (period_tahun ** (-1.0 / 3.0))
        * (mp_jupiter * sin_i)
        * (m_star_surya ** (-2.0 / 3.0))
    )

    # ---------------------------------------------------------
    # 6. RADIASI & TEMPERATUR EKUILIBRIUM
    # ---------------------------------------------------------
    teq_a0 = teff_star * math.sqrt(r_star_km / (2.0 * a_km))
    teq_a03 = teq_a0 * ((1.0 - 0.3) ** 0.25)

    l_star = (r_star_surya ** 2) * ((teff_star / T_SUN) ** 4)
    insolasi = l_star / (a_au ** 2)

    # ---------------------------------------------------------
    # 7. STRUKTUR DATA TABEL
    # ---------------------------------------------------------
    tabel_data = [
        ["Geometri", "Rasio Radius", "Rp / R*", f"{rp_over_rstar:.5f}", "-", "Akar dari kedalaman transit"],
        ["Geometri", "Radius Planet (Bumi)", "Rp", f"{rp_bumi:.2f}", "R_Earth", "Ukuran relatif thd Bumi"],
        ["Geometri", "Radius Planet (Jupiter)", "Rp", f"{rp_jupiter:.3f}", "R_Jup", "Kelas Sub-Saturn / Neptunian"],
        ["Massa", "Massa Teoretis (Bumi)", "Mp", f"{mp_bumi:.2f}", "M_Earth", "Inversi Chen & Kipping (2017)"],
        ["Massa", "Massa Teoretis (Jupiter)", "Mp", f"{mp_jupiter:.4f}", "M_Jup", "Perkiraan massa analitis"],
        ["Massa", "Densitas Rata-rata Planet", "rho_p", f"{rho_planet_cgs:.2f}", "g/cm^3", "Dari Rp dan Mp teoretis"],
        ["Orbit", "Sumbu Semi-Mayor", "a", f"{a_au:.5f}", "AU", "Hukum III Kepler eksak"],
        ["Orbit", "Jarak ke Pusat Bintang", "a", f"{a_km:,.0f}", "km", "Orbit sangat rapat (USP)"],
        ["Orbit", "Sumbu Semi-Mayor Terskala", "a / R*", f"{a_over_rstar:.3f}", "-", "Rasio jarak orbit thd radius bintang"],
        ["Orbit", "Durasi Transit Maksimum (b=0)", "T_14,max", f"{t_dur_max_jam:.2f}", "jam", "Batas atas durasi transit sirkular"],
        ["Pasang Surut", "Batas Roche Fluida", "a_Roche", f"{a_roche_km:,.0f}", "km", f"Setara {a_roche_au:.5f} AU ({a_roche_over_rstar:.2f} R*)"],
        ["Pasang Surut", "Rasio Stabilitas Roche", "a / a_Roche", f"{rasio_a_roche:.3f}", "-", status_roche],
        ["Pasang Surut", "Densitas Min. Stabilitas Roche", "rho_min", f"{rho_min_cgs:.2f}", "g/cm^3", "Densitas minimum agar a >= a_Roche"],
        ["Spektroskopi", "Semi-Amplitudo RV (Eksak)", "K", f"{k_rv:.2f}", "m/s", f"Orbit sirkular (aproksimasi: {k_rv_approx:.2f} m/s)"],
        ["Termal", "Insolasi Relatif", "S", f"{insolasi:,.0f}", "S_Earth", "Fluks radiasi dibanding Bumi"],
        ["Termal", "Temperatur Ekuilibrium (A=0)", "Teq", f"{teq_a0:.0f}", "Kelvin", "Model albedo nol & redistribusi penuh"],
        ["Termal", "Temperatur Ekuilibrium (A=0.3)", "Teq", f"{teq_a03:.0f}", "Kelvin", "Model albedo atmosferik tipikal"],
    ]

    # Cetak ringkasan ke terminal
    print(f"\n=== HASIL KARAKTERISASI FISIS: {nama_planet} (TIC {tic_id}) ===")
    print(f"Radius Planet     : {rp_bumi:.2f} R_Earth ({rp_jupiter:.3f} R_Jup)")
    print(f"Massa Teoretis    : {mp_bumi:.2f} M_Earth ({mp_jupiter:.4f} M_Jup) | rho_p = {rho_planet_cgs:.2f} g/cm^3")
    print(f"Orbit             : a = {a_au:.5f} AU ({a_km:,.0f} km) | a/R* = {a_over_rstar:.3f}")
    print(f"Batas Roche       : a_Roche = {a_roche_km:,.0f} km ({a_roche_over_rstar:.2f} R*) | a/a_Roche = {rasio_a_roche:.3f}")
    print(f"Status Roche      : {status_roche} (rho_min = {rho_min_cgs:.2f} g/cm^3)")
    print(f"Semi-Amplitudo RV : K = {k_rv:.2f} m/s (aproksimasi 28.4/P_yr: {k_rv_approx:.2f} m/s)")
    print(f"Termal            : Teq (A=0) = {teq_a0:.0f} K | Insolasi = {insolasi:,.0f} S_Earth")

    # ---------------------------------------------------------
    # 8. EKSPOR KE CSV
    # ---------------------------------------------------------
    nama_csv = f"{export_dir}/parameter_fisis_toi5603.csv"
    with open(nama_csv, mode="w", newline="", encoding="utf-8") as f_csv:
        writer = csv.writer(f_csv)
        writer.writerow(["Kategori", "Parameter", "Simbol", "Nilai", "Satuan", "Keterangan"])
        writer.writerows(tabel_data)
    print(f"\n[v] Berhasil mengekspor tabel ke CSV : {nama_csv}")

    # ---------------------------------------------------------
    # 9. EKSPOR KE MARKDOWN
    # ---------------------------------------------------------
    nama_md = f"{export_dir}/catatan_parameter_toi5603.md"
    with open(nama_md, mode="w", encoding="utf-8") as f_md:
        f_md.write(f"# Laporan Karakterisasi Fisis: {nama_planet}\n\n")
        f_md.write(f"- **ID Katalog:** TIC {tic_id}\n")
        f_md.write(f"- **Periode Orbit:** {period_hari} hari (~{period_hari * 24:.2f} jam)\n")
        f_md.write(f"- **Kedalaman Transit:** {depth_fraction * 100:.3f}%\n")
        f_md.write(f"- **Massa Bintang ($M_*$):** {m_star_surya} $M_\\odot$ (TIC v8.2 / FITS Header)\n")
        f_md.write(f"- **Radius Bintang ($R_*$):** {r_star_surya} $R_\\odot$ (TIC v8.2 / FITS Header)\n")
        f_md.write(f"- **Suhu Bintang ($T_{{\\text{{eff}}}}$):** {teff_star:.2f} K\n\n")
        f_md.write("## Tabel Parameter Turunan\n\n")

        f_md.write("| Kategori | Parameter | Simbol | Nilai | Satuan | Keterangan |\n")
        f_md.write("| :--- | :--- | :---: | :---: | :---: | :--- |\n")

        for kat, param, symb, val, unit, note in tabel_data:
            f_md.write(f"| {kat} | {param} | `{symb}` | {val} | {unit} | {note} |\n")

        f_md.write(
            f"\n> *Catatan Stabilitas Pasang Surut:* Dengan asumsi relasi massa-radius Chen & Kipping (2017), "
            f"rasio $a / a_{{\\text{{Roche}}}} = {rasio_a_roche:.3f}$ ($\\rho_p \\approx {rho_planet_cgs:.2f}\\text{{ g/cm}}^3$ "
            f"vs. $\\rho_{{\\min}} \\approx {rho_min_cgs:.2f}\\text{{ g/cm}}^3$). Jika kandidat ini benar-benar planet, "
            f"densitas aslinya harus lebih tinggi dari estimasi empiris tersebut, atau radius planet/bintang lebih kecil "
            f"dari nilai katalog awal.\n"
        )

    print(f"[v] Berhasil mengekspor catatan ke MD  : {nama_md}\n")


# =============================================================
# EKSEKUSI DATA TOI-5603.01 (PARAMETER BINTANG DARI HEADER FITS TIC v8.2)
# =============================================================
if __name__ == "__main__":
    hitung_dan_ekspor_eksoplanet(
        nama_planet="TOI-5603.01",
        tic_id="224293782",
        period_hari=0.5736183,
        depth_fraction=0.00067,
        r_star_surya=2.11755,
        teff_star=6711.93,
        m_star_surya=1.43,
    )