import streamlit as st

from database import change_password
from ui.components import header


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
