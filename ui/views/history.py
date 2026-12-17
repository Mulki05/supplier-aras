import streamlit as st

from database import delete_run, get_runs
from ui.components import header, show_table
from ui.views.calculation import render_run


def history_page():
    header("Hasil & Riwayat", "Lihat hasil perangkingan dari setiap sesi perhitungan yang tersimpan.")
    runs = get_runs()
    if not runs:
        st.info("Belum ada riwayat perhitungan. Jalankan perhitungan ARAS terlebih dahulu.")
        return
    show_table(runs)
    options = {f"Sesi #{r['id']} · {r['tanggal_hitung']}": r["id"] for r in runs}
    run_id = options[st.selectbox("Pilih sesi perhitungan", list(options))]
    render_run(run_id)
    with st.expander("Hapus sesi perhitungan terpilih"):
        st.warning("Tindakan ini hanya menghapus riwayat sesi yang dipilih, bukan data supplier atau kriteria.")
        if st.button("Hapus sesi ini", type="secondary"):
            delete_run(run_id)
            st.success("Riwayat dihapus.")
            st.rerun()
