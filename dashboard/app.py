import sys
import os

# Ensure subway_system root is importable (for core/ai/auth packages)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import datetime as dt_lib
from auth.auth import authenticate
from core.predict import predict
from core.alerts import get_level
from ai.insights import generate_insight
from utils.stations import STATION_MAP, REVERSE_MAP
from utils.station_weights import STATION_WEIGHTS
from utils.logger import log

# Station names for the UI (real names → internal codes via REVERSE_MAP)
_station_names = list(STATION_MAP.values())

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Subway Ridership Forecasting Prediction System",
    page_icon="🚇",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* Dark background */
    .stApp { background: #0d1117; color: #e6edf3; }

    /* Sidebar */
    section[data-testid="stSidebar"] { background: #161b22; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: #1c2128;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 16px;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #238636, #2ea043);
        color: #fff;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 10px 28px;
        transition: opacity .2s;
    }
    .stButton > button:hover { opacity: .85; }

    /* Header bar */
    .header-bar {
        background: linear-gradient(90deg, #238636 0%, #1f6feb 100%);
        padding: 20px 32px;
        border-radius: 12px;
        margin-bottom: 24px;
    }
    .header-bar h1 { color: #fff; margin: 0; font-size: 1.8rem; }
    .header-bar p  { color: rgba(255,255,255,.8); margin: 4px 0 0; font-size: .95rem; }

    /* Alert badge */
    .badge-critical { background:#7d1a1a; color:#fff; padding:4px 12px; border-radius:20px; font-size:.8rem; font-weight:600; }
    .badge-high     { background:#da3633; color:#fff; padding:4px 12px; border-radius:20px; font-size:.8rem; font-weight:600; }
    .badge-normal   { background:#1f6feb; color:#fff; padding:4px 12px; border-radius:20px; font-size:.8rem; font-weight:600; }
    .badge-low      { background:#388bfd; color:#fff; padding:4px 12px; border-radius:20px; font-size:.8rem; font-weight:600; }

    /* Divider */
    hr { border-color: #30363d; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Authentication ─────────────────────────────────────────────────────────────
if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    col_center = st.columns([1, 2, 1])[1]
    with col_center:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown(
            """
            <div style="background:#161b22;border:1px solid #30363d;border-radius:16px;padding:40px 36px;text-align:center">
                <h2 style="color:#e6edf3;margin-bottom:4px">🚇 Subway Ridership Forecasting Prediction System</h2>
                <p style="color:#8b949e;margin-bottom:28px">Decision-Support System · Create an account to get started</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_register, tab_login = st.tabs(["📝 Register", "🔐 Login"])

        # ── Register tab ──────────────────────────────────────────────────
        with tab_register:
            st.markdown(
                "<p style='color:#8b949e;margin-bottom:12px'>Create a new account</p>",
                unsafe_allow_html=True,
            )
            reg_user = st.text_input("Choose a username", key="reg_user", placeholder="e.g. john_doe")
            reg_pass = st.text_input("Choose a password", type="password", key="reg_pass", placeholder="Min 4 characters")
            reg_pass2 = st.text_input("Confirm password", type="password", key="reg_pass2", placeholder="Re-enter password")

            if st.button("Create Account", use_container_width=True, key="btn_register"):
                if not reg_user.strip() or not reg_pass:
                    st.error("❌ Please fill in all fields.")
                elif reg_pass != reg_pass2:
                    st.error("❌ Passwords do not match.")
                else:
                    from auth.auth import register
                    ok, msg = register(reg_user, reg_pass)
                    if ok:
                        st.success(f"✅ {msg}")
                        st.info("👉 Switch to the **Login** tab to sign in.")
                    else:
                        st.error(f"❌ {msg}")

        # ── Login tab ────────────────────────────────────────────────────
        with tab_login:
            st.markdown(
                "<p style='color:#8b949e;margin-bottom:12px'>Sign in to your account</p>",
                unsafe_allow_html=True,
            )
            login_user = st.text_input("Username", key="login_user", placeholder="Your username")
            login_pass = st.text_input("Password", type="password", key="login_pass", placeholder="Your password")

            if st.button("Login", use_container_width=True, key="btn_login"):
                if not login_user.strip() or not login_pass:
                    st.error("❌ Please enter both username and password.")
                elif authenticate(login_user, login_pass):
                    st.session_state.login = True
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials. Please check your username and password.")

    st.stop()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="header-bar">
        <h1>🚇 Subway Ridership Forecasting Prediction System</h1>
        <p>Hybrid Analytics · Random Forest + Linear Regression · Multi-Station · AI Insights</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Sidebar controls ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Controls")
    st.markdown("---")

    station_name = st.selectbox("🏙️ Station", _station_names)
    station_code = REVERSE_MAP[station_name]
    mode = st.radio("📅 Mode", ["Single Date", "Date Range"])
    st.markdown("---")
    st.markdown("**Credentials**")
    st.code("admin / 1234\nuser  / 1234", language="text")
    if st.button("🔓 Logout"):
        st.session_state.login = False
        st.rerun()

def run_prediction(start, end, station_code, station_name):
    from utils.station_weights import STATION_WEIGHTS
    dates = pd.date_range(start=start, end=end)

    results = []
    weight = STATION_WEIGHTS.get(station_name, 1.0)
    
    for d in dates:
        base_val, typ = predict(d)
        val = int(base_val * weight)
        
        results.append({
            "date": str(d.date()),
            "day": d.strftime("%A"),
            "station": station_name,
            "passengers": val,
            "level": get_level(val),
            "type": typ
        })

    return pd.DataFrame(results)


def _badge_class(level: str) -> str:
    """Map alert level to CSS badge class."""
    return {
        "Critical": "badge-critical",
        "High": "badge-high",
        "Normal": "badge-normal",
        "Low": "badge-low",
    }.get(level, "badge-normal")


# ── Main panel ────────────────────────────────────────────────────────────────
if mode == "Single Date":
    st.subheader("🔍 Single Date Prediction")

    d = st.date_input("Select Date")

    if st.button("Predict All Stations"):

        try:
            # base prediction
            base_val, typ = predict(pd.to_datetime(d))

            results = []

            for station in STATION_MAP.values():

                weight = STATION_WEIGHTS.get(station, 1.0)

                val = int(base_val * weight)

                results.append({
                    "station": station,
                    "passengers": val,
                    "level": get_level(val),
                    "insight": generate_insight(val, pd.to_datetime(d).strftime("%A"))
                })

            df = pd.DataFrame(results)

            # -------------------
            # KPI CARDS
            # -------------------
            col1, col2, col3 = st.columns(3)

            col1.metric("Total Passengers", int(df['passengers'].sum()))
            col2.metric("Highest Station", df.loc[df['passengers'].idxmax()]['station'])
            col3.metric("Lowest Station", df.loc[df['passengers'].idxmin()]['station'])

            # -------------------
            # TABLE
            # -------------------
            st.subheader("📊 Station-wise Prediction")
            st.dataframe(df)

            # -------------------
            # GRAPH
            # -------------------
            st.subheader("📈 Station Comparison")
            st.bar_chart(df.set_index("station")["passengers"])
            
            st.markdown("---")
            col_csv, col_pdf = st.columns(2)
            csv = df.to_csv(index=False).encode("utf-8")
            col_csv.download_button("⬇ Download Report (CSV)", csv, file_name=f"single_date_{d}.csv", mime="text/csv", use_container_width=True)
            from utils.export import generate_pdf_report
            pdf_bytes = generate_pdf_report(df, title=f"Station Prediction for {d}")
            col_pdf.download_button("📄 Download Report (PDF)", pdf_bytes, file_name=f"single_date_{d}.pdf", mime="application/pdf", use_container_width=True)

        except Exception as e:
            st.error(f"Error: {str(e)}")

else:
    st.subheader("📆 Date Range Prediction")
    c1, c2 = st.columns(2)
    with c1:
        s = st.date_input(
            "Start Date",
            value=dt_lib.date.today(),
            min_value=dt_lib.date(2005, 1, 1),
            max_value=dt_lib.date(2050, 12, 31),
        )
    with c2:
        e = st.date_input(
            "End Date",
            value=dt_lib.date.today(),
            min_value=dt_lib.date(2005, 1, 1),
            max_value=dt_lib.date(2050, 12, 31),
        )

    if st.button("▶ Predict Range", use_container_width=False):
        # ── Validation ────────────────────────────────────────────────────
        if s > e:
            st.error("❌ Invalid date range: Start date must be before End date.")
            st.stop()
        if (e - s).days > 365:
            st.warning("⚠️ Large date range (>1 year) — predictions may be less accurate for distant future dates.")

        try:
            with st.spinner("Running predictions…"):
                log(f"Prediction run for {s} to {e}")
                df = run_prediction(s, e, station_code, station_name)
                df['insight'] = df.apply(lambda r: generate_insight(r['passengers'], r['day']), axis=1)
                log(f"Range complete: {len(df)} days | avg={int(df['passengers'].mean())} pax")

            st.markdown("---")

            # KPIs
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("📈 Avg Passengers", f"{int(df['passengers'].mean()):,}")
            k2.metric("🔝 Peak Day", df.loc[df['passengers'].idxmax(), 'date'])
            k3.metric("🔻 Lowest Day", df.loc[df['passengers'].idxmin(), 'date'])
            k4.metric("📅 Days Covered", len(df))

            st.markdown("### 📊 Ridership Trend")
            st.line_chart(df.set_index("date")["passengers"])

            st.markdown("### 📋 Full Data")
            st.dataframe(df, use_container_width=True)

            # =================================================
            # 🚀 ADVANCED ANALYTICS (safe zone — df only)
            # =================================================
            st.markdown("---")
            st.markdown("### 📊 Advanced Analytics")

            # 1. Trend change %
            df["change_%"] = df["passengers"].pct_change().mul(100).round(2)
            with st.expander("📉 Daily Trend Change (%)"):
                st.dataframe(df[["date", "day", "passengers", "change_%"]], use_container_width=True)

            # 2. Peak & Lowest callouts
            peak = df.loc[df["passengers"].idxmax()]
            low  = df.loc[df["passengers"].idxmin()]
            col_peak, col_low = st.columns(2)
            col_peak.success(f"🔥 **Peak Day:** {peak['day']} {peak['date']} — {int(peak['passengers']):,} passengers")
            col_low.warning(f"📉 **Lowest Day:** {low['day']} {low['date']} — {int(low['passengers']):,} passengers")

            # 3. Passengers Comparison Bar Graph
            st.markdown("#### 📊 Passengers Comparison")
            st.bar_chart(df.set_index("date")["passengers"])

            # CSV and PDF export
            col_csv, col_pdf = st.columns(2)
            csv = df.to_csv(index=False).encode("utf-8")
            col_csv.download_button(
                "⬇ Download Report (CSV)",
                csv,
                file_name=f"ridership_{station_name}_{s}_{e}.csv",
                mime="text/csv",
                use_container_width=True,
            )
            from utils.export import generate_pdf_report
            pdf_bytes = generate_pdf_report(df, title=f"Range Report: {station_name}")
            col_pdf.download_button(
                "📄 Download Report (PDF)",
                pdf_bytes,
                file_name=f"ridership_{station_name}_{s}_{e}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"Error: {str(e)}")
            log(f"ERROR in range prediction: {e}")
