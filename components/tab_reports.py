# components/tab_reports.py
import streamlit as st
import pandas as pd
from datetime import datetime
import io
from data.metrics import compute_per_truck_metrics
from components.daily_performance import show_daily_performance

def show_reports_tab(dfs, filters):
    """Reports tab with export functionality"""
    
    st.header("📄 Reports & Export")
    
    # === REPORT CONFIGURATION ===
    st.subheader("⚙️ Report Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        report_type = st.selectbox(
            "Report Type",
            ["Summary Report", "Detailed Truck Report", "Performance Report", "Custom Report"]
        )
    
    with col2:
        export_format = st.selectbox(
            "Export Format",
            ["Excel (.xlsx)", "CSV (.csv)"]
        )
    
    st.divider()
    
    # === GENERATE REPORT ===
    if report_type == "Summary Report":
        show_summary_report(dfs, filters, export_format)
    elif report_type == "Detailed Truck Report":
        show_detailed_truck_report(dfs, filters, export_format)
    elif report_type == "Performance Report":
        show_performance_report(dfs, filters, export_format)
    elif report_type == "Custom Report":
        show_custom_report(dfs, filters, export_format)

def show_summary_report(dfs, filters, export_format):
    """Summary report"""
    st.subheader("📊 Summary Report")
    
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
        st.warning("No data available for report")
        return
    
    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Trucks", len(df_kpi))
    with col2:
        st.metric("Avg Waiting Time", f"{df_kpi['Waiting_min'].mean():.1f} min")
    with col3:
        st.metric("Avg Loading Time", f"{df_kpi['Loading_min'].mean():.1f} min")
    with col4:
        completed = len(df_kpi[df_kpi["Completed_Time"].notna()])
        st.metric("Completed", completed)
    
    st.divider()
    
    # Summary by product group
    if "Product_Group" in df_kpi.columns:
        st.markdown("#### Summary by Product Group")
        summary = df_kpi.groupby("Product_Group").agg({
            "Truck_Plate_Number": "count",
            "Waiting_min": "mean",
            "Loading_min": "mean",
            "Total_min": "mean"
        }).reset_index()
        
        summary.columns = ["Product Group", "Truck Count", "Avg Waiting (min)", "Avg Loading (min)", "Avg Total (min)"]
        st.dataframe(summary, hide_index=True, use_container_width=True)
    
    # Export button
    if st.button("📥 Download Summary Report", use_container_width=True):
        export_data = {"Summary": df_kpi}
        
        if "Product_Group" in df_kpi.columns:
            export_data["By Product"] = summary
        
        download_report(export_data, "Summary_Report", export_format)

def show_detailed_truck_report(dfs, filters, export_format):
    """Detailed truck report"""
    st.subheader("🚚 Detailed Truck Report")
    
    df_kpi = compute_per_truck_metrics(
        dfs['security'], dfs['status'], dfs['logistic'], dfs['driver'],
        start_date=filters["start_date"],
        end_date=filters["end_date"],
        product_filter=filters["product_selected"],
        upload_type=filters["upload_type"],
        use_fallbacks=False
    )
    
    if df_kpi.empty:
        st.warning("No data available for report")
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
    
    # Display columns
    display_cols = [
        "Date", "Product_Group", "Truck_Plate_Number",
        "Arrival_Time", "Start_Loading_Time", "Completed_Time",
        "Waiting_min", "Loading_min", "Total_min",
        "Total_Weight_MT", "Loading_Rate_min/MT",
        "Data_Quality_Flag"
    ]
    display_cols = [c for c in display_cols if c in df_kpi.columns]
    
    # Show preview
    st.markdown("#### Report Preview")
    st.dataframe(df_kpi[display_cols].head(20), hide_index=True, use_container_width=True)
    
    st.info(f"Total records: {len(df_kpi)}")
    
    # Export button
    if st.button("📥 Download Detailed Report", use_container_width=True):
        export_data = {"Detailed Report": df_kpi[display_cols]}
        download_report(export_data, "Detailed_Truck_Report", export_format)

