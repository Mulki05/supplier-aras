import streamlit as st

from database import get_criteria, get_runs, get_suppliers
from ui.components import header


def dashboard():
    suppliers, criteria, runs = get_suppliers(), get_criteria(), get_runs()
    header("Dashboard", "Ringkasan pengelolaan alternatif supplier dan proses pengambilan keputusan.")
    st.markdown('<div class="brand-card"><h1>Selamat datang di Supplier</h1><p>Bandingkan supplier ayam secara terstruktur dengan metode Additive Ratio Assessment (ARAS).</p></div>', unsafe_allow_html=True)
    a, b, c, d = st.columns(4)
    a.metric("Total Supplier", len(suppliers), help="Jumlah alternatif supplier terdaftar")
    b.metric("Total Kriteria", len(criteria), help="Jumlah kriteria penilaian aktif")
    c.metric("Total Bobot", f"{sum(float(x['bobot']) for x in criteria)*100:.0f}%")
    d.metric("Riwayat Hitung", len(runs))
    left, right = st.columns([1.25, 1])
    with left:
        st.subheader("Alur penggunaan")
        steps = [
            ("01", "Kelola supplier", "Masukkan alternatif supplier ayam yang akan dibandingkan."),
            ("02", "Atur kriteria", "Periksa bobot serta atribut benefit atau cost."),
            ("03", "Isi penilaian", "Masukkan nilai supplier untuk setiap kriteria."),
            ("04", "Proses ARAS", "Jalankan normalisasi, pembobotan, dan perhitungan utilitas."),
            ("05", "Tinjau ranking", "Lihat hasil dan riwayat keputusan.")
        ]
        for no, title, desc in steps:
            st.markdown(f'<div style="display:flex;gap:13px;padding:12px 4px;border-bottom:1px solid #e9edf4"><div style="background:#e8f0fa;color:#1d4e89;font-weight:800;border-radius:9px;padding:9px 11px;height:fit-content">{no}</div><div><div style="font-weight:750;color:#1a2d4b">{title}</div><div class="small-muted">{desc}</div></div></div>', unsafe_allow_html=True)
    with right:
        st.subheader("Konfigurasi metode")
        st.markdown("""
        <div class="info-card"><div class="label">METODE YANG DIGUNAKAN</div><div class="value" style="font-size:22px">ARAS</div><div class="hint">Additive Ratio Assessment</div></div><br>
        <div class="info-card"><div class="label">OBJEK KEPUTUSAN</div><div class="value" style="font-size:20px">Supplier Ayam</div><div class="hint">Pemilihan pemasok bahan baku UMKM kuliner</div></div>
        """, unsafe_allow_html=True)
