import streamlit as st

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root, .stApp {
  --text-color: #17233c;
  --background-color: #f5f7fb;
  --secondary-background-color: #ffffff;
  --primary-color: #1d4e89;
}

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f5f7fb; color: #17233c; }
[data-testid="stHeader"] { background: rgba(245, 247, 251, .92); }
.block-container { padding-top: 1.8rem; padding-bottom: 3rem; max-width: 1450px; }

/* Main area: dark text on the light surface */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5 { color: #142747; letter-spacing: -.4px; }
[data-testid="stMain"] { color: #17233c; }
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
[data-testid="stWidgetLabel"] label, [data-testid="stWidgetLabel"] p { color: #17233c; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p, .small-muted { color: #6b7a92; }
.stApp input, .stApp textarea { color: #17233c; }
.stApp input::placeholder, .stApp textarea::placeholder { color: #9aa8bc; }
[data-baseweb="select"] span, [data-baseweb="select"] div { color: #17233c; }
[data-baseweb="popover"] li, [data-baseweb="popover"] span, [data-baseweb="popover"] div { color: #17233c; }
[data-testid="stMain"] [data-testid="stExpander"] summary,
[data-testid="stMain"] [data-testid="stExpander"] summary p { color: #142747; font-weight: 650; }

/* Sidebar: light text on the dark brand surface */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #101f3c, #142b50); border-right: 1px solid #1d355b; }
[data-testid="stSidebar"] * { color: #eaf0fb !important; }
[data-testid="stSidebar"] div[role="radiogroup"] label, [data-testid="stSidebar"] .stRadio label {
  padding: 7px 10px; border-radius: 9px; transition: background .15s ease;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover,
[data-testid="stSidebar"] .stRadio label:hover { background: #203b65; }
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
  background: #274a7d; box-shadow: inset 3px 0 0 #7fb0e8;
}
[data-testid="stSidebar"] div.stButton>button {
  background: #244D78 !important; color: #ffffff !important; border: 1px solid #365F89 !important;
  border-radius: 10px !important; font-weight: 600 !important; min-height: 42px !important;
}
[data-testid="stSidebar"] div.stButton>button:hover { background: #356A9F !important; border-color: #5B8DBB !important; }
[data-testid="stSidebar"] div.stButton>button:active { background: #163D6D !important; }

/* Metrics */
div[data-testid="stMetric"] {
  background: #ffffff; border: 1px solid #e5eaf2; padding: 17px 19px; border-radius: 14px;
  box-shadow: 0 3px 12px #1830540a;
}
div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] p { color: #71809a; font-weight: 600; }
div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] * { color: #142747; font-weight: 800; }

/* Buttons */
.stButton>button, .stDownloadButton>button, .stFormSubmitButton>button,
[data-testid="stFormSubmitButton"] button {
  border-radius: 9px; font-weight: 650; min-height: 2.55rem;
  background: #ffffff; color: #17335c; border: 1px solid #cfdbea;
}
.stButton>button:hover, .stDownloadButton>button:hover, .stFormSubmitButton>button:hover,
[data-testid="stFormSubmitButton"] button:hover {
  border-color: #1d4e89; color: #1d4e89; background: #f7faff;
}
.stButton>button p, .stDownloadButton>button p, .stFormSubmitButton>button p,
[data-testid="stFormSubmitButton"] button p { color: inherit !important; }
.stButton>button[kind="primary"], .stDownloadButton>button[kind="primary"],
.stFormSubmitButton>button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"] {
  background: #1d4e89; border: 1px solid #1d4e89; color: #ffffff;
}
.stButton>button[kind="primary"]:hover, .stDownloadButton>button[kind="primary"]:hover,
.stFormSubmitButton>button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
  background: #163d6d; border-color: #163d6d; color: #ffffff;
}

/* Containers and inputs */
div[data-testid="stDataFrame"] { border: 1px solid #e5eaf2; border-radius: 12px; overflow: hidden; }
div[data-testid="stExpander"] { background: #ffffff; border: 1px solid #e5eaf2; border-radius: 12px; }
div[data-baseweb="input"]>div, div[data-baseweb="select"]>div, div[data-baseweb="textarea"]>div {
  border-radius: 9px; background: #ffffff; border-color: #d7e1ee;
}
hr { border-color: #e5eaf2; }

/* Brand blocks */
.brand-card {
  background: linear-gradient(120deg, #142747, #1d4e89); border-radius: 17px; padding: 23px 25px;
  color: #ffffff; box-shadow: 0 8px 22px #14274722; margin-bottom: 18px;
}
.brand-card h1 { color: #ffffff; margin: 0; font-size: 27px; }
.brand-card p { color: #d6e4f8; margin: 5px 0 0; font-size: 13px; }
.page-kicker { color: #6780a2; font-size: 11px; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; }
.info-card {
  background: #ffffff; border: 1px solid #e5eaf2; border-radius: 14px; padding: 17px 18px; min-height: 105px;
}
.info-card .label { color: #75839a; font-size: 12px; font-weight: 700; }
.info-card .value { color: #142747; font-size: 25px; font-weight: 800; margin-top: 8px; }
.info-card .hint { color: #8a97aa; font-size: 11px; margin-top: 2px; }
.small-muted { color: #78869c; font-size: 12px; }
.login-wrap {
  width: 100%; box-sizing: border-box; margin: 0 auto 24px; background: #ffffff;
  border: 1px solid #e5eaf2; border-radius: 20px; padding: 30px; box-shadow: 0 14px 40px #14274714;
}
</style>
"""


def inject_theme():
    st.markdown(_CSS, unsafe_allow_html=True)
