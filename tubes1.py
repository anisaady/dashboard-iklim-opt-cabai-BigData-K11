import gzip
import json
from html import escape
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import statsmodels.api as sm
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

# ==============================================================================
# KONFIGURASI HALAMAN (AESTHETIC COASTAL / PASTEL SKY HERO UI)
# ==============================================================================
st.set_page_config(
    page_title="CHILIE",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==============================================================================
# CUSTOM CSS (GAYA HERO COASTAL PASTEL + KARTU VERTIKAL + TOP NAV BAR)
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');

    /* Latar belakang lembut bernuansa langit & pasir pantai pastel */
    .stApp {
        background: linear-gradient(155deg, #2B869C 0%, #7CC0CE 24%, #F4E6D8 56%, #E4D7CA 80%, #99BDC6 100%);
        background-attachment: fixed;
        color: #163C4B;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Sembunyikan sidebar & header bawaan */
    [data-testid="collapsedControl"], section[data-testid="stSidebar"], header[data-testid="stHeader"] {
        display: none;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 1.4rem;
        padding-bottom: 3rem;
    }

    /* TOP BAR BRANDING */
    .topbar-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        color: #FFFFFF;
        font-weight: 800;
        font-size: 1.15rem;
        letter-spacing: 1px;
        padding-top: 6px;
    }
    .logo-circle {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        border: 3px solid #FFFFFF;
        background: radial-gradient(circle at 65% 35%, #FFFFFF 35%, transparent 38%);
        display: inline-block;
    }

    /* STYLING RADIO BUTTON MENJADI TOP NAVIGATION BAR SIMPEL */
    div[data-testid="stRadio"] > div {
        flex-direction: row;
        justify-content: flex-end;
        gap: 10px;
        background: rgba(255, 255, 255, 0.16);
        backdrop-filter: blur(10px);
        padding: 6px 12px;
        border-radius: 999px;
        border: 1px solid rgba(255, 255, 255, 0.35);
    }
    div[data-testid="stRadio"] label {
        background: transparent !important;
        padding: 5px 14px !important;
        border-radius: 999px !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 0.8rem !important;
        letter-spacing: 0.6px;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    div[data-testid="stRadio"] label:has(input:checked) {
        background: #1C7C91 !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(22, 60, 75, 0.25);
    }
    /* Sembunyikan bulatan radio bawaan */
    div[data-testid="stRadio"] label > div:first-child {
        display: none !important;
    }

    /* HERO DISPLAY TYPOGRAPHY (SEPERTI "NEVER STOP EXPLORING THE WORLD.") */
    .kicker-text {
        font-size: 0.85rem;
        font-weight: 700;
        color: #164E63;
        letter-spacing: 0.8px;
        margin-top: 1.6rem;
        margin-bottom: 0.3rem;
    }
    .display-hero {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 4.3rem;
        line-height: 0.94;
        color: #124559;
        letter-spacing: 1px;
        margin: 0 0 1rem 0;
        text-shadow: 0 2px 12px rgba(255, 255, 255, 0.45);
    }
    .hero-copy {
        font-size: 0.9rem;
        line-height: 1.6;
        color: #264653;
        max-width: 440px;
        margin-bottom: 1.4rem;
    }
    .pill-cta {
        display: inline-block;
        background: #1C7C91;
        color: #FFFFFF !important;
        font-weight: 700;
        font-size: 0.78rem;
        letter-spacing: 1px;
        padding: 10px 26px;
        border-radius: 999px;
        box-shadow: 0 8px 18px rgba(28, 124, 145, 0.32);
        text-decoration: none;
    }

    /* 3 KARTU VERTIKAL ROUNDED (ALA KARTU BEACH / NATURE / HOTEL) */
    .story-card {
        border-radius: 22px;
        padding: 1.35rem 1.2rem;
        height: 310px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        color: #FFFFFF;
        box-shadow: 0 16px 32px rgba(18, 69, 89, 0.22);
        position: relative;
        overflow: hidden;
        transition: transform 0.25s ease;
    }
    .story-card:hover {
        transform: translateY(-6px);
    }
    .card-coral {
        background: linear-gradient(165deg, #E29578 0%, #C85A32 58%, #7F2D18 100%);
    }
    .card-lagoon {
        background: linear-gradient(165deg, #2A9D8F 0%, #1B6B7A 58%, #0F3D4C 100%);
    }
    .card-reef {
        background: linear-gradient(165deg, #48CAE4 0%, #0077B6 58%, #023E8A 100%);
    }
    .card-tag {
        background: rgba(255, 255, 255, 0.22);
        backdrop-filter: blur(6px);
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        align-self: flex-start;
        letter-spacing: 0.5px;
    }
    .card-stat {
        font-size: 1.55rem;
        font-weight: 800;
        line-height: 1.15;
        margin-top: auto;
        margin-bottom: 0.35rem;
    }
    .card-desc-mini {
        font-size: 0.78rem;
        opacity: 0.92;
        line-height: 1.4;
        margin-bottom: 0.7rem;
    }
    .card-footer-title {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 1.85rem;
        letter-spacing: 1px;
        line-height: 1;
        border-top: 1px solid rgba(255, 255, 255, 0.28);
        padding-top: 0.55rem;
    }

    /* PANEL KACA (GLASSMORPHISM) UNTUK AREA GRAFIK & ANALISIS */
    .glass-panel {
        background: rgba(255, 255, 255, 0.76);
        backdrop-filter: blur(14px);
        border-radius: 24px;
        padding: 1.6rem 1.8rem;
        border: 1px solid rgba(255, 255, 255, 0.65);
        box-shadow: 0 12px 30px rgba(18, 69, 89, 0.1);
        margin-top: 1.2rem;
    }
    .section-num {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 2.6rem;
        color: #FFFFFF;
        text-shadow: 0 2px 10px rgba(18, 69, 89, 0.3);
        line-height: 1;
    }

    /* Detail OPT di Home */
    .opt-detail {
        display: flex;
        flex-wrap: wrap;
        align-items: flex-start;
        gap: 0.85rem;
    }
    .opt-photo {
        flex: 1 1 8rem;
        margin: 0;
    }
    .opt-photo img {
        display: block;
        width: 100%;
        border-radius: 0.5rem;
    }
    .opt-photo figcaption {
        margin-top: 0.3rem;
        font-size: 0.75rem;
        color: #264653;
    }
    .opt-info {
        flex: 2 1 12rem;
        min-width: 0;
    }
    .opt-climate {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.4rem;
        margin-bottom: 0.7rem;
    }
    .opt-climate-pill {
        background: #1C7C91;
        color: #FFFFFF;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        white-space: nowrap;
    }
    .st-key-opt_filter_panel,
    .st-key-cluster_summary_controls {
        background: rgba(255, 255, 255, 0.35);
        border-radius: 1rem;
    }
    .st-key-cluster_summary_controls [data-testid="stButtonGroup"] button {
        max-width: 100%;
        white-space: normal;
    }
    @media (min-width: 768px) {
        /* Kolom hasil membatasi posisi panel pilihan saat halaman digulir. */
        [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .st-key-cluster_summary_controls) {
            overflow: visible;
        }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.st-key-cluster_summary_controls) {
            position: sticky;
            top: 1rem;
            align-self: flex-start;
        }
    }
    .st-key-opt_filter_panel button[data-selected],
    .st-key-opt_filter_panel button[aria-pressed="true"],
    .st-key-cluster_summary_controls button[data-selected],
    .st-key-cluster_summary_controls button[aria-pressed="true"] {
        background: #1C7C91;
        border-color: #1C7C91;
        color: #FFFFFF;
    }

    /* Rincian OPT dominan di Data & Kesimpulan */
    .cluster-summary-header {
        background: linear-gradient(110deg, #E7F5F7, #FFF9EF);
        border: 1px solid rgba(255, 255, 255, 0.85);
        border-left: 5px solid #1C7C91;
        border-radius: 1rem;
        padding: clamp(1rem, 3vw, 1.7rem);
    }
    .cluster-summary-header h2 {
        color: #124559;
        font-size: clamp(1.65rem, 3.5vw, 2.4rem);
        line-height: 1.2;
        margin: 0 0 0.55rem;
        padding: 0;
    }
    .cluster-summary-header p {
        color: #264653;
        margin: 0;
    }
    .cluster-summary-header .cluster-summary-meta {
        color: #164E63;
        font-size: 0.85rem;
        font-weight: 700;
        margin-top: 0.65rem;
    }
    .cluster-priority-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr));
        gap: 0.75rem;
    }
    .cluster-priority-card {
        background: rgba(255, 255, 255, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.8);
        border-radius: 0.85rem;
        padding: 0.85rem 1rem;
    }
    .cluster-priority-line {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.35rem 0.55rem;
        margin-top: 0.4rem;
        font-size: 0.82rem;
    }
    .cluster-priority-card p {
        margin: 0.55rem 0 0;
    }
    .cluster-priority-card .cluster-priority-0 { background: #8A3027; }
    .cluster-priority-card .cluster-priority-1 { background: #91451F; }
    .cluster-priority-card .cluster-priority-2 { background: #EEE1B8; color: #513A12; }
    .cluster-priority-card .cluster-priority-3 { background: #CFE8E6; color: #164E63; }
    .cluster-priority-card .cluster-priority-4 { background: #E5EDEE; color: #264653; }
    .cluster-opt-list > li + li {
        margin-top: 0.85rem;
    }
    .cluster-opt-rows {
        display: grid;
        grid-template-columns: 4.5rem minmax(0, 1fr);
        gap: 0.35rem 0.6rem;
        margin: 0.4rem 0 0;
        font-size: 0.85rem;
    }
    .cluster-opt-rows dt {
        font-weight: 700;
        padding-top: 0.2rem;
    }
    .cluster-opt-rows dd {
        display: flex;
        flex-wrap: wrap;
        gap: 0.35rem;
        margin: 0;
    }
    .cluster-opt-rows .opt-climate-pill {
        white-space: normal;
    }
    .cluster-opt-rows .cluster-mitigation-pill {
        background: #A5432D;
    }
    .cluster-opt-rows .cluster-no-label {
        background: #E5EDEE;
        color: #264653;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# LOAD DATA
# ==============================================================================
@st.cache_data
def load_data():
    return pd.read_csv("dataset_tubes_cabai_2023.csv")

@st.cache_resource(show_spinner=False, max_entries=1)
def load_batas_provinsi(path, versi_file):
    # Waktu modifikasi menjadi bagian dari kunci cache saat file peta diperbarui.
    with gzip.open(path, "rt", encoding="utf-8") as file_peta:
        return {fitur["properties"]["NAME_1"]: fitur for fitur in json.load(file_peta)["features"]}

try:
    df = load_data()
except FileNotFoundError:
    st.error("❌ File `dataset_tubes_cabai_2023.csv` tidak ditemukan di folder yang sama dengan `app.py`.")
    st.stop()

opt_cols = [
    "Virus Kuning", "Lalat Buah", "Antraknose", "Layu Bakteri",
    "Virus Keriting", "Bercak Daun", "Kutu Daun", "Layu Fusarium",
    "Tungau", "Ulat Grayak", "Virus Mozaik"
]

# Informasi OPT dan rujukan gambar untuk bagian Home dan kesimpulan.
info_opt = {
    "Virus Kuning": ("Penyakit virus dengan gejala daun menguning dan pertumbuhan terhambat.", [], "Bibit sehat; kendalikan kutu kebul; cabut tanaman sakit", "https://www.mdpi.com/viruses/viruses-15-01278/article_deploy/html/images/viruses-15-01278-g005.png", "Penelitian begomovirus cabai di Jawa", "https://www.mdpi.com/1999-4915/15/6/1278"),
    "Lalat Buah": ("Larvanya berkembang di dalam buah dan menyebabkan buah rusak atau membusuk.", [], "Sanitasi buah; perangkap; panen teratur", "https://databases.nbair.res.in/insectpests/images/Bactrocera-latifrons1.jpg", "ICAR-NBAIR, Bactrocera latifrons", "https://databases.nbair.res.in/insectpests/Bactrocera-latifrons.php"),
    "Antraknose": ("Penyakit jamur yang menimbulkan bercak cekung dan busuk pada buah.", ["Curah hujan", "Suhu", "Kelembapan"], "Benih sehat; sanitasi; kurangi percikan air", "https://apps.lucidcentral.org/pppw_v10/images/entities/capsicum_chilli_anthracnose_177/2004062301.jpg", "Pacific Pests, Pathogens and Weeds", "https://apps.lucidcentral.org/pppw_v10/text/web_full/entities/capsicum_chilli_anthracnose_177.htm"),
    "Layu Bakteri": ("Penyakit bakteri yang menyumbat jaringan tanaman dan menyebabkan layu.", ["Suhu"], "Drainase; varietas tahan; rotasi bukan inang", "https://infonet-biovision.org/sites/default/files/plant_health/cropsfruitsvegetables/1659_0.jpeg", "Biovision, layu bakteri", "https://infonet-biovision.org/PlantHealth/MinorPests/Bacterial-wilt-3"),
    "Virus Keriting": ("Penyakit virus yang menyebabkan daun keriting dan tanaman kerdil.", ["Curah hujan", "Suhu", "Kelembapan"], "Bibit sehat; kendalikan kutu kebul; sanitasi", "https://bugwoodcloud.org/images/768x512/5627152.jpg", "Thirunarayanan Perumal, Banaras Hindu University, Bugwood.org", "https://www.ipmimages.org/browse/image/5627152"),
    "Bercak Daun": ("Penyakit yang menimbulkan bercak pada daun dan dapat menyebabkan daun rontok.", ["Curah hujan", "Suhu", "Kelembapan"], "Benih sehat; sanitasi; kurangi kebasahan daun", "https://cdn.shopify.com/s/files/1/0695/8333/9635/files/Frogeye-pepper-2-MNetz.jpg?v=1779530568", "Bhumi Agro, bercak daun cabai", "https://bhumiagroindustries.com/blogs/farming-tips/5-common-diseases-in-chilli-crops-symptoms-causes-and-treatment"),
    "Kutu Daun": ("Serangga pengisap cairan tanaman yang juga dapat menularkan virus.", [], "Pantau daun; kendalikan vektor; musuh alami", "https://www.pepperscale.com/wp-content/uploads/2021/11/Aphids-on-a-plant.jpg", "PepperScale, kutu daun", "https://www.pepperscale.com/aphids-on-pepper-plants/"),
    "Layu Fusarium": ("Penyakit jamur tular tanah yang menyebabkan daun menguning dan layu.", [], "Benih sehat; rotasi; sanitasi alat", "https://blog.cambiagro.com/wp-content/uploads/2024/09/Fusarium-oxysporum-fusariosis-chile-tomate.jpg", "Cambiagro, gejala Fusarium", "https://blog.cambiagro.com/chile-pimiento/enfermedades-del-chile-pimiento/enfermedades-del-chile-pimiento/"),
    "Tungau": ("Hama sangat kecil yang mengisap jaringan muda dan membuat daun berubah bentuk.", [], "Pantau pucuk; musuh alami; sanitasi", "https://upload.wikimedia.org/wikipedia/commons/8/84/2510006-PPT-broad_mite_%28Polyphagotarsonemus_latus%29.jpg", "David Riley, University of Georgia, CC BY, Wikimedia Commons", "https://commons.wikimedia.org/wiki/File:2510006-PPT-broad_mite_(Polyphagotarsonemus_latus).jpg"),
    "Ulat Grayak": ("Larva ngengat pemakan daun yang dapat merusak daun dan bagian tanaman lain.", [], "Pantau telur dan larva; kumpulkan; musuh alami", "https://databases.nbair.res.in/insectpests/images/Spodoptera-litura8.jpg", "ICAR-NBAIR, Spodoptera litura", "https://databases.nbair.res.in/insectpests/Spodoptera-litura.php"),
    "Virus Mozaik": ("Penyakit virus yang menyebabkan pola belang terang dan gelap pada daun.", [], "Bibit sehat; sanitasi alat; kendalikan vektor", "https://www.opsmoac.go.th/data/warning/l/620500000495.jpg", "Kementerian Pertanian dan Koperasi Thailand", "https://www.opsmoac.go.th/nongbualamphu-warning-preview-411291791338"),
}

@st.fragment
def tampilkan_katalog_opt():
    st.markdown("### Kenali 11 OPT Cabai")
    ikon_filter = {
        "Semua OPT": "🌶️", "Curah hujan": "🌧️", "Suhu": "🌡️",
        "Kelembapan": "💧", "Tanpa label": "○",
    }
    with st.container(border=True, key="opt_filter_panel"):
        pilihan = st.pills(
            "Filter label iklim", list(ikon_filter), default="Semua OPT",
            format_func=lambda label: f"{ikon_filter[label]} {label}",
            key="home_filter_iklim_opt",
        ) or "Semua OPT"

        with st.expander("ℹ️ Cara membaca label iklim"):
            st.markdown("""
**🏷️ Ada label** berarti literatur melaporkan kaitan antara OPT dan faktor iklim tersebut. Kesimpulan sebab-akibat memerlukan bukti tambahan.

**○ Tanpa label** berarti OPT ini belum diberi label iklim di katalog. Faktor iklim masih mungkin berperan.
""")

    if pilihan == "Semua OPT":
        daftar_opt = list(info_opt.items())
    elif pilihan == "Tanpa label":
        daftar_opt = [(nama, info) for nama, info in info_opt.items() if not info[1]]
    else:
        daftar_opt = [(nama, info) for nama, info in info_opt.items() if pilihan in info[1]]

    st.caption(f"Menampilkan **{len(daftar_opt)} dari {len(info_opt)} OPT**.")
    emoji_opt = {
        "Virus Kuning": "🟡", "Lalat Buah": "🪰", "Antraknose": "🍄",
        "Layu Bakteri": "🦠", "Virus Keriting": "🌀", "Bercak Daun": "🍃",
        "Kutu Daun": "🪲", "Layu Fusarium": "🥀", "Tungau": "🔎",
        "Ulat Grayak": "🐛", "Virus Mozaik": "🧩",
    }
    kiri, kanan = st.columns(2)
    jumlah_kiri = (len(daftar_opt) + 1) // 2
    for indeks, (nama_opt, (deskripsi, label_iklim, _, foto, kredit, sumber_foto)) in enumerate(daftar_opt):
        kolom = kiri if indeks < jumlah_kiri else kanan
        label_html = "".join(
            f'<span class="opt-climate-pill">{escape(label)}</span>' for label in label_iklim
        ) or "<span>Belum diberi label</span>"

        with kolom.expander(f"{emoji_opt[nama_opt]} {nama_opt}"):
            st.markdown(
                f"""<div class="opt-detail">
    <figure class="opt-photo">
        <img src="{escape(foto)}" alt="Foto {escape(nama_opt)}" loading="lazy" decoding="async">
        <figcaption>Sumber foto: {escape(kredit)}</figcaption>
    </figure>
    <div class="opt-info">
        <p>{escape(deskripsi)}</p>
        <div class="opt-climate"><strong>Faktor iklim:</strong>{label_html}</div>
        <a href="{escape(sumber_foto)}" target="_blank" rel="noopener noreferrer">Lihat sumber foto</a>
    </div>
</div>""",
                unsafe_allow_html=True,
            )


PRIORITAS_KLASTER = ("Sangat tinggi", "Tinggi", "Sedang", "Rendah", "Sangat rendah")


def indeks_prioritas_klaster(peringkat, jumlah_klaster):
    if jumlah_klaster <= 1:
        return 2
    return round((peringkat - 1) * (len(PRIORITAS_KLASTER) - 1) / (jumlah_klaster - 1))


@st.fragment
def tampilkan_ringkasan_klaster(hasil_klaster):
    meta = ""
    if hasil_klaster is not None:
        tahun = ", ".join(map(str, hasil_klaster["tahun"]))
        meta = (
            f'<p class="cluster-summary-meta">Hasil terakhir di menu Klustering '
            f'• Tahun {escape(tahun)} • {hasil_klaster["k"]} klaster</p>'
        )
    st.markdown(
        f"""<section class="cluster-summary-header">
    <h2>Ringkasan Klaster dan Mitigasi</h2>
    <p>Bandingkan luas serangan, lihat provinsi anggota, dan kenali mitigasi OPT dominan di tiap klaster.</p>
    {meta}
</section>""",
        unsafe_allow_html=True,
    )
    if hasil_klaster is None:
        st.info("Buka menu Klustering dan pilih tahun serta jumlah klaster untuk melihat ringkasan di sini.")
        return

    data_hasil = hasil_klaster["data"]
    statistik = data_hasil.groupby("Klaster", sort=True)["Total_LTS_11_OPT_Ha"].agg(
        Pasangan="size", Rata_rata="mean", Akumulasi="sum"
    )
    jumlah_klaster = len(statistik)
    opsi_klaster = statistik.index.tolist()
    label_rerata = "Rata-rata per provinsi-tahun"
    opsi_ukuran = {label_rerata: "Rata_rata", "Akumulasi": "Akumulasi"}
    kolom_kontrol, kolom_hasil = st.columns([1, 2.7], gap="medium")
    with kolom_kontrol.container(border=True, key="cluster_summary_controls"):
        nama_klaster = st.pills(
            "Pilih klaster", opsi_klaster, default=opsi_klaster[0], key="ringkasan_klaster_dipilih",
        ) or opsi_klaster[0]
        ukuran = st.pills(
            "Bandingkan luas serangan", list(opsi_ukuran),
            default=label_rerata, format_func=str, key="ringkasan_ukuran_klaster",
        ) or label_rerata

    pembanding = statistik.reset_index().sort_values(opsi_ukuran[ukuran], ascending=False, kind="stable")
    fig = px.bar(
        pembanding, x=opsi_ukuran[ukuran], y="Klaster", orientation="h", text_auto=",.0f",
        custom_data=["Pasangan", "Rata_rata", "Akumulasi"],
    )
    fig.update_traces(
        marker_color=["#1C7C91" if nama == nama_klaster else "#91B4BB" for nama in pembanding["Klaster"]],
        hovertemplate=(
            "<b>%{y}</b><br>%{customdata[0]} pasangan provinsi dan tahun"
            "<br>Rata-rata per pasangan %{customdata[1]:,.1f} ha"
            "<br>Akumulasi %{customdata[2]:,.1f} ha<extra></extra>"
        ),
    )
    fig.update_yaxes(title_text=None, categoryorder="array", categoryarray=pembanding["Klaster"].tolist(), autorange="reversed")
    fig.update_xaxes(title_text=f"{ukuran} (ha)", rangemode="tozero")
    fig.update_layout(
        height=max(170, 78 + 33 * jumlah_klaster), margin=dict(t=12, b=40, l=10, r=18),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    kolom_hasil.markdown(f"#### Apa arti {nama_klaster}?")
    kolom_hasil.plotly_chart(fig, key="ringkasan_grafik_klaster", config={"displayModeBar": False})

    kelompok = data_hasil[data_hasil["Klaster"] == nama_klaster]
    terpilih = statistik.loc[nama_klaster]
    jumlah = len(kelompok)
    jumlah_pasangan = len(data_hasil)
    total_luas = statistik["Akumulasi"].sum()
    porsi_luas = terpilih["Akumulasi"] / total_luas if total_luas else 0.0
    peringkat = statistik[["Rata_rata", "Akumulasi"]].rank(ascending=False, method="min").loc[nama_klaster]

    pasangan, rerata, akumulasi = kolom_hasil.columns(3)
    pasangan.metric("Pasangan provinsi dan tahun", f"{jumlah} dari {jumlah_pasangan}")
    rerata.metric(label_rerata, f"{terpilih['Rata_rata']:,.1f} ha")
    akumulasi.metric("Akumulasi serangan", f"{terpilih['Akumulasi']:,.1f} ha")
    kolom_hasil.markdown(
        f"Klaster ini mencakup **{jumlah / jumlah_pasangan:.1%} dari seluruh pasangan provinsi dan tahun** "
        f"dan menyumbang **{porsi_luas:.1%} dari total luas serangan 11 OPT** di semua klaster untuk tahun yang dipilih."
    )
    if jumlah == 1:
        kolom_hasil.caption("Profil ini berasal dari satu provinsi pada satu tahun. Buka daftar anggota untuk melihat kasusnya.")

    kolom_hasil.markdown("##### Prioritas relatif dan langkah berikutnya")
    ukuran_prioritas = (
        ("Fokus pemeriksaan wilayah", "Rata_rata", label_rerata, (
            "Dahulukan pemeriksaan provinsi anggota, dimulai dari wilayah dengan luas serangan terbesar di klaster ini.",
            "Lakukan pemeriksaan berkala di provinsi anggota dan utamakan OPT dengan luas serangan tertinggi.",
            "Lanjutkan pemantauan rutin. Tingkatkan pemeriksaan bila laporan terbaru menunjukkan kenaikan luas serangan.",
        )),
        ("Cakupan pemantauan", "Akumulasi", "Akumulasi luas serangan", (
            "Dahulukan cakupan pemantauan klaster ini jika tujuannya menjangkau luas serangan terbesar secara keseluruhan.",
            "Atur cakupan pemantauan berdasarkan daftar provinsi per tahun dan luas serangan masing-masing.",
            "Fokuskan pemantauan pada anggota dengan luas serangan terbesar. Pertimbangkan perluasan jika serangan menyebar.",
        )),
    )
    kartu_prioritas = []
    for judul, kolom, dasar, (saran_tinggi, saran_sedang, saran_rendah) in ukuran_prioritas:
        urutan = int(peringkat[kolom])
        if statistik[kolom].nunique() <= 1:
            indeks, tingkat, posisi = 2, "Setara", "Nilainya sama di semua klaster"
            langkah = "Gunakan laporan terbaru dan OPT dominan untuk menentukan lokasi yang perlu diperiksa lebih dulu."
        else:
            indeks = indeks_prioritas_klaster(urutan, jumlah_klaster)
            tingkat = PRIORITAS_KLASTER[indeks]
            posisi = f"Peringkat {urutan} dari {jumlah_klaster}"
            if indeks < 2:
                langkah = saran_tinggi
            elif indeks > 2:
                langkah = saran_rendah
            else:
                langkah = saran_sedang
        kartu_prioritas.append(
            f"""<div class="cluster-priority-card">
    <strong>{judul}</strong>
    <div class="cluster-priority-line">
        <span class="opt-climate-pill cluster-priority-{indeks}">{tingkat}</span>
        <span>{posisi} · {dasar}</span>
    </div>
    <p>{langkah}</p>
</div>"""
        )
    kolom_hasil.markdown('<div class="cluster-priority-grid">\n' + "\n".join(kartu_prioritas) + "\n</div>", unsafe_allow_html=True)

    if terpilih["Akumulasi"] > 0:
        anggota_teratas = kelompok.loc[kelompok["Total_LTS_11_OPT_Ha"].idxmax()]
        tahun_teratas = anggota_teratas["Tahun"]
        provinsi_teratas = anggota_teratas["Provinsi"].removesuffix(f" ({tahun_teratas})")
        kolom_hasil.markdown(
            f"**Mulai tinjau {provinsi_teratas} ({tahun_teratas})**, anggota dengan luas serangan terbesar "
            f"di klaster ini (**{anggota_teratas['Total_LTS_11_OPT_Ha']:,.1f} ha**). "
            "Cek laporan terbaru di wilayah itu, lalu gunakan daftar OPT dominan dan mitigasi di bawah."
        )
    kolom_hasil.caption("Prioritas ini berlaku untuk perbandingan klaster pada tahun yang dipilih. Status darurat perlu ditentukan dari pemeriksaan lapangan dan ambang yang relevan.")

    with kolom_hasil.expander("Cara membaca angka dan skala prioritas"):
        st.markdown("""
**Satu pasangan provinsi dan tahun** berarti satu provinsi pada satu tahun. **Rata-rata** membagi luas serangan total klaster dengan jumlah pasangan. **Akumulasi** menjumlahkan luas serangan dari semua pasangan dalam klaster.

**Label iklim** merangkum kaitan dari literatur. Untuk membandingkan tingkat serangan relatif antarprovinsi, kamu juga perlu mengetahui luas tanamnya.
""")
        skala = " • ".join(
            f"{urutan} {PRIORITAS_KLASTER[indeks_prioritas_klaster(urutan, jumlah_klaster)]}"
            for urutan in range(1, jumlah_klaster + 1)
        )
        st.markdown(f"**Skala peringkat untuk {jumlah_klaster} klaster**\n\n{skala}")
        st.caption("Peringkat 1 berarti luas serangan tertinggi. Nilai yang sama berbagi peringkat dan prioritas.")

    anggota_per_tahun = list(kelompok.groupby("Tahun", sort=True))
    tahun_anggota = ", ".join(str(tahun) for tahun, _ in anggota_per_tahun)
    with kolom_hasil.expander(f"Daftar provinsi per tahun · {tahun_anggota}", expanded=jumlah <= 12):
        for tahun, anggota in anggota_per_tahun:
            nama_provinsi = anggota["Provinsi"].str.removesuffix(f" ({tahun})").sort_values()
            st.markdown(f"**{tahun}** ({len(anggota)} provinsi) · {', '.join(nama_provinsi)}")

    kolom_hasil.markdown(f"##### OPT dominan dan mitigasi {nama_klaster.lower()}")
    rata_opt = kelompok[opt_cols].mean().sort_values(ascending=False)
    dominan = rata_opt[rata_opt > 0].head(3)
    if dominan.empty:
        kolom_hasil.write("Dataset tidak memuat luas serangan OPT di atas nol untuk anggota klaster ini.")
        return
    opt_utama = dominan.index[0]
    if terpilih["Rata_rata"] > 0:
        porsi_opt = dominan.iloc[0] / terpilih["Rata_rata"]
        kolom_hasil.markdown(f"**{opt_utama}** memiliki rata-rata serangan tertinggi dan menyumbang sekitar **{porsi_opt:.1%}** dari luas serangan klaster ini.")

    rincian_opt = []
    for nama_opt, luas in dominan.items():
        _, labels, mitigasi, _, _, _ = info_opt[nama_opt]
        pil_iklim = "".join(
            f'<span class="opt-climate-pill">{escape(label)}</span>' for label in labels
        ) or '<span class="opt-climate-pill cluster-no-label">Belum diberi label</span>'
        pil_mitigasi = "".join(
            f'<span class="opt-climate-pill cluster-mitigation-pill">{escape(langkah.strip())}</span>'
            for langkah in mitigasi.split(";")
        )
        rincian_opt.append(
            f"""<li><strong>{escape(nama_opt)}</strong> ({luas:,.1f} ha rata-rata)
    <dl class="cluster-opt-rows">
        <dt>Iklim</dt><dd>{pil_iklim}</dd>
        <dt>Mitigasi</dt><dd>{pil_mitigasi}</dd>
    </dl>
</li>"""
        )
    kolom_hasil.markdown(
        '<ul class="cluster-opt-list">\n' + "\n".join(rincian_opt) + "\n</ul>",
        unsafe_allow_html=True,
    )


# ==============================================================================
# TOP BAR (LOGO DI KIRI + MENU PILIHAN DI BAR ATAS KANAN)
# ==============================================================================
nav_l, nav_r = st.columns([1, 2.2])
with nav_l:
    st.markdown("""
    <div class="topbar-brand">
        <span class="logo-circle"></span>
        <span>KELOMPOK 11</span>
    </div>
    """, unsafe_allow_html=True)

with nav_r:
    menu = st.radio(
        "Navigasi Utama",
        ["HOME", "REGRESI IKLIM", "KLUSTERING", "DATA & KESIMPULAN"],
        horizontal=True,
        label_visibility="collapsed"
    )

st.write("")

# ==============================================================================
# HALAMAN 1: HOME (PERSIS LAYOUT HERO + 3 KARTU VERTIKAL ROUNDED)
# ==============================================================================
if menu == "HOME":
    col_hero, col_cards = st.columns([1, 1.35], gap="large")

    with col_hero:
        st.markdown("""
        <div class="kicker-text"> Dashboard Statistik Kementan & BMKG</div>
        <h1 class="display-hero">JELAJAHI POLA<br>IKLIM & HAMA<br>CABAI.</h1>
        <p class="hero-copy">
            Analisis interaktif pengaruh curah hujan, suhu, dan kelembapan terhadap 
            serangan 11 organisme pengganggu tumbuhan (OPT) cabai serta pemetaan klaster 
            34 provinsi di Indonesia.
        </p>
        <div class="pill-cta">PILIH MENU DI BAR ATAS ↑</div>
        """, unsafe_allow_html=True)

    with col_cards:
        c1, c2, c3 = st.columns(3, gap="medium")
        top_prov = df.sort_values("Total_LTS_11_OPT_Ha", ascending=False).iloc[0]
        top_opt_name = df[opt_cols].sum().idxmax()
        top_opt_val = df[opt_cols].sum().max()

        with c1:
            st.markdown(f"""
            <div class="story-card card-coral">
                <div class="card-tag"> OPT TERTINGGI</div>
                <div>
                    <div class="card-stat">{top_opt_val:,.0f} Ha</div>
                    <div class="card-desc-mini">Serangan nasional terluas tahun 2023 didominasi oleh jamur penyebab busuk buah.</div>
                    <div class="card-footer-title">{top_opt_name.upper()}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with c2:
            st.markdown(f"""
            <div class="story-card card-lagoon">
                <div class="card-tag"> RATA-RATA IKLIM</div>
                <div>
                    <div class="card-stat">{df['Curah_Hujan_Total_mm'].mean():,.0f} mm</div>
                    <div class="card-desc-mini">Suhu rata-rata {df['Suhu_Rata2_C'].mean():.1f}°C & kelembapan {df['Kelembapan_Rata2_Persen'].mean():.1f}% dari 157 stasiun BMKG.</div>
                    <div class="card-footer-title">IKLIM 2023</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with c3:
            st.markdown(f"""
            <div class="story-card card-reef">
                <div class="card-tag">SENTRA RAWAN</div>
                <div>
                    <div class="card-stat">{top_prov['Total_LTS_11_OPT_Ha']:,.0f} Ha</div>
                    <div class="card-desc-mini">Provinsi dengan akumulasi serangan tertinggi dari total {df['Total_LTS_11_OPT_Ha'].sum():,.0f} Ha nasional.</div>
                    <div class="card-footer-title">{top_prov['Provinsi'].upper()}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Indikator halaman & grafik ringkas di bawah
    st.markdown("""
    <div style="display:flex; justify-content:space-between; align-items:center; margin-top:1.5rem;">
        <div style="color:#FFFFFF; font-weight:700; font-size:0.85rem;">● 34 PROVINSI • 11 JENIS OPT • METODE OLS & K-MEANS</div>
        <div class="section-num">01</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    g_l, g_r = st.columns([1.2, 1])
    with g_l:
        top10 = df.sort_values("Total_LTS_11_OPT_Ha", ascending=False).head(10)
        fig_bar = px.bar(
            top10, x="Total_LTS_11_OPT_Ha", y="Provinsi", orientation="h",
            text_auto=",.0f", color="Total_LTS_11_OPT_Ha",
            color_continuous_scale=["#7CC0CE", "#1C7C91", "#124559"],
            title="Top 10 Provinsi dengan Luas Serangan OPT Tertinggi (Ha)"
        )
        fig_bar.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(autorange="reversed", title=""), xaxis=dict(title="Luas (Ha)"),
            coloraxis_showscale=False, height=340, margin=dict(t=40, b=10, l=10, r=10)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with g_r:
        opt_sum = df[opt_cols].sum().reset_index()
        opt_sum.columns = ["OPT", "Luas"]
        fig_pie = px.pie(
            opt_sum, names="OPT", values="Luas", hole=0.55,
            color_discrete_sequence=px.colors.qualitative.Pastel,
            title="Proporsi Jenis Serangan Nasional"
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label")
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", showlegend=False,
            height=340, margin=dict(t=40, b=10, l=10, r=10)
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    tampilkan_katalog_opt()

# ==============================================================================
# HALAMAN 2: REGRESI IKLIM
# ==============================================================================
elif menu == "REGRESI IKLIM":
    st.markdown("""
    <div style="display:flex; justify-content:space-between; align-items:flex-end;">
        <div>
            <div class="kicker-text" style="margin-top:0.4rem;"> Pemodelan Regresi Linear Berganda (OLS)</div>
            <h1 class="display-hero" style="font-size:3.2rem; margin-bottom:0;">HUBUNGAN IKLIM & SERANGAN</h1>
        </div>
        <div class="section-num">02</div>
    </div>
    """, unsafe_allow_html=True)

    panel_data = pd.read_csv("panel_cabai_2022_2024.csv")
    st.markdown('<div style="color:#164E63;font-weight:700;font-size:0.85rem;margin:1rem 0 0.3rem;">PILIH TAHUN DATA</div>', unsafe_allow_html=True)
    tahun_terpilih = []
    tahun_opsi = sorted(panel_data["Tahun"].unique())
    tahun_kolom = st.columns([1, 1, 1, 3])
    for kolom, tahun in zip(tahun_kolom, tahun_opsi):
        with kolom:
            if st.checkbox(str(tahun), value=(tahun == 2023), key=f"{menu}_{tahun}"):
                tahun_terpilih.append(tahun)
    if not tahun_terpilih:
        st.warning("Pilih minimal satu tahun.")
        st.stop()
    df = panel_data[panel_data["Tahun"].isin(tahun_terpilih)].copy()
    df["Virus Kuning"] = df["Virus Kuning/Thrip"]

    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([1.2, 1.5, 1.1, 0.8])
    with c1:
        target_y = st.selectbox("Target Serangan (Y)", ["Total_LTS_11_OPT_Ha"] + opt_cols)
    with c2:
        pred_x = st.multiselect(
            "Variabel Iklim (X)",
            ["Curah_Hujan_Total_mm", "Suhu_Rata2_C", "Kelembapan_Rata2_Persen"],
            default=["Curah_Hujan_Total_mm", "Suhu_Rata2_C", "Kelembapan_Rata2_Persen"]
        )
    with c3:
        x_plot = st.selectbox("Variabel Sumbu X", pred_x if pred_x else ["Curah_Hujan_Total_mm"])
    with c4:
        st.write("")
        use_log = st.toggle("Log(Y+1)", value=False)

    df = df.dropna(subset=[target_y] + pred_x)

    if len(pred_x) == 0:
        st.warning("Pilih minimal 1 variabel iklim di atas ya!")
    else:
        y = np.log1p(df[target_y]) if use_log else df[target_y]
        X = sm.add_constant(df[pred_x])
        model = sm.OLS(y, X).fit()

        m1, m2, m3 = st.columns(3)
        m1.metric("R-Squared (R²)", f"{model.rsquared:.4f}")
        m2.metric("Adjusted R²", f"{model.rsquared_adj:.4f}")
        m3.metric("P-Value Simultan (F)", f"{model.f_pvalue:.4f}")

        if model.f_pvalue < 0.05:
            st.success(f" **Signifikan (p = {model.f_pvalue:.4f} < 0,05):** Unsur iklim menjelaskan **{model.rsquared*100:.2f}%** variasi `{target_y}`.")
        else:
            st.info(f" **Tidak signifikan secara simultan (p = {model.f_pvalue:.4f}):** Unsur iklim hanya menjelaskan **{model.rsquared*100:.2f}%** variasi `{target_y}` karena luas lahan tanam tiap provinsi berbeda jauh.")

        col_sc, col_tb = st.columns([1.2, 1], gap="large")
        with col_sc:
            df_p = df.copy()
            df_p["Y_Val"] = y
            y_lbl = f"Log({target_y}+1)" if use_log else f"{target_y} (Ha)"
            fig_reg = px.scatter(
                df_p, x=x_plot, y="Y_Val", hover_name="Provinsi", trendline="ols",
                color_discrete_sequence=["#1C7C91"], labels={"Y_Val": y_lbl},
                title=f"Sebaran {x_plot} vs {y_lbl}"
            )
            fig_reg.update_traces(marker=dict(size=10, color="#C85A32", line=dict(width=1.5, color="#FFFFFF")))
            fig_reg.update_layout(plot_bgcolor="rgba(255,255,255,0.5)", paper_bgcolor="rgba(0,0,0,0)", height=360)
            st.plotly_chart(fig_reg, use_container_width=True)

        with col_tb:
            st.markdown("##### Tabel Koefisien & Uji Parsial")
            coef_df = pd.DataFrame({
                "Variabel": model.params.index,
                "Koefisien": model.params.values,
                "t-Stat": model.tvalues.values,
                "P-Value": model.pvalues.values,
                "Status": ["Signifikan" if p < 0.05 else "Tidak" for p in model.pvalues.values]
            })
            st.dataframe(
                coef_df.style.format({"Koefisien": "{:.4f}", "t-Stat": "{:.3f}", "P-Value": "{:.4f}"}),
                use_container_width=True, hide_index=True
            )
    st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# HALAMAN 3: KLUSTERING
# ==============================================================================
elif menu == "KLUSTERING":
    st.markdown("""
    <div style="display:flex; justify-content:space-between; align-items:flex-end;">
        <div>
            <div class="kicker-text" style="margin-top:0.4rem;"> Pengelompokan Wilayah (K-Means + PCA)</div>
            <h1 class="display-hero" style="font-size:3.2rem; margin-bottom:0;">KLASTER POLA SERANGAN PROVINSI</h1>
        </div>
        <div class="section-num">03</div>
    </div>
    """, unsafe_allow_html=True)

    panel_data = pd.read_csv("panel_cabai_2022_2024.csv")
    st.markdown('<div style="color:#164E63;font-weight:700;font-size:0.85rem;margin:1rem 0 0.3rem;">PILIH TAHUN DATA</div>', unsafe_allow_html=True)
    tahun_terpilih = []
    tahun_opsi = sorted(panel_data["Tahun"].unique())
    tahun_kolom = st.columns([1, 1, 1, 3])
    for kolom, tahun in zip(tahun_kolom, tahun_opsi):
        with kolom:
            if st.checkbox(str(tahun), value=(tahun == 2023), key=f"{menu}_{tahun}"):
                tahun_terpilih.append(tahun)
    if not tahun_terpilih:
        st.warning("Pilih minimal satu tahun.")
        st.stop()
    df = panel_data[panel_data["Tahun"].isin(tahun_terpilih)].copy()
    df["Virus Kuning"] = df["Virus Kuning/Thrip"]
    st.caption("Setiap titik dan anggota klaster mewakili satu provinsi pada satu tahun. Jika beberapa tahun dipilih, provinsi dapat muncul lebih dari sekali.")
    df["Provinsi"] = df["Provinsi"] + " (" + df["Tahun"].astype(str) + ")"

    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df[opt_cols])

    c_sl, c_mt = st.columns([2, 1])
    with c_sl:
        k_val = st.slider("Pilih Jumlah Klaster Provinsi (k):", 2, 6, 3)

    kmeans = KMeans(n_clusters=k_val, random_state=42, n_init=10)
    raw_lbl = kmeans.fit_predict(X_scaled)
    df_c = df.copy()
    df_c["raw"] = raw_lbl
    order_c = df_c.groupby("raw")["Total_LTS_11_OPT_Ha"].mean().sort_values(ascending=False).index.tolist()
    df_c["Klaster"] = df_c["raw"].map({old: f"Klaster {i+1}" for i, old in enumerate(order_c)})
    sil_val = silhouette_score(X_scaled, df_c["Klaster"])
    st.session_state["hasil_klaster_kesimpulan"] = {"data": df_c.copy(), "tahun": list(tahun_terpilih), "k": k_val}

    with c_mt:
        st.metric("Silhouette Score", f"{sil_val:.4f}", f"k = {k_val} Kelompok")

    pca = PCA(n_components=2)
    coords = pca.fit_transform(X_scaled)
    df_c["PC1"], df_c["PC2"] = coords[:, 0], coords[:, 1]

    fig_pca = px.scatter(
        df_c.sort_values("Klaster"), x="PC1", y="PC2", color="Klaster",
        size="Total_LTS_11_OPT_Ha", size_max=34, text="Provinsi",
        color_discrete_sequence=["#C85A32", "#1C7C91", "#2A9D8F", "#E9C46A", "#6D597A", "#8854D0"],
        hover_data=["Total_LTS_11_OPT_Ha", "Antraknose", "Virus Kuning"],
        title=f"Peta Sebaran Klaster 34 Provinsi (Varians Terjelaskan PCA: {pca.explained_variance_ratio_.sum()*100:.1f}%)"
    )
    fig_pca.update_traces(textposition="top center")
    fig_pca.update_layout(plot_bgcolor="rgba(255,255,255,0.5)", paper_bgcolor="rgba(0,0,0,0)", height=430)
    st.plotly_chart(fig_pca, use_container_width=True)

    # Peta provinsi memakai hasil klaster yang sama dengan grafik PCA di atas.
    path_peta = Path(__file__).with_name("indonesia-province.geojson.gz")
    batas_provinsi = load_batas_provinsi(path_peta, path_peta.stat().st_mtime_ns)
    data_peta = df_c.copy()
    data_peta["Nama_Peta"] = data_peta["Provinsi"].str.replace(r" \(\d{4}\)$", "", regex=True).replace({
        "DKI Jakarta": "Jakarta Raya", "DI Yogyakarta": "Yogyakarta"
    })
    warna_klaster = ["#C85A32", "#1C7C91", "#2A9D8F", "#E9C46A", "#6D597A", "#8854D0"]
    warna_peta = {f"Klaster {i+1}": warna_klaster[i % len(warna_klaster)] for i in range(k_val)}
    st.markdown("##### Peta Klaster Provinsi per Tahun")
    st.caption("Warna menunjukkan hasil klaster dari seluruh tahun yang dipilih. Pilih tab untuk melihat peta setiap tahun.")
    tab_tahun = st.tabs([str(tahun) for tahun in tahun_terpilih])
    for tab, tahun in zip(tab_tahun, tahun_terpilih):
        with tab:
            data_tahun = data_peta[data_peta["Tahun"] == tahun].sort_values("Klaster")
            fig_map = px.choropleth(
                data_tahun, locations="Nama_Peta",
                featureidkey="properties.NAME_1", color="Klaster",
                color_discrete_map=warna_peta,
                category_orders={"Klaster": [f"Klaster {i+1}" for i in range(k_val)]},
                hover_name="Provinsi", hover_data={"Nama_Peta": False, "Total_LTS_11_OPT_Ha": ":,.1f"},
                title=f"Peta Klaster Provinsi Tahun {tahun}"
            )
            # Setiap warna hanya membawa geometri provinsi pada klaster tersebut.
            for trace in fig_map.data:
                trace.geojson = {
                    "type": "FeatureCollection",
                    "features": [batas_provinsi[nama] for nama in trace.locations],
                }
            fig_map.update_geos(fitbounds="locations", visible=False)
            fig_map.update_layout(paper_bgcolor="rgba(0,0,0,0)", height=450, margin=dict(t=50, b=10, l=10, r=10))
            st.plotly_chart(fig_map, use_container_width=True)

    t1, t2 = st.columns([1, 1.3], gap="large")
    with t1:
        st.markdown("##### Daftar Provinsi per Klaster")
        anggota = (
            df_c.sort_values(["Klaster", "Total_LTS_11_OPT_Ha"], ascending=[True, False])
            .groupby("Klaster")
            .agg(Jml=("Provinsi", "count"), Rata2_Ha=("Total_LTS_11_OPT_Ha", "mean"), Provinsi=("Provinsi", lambda x: ", ".join(x)))
            .reset_index()
        )
        anggota["Rata2_Ha"] = anggota["Rata2_Ha"].round(1)
        st.dataframe(anggota, use_container_width=True, hide_index=True)

    with t2:
        st.markdown("##### Rata-rata Luas Serangan Tiap Klaster (Ha)")
        profil = df_c.groupby("Klaster")[opt_cols + ["Total_LTS_11_OPT_Ha"]].mean().round(1)
        st.dataframe(profil, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# HALAMAN 4: DATA & KESIMPULAN
# ==============================================================================
else:
    st.markdown("""
    <div style="display:flex; justify-content:space-between; align-items:flex-end;">
        <div>
            <div class="kicker-text" style="margin-top:0.4rem;">📑 Ringkasan Temuan & Dataset Master</div>
            <h1 class="display-hero" style="font-size:3.2rem; margin-bottom:0;">KESIMPULAN & DATA LENGKAP</h1>
        </div>
        <div class="section-num">04</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    s1, s2 = st.columns(2, gap="large")
    with s1:
        st.markdown("""
        ###  Kesimpulan Regresi Iklim vs OPT
        * **Agregat Nasional:** Curah hujan, suhu, dan kelembapan rata-rata tahunan memiliki korelasi linear yang rendah terhadap total luas serangan lintas provinsi karena perbedaan luas lahan tanam cabai tiap daerah.
        * **Spesifik Patogen:** Penyakit berbasis kelembapan tinggi (*Antraknose* dan *Layu Fusarium*) menunjukkan sensitivitas iklim lebih kuat dibanding hama vektor.
        """)
    with s2:
        st.markdown("""
        ###  Kesimpulan Klustering Provinsi
        * **Klaster 1 (Endemik Tinggi):** Sentra produksi utama seperti Sumatera Utara dan Jawa Tengah dengan serangan dominan pada *Antraknose*, *Virus Keriting*, dan *Virus Kuning*.
        * **Klaster 2 & 3 (Menengah & Rendah):** Kelompok provinsi dengan serangan spesifik (Jawa Barat, Gorontalo, NTB, Jawa Timur) serta kelompok provinsi dengan intensitas serangan rendah.
        """)
    st.divider()
    tampilkan_ringkasan_klaster(st.session_state.get("hasil_klaster_kesimpulan"))

    st.divider()
    st.markdown("#####  Dataset Gabungan 34 Provinsi (Tahun 2023)")
    st.dataframe(df, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("### Referensi")
    st.markdown("""
- [HortiFresh: Pest Management Guide for Sweet Pepper](https://www.hortifresh.org/wp-content/uploads/PestManagementGuide_SweetPepper_2022_online.pdf) — gejala dan mitigasi OPT cabai.
- [ICAR-NCIPM: Integrated Pest Management for Chilli](https://nriipm.res.in/NCIPMPDFs/FOLDERS/chilienglish_.pdf) — pengelolaan hama terpadu.
- [UF/IFAS: Some Common Diseases of Pepper](https://ask.ifas.ufl.edu/publication/VH054) — antraknose dan bercak daun dalam kondisi hangat dan basah.
- [Bayer: Pepper Anthracnose](https://www.vegetables.bayer.com/language-masters/en-us/resources/growing-tips-and-innovation-articles/agronomic-spotlights/pepper-anthracnose.html) — kelembapan, hujan, dan mitigasi antraknose.
- [Bayer: Bacterial Wilt](https://www.vegetables.bayer.com/us/en-us/resources/disease-guides/pepper-eggplant/bacterial-wilt-2.html) — suhu dan pengelolaan layu bakteri; sumber membahas kelembapan tanah, bukan kelembapan udara.
- [Pakistan Journal of Phytopathology: Environmental Factors and Chilli Leaf Curl](https://www.pjp.pakps.com/index.php/PJP/article/view/333) — hubungan cuaca dan penyakit keriting cabai.
- [Biovision: Fusarium Wilt](https://infonet-biovision.org/plant_pests/fusarium-wilt) — gejala dan pengelolaan layu Fusarium.
    """)
    st.markdown("**Sumber foto:**")
    for nama_opt, (_, _, _, _, kredit, sumber_foto) in info_opt.items():
        st.markdown(f"- {nama_opt}: [{kredit}]({sumber_foto})")
