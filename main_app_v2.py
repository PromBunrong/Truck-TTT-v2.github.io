# main_app_v2.py - Enhanced Professional Dashboard
import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd

# ---------------- CONFIG IMPORTS ----------------
from config.config import REFRESH_INTERVAL_SECONDS, DEBUG_MODE
from data.loader import load_all_sheets, get_current_date_from_sheets
from data.processor import clean_sheet_dfs

# ---------------- COMPONENT IMPORTS ----------------
from components.sidebar import render_sidebar
from components.tab_overview import show_overview_tab
from components.tab_live_tracking import show_live_tracking_tab
from components.tab_analytics import show_analytics_tab
from components.tab_reports import show_reports_tab
from components.styles import inject_styles

# ----------------------------------------------------
# APP CONFIG
# ----------------------------------------------------
st.set_page_config(
    page_title="🚚 Truck Turnaround Dashboard v2.0",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject enhanced CSS styles
try:
    inject_styles()
except Exception:
    pass

# Initialize session state for theme
if "theme" not in st.session_state:
    st.session_state.theme = "light"

# ----------------------------------------------------
# HEADER WITH THEME TOGGLE
# ----------------------------------------------------
col1, col2 = st.columns([6, 1])

with col1:
    st.title("🚚 Truck Turnaround Live Dashboard v2.0")
    st.caption("Professional real-time monitoring and analytics system")

with col2:
    # Theme toggle
    theme_label = "🌙 Dark" if st.session_state.theme == "light" else "☀️ Light"
    if st.button(theme_label, use_container_width=True):
        st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
        st.rerun()

# Apply theme
if st.session_state.theme == "dark":
    st.markdown(
        """
        <script>
        document.documentElement.setAttribute('data-theme', 'dark');
        </script>
        """,
        unsafe_allow_html=True
    )

st.divider()

# ----------------------------------------------------
# LOAD DATA
# ----------------------------------------------------
with st.spinner("Loading data..."):
    raw_dfs = load_all_sheets()
    default_date = get_current_date_from_sheets(raw_dfs)

# ----------------------------------------------------
# FUNCTION: Safe Rerun
# ----------------------------------------------------
def safe_rerun():
    """Safe rerun across Streamlit versions"""
    try:
        return st.rerun()
    except Exception:
        try:
            return st.experimental_rerun()
        except Exception:
            try:
                st.markdown("<meta http-equiv='refresh' content='0'>", unsafe_allow_html=True)
                return
            except Exception:
                st.stop()
                return

# ----------------------------------------------------
# SIDEBAR
# ----------------------------------------------------
filters = render_sidebar(default_date, REFRESH_INTERVAL_SECONDS)

# ----------------------------------------------------
# AUTO REFRESH LOGIC
# ----------------------------------------------------
if filters["auto_refresh"]:
    count = st_autorefresh(interval=REFRESH_INTERVAL_SECONDS * 1000, key="autorefresh_v2")

# Manual refresh button
if filters["manual_refresh"]:
    with st.spinner("Refreshing data..."):
        try:
            st.cache_data.clear()
        except Exception:
            try:
                st.caching.clear_cache()
            except Exception:
                pass
        safe_rerun()

# ----------------------------------------------------
# CLEAN + PROCESS DATA
# ----------------------------------------------------
dfs = clean_sheet_dfs(raw_dfs)

# ----------------------------------------------------
# DEBUG PANEL (Optional)
# ----------------------------------------------------
if DEBUG_MODE:
    with st.sidebar.expander("🧑‍💻 Debug Info", expanded=False):
        st.write("🌐 Server Time:", pd.Timestamp.now(tz="Asia/Phnom_Penh"))
        st.write("📊 Data Loaded:")
        for name, df in dfs.items():
            st.write(f"- {name}: {len(df)} records")
        st.caption("Debug mode active")

# ----------------------------------------------------
# MAIN TABBED INTERFACE
# ----------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview",
    "🔴 Live Tracking",
    "📈 Analytics",
    "📄 Reports"
])

with tab1:
    show_overview_tab(dfs, filters)

with tab2:
    show_live_tracking_tab(dfs, filters)

with tab3:
    show_analytics_tab(dfs, filters)

with tab4:
    show_reports_tab(dfs, filters)

# ----------------------------------------------------
# FOOTER
# ----------------------------------------------------
st.divider()

footer_col1, footer_col2, footer_col3 = st.columns(3)

with footer_col1:
    st.caption(f"🔄 Auto-refresh: {REFRESH_INTERVAL_SECONDS}s")

with footer_col2:
    st.caption(f"📅 Date Range: {filters['start_date']} to {filters['end_date']}")

with footer_col3:
    st.caption("🚀 Dashboard v2.0 - Professional Edition")

# Show last update time
if "last_update" not in st.session_state:
    st.session_state.last_update = pd.Timestamp.now(tz="Asia/Phnom_Penh")

st.caption(f"🕐 Last Updated: {st.session_state.last_update.strftime('%Y-%m-%d %H:%M:%S')}")
