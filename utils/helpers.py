# utils/helpers.py
import pandas as pd
import streamlit as st
from typing import Optional, List, Tuple
from datetime import datetime, date, timedelta

def format_duration(minutes: float) -> str:
    """Format minutes into readable duration (e.g., '2h 30m')"""
    if pd.isna(minutes):
        return "N/A"
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    if hours > 0:
        return f"{hours}h {mins}m"
    return f"{mins}m"

def calculate_trend(current: float, previous: float) -> Tuple[str, float]:
    """Calculate trend percentage and direction"""
    if pd.isna(current) or pd.isna(previous) or previous == 0:
        return "→", 0.0
    
    change = ((current - previous) / previous) * 100
    direction = "↑" if change > 0 else "↓" if change < 0 else "→"
    return direction, abs(change)

def get_color_for_status(status: str) -> str:
    """Return color code for status"""
    colors = {
        "Arrival": "#ef4444",
        "Start_Loading": "#3b82f6",
        "Completed": "#10b981"
    }
    return colors.get(status, "#6b7280")

def get_threshold_color(value: float, thresholds: dict) -> str:
    """Return color based on value and thresholds"""
    if pd.isna(value):
        return "#6b7280"
    
    if value >= thresholds.get("high", 100):
        return "#ef4444"  # red
    elif value >= thresholds.get("medium", 60):
        return "#f59e0b"  # amber
    else:
        return "#10b981"  # green

def filter_by_date_range(df: pd.DataFrame, start_date: date, end_date: date, date_col: str = "Date") -> pd.DataFrame:
    """Filter dataframe by date range"""
    if df.empty or date_col not in df.columns:
        return df
    
    df_copy = df.copy()
    df_copy[date_col] = pd.to_datetime(df_copy[date_col], errors="coerce").dt.date
    
    return df_copy[(df_copy[date_col] >= start_date) & (df_copy[date_col] <= end_date)]

def calculate_efficiency(actual: float, target: float) -> float:
    """Calculate efficiency percentage"""
    if pd.isna(actual) or pd.isna(target) or target == 0:
        return 0.0
    return (actual / target) * 100

def get_time_bucket(timestamp: pd.Timestamp) -> str:
    """Get hour bucket for time-based analysis (e.g., '08:00-09:00')"""
    if pd.isna(timestamp):
        return "Unknown"
    hour = timestamp.hour
    return f"{hour:02d}:00-{(hour+1):02d}:00"

def export_to_excel(dataframes: dict, filename: str = "export.xlsx"):
    """Export multiple dataframes to Excel with multiple sheets"""
    import io
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        for sheet_name, df in dataframes.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)  # Excel sheet name max 31 chars
    
    output.seek(0)
    return output

def create_comparison_metrics(current_value: float, previous_value: float, label: str, format_str: str = "{:.1f}"):
    """Create metric display with comparison"""
    trend_symbol, trend_pct = calculate_trend(current_value, previous_value)
    
    delta = None
    if previous_value and not pd.isna(previous_value):
        delta = f"{trend_symbol} {trend_pct:.1f}%"
    
    formatted_value = format_str.format(current_value) if not pd.isna(current_value) else "N/A"
    
    return formatted_value, delta

def get_business_hours_data(df: pd.DataFrame, timestamp_col: str = "Timestamp") -> pd.DataFrame:
    """Filter data for business hours (7 AM - 6 PM)"""
    if df.empty or timestamp_col not in df.columns:
        return df
    
    df_copy = df.copy()
    df_copy[timestamp_col] = pd.to_datetime(df_copy[timestamp_col], errors="coerce")
    df_copy["hour"] = df_copy[timestamp_col].dt.hour
    
    return df_copy[(df_copy["hour"] >= 7) & (df_copy["hour"] <= 18)]

def detect_anomalies(series: pd.Series, threshold: float = 2.0) -> pd.Series:
    """Detect anomalies using standard deviation method"""
    mean = series.mean()
    std = series.std()
    
    if pd.isna(std) or std == 0:
        return pd.Series([False] * len(series), index=series.index)
    
    z_scores = abs((series - mean) / std)
    return z_scores > threshold

def format_phone_number(phone: str) -> str:
    """Format phone number for display"""
    if pd.isna(phone) or phone == "None":
        return "N/A"
    phone = str(phone).strip()
    if len(phone) == 0:
        return "N/A"
    return phone

def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safely divide two numbers"""
    if pd.isna(numerator) or pd.isna(denominator) or denominator == 0:
        return default
    return numerator / denominator
