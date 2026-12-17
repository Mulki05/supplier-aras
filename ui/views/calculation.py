import pandas as pd
import streamlit as st

from database import calculate_and_save, get_assessments, get_criteria, get_run_detail, get_suppliers
from ui.components import header, show_table
from ui.export import create_excel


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
    display = results.rename(columns={"ranking": "Ranking", "kode_supplier": "Kode",
        "nama_supplier": "Nama Supplier", "nilai_si": "Nilai Si", "nilai_ki": "Nilai Ki"})
    st.dataframe(display, use_container_width=True, hide_index=True,
        column_config={"Nilai Si": st.column_config.NumberColumn(format="%.6f"),
                       "Nilai Ki": st.column_config.NumberColumn(format="%.6f")})
    best = results.iloc[0]
    st.success(f"Ranking pertama pada dataset ini: {best['nama_supplier']} · Ki = {best['nilai_ki']:.6f}")
    st.bar_chart(results.set_index("nama_supplier")[["nilai_ki"]].rename(columns={"nilai_ki": "Nilai Ki"}))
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
    assessments = {(s["id"], a["criteria_id"]): a["nilai"]
                   for s in suppliers for a in get_assessments(s["id"])}
    missing = [f"{s['kode_supplier']} / {c['kode_kriteria']}" for s in suppliers
               for c in criteria if (s["id"], c["id"]) not in assessments]
    if missing:
        st.error("Penilaian belum lengkap: " + ", ".join(missing[:12]))
        return
    raw = [{"Alternatif": s["kode_supplier"], "Supplier": s["nama_supplier"],
            **{c["kode_kriteria"]: assessments[(s["id"], c["id"])] for c in criteria}}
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
