# 🚚 Truck Turnaround Dashboard v2.0

## Professional Real-Time Monitoring and Analytics System

A complete redesign of the truck turnaround tracking system with advanced features, professional UI, and comprehensive analytics.

---

## 🎯 What's New in Version 2.0

### ✨ Major Features

#### 1. **Tabbed Interface**
- **Overview Tab**: KPIs, real-time status, trends, and charts
- **Live Tracking Tab**: Current waiting trucks, loading durations, alerts
- **Analytics Tab**: Deep insights, performance metrics, anomaly detection
- **Reports Tab**: Export functionality with multiple report types

#### 2. **Enhanced UI/UX**
- Modern, professional design with CSS variables
- Dark mode support (toggle button)
- Responsive layout for all screen sizes
- Improved color schemes and visual hierarchy
- Smooth animations and transitions

#### 3. **Advanced Analytics**
- Performance metrics with statistics
- Time-based analysis (hourly, daily activity)
- Heatmaps for busy periods
- Efficiency analysis and correlations
- Anomaly detection using statistical methods

#### 4. **Alert System**
- Real-time monitoring of:
  - Long waiting times (>60 min)
  - Long loading times (>120 min)
  - Missing data
  - Timestamp errors
  - Low loading efficiency
- Color-coded priority levels (High/Medium/Low)
- Alert panels with expandable sections

#### 5. **Enhanced Filtering**
- Quick date presets: Today, Yesterday, Last 7/30 Days
- Multiple product group selection
- Operation type filtering (Loading/Unloading)
- Date range visualization
- Quick filter buttons (Delayed, In Progress, Completed)

#### 6. **Export & Reporting**
- Multiple report types:
  - Summary Report
  - Detailed Truck Report
  - Performance Report
  - Custom Report Builder
- Export formats: Excel (.xlsx) and CSV
- Automated report generation with timestamps

#### 7. **Utility Functions**
- Reusable chart components
- Helper functions for data processing
- Trend calculations
- Duration formatting
- Color coding based on thresholds

---

## 📁 Project Structure

```
truck_turnaround_dashboard/
├── main_app.py                 # Original version 1
├── main_app_v2.py              # New version 2 (USE THIS)
├── requirements.txt            # Updated dependencies
├── README_V2.md               # This file
│
├── config/
│   └── config.py              # Configuration settings
│
├── data/
│   ├── loader.py              # Data loading from Google Sheets
│   ├── processor.py           # Data cleaning and normalization
│   └── metrics.py             # KPI calculations
│
├── components/
│   ├── sidebar.py             # Enhanced sidebar with filters
│   ├── tab_overview.py        # Overview tab
│   ├── tab_live_tracking.py   # Live tracking tab
│   ├── tab_analytics.py       # Analytics tab
│   ├── tab_reports.py         # Reports tab
│   ├── styles.py              # CSS injection utility
│   │
│   # Legacy components (still used in tabs)
│   ├── current_waiting.py
│   ├── loading_durations_status.py
│   └── daily_performance.py
│
├── utils/
│   ├── helpers.py             # Helper functions
│   ├── charts.py              # Reusable chart components
│   └── alerts.py              # Alert system
│
└── assets/
    └── styles.css             # Enhanced CSS with dark mode
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**New dependencies added:**
- `openpyxl` - Excel export support
- `xlsxwriter` - Enhanced Excel features
- `streamlit-aggrid` - Advanced table functionality
- `streamlit-option-menu` - Better navigation options

### 2. Run Version 2

```bash
streamlit run main_app_v2.py
```

### 3. Access Dashboard

Open your browser to: `http://localhost:8501`

---

## 📊 Features Guide

### Overview Tab 📊

**Key Performance Indicators**
- Total Trucks processed
- Average Waiting Time (with trend comparison)
- Average Loading Time (with trend comparison)
- Total Weight handled

**Real-Time Status Cards**
- 🕒 Waiting: Trucks waiting to start loading
- ⚙️ Loading: Trucks currently loading
- ✅ Completed: Trucks completed in period

**Charts & Visualizations**
- Product Distribution (Pie Chart)
- Average Times by Product (Bar Chart)
- Hourly Completion Trend (Line Chart)

### Live Tracking Tab 🔴

**Alert System**
- High Priority: Critical issues requiring immediate attention
- Medium Priority: Issues to monitor
- Low Priority: Informational alerts

**Quick Filters**
- Show All
- Delayed (>60min)
- In Progress
- Completed

**Current Waiting Trucks Table**
- Sortable columns
- Real-time waiting times
- Driver contact information
- Delivery numbers

**Loading Durations Status Table**
- Complete timeline (Arrival → Start → Completed)
- Duration calculations
- Weight and loading rate information
- Data quality flags
- Timestamp validation with error highlighting

**Search Functionality**
- Search by truck plate number
- Instant results with full details

### Analytics Tab 📈

**Analysis Types**

