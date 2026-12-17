import streamlit as st


def show_brand_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="padding:12px 7px 20px">
          <div style="font-size:27px">🐔</div>
          <div style="font-size:19px;font-weight:800;color:#fff">SUPPLIER</div>
          <div style="font-size:10px;letter-spacing:1.4px;color:#a9c0df">ARAS DECISION SYSTEM</div>
        </div>""", unsafe_allow_html=True)
        st.markdown("---")
        st.caption(f"ADMINISTRATOR · {st.session_state.get('username', 'admin').upper()}")
        page = st.radio("MENU UTAMA", [
            "Dashboard", "Data Supplier", "Data Kriteria", "Penilaian Supplier",
            "Perhitungan ARAS", "Hasil & Riwayat", "Pengaturan"
        ])
        st.markdown("---")
        st.caption("Supplier v1.0")
        if st.button("Keluar", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    return page
