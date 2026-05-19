"""Live Monitor — real-time simulation of passenger flow."""
import streamlit as st
import random
import time
from core.predict import predict
from core.alerts import get_level
from utils.stations import STATION_MAP
import pandas as pd
import datetime as dt_lib


def render():
    st.subheader("⚡ Live Passenger Monitor")
    st.caption("Simulated real-time passenger flow across all stations")

    # Controls
    col_a, col_b = st.columns([1, 3])
    with col_a:
        refresh = st.toggle("🔴 Live Mode", value=False, key="live_toggle")

    today = pd.to_datetime(dt_lib.date.today())

    # Build station data
    # Cache the base predictions so we don't run the ML models every single second
    if "live_base_preds" not in st.session_state or st.session_state.get("live_date") != today:
        st.session_state.live_base_preds = {}
        st.session_state.live_date = today
        for code in STATION_MAP.keys():
            base, _ = predict(today, code)
            st.session_state.live_base_preds[code] = base

    station_data = []
    for code, name in STATION_MAP.items():
        base = st.session_state.live_base_preds[code]
        noise = random.randint(-int(base * 0.05), int(base * 0.05))
        live_val = base + noise
        delta = noise
        level = get_level(live_val)
        station_data.append({
            'code': code, 'name': name, 'passengers': live_val,
            'delta': delta, 'level': level, 'base': base,
        })

    # Total system KPIs
    total = sum(s['passengers'] for s in station_data)
    avg = total // len(station_data)
    critical_count = sum(1 for s in station_data if s['level'] == 'Critical')
    high_count = sum(1 for s in station_data if s['level'] == 'High')

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("🚇 System Total", f"{total:,}")
    k2.metric("📊 Avg Per Station", f"{avg:,}")
    k3.metric("🔴 Critical Alerts", critical_count)
    k4.metric("🟠 High Alerts", high_count)

    st.markdown("---")

    # Station cards in 2-column grid
    for i in range(0, len(station_data), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            if i + j < len(station_data):
                s = station_data[i + j]
                delta_str = f"+{s['delta']:,}" if s['delta'] >= 0 else f"{s['delta']:,}"
                badge_map = {'Critical': '🔴', 'High': '🟠', 'Normal': '🔵', 'Low': '🟢'}
                badge = badge_map.get(s['level'], '🔵')

                with col:
                    st.metric(
                        label=f"{badge} {s['name']}",
                        value=f"{s['passengers']:,}",
                        delta=delta_str,
                    )

    # Auto-refresh
    if refresh:
        time.sleep(3)
        st.rerun()
