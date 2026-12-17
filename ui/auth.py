import streamlit as st

from database import verify_login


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
                else:
                    st.error("Username atau password tidak sesuai.")
