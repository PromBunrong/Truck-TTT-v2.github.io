# components/tab_analytics.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from data.metrics import compute_per_truck_metrics
from utils.charts import create_heatmap, create_histogram_with_stats, create_scatter_plot, create_multi_line_chart
from utils.helpers import get_time_bucket, detect_anomalies

def show_analytics_tab(dfs, filters):
    """Advanced Analytics tab with deep insights"""
    
    st.header("📊 Analytics & Insights")
    
    # Compute KPI data
    df_kpi = compute_per_truck_metrics(
        dfs['security'], dfs['status'], dfs['logistic'], dfs['driver'],
        start_date=filters["start_date"],
        end_date=filters["end_date"],
        product_filter=filters["product_selected"],
        upload_type=filters["upload_type"],
        use_fallbacks=False
    )
    
    if df_kpi.empty:
        st.warning("No data available for analytics")
        return
    
    # Merge weight data
    df_log = dfs['logistic'].copy()
    if "Timestamp" in df_log.columns:
        df_log["Timestamp"] = pd.to_datetime(df_log["Timestamp"], errors="coerce")
        df_log["Date"] = df_log["Timestamp"].dt.date
    
    if "Product_Group" in df_log.columns and "Total_Weight_MT" in df_log.columns:
        weight_map = df_log.groupby(["Truck_Plate_Number", "Product_Group", "Date"])["Total_Weight_MT"].sum().reset_index()
        df_kpi = df_kpi.merge(weight_map, on=["Truck_Plate_Number", "Product_Group", "Date"], how="left")
    
    # Calculate loading rate
    df_kpi["Loading_Rate_min/MT"] = df_kpi.apply(
        lambda r: r["Loading_min"] / r["Total_Weight_MT"] if pd.notna(r.get("Loading_min")) and pd.notna(r.get("Total_Weight_MT")) and r.get("Total_Weight_MT", 0) > 0 else None,
        axis=1
    )
    
    # === ANALYSIS SELECTION ===
    analysis_type = st.selectbox(
        "Select Analysis Type",
        ["Performance Metrics", "Time Analysis", "Efficiency Analysis", "Anomaly Detection"]
    )
    
    st.divider()
    
    if analysis_type == "Performance Metrics":
        show_performance_metrics(df_kpi, dfs)
    elif analysis_type == "Time Analysis":
        show_time_analysis(df_kpi, dfs, filters)
    elif analysis_type == "Efficiency Analysis":
        show_efficiency_analysis(df_kpi)
    elif analysis_type == "Anomaly Detection":
        show_anomaly_detection(df_kpi)

