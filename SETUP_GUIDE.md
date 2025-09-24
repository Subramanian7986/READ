# 🔌 Real-Time Motor Failure Prediction - Setup Guide

## 📋 Overview

This guide will help you set up a complete real-time motor failure prediction system that can collect sensor data from IoT platforms and provide instant failure predictions using your trained ML model.

## 🎯 What You'll Get

- **Real-time data collection** from ThingSpeak, ThingsBoard, or Blynk
- **Instant failure predictions** using your trained ML model
- **Live monitoring dashboard** with auto-refresh capabilities
- **Data simulator** for testing without real hardware
- **Multi-platform support** for different IoT setups

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Train Your Model (if not already done)

```bash
python create_model.py
```

### Step 3: Choose Your IoT Platform

#### Option A: ThingSpeak (Recommended for Beginners)

**Free Tier Limits:**
- 3 channels
- 8 fields per channel
- 15-second minimum update interval

**Setup:**
1. Go to [ThingSpeak.com](https://thingspeak.com)
2. Create a free account
3. Create a new channel
4. Note your Channel ID and API Key

**Field Mapping:**
- Field 1: Temperature (°C)
- Field 2: Vibration (mm/s)
- Field 3: Current (A)
- Field 4: Voltage (V)
- Field 5: Runtime (hrs)

#### Option B: ThingsBoard (Advanced)

**Free Community Edition:**
- 1000 devices
- 10,000 messages/day
- Self-hosted or cloud

**Setup:**
1. Go to [ThingsBoard.io](https://thingsboard.io)
2. Use demo server or self-host
3. Create device and get device token

#### Option C: Blynk (Mobile-Friendly)

**Free Tier:**
- 5 devices
- 2000 energy points
- Mobile app support

**Setup:**
1. Download Blynk app
2. Create account
3. Create new device
4. Get auth token

### Step 4: Run the Real-Time Dashboard

```bash
streamlit run app_with_realtime.py
```

### Step 5: Configure IoT Platform

1. Go to "IoT Configuration" page
2. Select your platform
3. Enter your credentials
4. Click "Configure"

### Step 6: Start Real-Time Monitoring

1. Go to "Real-time Monitoring" page
2. Set update interval (minimum 15 seconds for ThingSpeak)
3. Enable auto-refresh
4. Watch live predictions!

## 🔧 Testing Without Real Hardware

### Option 1: Use Data Simulator

```bash
python data_simulator.py
```

This will generate realistic motor data and send it to your IoT platform.

### Option 2: Use Sample Data

The dashboard automatically falls back to sample data if no IoT connection is available.

## 📊 Dashboard Features

### 1. Real-time Monitoring
- Live sensor data display
- Auto-refreshing metrics
- Instant failure predictions
- Status indicators

### 2. IoT Configuration
- Multi-platform support
- Easy credential management
- Connection testing

### 3. Historical Analysis
- Time series plots
- Failure pattern analysis
- Date range selection

### 4. Feature Analysis
- Correlation matrices
- Feature importance
- Distribution analysis

### 5. System Health
- Component health scores
- Maintenance recommendations
- Status monitoring

## 🔍 Troubleshooting

### Common Issues

**1. "Model not loaded" error**
```bash
# Solution: Train the model first
python create_model.py
```

**2. "No data received from IoT platform"**
- Check your credentials
- Verify platform is configured
- Test connection manually

**3. "ThingSpeak rate limit exceeded"**
- Increase update interval to 15+ seconds
- Check free tier limits

**4. "Connection timeout"**
- Check internet connection
- Verify API endpoints
- Try different platform

### Testing Your Setup

1. **Test IoT Connection:**
```python
# Test ThingSpeak
import requests
url = "https://api.thingspeak.com/channels/YOUR_CHANNEL_ID/feeds.json"
response = requests.get(url)
print(response.status_code)
```

2. **Test Model Loading:**
```python
import pickle
with open("model.pkl", "rb") as f:
    model = pickle.load(f)
print("Model loaded successfully!")
```

3. **Test Data Flow:**
- Run data simulator
- Check dashboard updates
- Verify predictions

## 📱 Mobile Access

### Streamlit Cloud Deployment

1. Push code to GitHub
2. Connect to Streamlit Cloud
3. Deploy automatically
4. Access from anywhere

### Local Network Access

```bash
streamlit run app_with_realtime.py --server.address 0.0.0.0 --server.port 8501
```

Then access via: `http://YOUR_IP:8501`

## 🔒 Security Considerations

1. **API Keys:** Never commit credentials to Git
2. **Network:** Use HTTPS for production
3. **Access:** Implement authentication for sensitive data
4. **Updates:** Keep dependencies updated

## 📈 Scaling Up

### For Production Use

1. **Database Integration:**
   - Add PostgreSQL/MySQL for data storage
   - Implement data retention policies

2. **Alert System:**
   - Email/SMS notifications
   - Slack/Discord integration
   - Webhook support

3. **Multiple Machines:**
   - Support for multiple motor monitoring
   - Dashboard filtering by machine

4. **Advanced Analytics:**
   - Trend analysis
   - Predictive maintenance scheduling
   - Performance optimization

## 🎓 Learning Resources

- **ThingSpeak:** [Documentation](https://www.mathworks.com/help/thingspeak/)
- **ThingsBoard:** [Getting Started](https://thingsboard.io/docs/getting-started-guides/)
- **Blynk:** [Tutorials](https://docs.blynk.io/)
- **Streamlit:** [App Gallery](https://streamlit.io/gallery)

## 🤝 Support

If you encounter issues:

1. Check the troubleshooting section
2. Verify your IoT platform setup
3. Test with data simulator first
4. Check console logs for errors

## 🎉 Success Metrics

You'll know it's working when:

- ✅ Dashboard shows live sensor data
- ✅ Predictions update automatically
- ✅ Historical data displays correctly
- ✅ No connection errors in console
- ✅ Real-time monitoring works smoothly

---

**Happy Monitoring! 🚀**