1. **Performance Metrics**
   - Waiting time distribution with statistics
   - Loading time distribution with statistics
   - Performance by product group table

2. **Time Analysis**
   - Activity by hour of day
   - Activity by day of week
   - Heatmap: Product group vs Hour

3. **Efficiency Analysis**
   - Loading rate by product
   - Weight vs loading time correlation
   - Top performers ranking

4. **Anomaly Detection**
   - Statistical outlier detection (Z-score > 2.0)
   - Waiting time anomalies
   - Loading time anomalies

### Reports Tab 📄

**Report Types**

1. **Summary Report**
   - Overall statistics
   - Summary by product group
   - Quick export

2. **Detailed Truck Report**
   - Complete truck records
   - All timestamps and durations
   - Weight and efficiency data

3. **Performance Report**
   - Aggregated performance metrics
   - Mean, median, and max values
   - Product group breakdowns

4. **Custom Report Builder**
   - Select specific columns
   - Apply custom filters
   - Generate tailored reports

**Export Options**
- Excel (.xlsx) - Multiple sheets supported
- CSV (.csv) - Single file export
- Automatic timestamping of filenames

---

## 🎨 UI Customization

### Dark Mode

Click the 🌙/☀️ button in the top-right corner to toggle between light and dark themes.

**Theme Features:**
- Automatic color scheme switching
- Consistent across all components
- Smooth transitions
- Optimized for readability

### CSS Customization

Edit `assets/styles.css` to customize:
- Colors (CSS variables in `:root` and `[data-theme="dark"]`)
- Spacing and layout
- Card styles
- Table appearance
- Button designs

---

## ⚙️ Configuration

### `config/config.py`

```python
# Environment
ENVIRONMENT = "local"  # or "host"

# Google Sheets
SPREADSHEET_ID = "your_spreadsheet_id"
SHEET_GIDS = {...}

# Refresh interval
REFRESH_INTERVAL_SECONDS = 30

# Timezone
LOCAL_TZ = "Asia/Phnom_Penh"
```

### Alert Thresholds

Edit `utils/alerts.py` to customize alert triggers:

```python
check_waiting_time(df, threshold_minutes=60)      # Waiting alert
check_loading_time(df, threshold_minutes=120)     # Loading alert
check_loading_rate(df, threshold_rate=5.0)        # Efficiency alert
```

---

## 📱 Mobile Support

The dashboard is responsive and works on:
- Desktop (1920x1080 and above)
- Tablets (768x1024)
- Mobile devices (375x667 and above)

**Mobile Features:**
- Stacked card layout
- Touch-friendly controls
- Simplified views
- Swipe-friendly tables

---

## 🔧 Troubleshooting

### Issue: Dependencies Not Installing

```bash
# Try upgrading pip first
pip install --upgrade pip

# Then install requirements
pip install -r requirements.txt
```

### Issue: Dark Mode Not Working

Clear browser cache and refresh the page.

### Issue: Charts Not Displaying

Ensure `plotly` is properly installed:

```bash
pip install --upgrade plotly
```

### Issue: Export Not Working

Install Excel dependencies:

```bash
pip install openpyxl xlsxwriter
```

---

## 📈 Performance Tips

1. **Optimize Date Range**: Shorter date ranges load faster
2. **Filter Products**: Select only needed product groups
3. **Auto-Refresh**: Disable during intensive analysis
4. **Cache Clearing**: Use manual refresh sparingly

---

## 🆚 Version Comparison

| Feature | v1.0 | v2.0 |
|---------|------|------|
| UI Design | Basic | Professional |
| Navigation | Scrolling | Tabs |
| Dark Mode | ❌ | ✅ |
| Analytics | Basic | Advanced |
| Alerts | ❌ | ✅ |
| Export | ❌ | ✅ (Excel/CSV) |
| Anomaly Detection | ❌ | ✅ |
| Search | ❌ | ✅ |
| Quick Filters | ❌ | ✅ |
| Mobile Support | Limited | Full |
| Custom Reports | ❌ | ✅ |

---

## 🔮 Future Enhancements

Potential additions for v3.0:
- Predictive analytics (forecast busy periods)
- Real-time notifications (email/SMS)
- Multi-user access with roles
- Historical trend analysis
- Integration with ERP systems
- API endpoints for external access
- Automated report scheduling
- Driver mobile app integration

---

## 👥 Support

For issues or questions:
1. Check the troubleshooting section
2. Review configuration settings
3. Check data source connectivity
4. Verify Google Sheets permissions

---

## 📝 License

Internal use only - ISI Truck Turnaround System

---

## 🎉 Credits

**Version 2.0 Development**
- Complete UI/UX redesign
- Advanced analytics engine
- Alert system implementation
- Report generation system
- Utility framework

**Built with:**
- Streamlit
- Plotly
- Pandas
- Python 3.x

---

**Last Updated:** December 2025  
**Version:** 2.0.0  
**Status:** Production Ready ✅
