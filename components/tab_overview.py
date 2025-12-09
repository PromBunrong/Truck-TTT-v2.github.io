# components/tab_overview.py
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from utils.charts import create_metric_card_chart, create_trend_line_chart, create_gauge_chart, create_pie_chart
from utils.helpers import calculate_trend, format_duration
from data.metrics import compute_per_truck_metrics

def show_overview_tab(dfs, filters):
    """Enhanced Overview tab with KPIs, trends, and real-time status"""
    
    st.header("📊 Dashboard Overview")
    
    # Calculate metrics for current period
    df_kpi_current = compute_per_truck_metrics(
        dfs['security'], dfs['status'], dfs['logistic'], dfs['driver'],
        start_date=filters["start_date"],
        end_date=filters["end_date"],
        product_filter=filters["product_selected"],
        upload_type=filters["upload_type"],
        use_fallbacks=False
    )
    
    # Calculate metrics for previous period (for comparison)
    days_diff = (filters["end_date"] - filters["start_date"]).days + 1
    prev_start = filters["start_date"] - timedelta(days=days_diff)
    prev_end = filters["start_date"] - timedelta(days=1)
    
    df_kpi_previous = compute_per_truck_metrics(
        dfs['security'], dfs['status'], dfs['logistic'], dfs['driver'],
        start_date=prev_start,
        end_date=prev_end,
        product_filter=filters["product_selected"],
        upload_type=filters["upload_type"],
        use_fallbacks=False
    )
    
    # Get current status counts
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
    else:
        latest_status = pd.DataFrame()
    
    # Count current status
    waiting_count = len(latest_status[latest_status["Status"] == "Arrival"]) if not latest_status.empty else 0
    loading_count = len(latest_status[latest_status["Status"] == "Start_Loading"]) if not latest_status.empty else 0
    completed_count = len(latest_status[latest_status["Status"] == "Completed"]) if not latest_status.empty else 0
    
    # === TOP KPI CARDS ===
    st.subheader("📈 Key Performance Indicators")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        current_trucks = len(df_kpi_current) if not df_kpi_current.empty else 0
        prev_trucks = len(df_kpi_previous) if not df_kpi_previous.empty else 0
        trend_dir, trend_pct = calculate_trend(current_trucks, prev_trucks)
        
        st.metric(
            label="🚚 Total Trucks",
            value=current_trucks,
            delta=f"{trend_dir} {trend_pct:.1f}%" if prev_trucks > 0 else None
        )
    
    with col2:
        avg_waiting = df_kpi_current["Waiting_min"].mean() if not df_kpi_current.empty else 0
        prev_waiting = df_kpi_previous["Waiting_min"].mean() if not df_kpi_previous.empty else 0
        trend_dir, trend_pct = calculate_trend(avg_waiting, prev_waiting)
        
        st.metric(
            label="⏱️ Avg Waiting Time",
            value=format_duration(avg_waiting),
            delta=f"{trend_dir} {trend_pct:.1f}%" if prev_waiting > 0 else None,
            delta_color="inverse"
        )
    
    with col3:
        avg_loading = df_kpi_current["Loading_min"].mean() if not df_kpi_current.empty else 0
        prev_loading = df_kpi_previous["Loading_min"].mean() if not df_kpi_previous.empty else 0
        trend_dir, trend_pct = calculate_trend(avg_loading, prev_loading)
        
        st.metric(
            label="⚙️ Avg Loading Time",
            value=format_duration(avg_loading),
            delta=f"{trend_dir} {trend_pct:.1f}%" if prev_loading > 0 else None,
            delta_color="inverse"
        )
    
    with col4:
        # Merge weights from logistic
        df_log = dfs['logistic'].copy()
        if "Timestamp" in df_log.columns:
            df_log["Timestamp"] = pd.to_datetime(df_log["Timestamp"], errors="coerce")
            df_log["Date"] = df_log["Timestamp"].dt.date
        
        total_weight = 0
        if "Total_Weight_MT" in df_log.columns and not df_log.empty:
            weight_filtered = df_log[
                (df_log["Date"] >= filters["start_date"]) & 
                (df_log["Date"] <= filters["end_date"])
            ]
            if filters["product_selected"] and "Product_Group" in weight_filtered.columns:
                weight_filtered = weight_filtered[weight_filtered["Product_Group"].isin(filters["product_selected"])]
            total_weight = weight_filtered["Total_Weight_MT"].sum()
        
        st.metric(
            label="📦 Total Weight",
            value=f"{total_weight:.1f} MT"
        )
    
    st.divider()
    
    # === REAL-TIME STATUS ===
    st.subheader("🔴 Real-Time Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="status-card waiting">
            <div class="status-label">🕒 Waiting</div>
            <div class="status-value">{waiting_count}</div>
            <div class="status-description">Trucks waiting to start loading</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="status-card loading">
            <div class="status-label">⚙️ Loading</div>
            <div class="status-value">{loading_count}</div>
            <div class="status-description">Trucks currently loading</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="status-card completed">
            <div class="status-label">✅ Completed</div>
            <div class="status-value">{completed_count}</div>
            <div class="status-description">Trucks completed</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # === CHARTS ROW ===
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Product Distribution")
        if not df_kpi_current.empty and "Product_Group" in df_kpi_current.columns:
            product_counts = df_kpi_current["Product_Group"].value_counts()
            fig = create_pie_chart(
                product_counts.values.tolist(),
                product_counts.index.tolist(),
                title="Trucks by Product Group"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No product data available")
    
    with col2:
        st.subheader("⏱️ Average Times by Product")
        if not df_kpi_current.empty and "Product_Group" in df_kpi_current.columns:
            avg_times = df_kpi_current.groupby("Product_Group").agg({
                "Waiting_min": "mean",
                "Loading_min": "mean"
            }).reset_index()
            
            fig = px.bar(
                avg_times, 
                x="Product_Group", 
                y=["Waiting_min", "Loading_min"],
                title="Average Waiting and Loading Times",
                labels={"value": "Minutes", "variable": "Type"},
                barmode="group",
                color_discrete_map={
                    "Waiting_min": "#ef4444",
                    "Loading_min": "#3b82f6"
                }
            )
            fig.update_layout(
                template='plotly_white',
                height=350,
                xaxis_tickangle=-45
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No timing data available")
    
    st.divider()
    
    # === HOURLY TREND ===
    if not status_filtered.empty:
        st.subheader("📈 Hourly Completion Trend")
        
        completed_only = status_filtered[status_filtered["Status"] == "Completed"].copy()
        
        if not completed_only.empty:
            completed_only["Hour"] = completed_only["Timestamp"].dt.hour
            hourly_counts = completed_only.groupby("Hour").size().reset_index(name="Count")
            
            # Fill missing hours with 0
            all_hours = pd.DataFrame({"Hour": range(0, 24)})
            hourly_counts = all_hours.merge(hourly_counts, on="Hour", how="left").fillna(0)
            hourly_counts["Hour_Label"] = hourly_counts["Hour"].apply(lambda x: f"{x:02d}:00")
            
            fig = px.line(
                hourly_counts,
                x="Hour_Label",
                y="Count",
                title="Trucks Completed by Hour",
                markers=True
            )
            fig.update_traces(line_color='#10b981', marker=dict(size=8))
            fig.update_layout(
                template='plotly_white',
                height=300,
                xaxis_title="Hour of Day",
                yaxis_title="Trucks Completed"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No completed trucks in selected period")
