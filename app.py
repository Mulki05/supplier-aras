import streamlit as st
import pandas as pd
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

from database import (
    init_db, seed_demo_data, verify_login, change_password,
    get_suppliers, add_supplier, update_supplier, delete_supplier,
    get_criteria, add_criterion, update_criterion, delete_criterion,
    get_assessments, save_assessment, calculate_and_save,
    get_runs, get_run_detail, delete_run
)

st.set_page_config(page_title="Supplier ARAS", page_icon="🐔", layout="wide",
                   initial_sidebar_state="expanded")
init_db()
seed_demo_data()

# ----------------------------- STYLE ---------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#f5f7fb;color:#17233c}
[data-testid="stHeader"]{background:rgba(245,247,251,.92)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#101f3c,#142b50);border-right:1px solid #1d355b}
[data-testid="stSidebar"] *{color:#eaf0fb!important}
[data-testid="stSidebar"] .stRadio label{padding:7px 10px;border-radius:9px}
[data-testid="stSidebar"] .stRadio label:hover{background:#203b65}
.block-container{padding-top:1.8rem;padding-bottom:3rem;max-width:1450px}
h1,h2,h3{color:#142747;letter-spacing:-.4px}
div[data-testid="stMetric"]{background:white;border:1px solid #e5eaf2;padding:17px 19px;border-radius:14px;box-shadow:0 3px 12px #1830540a}
div[data-testid="stMetricLabel"]{color:#71809a;font-weight:600}
div[data-testid="stMetricValue"]{color:#142747;font-weight:800}
.stButton>button,.stDownloadButton>button{border-radius:9px;font-weight:650;min-height:2.55rem}
.stButton>button[kind="primary"],.stFormSubmitButton>button{background:#1d4e89;border:1px solid #1d4e89;color:white}
.stButton>button[kind="primary"]:hover,.stFormSubmitButton>button:hover{background:#163d6d;border-color:#163d6d;color:white}
div[data-testid="stDataFrame"]{border:1px solid #e5eaf2;border-radius:12px;overflow:hidden}
div[data-testid="stExpander"]{background:white;border:1px solid #e5eaf2;border-radius:12px}
div[data-baseweb="input"]>div,div[data-baseweb="select"]>div,div[data-baseweb="textarea"]>div{border-radius:9px}
hr{border-color:#e5eaf2}
.brand-card{background:linear-gradient(120deg,#142747,#1d4e89);border-radius:17px;padding:23px 25px;color:white;box-shadow:0 8px 22px #14274722;margin-bottom:18px}
.brand-card h1{color:white;margin:0;font-size:27px}
.brand-card p{color:#d6e4f8;margin:5px 0 0;font-size:13px}
.page-kicker{color:#6780a2;font-size:11px;font-weight:800;letter-spacing:1.5px;text-transform:uppercase}
.info-card{background:white;border:1px solid #e5eaf2;border-radius:14px;padding:17px 18px;min-height:105px}
.info-card .label{color:#75839a;font-size:12px;font-weight:700}
.info-card .value{color:#142747;font-size:25px;font-weight:800;margin-top:8px}
.info-card .hint{color:#8a97aa;font-size:11px;margin-top:2px}
.small-muted{color:#78869c;font-size:12px}
.login-wrap{width:100%;box-sizing:border-box;margin:0 auto 24px;background:white;border:1px solid #e5eaf2;border-radius:20px;padding:30px;box-shadow:0 14px 40px #14274714}
[data-testid="stSidebar"] div.stButton>button{background:#244D78!important;color:white!important;border:1px solid #365F89!important;border-radius:10px!important;font-weight:600!important;min-height:42px!important}
[data-testid="stSidebar"] div.stButton>button p,[data-testid="stSidebar"] div.stButton>button span{color:white!important}
[data-testid="stSidebar"] div.stButton>button:hover{background:#356A9F!important;border-color:#5B8DBB!important}
[data-testid="stSidebar"] div.stButton>button:active{background:#163D6D!important}
</style>
""", unsafe_allow_html=True)


# ----------------------------- HELPERS ------------------------------
def money(value):
    return "Rp" + f"{float(value):,.0f}".replace(",", ".")


def header(title, subtitle):
    st.markdown(
        f'<div class="page-kicker">SUPPLIER / SPK ARAS</div>'
        f'<h1 style="margin:4px 0 2px">{title}</h1>'
        f'<div class="small-muted">{subtitle}</div>', unsafe_allow_html=True
    )


def show_table(data, columns=None, **kwargs):
    df = pd.DataFrame(data)
    if columns:
        df = df[columns]
    st.dataframe(df, use_container_width=True, hide_index=True, **kwargs)


def login_screen():
    _, center, _ = st.columns([1, 2, 1])
    with center:
        st.markdown("""
        <div class="login-wrap">
          <div style="font-size:34px">🐔</div>
          <div class="page-kicker">DECISION SUPPORT SYSTEM</div>
          <h1 style="margin:5px 0">Supplier ARAS</h1>
          <p style="color:#75839a">Sistem Pendukung Keputusan Pemilihan Supplier Ayam dengan metode ARAS.</p>
        </div>""", unsafe_allow_html=True)
        with st.form("login_form"):
            st.subheader("Masuk sebagai administrator")
            username = st.text_input("Username", value="admin")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Masuk ke aplikasi", use_container_width=True):
                if verify_login(username, password):
                    st.session_state.update(logged_in=True, username=username)
                    st.rerun()
                st.error("Username atau password tidak sesuai.")
        st.caption("Akun demo awal: admin / admin123. Ganti password melalui menu Pengaturan setelah masuk.")


def show_brand_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="padding:12px 7px 20px">
          <div style="font-size:27px">🐔</div>
          <div style="font-size:19px;font-weight:800;color:#fff">SUPPLIER</div>
          <div style="font-size:10px;letter-spacing:1.4px;color:#a9c0df">ARAS DECISION SYSTEM</div>
        </div>""", unsafe_allow_html=True)
        st.markdown("---")
        st.caption(f"ADMINISTRATOR · {st.session_state.get('username','admin').upper()}")
        page = st.radio("MENU UTAMA", [
            "Dashboard", "Data Supplier", "Data Kriteria", "Penilaian Supplier",
            "Perhitungan ARAS", "Hasil & Riwayat", "Pengaturan"
        ])
        st.markdown("---")
        st.caption("Supplier v1.0 · Demo akademik")
        if st.button("Keluar", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    return page


# ----------------------------- DASHBOARD ----------------------------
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
        st.info("Dataset awal yang tersedia adalah data simulasi untuk demonstrasi aplikasi, bukan data supplier aktual.")


# ----------------------------- DATA SUPPLIER ------------------------
def supplier_page():
    header("Data Supplier", "Kelola alternatif supplier ayam yang akan dinilai.")
    data = get_suppliers()
    if data:
        show_table(data, ["kode_supplier", "nama_supplier", "alamat", "no_telepon", "keterangan"],
                   column_config={"kode_supplier":"Kode", "nama_supplier":"Nama Supplier",
                                  "no_telepon":"Nomor Telepon", "keterangan":"Keterangan"})
    else:
        st.info("Belum ada supplier.")
    add_col, edit_col = st.columns(2)
    with add_col, st.expander("＋ Tambah supplier"):
        with st.form("add_supplier"):
            code = st.text_input("Kode supplier", placeholder="A6")
            name = st.text_input("Nama supplier")
            address = st.text_input("Alamat")
            phone = st.text_input("Nomor telepon")
            note = st.text_area("Keterangan")
            if st.form_submit_button("Simpan supplier", type="primary", use_container_width=True):
                try:
                    add_supplier(code, name, address, phone, note)
                    st.success("Supplier berhasil ditambahkan.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
    with edit_col, st.expander("✎ Ubah / hapus supplier"):
        if data:
            options = {f"{x['kode_supplier']} — {x['nama_supplier']}": x for x in data}
            item = options[st.selectbox("Pilih supplier", list(options))]
            with st.form("edit_supplier"):
                name = st.text_input("Nama supplier", item["nama_supplier"])
                address = st.text_input("Alamat", item.get("alamat") or "")
                phone = st.text_input("Nomor telepon", item.get("no_telepon") or "")
                note = st.text_area("Keterangan", item.get("keterangan") or "")
                save, delete = st.columns(2)
                do_save = save.form_submit_button("Simpan perubahan")
                do_delete = delete.form_submit_button("Hapus")
                if do_save:
                    update_supplier(item["id"], name, address, phone, note)
                    st.success("Data diperbarui.")
                    st.rerun()
                if do_delete:
                    try:
                        delete_supplier(item["id"])
                        st.success("Supplier dihapus.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))


# ----------------------------- DATA KRITERIA ------------------------
def criteria_page():
    header("Data Kriteria", "Atur kriteria, bobot kepentingan, dan jenis atribut.")
    data = get_criteria()
    total = sum(float(x["bobot"]) for x in data)
    x, y = st.columns([1, 2])
    x.metric("Jumlah kriteria", len(data))
    y.metric("Total bobot", f"{total*100:.2f}%", delta="Valid" if abs(total-1)<1e-8 else "Harus 100%")
    if data:
        df = pd.DataFrame(data)
        df["bobot"] = df["bobot"].map(lambda z: f"{float(z)*100:.2f}%")
        show_table(df, ["kode_kriteria", "nama_kriteria", "bobot", "atribut"])
    if abs(total-1) > 1e-8:
        st.warning("Total bobot harus tepat 100% sebelum perhitungan ARAS dapat dijalankan.")
    add_col, edit_col = st.columns(2)
    with add_col, st.expander("＋ Tambah kriteria"):
        with st.form("add_criteria"):
            code = st.text_input("Kode kriteria", placeholder="C6")
            name = st.text_input("Nama kriteria")
            weight = st.number_input("Bobot (%)", min_value=0.0, max_value=100.0, value=5.0, step=1.0)
            attr = st.selectbox("Atribut", ["Benefit", "Cost"])
            if st.form_submit_button("Simpan kriteria", type="primary"):
                try:
                    add_criterion(code, name, weight/100, attr)
                    st.success("Kriteria ditambahkan. Periksa kembali total bobot.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
    with edit_col, st.expander("✎ Ubah / hapus kriteria"):
        if data:
            opts = {f"{x['kode_kriteria']} — {x['nama_kriteria']}": x for x in data}
            item = opts[st.selectbox("Pilih kriteria", list(opts), key="edit_crit_select")]
            with st.form("edit_criteria"):
                name = st.text_input("Nama kriteria", item["nama_kriteria"])
                weight = st.number_input("Bobot (%)", min_value=0.0, max_value=100.0,
                                         value=float(item["bobot"])*100, step=1.0)
                attr = st.selectbox("Atribut", ["Benefit", "Cost"],
                                    index=0 if item["atribut"]=="Benefit" else 1)
                save, delete = st.columns(2)
                do_save, do_delete = save.form_submit_button("Simpan perubahan"), delete.form_submit_button("Hapus")
                if do_save:
                    update_criterion(item["id"], name, weight/100, attr)
                    st.success("Kriteria diperbarui.")
                    st.rerun()
                if do_delete:
                    try:
                        delete_criterion(item["id"])
                        st.success("Kriteria dihapus.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))


# ----------------------------- PENILAIAN ----------------------------
def assessment_page():
    header("Penilaian Supplier", "Masukkan nilai setiap alternatif berdasarkan kriteria yang telah ditetapkan.")
    suppliers, criteria = get_suppliers(), get_criteria()
    if not suppliers or not criteria:
        st.warning("Tambahkan supplier dan kriteria terlebih dahulu.")
        return
    choices = {f"{s['kode_supplier']} — {s['nama_supplier']}": s for s in suppliers}
    supplier = choices[st.selectbox("Pilih supplier yang akan dinilai", list(choices))]
    existing = {a["criteria_id"]: a["nilai"] for a in get_assessments(supplier["id"])}
    st.caption("Harga dimasukkan dalam rupiah per kilogram. Kriteria penilaian lainnya menggunakan skala 1–5.")
    with st.form("assessment_form"):
        vals = {}
        for crit in criteria:
            current = float(existing.get(crit["id"], 1 if crit["kode_kriteria"]=="C1" else 3))
            label = f"{crit['kode_kriteria']} · {crit['nama_kriteria']}"
            vals[crit["id"]] = (
                st.number_input(f"{label} (Rp/kg)", min_value=1.0, value=max(1.0, current), step=500.0)
                if crit["kode_kriteria"]=="C1" else
                st.slider(label, min_value=1, max_value=5, value=max(1, min(5, int(current))))
            )
        if st.form_submit_button("Simpan penilaian", type="primary", use_container_width=True):
            for cid, value in vals.items():
                save_assessment(supplier["id"], cid, float(value))
            st.success("Penilaian berhasil disimpan.")
            st.rerun()
    st.divider()
    st.subheader("Ringkasan penilaian")
    records = []
    for s in suppliers:
        lookup = {a["criteria_id"]: a["nilai"] for a in get_assessments(s["id"])}
        records.append({"Supplier": s["nama_supplier"], **{
            c["kode_kriteria"]: money(v) if v is not None and c["kode_kriteria"]=="C1"
            else v if v is not None else "Belum diisi"
            for c in criteria for v in [lookup.get(c["id"])]
        }})
    show_table(records)


# ----------------------------- EXPORT EXCEL -------------------------
def create_excel(results, run_id, calculated_at):
    columns = ["ranking", "kode_supplier", "nama_supplier", "nilai_si", "nilai_ki"]
    headings = ["Ranking", "Kode Supplier", "Nama Supplier", "Nilai Si", "Nilai Ki"]
    data = results[columns].copy()
    data.columns = headings
    output = BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.title, ws.sheet_view.showGridLines = "Hasil Ranking", False
    ws.merge_cells("A1:E1")
    ws["A1"] = "HASIL PERANGKINGAN SUPPLIER AYAM"
    ws["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor="142B50")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30
    ws.merge_cells("A2:E2")
    ws["A2"] = f"Supplier – Metode ARAS | Sesi #{run_id} | Waktu: {calculated_at}"
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="64748B")
    ws["A2"].alignment = Alignment(horizontal="left")
    for col, heading in enumerate(headings, 1):
        cell = ws.cell(4, col, heading)
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row_no, row in enumerate(data.itertuples(index=False, name=None), 5):
        for col, value in enumerate(row, 1):
            cell = ws.cell(row_no, col, value)
            cell.alignment = Alignment(vertical="center", horizontal="left" if col in (2, 3) else "center")
            if col in (4, 5):
                cell.number_format = "0.000000"
            if row_no == 5:
                cell.fill, cell.font = PatternFill("solid", fgColor="E8F2FC"), Font(bold=True, color="142B50")
    last = 4 + len(data)
    table = Table(displayName="TabelRankingSupplier", ref=f"A4:E{last}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False,
                                          showLastColumn=False, showRowStripes=True, showColumnStripes=False)
    ws.add_table(table)
    ws.freeze_panes, ws.auto_filter.ref = "A5", f"A4:E{last}"
    ws.row_dimensions[4].height = 24
    for col, width in {1:12, 2:18, 3:30, 4:18, 5:18}.items():
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.page_setup.orientation, ws.print_title_rows = "landscape", "1:4"
    ws.merge_cells(start_row=last+2, start_column=1, end_row=last+2, end_column=5)
    note = ws.cell(last+2, 1, "Catatan: hasil merupakan rekomendasi berdasarkan dataset dan bobot yang dimasukkan.")
    note.font, note.alignment = Font(italic=True, size=9, color="64748B"), Alignment(wrap_text=True)
    wb.save(output)
    return output.getvalue()


# ----------------------------- HASIL ARAS ---------------------------
def render_run(run_id):
    detail = get_run_detail(run_id)
    if not detail:
        st.warning("Detail perhitungan tidak ditemukan.")
        return
    st.subheader(f"Detail hasil perhitungan · Sesi #{run_id}")
    st.caption(f"Waktu perhitungan: {detail['run']['tanggal_hitung']}")
    st.markdown("**Matriks normalisasi**")
    show_table(detail["normalized_matrix"])
    st.markdown("**Matriks normalisasi berbobot**")
    show_table(detail["weighted_matrix"])
    st.markdown("**Hasil akhir perangkingan**")
    results = pd.DataFrame(detail["results"])
    display = results.rename(columns={"ranking":"Ranking", "kode_supplier":"Kode",
        "nama_supplier":"Nama Supplier", "nilai_si":"Nilai Si", "nilai_ki":"Nilai Ki"})
    st.dataframe(display, use_container_width=True, hide_index=True,
        column_config={"Nilai Si":st.column_config.NumberColumn(format="%.6f"),
                       "Nilai Ki":st.column_config.NumberColumn(format="%.6f")})
    best = results.iloc[0]
    st.success(f"Ranking pertama pada dataset ini: {best['nama_supplier']} · Ki = {best['nilai_ki']:.6f}")
    st.bar_chart(results.set_index("nama_supplier")[["nilai_ki"]].rename(columns={"nilai_ki":"Nilai Ki"}))
    st.download_button("Unduh hasil ranking (Excel .xlsx)",
        data=create_excel(results, run_id, detail["run"]["tanggal_hitung"]),
        file_name=f"ranking_supplier_sesi_{run_id}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", type="primary")


def calculation_page():
    header("Perhitungan ARAS", "Proses perhitungan dan tinjau tahapan metode secara transparan.")
    suppliers, criteria = get_suppliers(), get_criteria()
    if not suppliers or not criteria:
        st.warning("Data supplier dan kriteria belum tersedia.")
        return
    total = sum(float(c["bobot"]) for c in criteria)
    if abs(total-1) > 1e-8:
        st.error(f"Total bobot saat ini {total*100:.2f}%. Total bobot harus 100%.")
        return
    assessments = {(s["id"], a["criteria_id"]):a["nilai"]
                   for s in suppliers for a in get_assessments(s["id"])}
    missing = [f"{s['kode_supplier']} / {c['kode_kriteria']}" for s in suppliers
               for c in criteria if (s["id"], c["id"]) not in assessments]
    if missing:
        st.error("Penilaian belum lengkap: " + ", ".join(missing[:12]))
        return
    raw = [{"Alternatif":s["kode_supplier"], "Supplier":s["nama_supplier"],
            **{c["kode_kriteria"]:assessments[(s["id"], c["id"])] for c in criteria}}
           for s in suppliers]
    st.markdown("#### Matriks keputusan awal")
    show_table(raw)
    st.info("ARAS akan menambahkan alternatif optimal A0: nilai maksimum untuk Benefit dan minimum untuk Cost.")
    if st.button("Jalankan perhitungan ARAS", type="primary", use_container_width=True):
        try:
            result = calculate_and_save()
            st.session_state["latest_run_id"] = result["run_id"]
            st.success("Perhitungan berhasil disimpan.")
            st.rerun()
        except Exception as e:
            st.error(f"Perhitungan gagal: {e}")
    if run_id := st.session_state.get("latest_run_id"):
        st.divider()
        render_run(run_id)


def history_page():
    header("Hasil & Riwayat", "Lihat hasil perangkingan dari setiap sesi perhitungan yang tersimpan.")
    runs = get_runs()
    if not runs:
        st.info("Belum ada riwayat perhitungan. Jalankan perhitungan ARAS terlebih dahulu.")
        return
    show_table(runs)
    options = {f"Sesi #{r['id']} · {r['tanggal_hitung']}":r["id"] for r in runs}
    run_id = options[st.selectbox("Pilih sesi perhitungan", list(options))]
    render_run(run_id)
    with st.expander("Hapus sesi perhitungan terpilih"):
        st.warning("Tindakan ini hanya menghapus riwayat sesi yang dipilih, bukan data supplier atau kriteria.")
        if st.button("Hapus sesi ini", type="secondary"):
            delete_run(run_id)
            st.success("Riwayat dihapus.")
            st.rerun()


# ----------------------------- PENGATURAN ---------------------------
def settings_page():
    header("Pengaturan", "Pengaturan akun administrator.")
    st.subheader("Ubah password admin")
    with st.form("change_password"):
        old = st.text_input("Password saat ini", type="password")
        new = st.text_input("Password baru", type="password")
        confirm = st.text_input("Konfirmasi password baru", type="password")
        if st.form_submit_button("Ubah password", type="primary"):
            if new != confirm:
                st.error("Konfirmasi password tidak sama.")
            elif len(new) < 8:
                st.error("Password baru minimal 8 karakter.")
            elif not change_password(st.session_state["username"], old, new):
                st.error("Password saat ini salah.")
            else:
                st.success("Password berhasil diubah.")
    st.divider()
    st.subheader("Informasi dataset")
    st.info("Data awal yang dimasukkan aplikasi adalah dataset simulasi untuk demonstrasi akademik. Ganti dengan data yang telah diverifikasi apabila tersedia.")


def main():
    if not st.session_state.get("logged_in"):
        login_screen()
        return
    pages = {
        "Dashboard":dashboard, "Data Supplier":supplier_page, "Data Kriteria":criteria_page,
        "Penilaian Supplier":assessment_page, "Perhitungan ARAS":calculation_page,
        "Hasil & Riwayat":history_page, "Pengaturan":settings_page
    }
    pages[show_brand_sidebar()]()


if __name__ == "__main__":
    main()
