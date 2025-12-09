# 🚀 Quick Start Guide - Dashboard v2.0

## Installation & Setup (5 minutes)

### Step 1: Install Dependencies

```bash
cd "/Users/rong/Desktop/Internship/Truck real time/Copy Version/truck_turnaround_dashboard"
pip install -r requirements.txt
```

### Step 2: Run the New Dashboard

```bash
streamlit run main_app_v2.py
```

### Step 3: Open in Browser

The dashboard will automatically open at: `http://localhost:8501`

---

## 🎯 Key Features to Try

### 1. Navigate Tabs
- **📊 Overview**: See KPIs and trends
- **🔴 Live Tracking**: Monitor real-time operations
- **📈 Analytics**: Deep dive into performance
- **📄 Reports**: Export your data

### 2. Use Filters (Left Sidebar)
- Select date range (Today, Last 7 Days, etc.)
- Choose product groups
- Filter by Loading/Unloading

### 3. View Alerts
- Check the alert panel in Live Tracking tab
- See high/medium/low priority issues

### 4. Export Reports
- Go to Reports tab
- Choose report type
- Click download button
- Get Excel or CSV file

### 5. Toggle Dark Mode
- Click 🌙 button (top-right)
- Enjoy dark theme

---

## 📊 Quick Comparison

| Task | v1.0 | v2.0 |
|------|------|------|
| View real-time status | Scroll down | Overview tab → Status cards |
| See analytics | Not available | Analytics tab → Choose analysis |
| Export data | Not available | Reports tab → Select & download |
| Check alerts | Manual inspection | Live tab → Alert panel |
| Search truck | Not available | Live tab → Search box |

---

## 🔧 Common Tasks

### Check Today's Performance
1. Sidebar: Select "Today"
2. Overview tab: View KPI cards

### Find Delayed Trucks
1. Live Tracking tab
2. Click "Delayed (>60min)" button
3. View results in table

### Export Last Week's Data
1. Sidebar: Select "Last 7 Days"
2. Reports tab
3. Choose "Detailed Truck Report"
4. Click "Download"

### Analyze Efficiency
1. Analytics tab
2. Select "Efficiency Analysis"
3. View loading rates and correlations

---

## 💡 Tips

- **Auto-refresh is enabled by default** - Turn off in sidebar for intensive analysis
- **Use quick date presets** - Faster than custom date selection
- **Check alerts regularly** - They highlight important issues
- **Export before end of day** - Generate daily reports
- **Dark mode saves eyes** - Great for extended monitoring

---

## ⚡ Keyboard Shortcuts

- `Ctrl/Cmd + R` - Refresh page
- `Ctrl/Cmd + F` - Find in page
- `Tab` - Navigate between inputs

---

## 📱 Mobile Access

1. Find your computer's IP address
2. On phone/tablet, visit: `http://YOUR_IP:8501`
3. Enjoy mobile-optimized view

---

## 🆘 Quick Help

**Dashboard not loading?**
- Check internet connection (for Google Sheets)
- Verify requirements are installed
- Try running v1 first: `streamlit run main_app.py`

**Data looks wrong?**
- Check date range selection
- Verify product filters
- Check Google Sheets data source

**Export not working?**
- Ensure openpyxl is installed: `pip install openpyxl`
- Try CSV format instead

---

## 🎓 Next Steps

1. ✅ Explore all 4 tabs
2. ✅ Try different date ranges
3. ✅ Export a report
4. ✅ Enable/disable dark mode
5. ✅ Check the analytics features
6. ✅ Review the alert system

---

**Ready to go! 🎉**

Compare side-by-side:
- Run v1: `streamlit run main_app.py` (port 8501)
- Run v2: `streamlit run main_app_v2.py --server.port 8502` (port 8502)

See the difference! 🚀
