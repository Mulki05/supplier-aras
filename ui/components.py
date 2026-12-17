import pandas as pd
import streamlit as st


def money(value):
    return "Rp" + f"{float(value):,.0f}".replace(",", ".")


def header(title, subtitle):
    st.markdown(
        f'<div class="page-kicker">SUPPLIER / SPK ARAS</div>'
        f'<h1 style="margin:4px 0 2px">{title}</h1>'
        f'<div class="small-muted">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def show_table(data, columns=None, **kwargs):
    df = pd.DataFrame(data)
    if columns:
        df = df[columns]
    st.dataframe(df, use_container_width=True, hide_index=True, **kwargs)
