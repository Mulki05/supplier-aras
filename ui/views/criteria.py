import pandas as pd
import streamlit as st

from database import add_criterion, delete_criterion, get_criteria, update_criterion
from ui.components import header, show_table


def criteria_page():
    header("Data Kriteria", "Atur kriteria, bobot kepentingan, dan jenis atribut.")
    data = get_criteria()
    total = sum(float(x["bobot"]) for x in data)
    x, y = st.columns([1, 2])
    x.metric("Jumlah kriteria", len(data))
    y.metric("Total bobot", f"{total*100:.2f}%", delta="Valid" if abs(total-1) < 1e-8 else "Harus 100%")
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
                                    index=0 if item["atribut"] == "Benefit" else 1)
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
