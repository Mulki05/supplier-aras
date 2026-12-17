import streamlit as st

from database import init_db, seed_demo_data
from ui.auth import login_screen
from ui.sidebar import show_brand_sidebar
from ui.theme import inject_theme
from ui.views.assessment import assessment_page
from ui.views.calculation import calculation_page
from ui.views.criteria import criteria_page
from ui.views.dashboard import dashboard
from ui.views.history import history_page
from ui.views.settings import settings_page
from ui.views.supplier import supplier_page

st.set_page_config(page_title="Supplier ARAS", page_icon="🐔", layout="wide",
                   initial_sidebar_state="expanded")
init_db()
seed_demo_data()
inject_theme()

PAGES = {
    "Dashboard": dashboard,
    "Data Supplier": supplier_page,
    "Data Kriteria": criteria_page,
    "Penilaian Supplier": assessment_page,
    "Perhitungan ARAS": calculation_page,
    "Hasil & Riwayat": history_page,
    "Pengaturan": settings_page,
}


def main():
    if not st.session_state.get("logged_in"):
        login_screen()
        return
    PAGES[show_brand_sidebar()]()


if __name__ == "__main__":
    main()
