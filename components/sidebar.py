# components/sidebar.py
import streamlit as st
from streamlit_autorefresh import st_autorefresh
from datetime import date, timedelta
import os

def render_sidebar(default_date, refresh_interval_seconds):
    # Display logo at the top of sidebar
    logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ISI_logo.jpg")
    if os.path.exists(logo_path):
        st.sidebar.image(logo_path, use_container_width=True)
    else:
        st.sidebar.markdown("### 🚚 ISI Truck Dashboard")
    
    st.sidebar.title("⚙️ Filters & Settings")

    
    # === DATE SELECTION ===
    st.sidebar.markdown("### 📅 Date Selection")
    
    # Quick date selector with improved layout
    date_option = st.sidebar.radio(
        "Select Period",
        options=["Today", "Yesterday", "Last 7 Days", "Last 30 Days", "Custom Range"],
        index=0
    )
    
    if date_option == "Today":
        today = default_date if default_date else date.today()
        start_date = end_date = today
    elif date_option == "Yesterday":
        yesterday = (default_date if default_date else date.today()) - timedelta(days=1)
        start_date = end_date = yesterday
    elif date_option == "Last 7 Days":
        end_date = default_date if default_date else date.today()
        start_date = end_date - timedelta(days=6)
    elif date_option == "Last 30 Days":
        end_date = default_date if default_date else date.today()
        start_date = end_date - timedelta(days=29)
    else:  # Custom Range
        default_start = default_date - timedelta(days=6) if default_date else date.today() - timedelta(days=6)
        default_end = default_date if default_date else date.today()
        
        date_range = st.sidebar.date_input(
            "Select date range",
            value=(default_start, default_end),
            help="Select start and end dates for the report period"
        )
        
        # Handle both single date and date range
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
        elif isinstance(date_range, tuple) and len(date_range) == 1:
            start_date = end_date = date_range[0]
        else:
            start_date = end_date = date_range
    
    # Show selected date range
    if start_date == end_date:
        st.sidebar.success(f"📅 {start_date}")
    else:
        days_diff = (end_date - start_date).days + 1
        st.sidebar.success(f"📅 {start_date} to {end_date} ({days_diff} days)")
    
    st.sidebar.divider()
    
    # === REFRESH SETTINGS ===
    st.sidebar.markdown("### 🔄 Refresh Settings")
    
    # Auto refresh toggle
    auto_refresh = st.sidebar.toggle("Auto-refresh enabled", value=True)
    
    if auto_refresh:
        st.sidebar.caption(f"⏱️ Refreshing every {refresh_interval_seconds} seconds")
    
    # Manual refresh button
    manual_refresh = st.sidebar.button("🔄 Refresh Now", use_container_width=True, type="primary")
    
    st.sidebar.divider()
    
    # === FILTERS ===
    st.sidebar.markdown("### 🔍 Filters")

    # Upload/Unload selector with icons
    upload_type = st.sidebar.selectbox(
        "📦 Operation Type",
        options=["All", "Loading", "Unloading"],
        index=0,
        help="Filter by loading or unloading operations"
    )

    # Product groups (multi) with select all option
    product_options = ["Pipe", "Coil", "Trading", "Roofing", "PU", "BM", "Other"]
    
    col1, col2 = st.sidebar.columns([3, 1])
    with col1:
        st.markdown("**Product Groups**")
    with col2:
        if st.button("All", key="select_all_products"):
            product_selected = product_options
        else:
            product_selected = None
    
    if product_selected is None:
        product_selected = st.sidebar.multiselect(
            "Select products",
            options=product_options,
            default=product_options,
            label_visibility="collapsed"
        )
    
    st.sidebar.divider()
    
    # === QUICK STATS ===
    st.sidebar.markdown("### 📊 Quick Stats")
    st.sidebar.caption(f"📅 Period: {start_date} to {end_date}")
    st.sidebar.caption(f"📦 Products: {len(product_selected)} selected")
    st.sidebar.caption(f"🔄 Mode: {upload_type}")

    return {
        "start_date": start_date,
        "end_date": end_date,
        "auto_refresh": auto_refresh,
        "manual_refresh": manual_refresh,
        "upload_type": None if upload_type == "All" else upload_type,
        "product_selected": product_selected
    }

