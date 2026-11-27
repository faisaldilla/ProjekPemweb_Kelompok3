from datetime import date, timedelta

import pandas as pd

# 1. EKSTRAKSI DATA DARI REST API USGS (3 tahun terakhir, kotak koordinat Indonesia)
akhir = date.today()
awal = akhir - timedelta(days=3 * 365)

url = (
    "https://earthquake.usgs.gov/fdsnws/event/1/query"
    "?format=csv"
    f"&starttime={awal}&endtime={akhir}"
    "&minlatitude=-11&maxlatitude=6"
    "&minlongitude=95&maxlongitude=141"
    "&minmagnitude=4.5"
    "&orderby=time"
)

try:
    print("Sedang mengambil data dari USGS, mohon tunggu...")
    df = pd.read_csv(url)
    print("Jumlah baris mentah:", len(df))
    print("Kolom asli:", df.columns.tolist())

    # 2. PEMBERSIHAN DATA
    kolom_penting = ["time", "latitude", "longitude", "depth", "mag", "place", "magType"]
    df_clean = df[kolom_penting].copy()

    # Missing values dan duplikat
    print("\nMissing values sebelum dibersihkan:\n", df_clean.isna().sum())
    df_clean = df_clean.dropna(subset=["time", "latitude", "longitude", "mag"])
    df_clean["place"] = df_clean["place"].fillna("Tidak diketahui")
    jumlah_duplikat = df_clean.duplicated().sum()
    print("\nJumlah baris duplikat:", jumlah_duplikat)
    df_clean = df_clean.drop_duplicates()

    # Format waktu dan kolom turunan
    df_clean["time"] = pd.to_datetime(df_clean["time"], format="ISO8601")
    df_clean["tahun"] = df_clean["time"].dt.year
    df_clean["bulan_tahun"] = df_clean["time"].dt.strftime("%Y-%m")

    # Ambil bagian setelah koma terakhir pada kolom place
    df_clean["wilayah_utama"] = df_clean["place"].apply(
        lambda x: x.split(",")[-1].strip() if "," in x else x
    )

    # Kategori kekuatan gempa
    def kategori_gempa(mag):
        if mag < 5.0:
            return "Ringan (4.5 - 4.9)"
        elif mag < 6.0:
            return "Sedang (5.0 - 5.9)"
        else:
            return "Kuat (>= 6.0)"

    df_clean["kategori"] = df_clean["mag"].apply(kategori_gempa)

    # Simpan hasil
    df_clean.to_csv("dataset.csv", index=False)

    print("\nJumlah baris setelah dibersihkan:", len(df_clean))
    print("\n15 nilai wilayah_utama terbanyak:")
    print(df_clean["wilayah_utama"].value_counts().head(15))
    print("\nSUKSES! File dataset.csv sudah tersimpan.")

except Exception as e:
    print(f"Terjadi kesalahan: {e}")