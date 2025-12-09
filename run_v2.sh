#!/bin/bash

# 🚀 Launch Dashboard v2.0
# Simple script to run the new professional dashboard

echo "🚚 Truck Turnaround Dashboard v2.0"
echo "=================================="
echo ""
echo "Starting professional dashboard..."
echo ""

cd "/Users/rong/Desktop/Internship/Truck real time/Copy Version/truck_turnaround_dashboard"

# Run the new version
streamlit run main_app_v2.py

# Note: To run both versions side-by-side:
# Terminal 1: streamlit run main_app.py
# Terminal 2: streamlit run main_app_v2.py --server.port 8502
