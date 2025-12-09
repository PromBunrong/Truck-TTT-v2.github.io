# utils/alerts.py
import pandas as pd
import streamlit as st
from typing import List, Dict
from datetime import datetime

class AlertSystem:
    """Alert system for monitoring truck operations"""
    
    def __init__(self):
        self.alerts = []
    
    def check_waiting_time(self, df: pd.DataFrame, threshold_minutes: float = 60):
        """Check for trucks waiting too long"""
        if df.empty or "Waiting_min" not in df.columns:
            return
        
        long_waiting = df[df["Waiting_min"] > threshold_minutes]
        
        for _, row in long_waiting.iterrows():
            self.alerts.append({
                "severity": "high" if row["Waiting_min"] > threshold_minutes * 1.5 else "medium",
                "type": "Long Waiting Time",
                "message": f"Truck {row.get('Truck_Plate_Number', 'Unknown')} waiting for {row['Waiting_min']:.0f} minutes",
                "truck": row.get('Truck_Plate_Number'),
                "value": row["Waiting_min"],
                "timestamp": datetime.now()
            })
    
    def check_loading_time(self, df: pd.DataFrame, threshold_minutes: float = 120):
        """Check for trucks taking too long to load"""
        if df.empty or "Loading_min" not in df.columns:
            return
        
        long_loading = df[df["Loading_min"] > threshold_minutes]
        
        for _, row in long_loading.iterrows():
            self.alerts.append({
                "severity": "high" if row["Loading_min"] > threshold_minutes * 1.5 else "medium",
                "type": "Long Loading Time",
                "message": f"Truck {row.get('Truck_Plate_Number', 'Unknown')} loading for {row['Loading_min']:.0f} minutes",
                "truck": row.get('Truck_Plate_Number'),
                "value": row["Loading_min"],
                "timestamp": datetime.now()
            })
    
    def check_missing_data(self, df: pd.DataFrame):
        """Check for missing critical data"""
        if df.empty:
            return
        
        if "Data_Quality_Flag" in df.columns:
            missing = df[df["Data_Quality_Flag"] != "OK"]
            
            for _, row in missing.iterrows():
                self.alerts.append({
                    "severity": "low",
                    "type": "Missing Data",
                    "message": f"Truck {row.get('Truck_Plate_Number', 'Unknown')}: {row['Data_Quality_Flag']}",
                    "truck": row.get('Truck_Plate_Number'),
                    "value": row["Data_Quality_Flag"],
                    "timestamp": datetime.now()
                })
    
    def check_timestamp_errors(self, df: pd.DataFrame):
        """Check for timestamp order errors"""
        if df.empty or "Is_Valid_Order" not in df.columns:
            return
        
        errors = df[df["Is_Valid_Order"] == False]
        
        for _, row in errors.iterrows():
            self.alerts.append({
                "severity": "high",
                "type": "Timestamp Error",
                "message": f"Truck {row.get('Truck_Plate_Number', 'Unknown')}: {row.get('Order_Error', 'Invalid timestamp order')}",
                "truck": row.get('Truck_Plate_Number'),
                "value": row.get("Order_Error"),
                "timestamp": datetime.now()
            })
    
    def check_loading_rate(self, df: pd.DataFrame, threshold_rate: float = 5.0):
        """Check for abnormal loading rates (min/MT)"""
        if df.empty or "Loading_Rate_min/MT" not in df.columns:
            return
        
        abnormal = df[df["Loading_Rate_min/MT"] > threshold_rate]
        
        for _, row in abnormal.iterrows():
            self.alerts.append({
                "severity": "medium",
                "type": "Low Loading Efficiency",
                "message": f"Truck {row.get('Truck_Plate_Number', 'Unknown')} has low efficiency: {row['Loading_Rate_min/MT']:.2f} min/MT",
                "truck": row.get('Truck_Plate_Number'),
                "value": row["Loading_Rate_min/MT"],
                "timestamp": datetime.now()
            })
    
    def get_alerts(self, severity: str = None) -> List[Dict]:
        """Get alerts, optionally filtered by severity"""
        if severity:
            return [a for a in self.alerts if a["severity"] == severity]
        return self.alerts
    
    def get_alert_count(self, severity: str = None) -> int:
        """Get count of alerts by severity"""
        return len(self.get_alerts(severity))
    
    def clear_alerts(self):
        """Clear all alerts"""
        self.alerts = []
    
    def display_alert_panel(self):
        """Display alert panel in Streamlit"""
        if not self.alerts:
            st.success("✅ No alerts - All systems operating normally")
            return
        
        high = self.get_alert_count("high")
        medium = self.get_alert_count("medium")
        low = self.get_alert_count("low")
        
        # Alert summary
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🔴 High Priority", high)
        with col2:
            st.metric("🟡 Medium Priority", medium)
        with col3:
            st.metric("🔵 Low Priority", low)
        
        st.divider()
        
        # Show alerts by severity
        if high > 0:
            with st.expander(f"🔴 High Priority Alerts ({high})", expanded=True):
                for alert in self.get_alerts("high"):
                    st.error(f"**{alert['type']}**: {alert['message']}")
        
        if medium > 0:
            with st.expander(f"🟡 Medium Priority Alerts ({medium})", expanded=False):
                for alert in self.get_alerts("medium"):
                    st.warning(f"**{alert['type']}**: {alert['message']}")
        
        if low > 0:
            with st.expander(f"🔵 Low Priority Alerts ({low})", expanded=False):
                for alert in self.get_alerts("low"):
                    st.info(f"**{alert['type']}**: {alert['message']}")

def run_all_checks(df_kpi: pd.DataFrame, df_waiting: pd.DataFrame) -> AlertSystem:
    """Run all alert checks and return alert system"""
    alert_system = AlertSystem()
    
    # Run checks
    alert_system.check_waiting_time(df_waiting, threshold_minutes=60)
    alert_system.check_loading_time(df_kpi, threshold_minutes=120)
    alert_system.check_missing_data(df_kpi)
    alert_system.check_timestamp_errors(df_kpi)
    alert_system.check_loading_rate(df_kpi, threshold_rate=5.0)
    
    return alert_system
