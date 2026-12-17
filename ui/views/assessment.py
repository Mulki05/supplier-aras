import streamlit as st

from database import get_assessments, get_criteria, get_suppliers, save_assessment
from ui.components import header, money, show_table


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
            current = float(existing.get(crit["id"], 1 if crit["kode_kriteria"] == "C1" else 3))
            label = f"{crit['kode_kriteria']} · {crit['nama_kriteria']}"
            vals[crit["id"]] = (
                st.number_input(f"{label} (Rp/kg)", min_value=1.0, value=max(1.0, current), step=500.0)
                if crit["kode_kriteria"] == "C1" else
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
            c["kode_kriteria"]: money(v) if v is not None and c["kode_kriteria"] == "C1"
            else v if v is not None else "Belum diisi"
            for c in criteria for v in [lookup.get(c["id"])]
        }})
    show_table(records)
