# Dashboard Aktivitas Gempa Bumi Indonesia dan Sekitarnya

Dashboard interaktif berbasis Streamlit untuk memantau dan menganalisis gempa bumi bermagnitudo 4.5 ke atas di wilayah Indonesia dan sekitarnya selama 3 tahun terakhir. Proyek ini dibuat sebagai tugas UAS.

Link dashboard: https://dashboardgempaindonesia-projek-kelompok3-ylsqcu6avhb5ln2qqde5nm.streamlit.app/

## Latar Belakang
Indonesia berada di jalur pertemuan lempeng tektonik sehingga gempa bumi sering terjadi. Dashboard ini membantu melihat pola frekuensi, kekuatan, kedalaman, dan sebaran lokasi gempa agar mudah dipahami oleh pembaca non-teknis.

## Sumber Data
Data diambil dari REST API USGS Earthquake Catalog (https://earthquake.usgs.gov/fdsnws/event/1/) dengan parameter:
- Kotak koordinat: lintang -11 sampai 6 dan bujur 95 sampai 141
- Magnitudo minimum: 4.5
- Rentang waktu: 3 tahun terakhir dari tanggal pengambilan data
- Tanggal pengambilan data: 27 November 2026

## Pembersihan Data
Proses ekstraksi dan pembersihan ada di `ekstraksi_data.py` dengan Pandas:
- Memilih kolom yang dipakai dan menangani missing values
- Menghapus baris duplikat
- Mengubah kolom waktu ke tipe datetime (format ISO8601)
- Membuat kolom turunan: tahun, bulan-tahun, wilayah utama, dan kategori kekuatan gempa
- Hasil disimpan ke `dataset.csv`

## Fitur Dashboard
- 3 kartu KPI: total kejadian, rata-rata magnitudo, magnitudo tertinggi
- 2 grafik interaktif: tren jumlah gempa per bulan dan jumlah gempa menurut kategori kekuatan
- Peta sebaran episenter
- 3 filter interaktif: rentang magnitudo, tahun kejadian, dan wilayah
- Ringkasan temuan utama dan tabel data detail
- Optimasi: `@st.cache_data`, `st.spinner`, penanganan error dengan `st.error`, dan `st.expander`

## Keterbatasan Data
- Data bersifat statis dan hanya potret pada tanggal pengambilan, tidak diperbarui otomatis.
- Rentang 3 tahun dihitung mundur dari tanggal pengambilan, sehingga data 2023 hanya mencakup sekitar satu bulan terakhir dan 2026 belum penuh satu tahun. Jumlah gempa antartahun tidak bisa dibandingkan langsung.
- Kolom wilayah diambil dari teks lokasi USGS. Kejadian yang lokasinya hanya berupa nama laut tanpa nama negara tidak ikut terhitung saat filter Indonesia dipakai.
- Kotak koordinat juga mencakup sebagian wilayah negara tetangga, sehingga filter wilayah disediakan.
- Waktu kejadian ditampilkan dalam UTC (WIB = UTC+7).

## Struktur File
- `app.py`: aplikasi dashboard Streamlit
- `ekstraksi_data.py`: pengambilan data dari API dan pembersihan data
- `dataset.csv`: data hasil pembersihan
- `requirements.txt`: daftar library

## Cara Menjalankan
1. Pasang library: `pip install -r requirements.txt`
2. (Opsional) Perbarui data: `python ekstraksi_data.py`
3. Jalankan dashboard: `python -m streamlit run app.py`

## Anggota Kelompok
- Faisal Syafiq Dilla (K1D025017)
- Zaneta Widhie Maheswari (K1D025061)
- Inas Nidaurrahma (K1D025080)
- Khalisa Irfani (K1D025093)