def show_performance_metrics(df_kpi, dfs):
    """Performance metrics analysis"""
    st.subheader("📈 Performance Metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Waiting Time Distribution")
        if "Waiting_min" in df_kpi.columns and not df_kpi["Waiting_min"].isna().all():
            fig = create_histogram_with_stats(
                df_kpi.dropna(subset=["Waiting_min"]),
                "Waiting_min",
                bins=30,
                title="Waiting Time Distribution",
                color="#ef4444"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Statistics
            st.markdown(f"""
            - **Mean:** {df_kpi['Waiting_min'].mean():.1f} min
            - **Median:** {df_kpi['Waiting_min'].median():.1f} min
            - **Std Dev:** {df_kpi['Waiting_min'].std():.1f} min
            - **Max:** {df_kpi['Waiting_min'].max():.1f} min
            """)
        else:
            st.info("No waiting time data")
    
    with col2:
        st.markdown("#### Loading Time Distribution")
        if "Loading_min" in df_kpi.columns and not df_kpi["Loading_min"].isna().all():
            fig = create_histogram_with_stats(
                df_kpi.dropna(subset=["Loading_min"]),
                "Loading_min",
                bins=30,
                title="Loading Time Distribution",
                color="#3b82f6"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Statistics
            st.markdown(f"""
            - **Mean:** {df_kpi['Loading_min'].mean():.1f} min
            - **Median:** {df_kpi['Loading_min'].median():.1f} min
            - **Std Dev:** {df_kpi['Loading_min'].std():.1f} min
            - **Max:** {df_kpi['Loading_min'].max():.1f} min
            """)
        else:
            st.info("No loading time data")
    
    st.divider()
    
    # Performance by Product Group
    st.subheader("📦 Performance by Product Group")
    
    if "Product_Group" in df_kpi.columns:
        perf_by_product = df_kpi.groupby("Product_Group").agg({
            "Truck_Plate_Number": "count",
            "Waiting_min": "mean",
            "Loading_min": "mean",
            "Total_min": "mean"
        }).reset_index()
        
        perf_by_product.columns = ["Product Group", "Truck Count", "Avg Waiting (min)", "Avg Loading (min)", "Avg Total (min)"]
        
        st.dataframe(
            perf_by_product.style.format({
                "Avg Waiting (min)": "{:.1f}",
                "Avg Loading (min)": "{:.1f}",
                "Avg Total (min)": "{:.1f}"
            }).background_gradient(subset=["Avg Total (min)"], cmap="RdYlGn_r"),
            hide_index=True,
            use_container_width=True
        )

def show_time_analysis(df_kpi, dfs, filters):
    """Time-based analysis"""
    st.subheader("⏰ Time Analysis")
    
    # Prepare data with timestamps
    df_status = dfs['status'].copy()
    df_status["Timestamp"] = pd.to_datetime(df_status["Timestamp"], errors="coerce")
    df_status["Date"] = df_status["Timestamp"].dt.date
    df_status["Hour"] = df_status["Timestamp"].dt.hour
    df_status["DayOfWeek"] = df_status["Timestamp"].dt.day_name()
    
    # Filter by date
    df_status = df_status[
        (df_status["Date"] >= filters["start_date"]) & 
        (df_status["Date"] <= filters["end_date"])
    ]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Activity by Hour of Day")
        hourly_activity = df_status.groupby("Hour").size().reset_index(name="Count")
        
        fig = px.bar(
            hourly_activity,
            x="Hour",
            y="Count",
            title="Truck Activity by Hour",
            color="Count",
            color_continuous_scale="blues"
        )
        fig.update_layout(template='plotly_white', height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Activity by Day of Week")
        if not df_status.empty:
            daily_activity = df_status.groupby("DayOfWeek").size().reset_index(name="Count")
            
            # Order days
            day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            daily_activity["DayOfWeek"] = pd.Categorical(daily_activity["DayOfWeek"], categories=day_order, ordered=True)
            daily_activity = daily_activity.sort_values("DayOfWeek")
            
            fig = px.bar(
                daily_activity,
                x="DayOfWeek",
                y="Count",
                title="Truck Activity by Day",
                color="Count",
                color_continuous_scale="greens"
            )
            fig.update_layout(template='plotly_white', height=350, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Heatmap: Hour vs Product Group
    st.markdown("#### Busy Hours by Product Group")
    
    if "Product_Group" in df_status.columns and not df_status.empty:
        # Count activities per hour per product
        heatmap_data = df_status.groupby(["Hour", "Product_Group"]).size().reset_index(name="Activity_Count")
        
        if not heatmap_data.empty:
            pivot_data = heatmap_data.pivot(index="Product_Group", columns="Hour", values="Activity_Count").fillna(0)
            
            fig = go.Figure(data=go.Heatmap(
                z=pivot_data.values,
                x=pivot_data.columns,
                y=pivot_data.index,
                colorscale='YlOrRd',
                text=pivot_data.values,
                texttemplate='%{text:.0f}',
                textfont={"size": 10},
                colorbar=dict(title="Activities")
            ))
            
            fig.update_layout(
                title="Activity Heatmap: Product Group vs Hour",
                xaxis_title="Hour of Day",
                yaxis_title="Product Group",
                template='plotly_white',
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Insufficient data for heatmap")

def show_efficiency_analysis(df_kpi):
    """Efficiency analysis"""
    st.subheader("⚡ Efficiency Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Loading Rate by Product")
        if "Loading_Rate_min/MT" in df_kpi.columns and "Product_Group" in df_kpi.columns:
            rate_by_product = df_kpi.dropna(subset=["Loading_Rate_min/MT"]).groupby("Product_Group")["Loading_Rate_min/MT"].mean().reset_index()
            rate_by_product = rate_by_product.sort_values("Loading_Rate_min/MT")
            
            fig = px.bar(
                rate_by_product,
                x="Product_Group",
                y="Loading_Rate_min/MT",
                title="Average Loading Rate by Product",
                color="Loading_Rate_min/MT",
                color_continuous_scale="RdYlGn_r"
            )
            fig.update_layout(template='plotly_white', height=350, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No loading rate data")
    
    with col2:
        st.markdown("#### Weight vs Loading Time")
        if "Total_Weight_MT" in df_kpi.columns and "Loading_min" in df_kpi.columns:
            scatter_data = df_kpi.dropna(subset=["Total_Weight_MT", "Loading_min"])
            
            if not scatter_data.empty:
                fig = px.scatter(
                    scatter_data,
                    x="Total_Weight_MT",
                    y="Loading_min",
                    color="Product_Group" if "Product_Group" in scatter_data.columns else None,
                    title="Weight vs Loading Time Correlation",
                    trendline="ols",
                    hover_data=["Truck_Plate_Number"]
                )
                fig.update_layout(template='plotly_white', height=350)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Insufficient data for correlation")
        else:
            st.info("No weight/loading data")
    
    st.divider()
    
    # Efficiency ranking
    st.markdown("#### Top Performers (Fastest Loading Rate)")
    
    if "Loading_Rate_min/MT" in df_kpi.columns:
        top_performers = df_kpi.dropna(subset=["Loading_Rate_min/MT"]).nsmallest(10, "Loading_Rate_min/MT")
        
        if not top_performers.empty:
            display_cols = ["Truck_Plate_Number", "Product_Group", "Total_Weight_MT", "Loading_min", "Loading_Rate_min/MT"]
            display_cols = [c for c in display_cols if c in top_performers.columns]
            
            st.dataframe(
                top_performers[display_cols].style.format({
                    "Total_Weight_MT": "{:.2f}",
                    "Loading_min": "{:.1f}",
                    "Loading_Rate_min/MT": "{:.2f}"
                }).background_gradient(subset=["Loading_Rate_min/MT"], cmap="RdYlGn_r"),
                hide_index=True,
                use_container_width=True
            )

def show_anomaly_detection(df_kpi):
    """Anomaly detection"""
    st.subheader("🔍 Anomaly Detection")
    
    st.info("Detecting outliers using statistical methods (Z-score > 2.0)")
    
    # Detect anomalies in waiting time
    if "Waiting_min" in df_kpi.columns:
        waiting_data = df_kpi.dropna(subset=["Waiting_min"])
        if len(waiting_data) > 0:
            anomalies_waiting = detect_anomalies(waiting_data["Waiting_min"])
            waiting_anomalies = waiting_data[anomalies_waiting]
            
            st.markdown(f"#### Waiting Time Anomalies ({len(waiting_anomalies)} found)")
            
            if not waiting_anomalies.empty:
                display_cols = ["Truck_Plate_Number", "Product_Group", "Date", "Waiting_min"]
                display_cols = [c for c in display_cols if c in waiting_anomalies.columns]
                
                st.dataframe(
                    waiting_anomalies[display_cols].style.format({"Waiting_min": "{:.1f}"}).background_gradient(subset=["Waiting_min"], cmap="Reds"),
                    hide_index=True,
                    use_container_width=True
                )
            else:
                st.success("No waiting time anomalies detected")
    
    st.divider()
    
    # Detect anomalies in loading time
    if "Loading_min" in df_kpi.columns:
        loading_data = df_kpi.dropna(subset=["Loading_min"])
        if len(loading_data) > 0:
            anomalies_loading = detect_anomalies(loading_data["Loading_min"])
            loading_anomalies = loading_data[anomalies_loading]
            
            st.markdown(f"#### Loading Time Anomalies ({len(loading_anomalies)} found)")
            
            if not loading_anomalies.empty:
                display_cols = ["Truck_Plate_Number", "Product_Group", "Date", "Loading_min"]
                display_cols = [c for c in display_cols if c in loading_anomalies.columns]
                
                st.dataframe(
                    loading_anomalies[display_cols].style.format({"Loading_min": "{:.1f}"}).background_gradient(subset=["Loading_min"], cmap="Reds"),
                    hide_index=True,
                    use_container_width=True
                )
            else:
                st.success("No loading time anomalies detected")
