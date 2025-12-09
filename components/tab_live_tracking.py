# components/tab_live_tracking.py
import streamlit as st
import pandas as pd
from components.current_waiting import show_current_waiting
from components.loading_durations_status import show_loading_durations_status
from utils.alerts import run_all_checks

def show_live_tracking_tab(dfs, filters):
    """Enhanced Live Tracking tab with alerts and interactive tables"""
    
    st.header("🔴 Live Tracking")
    
    # Get data for alert system
    from data.metrics import compute_per_truck_metrics
    
    df_kpi = compute_per_truck_metrics(
        dfs['security'], dfs['status'], dfs['logistic'], dfs['driver'],
        start_date=filters["start_date"],
        end_date=filters["end_date"],
        product_filter=filters["product_selected"],
        upload_type=filters["upload_type"],
        use_fallbacks=False
    )
    
    # Prepare waiting trucks data
    df_status = dfs['status'].copy()
    df_status["Timestamp"] = pd.to_datetime(df_status["Timestamp"], errors="coerce")
    df_status["Date"] = df_status["Timestamp"].dt.date
    
    status_filtered = df_status[
        (df_status["Date"] >= filters["start_date"]) & 
        (df_status["Date"] <= filters["end_date"])
    ]
    
    if "Product_Group" in status_filtered.columns and filters["product_selected"]:
        status_filtered = status_filtered[status_filtered["Product_Group"].isin(filters["product_selected"])]
    
    if not status_filtered.empty:
        if "Product_Group" in status_filtered.columns:
            latest_status = status_filtered.sort_values("Timestamp").groupby(["Truck_Plate_Number", "Product_Group"]).last().reset_index()
        else:
            latest_status = status_filtered.sort_values("Timestamp").groupby("Truck_Plate_Number").last().reset_index()
        
        waiting_trucks = latest_status[latest_status["Status"] == "Arrival"]
    else:
        waiting_trucks = pd.DataFrame()
    
    # === ALERT SYSTEM ===
    with st.expander("🚨 Alerts & Notifications", expanded=True):
        alert_system = run_all_checks(df_kpi, waiting_trucks)
        alert_system.display_alert_panel()
    
    st.divider()
    
    # === QUICK FILTERS ===
    st.subheader("🔍 Quick Filters")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        show_all = st.button("📋 Show All", use_container_width=True)
    with col2:
        show_delayed = st.button("⚠️ Delayed (>60min)", use_container_width=True)
    with col3:
        show_in_progress = st.button("⚙️ In Progress", use_container_width=True)
    with col4:
        show_completed = st.button("✅ Completed", use_container_width=True)
    
    # Apply quick filters
    quick_filter = None
    if show_delayed:
        quick_filter = "delayed"
    elif show_in_progress:
        quick_filter = "in_progress"
    elif show_completed:
        quick_filter = "completed"
    
    st.divider()
    
    # === CURRENT WAITING TRUCKS ===
    show_current_waiting(
        dfs['security'], dfs['status'], dfs['driver'], dfs.get('logistic'),
        product_filter=filters["product_selected"],
        upload_type=filters["upload_type"],
        start_date=filters["start_date"],
        end_date=filters["end_date"]
    )
    
    st.divider()
    
    # === LOADING DURATIONS TABLE ===
    show_loading_durations_status(
        dfs,
        start_date=filters["start_date"],
        end_date=filters["end_date"],
        product_selected=filters["product_selected"],
        upload_type=filters["upload_type"]
    )
    
    # === SEARCH FUNCTIONALITY ===
    with st.expander("🔎 Search Truck", expanded=False):
        search_plate = st.text_input("Enter Truck Plate Number", placeholder="e.g., 3A-4266")
        
        if search_plate and not df_kpi.empty:
            search_results = df_kpi[df_kpi["Truck_Plate_Number"].str.contains(search_plate, case=False, na=False)]
            
            if not search_results.empty:
                st.success(f"Found {len(search_results)} result(s)")
                
                # Display columns
                display_cols = [
                    "Date", "Product_Group", "Truck_Plate_Number",
                    "Arrival_Time", "Start_Loading_Time", "Completed_Time",
                    "Waiting_min", "Loading_min", "Mission"
                ]
                display_cols = [c for c in display_cols if c in search_results.columns]
                
                st.dataframe(search_results[display_cols], hide_index=True, use_container_width=True)
            else:
                st.warning(f"No results found for '{search_plate}'")
