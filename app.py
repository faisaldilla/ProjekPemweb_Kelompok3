import pandas as pd
import plotly.express as px
import streamlit as st

# ---------- Konfigurasi halaman ----------
st.set_page_config(page_title="Dashboard Seismik Indonesia", page_icon="🌋", layout="wide")

# Palet 60-30-10: latar netral 60%, kartu putih 30%, aksen merah 10%
st.markdown(
    """
    <style>
    .stApp { background-color: #F4F5F7; }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #E63946;
        padding: 16px 20px;
        border-radius: 10px;
    }
    div[data-testid="stMetricValue"] { color: #E63946; font-weight: 700; }
    .kartu-insight {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 18px 22px;
        border-radius: 10px;
        line-height: 1.7;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Pemuatan data dengan cache ----------
@st.cache_data
def muat_data(path):
    data = pd.read_csv(path)
    data["time"] = pd.to_datetime(data["time"], format="ISO8601")
    return data


st.title("🌋 Dashboard Aktivitas Gempa Bumi Indonesia dan Sekitarnya")
st.caption("Gempa bermagnitudo 4.5 ke atas selama 3 tahun terakhir (data USGS). Secara default hanya menampilkan wilayah Indonesia, wilayah lain bisa ditambahkan lewat filter.")

try:
    with st.spinner("Memuat data gempa..."):
        df = muat_data("dataset.csv")
except FileNotFoundError:
    st.error("File dataset.csv tidak ditemukan. Pastikan file berada satu folder dengan app.py.")
    st.stop()
except Exception as e:
    st.error(f"Terjadi kesalahan saat memuat data: {e}")
    st.stop()

# ---------- Filter interaktif (sidebar) ----------
st.sidebar.header("Filter Data")

mag_min = float(df["mag"].min())
mag_max = float(df["mag"].max())
rentang_mag = st.sidebar.slider(
    "Rentang magnitudo", min_value=mag_min, max_value=mag_max, value=(mag_min, mag_max), step=0.1
)

daftar_tahun = sorted(df["tahun"].unique())
pilih_tahun = st.sidebar.multiselect("Tahun kejadian", daftar_tahun, default=daftar_tahun)

daftar_wilayah = df["wilayah_utama"].value_counts().index.tolist()
default_wilayah = ["Indonesia"] if "Indonesia" in daftar_wilayah else daftar_wilayah[:5]
pilih_wilayah = st.sidebar.multiselect("Wilayah", daftar_wilayah, default=default_wilayah)

df_f = df[
    (df["mag"] >= rentang_mag[0])
    & (df["mag"] <= rentang_mag[1])
    & (df["tahun"].isin(pilih_tahun))
    & (df["wilayah_utama"].isin(pilih_wilayah))
]

if df_f.empty:
    st.warning("Tidak ada data yang cocok dengan kombinasi filter ini.")
    st.stop()

# ---------- Bagian 1: KPI ----------
st.subheader("Ringkasan Utama")
k1, k2, k3 = st.columns(3)

idx_kuat = df_f["mag"].idxmax()
k1.metric("Total kejadian gempa", f"{len(df_f):,}")
k2.metric("Rata-rata magnitudo", f"{df_f['mag'].mean():.2f} M")
k3.metric("Magnitudo tertinggi", f"{df_f.loc[idx_kuat, 'mag']:.1f} M")

st.write("")

# ---------- Bagian 2: Grafik ----------
st.subheader("Tren dan Sebaran")
g1, g2 = st.columns(2)

with g1:
    tren = df_f.groupby("bulan_tahun").size().reset_index(name="jumlah")
    fig_tren = px.line(
        tren, x="bulan_tahun", y="jumlah", markers=True,
        title="Jumlah gempa per bulan", color_discrete_sequence=["#E63946"],
    )
    fig_tren.update_layout(xaxis_title="Bulan", yaxis_title="Jumlah kejadian", plot_bgcolor="white")
    st.plotly_chart(fig_tren, width="stretch")

with g2:
    kat = df_f["kategori"].value_counts().reset_index()
    kat.columns = ["kategori", "jumlah"]
    fig_kat = px.bar(
        kat, x="kategori", y="jumlah",
        title="Jumlah gempa menurut kategori kekuatan", color_discrete_sequence=["#457B9D"],
    )
    fig_kat.update_layout(xaxis_title="Kategori", yaxis_title="Jumlah kejadian", plot_bgcolor="white")
    st.plotly_chart(fig_kat, width="stretch")

st.write("")
st.subheader("Peta Episenter")
fig_peta = px.scatter_map(
    df_f, lat="latitude", lon="longitude", color="mag", size="mag",
    hover_name="place", hover_data={"time": True, "depth": True},
    color_continuous_scale="OrRd", zoom=3.5, center={"lat": -2.5, "lon": 118.0},
    map_style="carto-positron", height=450,
)
fig_peta.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
st.plotly_chart(fig_peta, width="stretch")

# ---------- Bagian 3: Insight ----------
st.write("")
st.subheader("Temuan Utama")
persen_dangkal = (df_f["depth"] < 70).mean() * 100
bulan_puncak = df_f.groupby("bulan_tahun").size().idxmax()
wilayah_top = df_f["wilayah_utama"].value_counts().idxmax()
st.markdown(
    f"""
    <div class="kartu-insight">
    Dari {len(df_f):,} kejadian yang terpilih, <b>{persen_dangkal:.1f}%</b> merupakan gempa dangkal
    (kedalaman di bawah 70 km), jenis yang umumnya lebih terasa di permukaan.
    Aktivitas tertinggi tercatat pada <b>{bulan_puncak}</b>.
    Gempa terkuat berukuran <b>{df_f.loc[idx_kuat, 'mag']:.1f} M</b> di sekitar
    <b>{df_f.loc[idx_kuat, 'place']}</b>.
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Bagian 4: Tabel detail ----------
st.write("")
with st.expander(f"Lihat tabel data ({len(df_f):,} baris)"):
    st.dataframe(
        df_f[["time", "mag", "depth", "kategori", "wilayah_utama", "place", "latitude", "longitude"]],
        width="stretch",
    )