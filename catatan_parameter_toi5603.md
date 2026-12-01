# Laporan Karakterisasi Fisis: TOI-5603.01

- **ID Katalog:** TIC 224293782
- **Periode Orbit:** 0.5736183 hari (~13.77 jam)
- **Kedalaman Transit:** 0.067%
- **Massa Bintang ($M_*$):** 1.43 $M_\odot$ (TIC v8.2 / FITS Header)
- **Radius Bintang ($R_*$):** 2.11755 $R_\odot$ (TIC v8.2 / FITS Header)
- **Suhu Bintang ($T_{\text{eff}}$):** 6711.93 K

## Tabel Parameter Turunan

| Kategori | Parameter | Simbol | Nilai | Satuan | Keterangan |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Geometri | Rasio Radius | `Rp / R*` | 0.02588 | - | Akar dari kedalaman transit |
| Geometri | Radius Planet (Bumi) | `Rp` | 5.98 | R_Earth | Ukuran relatif thd Bumi |
| Geometri | Radius Planet (Jupiter) | `Rp` | 0.533 | R_Jup | Kelas Sub-Saturn / Neptunian |
| Massa | Massa Teoretis (Bumi) | `Mp` | 29.89 | M_Earth | Inversi Chen & Kipping (2017) |
| Massa | Massa Teoretis (Jupiter) | `Mp` | 0.0940 | M_Jup | Perkiraan massa analitis |
| Massa | Densitas Rata-rata Planet | `rho_p` | 0.77 | g/cm^3 | Dari Rp dan Mp teoretis |
| Orbit | Sumbu Semi-Mayor | `a` | 0.01522 | AU | Hukum III Kepler eksak |
| Orbit | Jarak ke Pusat Bintang | `a` | 2,277,197 | km | Orbit sangat rapat (USP) |
| Orbit | Sumbu Semi-Mayor Terskala | `a / R*` | 1.546 | - | Rasio jarak orbit thd radius bintang |
| Orbit | Durasi Transit Maksimum (b=0) | `T_14,max` | 3.18 | jam | Batas atas durasi transit sirkular |
| Pasang Surut | Batas Roche Fluida | `a_Roche` | 2,341,119 | km | Setara 0.01565 AU (1.59 R*) |
| Pasang Surut | Rasio Stabilitas Roche | `a / a_Roche` | 0.973 | - | Di dalam batas Roche fluida (a < a_Roche) |
| Pasang Surut | Densitas Min. Stabilitas Roche | `rho_min` | 0.84 | g/cm^3 | Densitas minimum agar a >= a_Roche |
| Spektroskopi | Semi-Amplitudo RV (Eksak) | `K` | 18.12 | m/s | Orbit sirkular (aproksimasi: 18.10 m/s) |
| Termal | Insolasi Relatif | `S` | 35,237 | S_Earth | Fluks radiasi dibanding Bumi |
| Termal | Temperatur Ekuilibrium (A=0) | `Teq` | 3817 | Kelvin | Model albedo nol & redistribusi penuh |
| Termal | Temperatur Ekuilibrium (A=0.3) | `Teq` | 3492 | Kelvin | Model albedo atmosferik tipikal |

> *Catatan Stabilitas Pasang Surut:* Dengan asumsi relasi massa-radius Chen & Kipping (2017), rasio $a / a_{\text{Roche}} = 0.973$ ($\rho_p \approx 0.77\text{ g/cm}^3$ vs. $\rho_{\min} \approx 0.84\text{ g/cm}^3$). Jika kandidat ini benar-benar planet, densitas aslinya harus lebih tinggi dari estimasi empiris tersebut, atau radius planet/bintang lebih kecil dari nilai katalog awal.