def show_performance_report(dfs, filters, export_format):
    """Performance report"""
    st.subheader("⚡ Performance Report")
    
    # Show daily performance component
    show_daily_performance(
        dfs,
        start_date=filters["start_date"],
        end_date=filters["end_date"],
        product_selected=filters["product_selected"],
        upload_type=filters["upload_type"]
    )
    
    st.divider()
    
    # Prepare performance data
    df_kpi = compute_per_truck_metrics(
        dfs['security'], dfs['status'], dfs['logistic'], dfs['driver'],
        start_date=filters["start_date"],
        end_date=filters["end_date"],
        product_filter=filters["product_selected"],
        upload_type=filters["upload_type"],
        use_fallbacks=False
    )
    
    if not df_kpi.empty and "Product_Group" in df_kpi.columns:
        perf_summary = df_kpi.groupby("Product_Group").agg({
            "Truck_Plate_Number": "count",
            "Waiting_min": ["mean", "median", "max"],
            "Loading_min": ["mean", "median", "max"],
            "Total_min": ["mean", "median", "max"]
        }).reset_index()
        
        perf_summary.columns = [
            "Product Group",
            "Truck Count",
            "Avg Waiting", "Median Waiting", "Max Waiting",
            "Avg Loading", "Median Loading", "Max Loading",
            "Avg Total", "Median Total", "Max Total"
        ]
        
        # Export button
        if st.button("📥 Download Performance Report", use_container_width=True):
            export_data = {
                "Performance Summary": perf_summary,
                "Raw Data": df_kpi
            }
            download_report(export_data, "Performance_Report", export_format)

def show_custom_report(dfs, filters, export_format):
    """Custom report builder"""
    st.subheader("🛠️ Custom Report Builder")
    
    df_kpi = compute_per_truck_metrics(
        dfs['security'], dfs['status'], dfs['logistic'], dfs['driver'],
        start_date=filters["start_date"],
        end_date=filters["end_date"],
        product_filter=filters["product_selected"],
        upload_type=filters["upload_type"],
        use_fallbacks=False
    )
    
    if df_kpi.empty:
        st.warning("No data available for report")
        return
    
    # Column selection
    st.markdown("#### Select Columns to Include")
    
    available_cols = df_kpi.columns.tolist()
    
    selected_cols = st.multiselect(
        "Choose columns",
        available_cols,
        default=["Date", "Product_Group", "Truck_Plate_Number", "Waiting_min", "Loading_min"]
    )
    
    if not selected_cols:
        st.warning("Please select at least one column")
        return
    
    # Filters
    st.markdown("#### Additional Filters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if "Waiting_min" in df_kpi.columns:
            max_waiting = st.number_input("Max Waiting Time (min)", min_value=0, value=0, help="0 = no filter")
            if max_waiting > 0:
                df_kpi = df_kpi[df_kpi["Waiting_min"] <= max_waiting]
    
    with col2:
        if "Loading_min" in df_kpi.columns:
            max_loading = st.number_input("Max Loading Time (min)", min_value=0, value=0, help="0 = no filter")
            if max_loading > 0:
                df_kpi = df_kpi[df_kpi["Loading_min"] <= max_loading]
    
    # Preview
    st.markdown("#### Report Preview")
    st.dataframe(df_kpi[selected_cols].head(20), hide_index=True, use_container_width=True)
    
    st.info(f"Total records: {len(df_kpi)}")
    
    # Export button
    if st.button("📥 Download Custom Report", use_container_width=True):
        export_data = {"Custom Report": df_kpi[selected_cols]}
        download_report(export_data, "Custom_Report", export_format)

def download_report(data_dict, filename, export_format):
    """Generate and download report"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if export_format == "Excel (.xlsx)":
        # Create Excel file
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            for sheet_name, df in data_dict.items():
                df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
        
        output.seek(0)
        
        st.download_button(
            label="💾 Download Excel File",
            data=output,
            file_name=f"{filename}_{timestamp}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    
    else:  # CSV
        # Use first dataframe for CSV
        df = list(data_dict.values())[0]
        csv = df.to_csv(index=False)
        
        st.download_button(
            label="💾 Download CSV File",
            data=csv,
            file_name=f"{filename}_{timestamp}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    st.success("✅ Report generated successfully!")
