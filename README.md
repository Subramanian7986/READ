# ⚙️ CNC Predictive Maintenance Dashboard

A comprehensive Streamlit-based dashboard for predictive maintenance of CNC lathes and milling motors using machine learning.

## 🎯 Features

### 📊 Real-time Prediction

- Live sensor data input via manual entry or IoT platform integration (ThingSpeak, ThingsBoard, Blynk)
- Interactive gauges for critical parameters: Temperature, Humidity, Current, Voltage, Tool Wear
- Instant failure prediction with probability scores using a trained Random Forest model
- Visual alerts and recommendations for maintenance actions
- Auto-refresh and manual refresh options for real-time data monitoring

### 📈 Historical Analysis

- Time series plots for selected sensor data features over customizable date ranges
- Failure event markers on time series plots
- Daily failure count tracking with bar charts
- Summary metrics: total measurements, total failures, failure rate

### 🔬 Feature Analysis

- Correlation matrix heatmap for sensor features and failure status
- Feature importance visualization from the trained model
- Statistical summaries of failure and normal conditions

### 🏥 System Health Monitoring

- Real-time health indicators for key components (Temperature, Humidity, Current)
- Component health scores visualized with color-coded bar charts
- Status monitoring with delta indicators for parameter deviations

### 🌐 IoT Platform Integration

- Support for multiple IoT platforms: ThingSpeak, ThingsBoard, Blynk
- Configuration pages for platform credentials and settings
- Real-time data fetching from IoT platforms with error handling
- Fallback to manual input if IoT data is unavailable

### 📊 Graph Types Available

- Time Series Plots with failure markers
- Gauge Charts with color-coded thresholds
- Correlation Matrix heatmap
- Distribution Plots (Histograms)
- Box Plots by failure status
- Bar Charts for failure counts and feature importance

### 🔧 Customization

- Add new sensors by updating data generation and input fields
- Modify failure thresholds and gauge ranges
- Integrate real sensor data streams or databases
- Configure update intervals and auto-refresh settings

### 🚀 Usage

- Navigate between pages using the sidebar
- Input sensor values manually or via IoT platforms
- View real-time predictions and system health
- Analyze historical trends and feature relationships

### 📈 Business Value

- Preventive Maintenance: Predict failures before they occur
- Cost Reduction: Minimize unplanned downtime
- Safety: Prevent catastrophic equipment failures
- Efficiency: Optimize maintenance schedules
- Data-Driven Decisions: Base maintenance on actual sensor data

### 🔮 Future Enhancements

- Real-time IoT Integration with more platforms and devices
- Alert System with email/SMS notifications for critical conditions
- Automated Maintenance Scheduling recommendations
- Performance Analytics for machine efficiency tracking
- Mobile App for remote monitoring capabilities

## 🛠️ Installation

1. **Clone or download the project files**

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Generate the model:**

   ```bash
   python create_model.py
   ```

4. **Run the application:**

   ```bash
   streamlit run app_with_realtime.py
   ```

## 📝 Requirements

- Python 3.8+
- Streamlit 1.28+
- Pandas 2.0+
- Plotly 5.15+
- Scikit-learn 1.3+
- Requests

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve this dashboard.

---

**Built with ❤️ for Industrial IoT and Predictive Maintenance**
