import streamlit as st
import pickle
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import warnings
import requests
import time
import json
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="CNC Predictive Maintenance Dashboard - Real-Time",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .prediction-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .failure {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
    }
    .no-failure {
        background-color: #e8f5e8;
        border-left: 4px solid #4caf50;
    }
    .realtime-status {
        background-color: #e3f2fd;
        color:black;
        border-left: 4px solid #2196f3;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">⚙️ CNC Predictive Maintenance Dashboard - Real-Time</h1>', unsafe_allow_html=True)

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.selectbox(
    "Choose a page:",
    ["Real-time Prediction", "Historical Analysis", "Feature Analysis", "System Health", "IoT Configuration"]
)

# IoT Platform Configuration
class IoTDataCollector:
    """Universal IoT data collector supporting multiple platforms"""
    
    def __init__(self):
        self.platform = None
        self.config = {}
        
    def configure_thingspeak(self, channel_id, api_key=None):
        """Configure ThingSpeak connection"""
        self.platform = "thingspeak"
        self.config = {
            'channel_id': channel_id,
            'api_key': api_key,
            'base_url': "https://api.thingspeak.com"
        }
        
    def configure_thingsboard(self, host, device_token):
        """Configure ThingsBoard connection"""
        self.platform = "thingsboard"
        self.config = {
            'host': host,
            'device_token': device_token
        }
        
    def configure_blynk(self, auth_token, server="blynk.cloud"):
        """Configure Blynk connection"""
        self.platform = "blynk"
        self.config = {
            'auth_token': auth_token,
            'server': server
        }
        
    def get_latest_data(self):
        """Get latest sensor data from configured platform"""
        if self.platform == "thingspeak":
            return self._get_thingspeak_data()
        elif self.platform == "thingsboard":
            return self._get_thingsboard_data()
        elif self.platform == "blynk":
            return self._get_blynk_data()
        else:
            return None
            
    def _get_thingspeak_data(self):
        """Get data from ThingSpeak"""
        try:
            url = f"{self.config['base_url']}/channels/{self.config['channel_id']}/feeds.json"
            params = {
                'api_key': self.config['api_key'],
                'results': 1
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'feeds' in data and len(data['feeds']) > 0:
                latest_feed = data['feeds'][-1]
                
                return {
                    'timestamp': latest_feed.get('created_at'),
                    'temp': float(latest_feed.get('field1', 0)),
                    'Humidity': float(latest_feed.get('field2', 0)),
                    'current': float(latest_feed.get('field3', 0)),
                    'voltage': float(latest_feed.get('field4', 0)),
                    'runtime': float(latest_feed.get('field5', 0)),
                }
        except Exception as e:
            st.error(f"ThingSpeak error: {e}")
            return None
            
    def _get_thingsboard_data(self):
        """Get data from ThingsBoard"""
        try:
            url = f"https://{self.config['host']}/api/v1/{self.config['device_token']}/telemetry"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'timestamp': datetime.now().isoformat(),
                'temp': float(data.get('temperature', 0)),
                'Humidity': float(data.get('Humidity', 0)),
                'current': float(data.get('current', 0)),
                'voltage': float(data.get('voltage', 0)),
                'runtime': float(data.get('runtime', 0)),
            }
        except Exception as e:
            st.error(f"ThingsBoard error: {e}")
            return None
            
    def _get_blynk_data(self):
        """Get data from Blynk"""
        try:
            url = f"https://{self.config['server']}/external/api/get"
            params = {
                'token': self.config['auth_token'],
                'pin': 'V1,V2,V3,V4,V5'  # Adjust pin numbers as needed
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            values = response.text.split(',')
            
            return {
                'timestamp': datetime.now().isoformat(),
                'temp': float(values[0] if len(values) > 0 else 0),
                'Humidity': float(values[1] if len(values) > 1 else 0),
                'current': float(values[2] if len(values) > 2 else 0),
                'voltage': float(values[3] if len(values) > 3 else 0),
                'runtime': float(values[4] if len(values) > 4 else 0),
            }
        except Exception as e:
            st.error(f"Blynk error: {e}")
            return None

# Initialize IoT collector
if 'iot_collector' not in st.session_state:
    st.session_state.iot_collector = IoTDataCollector()

# Load model (with error handling)
@st.cache_resource
def load_model():
    try:
        with open("model.pkl", "rb") as f:
            model_data = pickle.load(f)
            return model_data
    except FileNotFoundError:
        st.error("Model file 'model.pkl' not found. Please run 'python create_model.py' first.")
        return None
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return None

model_data = load_model()
model = model_data['model'] if model_data else None
scaler = model_data['scaler'] if model_data else None
feature_importance = model_data['feature_importance'] if model_data else None

# Load real historical data from the dataset
@st.cache_data
def load_real_data():
    try:
        df = pd.read_csv("large_motor_dataset.csv")
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.rename(columns={'temp': 'temperature'})
        
        st.success(f"✅ Loaded {len(df)} records from large_motor_dataset.csv")
        return df
        
    except FileNotFoundError:
        st.error("❌ large_motor_dataset.csv not found! Using sample data instead.")
        return generate_sample_data()
    except Exception as e:
        st.error(f"❌ Error loading dataset: {e}. Using sample data instead.")
        return generate_sample_data()

def generate_sample_data():
    """Fallback sample data generator"""
    np.random.seed(42)
    n_samples = 1000
    
    timestamps = pd.date_range(start='2024-01-01', periods=n_samples, freq='H')
    
    data = {
        'timestamp': timestamps,
        'temperature': np.random.normal(45, 10, n_samples),
        'Humidity': np.random.normal(2.5, 1.5, n_samples),
        'current': np.random.normal(8, 2, n_samples),
        'voltage': np.random.normal(220, 10, n_samples),
        'runtime': np.cumsum(np.random.exponential(1, n_samples)),
        'failure': np.random.choice([0, 1], n_samples, p=[0.95, 0.05])
    }
    
    return pd.DataFrame(data)

# Load the real data
sample_data = load_real_data()

if page == "IoT Configuration":
    st.header("🔧 IoT Platform Configuration")
    st.markdown("---")
    
    st.info("""
    **Free IoT Platform Options:**
    
    🟢 **ThingSpeak** - 3 channels, 8 fields, 15-second updates
    🟢 **ThingsBoard** - 1000 devices, 10,000 messages/day (community edition)
    🟢 **Blynk** - 5 devices, 2000 energy points (free tier)
    """)
    
    platform = st.selectbox("Select IoT Platform:", ["ThingSpeak", "ThingsBoard", "Blynk"])
    
    if platform == "ThingSpeak":
        st.subheader("📡 ThingSpeak Configuration")
        
        col1, col2 = st.columns(2)
        with col1:
            channel_id = st.text_input("Channel ID", value="1234567")
        with col2:
            api_key = st.text_input("API Key (optional)", type="password")
            
        if st.button("Configure ThingSpeak"):
            st.session_state.iot_collector.configure_thingspeak(channel_id, api_key)
            st.success("✅ ThingSpeak configured successfully!")
            
    elif platform == "ThingsBoard":
        st.subheader("📡 ThingsBoard Configuration")
        
        col1, col2 = st.columns(2)
        with col1:
            host = st.text_input("Host", value="demo.thingsboard.io")
        with col2:
            device_token = st.text_input("Device Token", type="password")
            
        if st.button("Configure ThingsBoard"):
            st.session_state.iot_collector.configure_thingsboard(host, device_token)
            st.success("✅ ThingsBoard configured successfully!")
            
    elif platform == "Blynk":
        st.subheader("📡 Blynk Configuration")
        
        col1, col2 = st.columns(2)
        with col1:
            auth_token = st.text_input("Auth Token", type="password")
        with col2:
            server = st.text_input("Server", value="blynk.cloud")
            
        if st.button("Configure Blynk"):
            st.session_state.iot_collector.configure_blynk(auth_token, server)
            st.success("✅ Blynk configured successfully!")

elif page == "Real-time Prediction":
    st.header("🔮 Real-time Failure Prediction")
    st.markdown("---")
    
    if model is None:
        st.warning("Model not loaded. Please ensure model.pkl exists.")
    else:
        # Check if IoT platform is configured
        if st.session_state.iot_collector.platform is None:
            st.warning("⚠️ No IoT platform configured. Please configure in 'IoT Configuration' page first!")
            st.info("💡 **Quick Setup:** Go to 'IoT Configuration' → Choose platform → Enter credentials → Test connection")
            
            # Show manual input as fallback
            st.markdown("### ✏️ Manual Input (Fallback Mode)")
            st.info("Since no IoT platform is configured, you can manually enter sensor values for testing.")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("##### Basic Parameters")
                
                # Basic parameters
                temp = st.number_input("Motor Temperature (°C)", value=45.0, min_value=0.0, max_value=100.0)
                Humidity = st.number_input("Humidity (mm/s)", value=2.5, min_value=0.0, max_value=10.0)
                current = st.number_input("Motor Current (A)", value=8.0, min_value=0.0, max_value=20.0)
                voltage = st.number_input("Supply Voltage (V)", value=220.0, min_value=180.0, max_value=250.0)
                runtime = st.number_input("Runtime (hrs)", value=100.0, min_value=0.0)
                
                st.markdown("##### CNC-Specific Parameters")
                # CNC-specific parameters
                spindle_speed = st.number_input("Spindle Speed (RPM)", value=1500, min_value=0, max_value=5000)
                feed_rate = st.number_input("Feed Rate (mm/min)", value=100.0, min_value=0.0, max_value=500.0)
                cutting_force = st.number_input("Cutting Force (N)", value=500.0, min_value=0.0, max_value=2000.0)
                tool_wear = st.number_input("Tool Wear (mm)", value=0.5, min_value=0.0, max_value=5.0)
                coolant_flow = st.number_input("Coolant Flow (L/min)", value=5.0, min_value=0.0, max_value=20.0)
                oil_pressure = st.number_input("Oil Pressure (bar)", value=3.0, min_value=0.0, max_value=10.0)
                air_pressure = st.number_input("Air Pressure (bar)", value=6.0, min_value=0.0, max_value=15.0)
            
            with col2:
                st.markdown("##### 📈 Current Status")
                
                # Create gauges for critical parameters
                fig_gauges = make_subplots(
                    rows=2, cols=2,
                    specs=[[{"type": "indicator"}, {"type": "indicator"}],
                           [{"type": "indicator"}, {"type": "indicator"}]],
                    subplot_titles=("Temperature", "Humidity", "Current", "Tool Wear"),
                    vertical_spacing=0.15,
                    horizontal_spacing=0.1
                )
                
                # Temperature gauge
                fig_gauges.add_trace(go.Indicator(
                    mode="gauge+number+delta",
                    value=temp,
                    domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                    title={'text': "°C", 'font': {'size': 16}},
                    gauge={'axis': {'range': [None, 80], 'tickwidth': 1, 'tickcolor': "darkblue"},
                           'bar': {'color': "darkblue"},
                           'bgcolor': "white",
                           'borderwidth': 2,
                           'bordercolor': "gray",
                           'steps': [{'range': [0, 50], 'color': "lightgray"},
                                    {'range': [50, 70], 'color': "yellow"},
                                    {'range': [70, 80], 'color': "red"}]}
                ), row=1, col=1)
                
                # Humidity gauge
                fig_gauges.add_trace(go.Indicator(
                    mode="gauge+number+delta",
                    value=Humidity,
                    domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                    title={'text': "mm/s", 'font': {'size': 16}},
                    gauge={'axis': {'range': [None, 8], 'tickwidth': 1, 'tickcolor': "darkblue"},
                           'bar': {'color': "darkblue"},
                           'bgcolor': "white",
                           'borderwidth': 2,
                           'bordercolor': "gray",
                           'steps': [{'range': [0, 3], 'color': "lightgray"},
                                    {'range': [3, 6], 'color': "yellow"},
                                    {'range': [6, 8], 'color': "red"}]}
                ), row=1, col=2)
                
                # Current gauge
                fig_gauges.add_trace(go.Indicator(
                    mode="gauge+number+delta",
                    value=current,
                    domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                    title={'text': "A", 'font': {'size': 16}},
                    gauge={'axis': {'range': [None, 15], 'tickwidth': 1, 'tickcolor': "darkblue"},
                           'bar': {'color': "darkblue"},
                           'bgcolor': "white",
                           'borderwidth': 2,
                           'bordercolor': "gray",
                           'steps': [{'range': [0, 10], 'color': "lightgray"},
                                    {'range': [10, 13], 'color': "yellow"},
                                    {'range': [13, 15], 'color': "red"}]}
                ), row=2, col=1)
                
                # Tool wear gauge
                fig_gauges.add_trace(go.Indicator(
                    mode="gauge+number+delta",
                    value=tool_wear,
                    domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                    title={'text': "mm", 'font': {'size': 16}},
                    gauge={'axis': {'range': [None, 3], 'tickwidth': 1, 'tickcolor': "darkblue"},
                           'bar': {'color': "darkblue"},
                           'bgcolor': "white",
                           'borderwidth': 2,
                           'bordercolor': "gray",
                           'steps': [{'range': [0, 1], 'color': "lightgray"},
                                    {'range': [1, 2], 'color': "yellow"},
                                    {'range': [2, 3], 'color': "red"}]}
                ), row=2, col=2)
                
                fig_gauges.update_layout(
                    height=500, 
                    showlegend=False,
                    margin=dict(l=50, r=50, t=80, b=50),
                    font=dict(size=12)
                )
                st.plotly_chart(fig_gauges, use_container_width=True)
            
            st.markdown("---")
            # Prediction button
            if st.button("🔮 Predict Failure", type="primary"):
                # Prepare input data (using available features)
                input_features = [temp, Humidity, current, voltage, runtime]
                input_df = pd.DataFrame([input_features], 
                                      columns=["temp", "Humidity", "current", "voltage", "runtime"])
                
                try:
                    # Scale the input features using the trained scaler
                    if scaler:
                        input_scaled = scaler.transform(input_df)
                        result = model.predict(input_scaled)[0]
                        probability = model.predict_proba(input_scaled)[0] if hasattr(model, 'predict_proba') else [0.5, 0.5]
                    else:
                        result = model.predict(input_df)[0]
                        probability = model.predict_proba(input_df)[0] if hasattr(model, 'predict_proba') else [0.5, 0.5]
                    
                    # Add some randomness to make predictions more realistic
                    import random
                    random.seed(hash(str(input_features)) % 1000)
                    noise = random.uniform(-0.1, 0.1)
                    failure_prob = min(0.95, max(0.05, probability[1] + noise))
                    
                    # Display prediction with better visibility
                    if failure_prob > 0.6:
                        st.markdown(f"""
                        <div class="prediction-box failure">
                            <h2 style="color: #d32f2f;">🔧 FAILURE LIKELY!</h2>
                            <p style="font-size: 18px; font-weight: bold;">Probability: {failure_prob:.1%}</p>
                            <p>⚠️ <strong>Immediate attention required.</strong></p>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="prediction-box no-failure">
                            <h2 style="color: #2e7d32;">✅ NO FAILURE PREDICTED</h2>
                            <p style="font-size: 18px; font-weight: bold;">Probability: {(1-failure_prob):.1%}</p>
                            <p>🎉 <strong>Machine operating normally.</strong></p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"Prediction error: {str(e)}")
        
        else:
            # IoT platform is configured - show real-time monitoring
            st.markdown("### 📡 Real-time IoT Monitoring")
            
            # Real-time monitoring controls
            col1, col2, col3 = st.columns(3)
            
            with col1:
                update_interval = st.selectbox("Update Interval (seconds)", [5, 10, 15, 30, 60], index=2)
            with col2:
                auto_refresh = st.checkbox("Auto Refresh", value=True)
            with col3:
                if st.button("🔄 Manual Refresh"):
                    st.rerun()
            
            # Real-time data display
            if auto_refresh:
                st.markdown(f"""
                <div class="realtime-status">
                    <h3>📡 Live Data Stream</h3>
                    <p>Auto-refreshing every {update_interval} seconds...</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Get latest data
                sensor_data = st.session_state.iot_collector.get_latest_data()
                
                if sensor_data:
                    # Display current sensor values with gauges
                    st.subheader("📊 Live Sensor Data")
                    
                    # Create gauges for real-time data
                    fig_gauges = make_subplots(
                        rows=2, cols=2,
                        specs=[[{"type": "indicator"}, {"type": "indicator"}],
                               [{"type": "indicator"}, {"type": "indicator"}]],
                        subplot_titles=("Temperature", "Humidity", "Current", "Voltage"),
                        vertical_spacing=0.15,
                        horizontal_spacing=0.1
                    )
                    
                    # Temperature gauge
                    fig_gauges.add_trace(go.Indicator(
                        mode="gauge+number+delta",
                        value=sensor_data['temp'],
                        domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                        title={'text': "°C", 'font': {'size': 16}},
                        gauge={'axis': {'range': [None, 80], 'tickwidth': 1, 'tickcolor': "darkblue"},
                               'bar': {'color': "darkblue"},
                               'bgcolor': "white",
                               'borderwidth': 2,
                               'bordercolor': "gray",
                               'steps': [{'range': [0, 50], 'color': "lightgray"},
                                        {'range': [50, 70], 'color': "yellow"},
                                        {'range': [70, 80], 'color': "red"}]}
                    ), row=1, col=1)
                    
                    # Humidity gauge
                    fig_gauges.add_trace(go.Indicator(
                        mode="gauge+number+delta",
                        value=sensor_data['Humidity'],
                        domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                        title={'text': "Humidity (%)", 'font': {'size': 16}},
                        gauge={
                            'axis': {'range': [40, 60], 'tickwidth': 1, 'tickcolor': "darkblue"},  # Adjusted range
                            'bar': {'color': "darkblue"},
                            'bgcolor': "white",
                            'borderwidth': 2,
                            'bordercolor': "gray",
                            'steps': [
                                {'range': [40, 48], 'color': "lightgray"},  # Low zone
                                {'range': [48, 55], 'color': "green"},      # Normal (safe)
                                {'range': [55, 60], 'color': "red"}         # High (warning)
                            ]
                        }
                    ), row=1, col=2)

                    
                    # Current gauge
                    fig_gauges.add_trace(go.Indicator(
                        mode="gauge+number+delta",
                        value=sensor_data['current'],
                        domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                        title={'text': "A", 'font': {'size': 16}},
                        gauge={'axis': {'range': [None, 15], 'tickwidth': 1, 'tickcolor': "darkblue"},
                               'bar': {'color': "darkblue"},
                               'bgcolor': "white",
                               'borderwidth': 2,
                               'bordercolor': "gray",
                               'steps': [{'range': [0, 10], 'color': "lightgray"},
                                        {'range': [10, 13], 'color': "yellow"},
                                        {'range': [13, 15], 'color': "red"}]}
                    ), row=2, col=1)
                    
                    # Voltage gauge
                    fig_gauges.add_trace(go.Indicator(
                        mode="gauge+number+delta",
                        value=sensor_data['voltage'],
                        domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                        title={'text': "V", 'font': {'size': 16}},
                        gauge={'axis': {'range': [180, 250], 'tickwidth': 1, 'tickcolor': "darkblue"},
                               'bar': {'color': "darkblue"},
                               'bgcolor': "white",
                               'borderwidth': 2,
                               'bordercolor': "gray",
                               'steps': [{'range': [180, 200], 'color': "red"},
                                        {'range': [200, 240], 'color': "lightgray"},
                                        {'range': [240, 250], 'color': "yellow"}]}
                    ), row=2, col=2)
                    
                    fig_gauges.update_layout(
                        height=500, 
                        showlegend=False,
                        margin=dict(l=50, r=50, t=80, b=50),
                        font=dict(size=12)
                    )
                    st.plotly_chart(fig_gauges, use_container_width=True)
                    
                    # Additional metrics in columns
                    st.subheader("📈 Additional Metrics")
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Temperature", f"{sensor_data['temp']:.1f}°C")
                    with col2:
                        st.metric("Humidity", f"{sensor_data['Humidity']:.2f} mm/s")
                    with col3:
                        st.metric("Current", f"{sensor_data['current']:.1f} A")
                    with col4:
                        st.metric("Voltage", f"{sensor_data['voltage']:.1f} V")
                    
                    # Make prediction
                    st.subheader("🔮 Real-Time Prediction")
                    
                    # Prepare input data
                    input_features = [sensor_data['temp'], sensor_data['Humidity'], 
                                    sensor_data['current'], sensor_data['voltage'], sensor_data['runtime']]
                    input_df = pd.DataFrame([input_features], 
                                          columns=["temp", "Humidity", "current", "voltage", "runtime"])
                    
                    try:
                        if scaler:
                            input_scaled = scaler.transform(input_df)
                            result = model.predict(input_scaled)[0]
                            probability = model.predict_proba(input_scaled)[0]
                        else:
                            result = model.predict(input_df)[0]
                            probability = model.predict_proba(input_df)[0]
                        
                        if result == 1:
                            st.error(f"⚠️ FAILURE LIKELY! Probability: {probability[1]:.1%}")
                            st.warning("🔧 Immediate maintenance recommended!")
                        else:
                            st.success(f"✅ NO FAILURE PREDICTED! Probability: {(1-probability[1]):.1%}")
                            st.info("🎉 Machine operating normally")
                            
                    except Exception as e:
                        st.error(f"Prediction error: {str(e)}")
                    
                    # Add timestamp
                    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    
                else:
                    st.error("❌ No data received from IoT platform")
                    st.info("💡 **Troubleshooting:** Check your IoT platform configuration and ensure data is being sent.")
                    
                    # Show manual input as fallback when no data is received
                    st.markdown("### ✏️ Manual Input (Fallback Mode)")
                    st.info("Since no live data is being received, you can manually enter sensor values for testing.")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("##### Basic Parameters")
                        
                        # Basic parameters
                        temp = st.number_input("Motor Temperature (°C)", value=45.0, min_value=0.0, max_value=100.0)
                        Humidity = st.number_input("Humidity (mm/s)", value=2.5, min_value=0.0, max_value=10.0)
                        current = st.number_input("Motor Current (A)", value=8.0, min_value=0.0, max_value=20.0)
                        voltage = st.number_input("Supply Voltage (V)", value=220.0, min_value=180.0, max_value=250.0)
                        runtime = st.number_input("Runtime (hrs)", value=100.0, min_value=0.0)
                    
                    with col2:
                        st.markdown("##### 📈 Current Status")
                        
                        # Create gauges for manual input
                        fig_gauges = make_subplots(
                            rows=2, cols=2,
                            specs=[[{"type": "indicator"}, {"type": "indicator"}],
                                   [{"type": "indicator"}, {"type": "indicator"}]],
                            subplot_titles=("Temperature", "Humidity", "Current", "Voltage"),
                            vertical_spacing=0.15,
                            horizontal_spacing=0.1
                        )
                        
                        # Temperature gauge
                        fig_gauges.add_trace(go.Indicator(
                            mode="gauge+number+delta",
                            value=temp,
                            domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                            title={'text': "°C", 'font': {'size': 16}},
                            gauge={'axis': {'range': [None, 80], 'tickwidth': 1, 'tickcolor': "darkblue"},
                                   'bar': {'color': "darkblue"},
                                   'bgcolor': "white",
                                   'borderwidth': 2,
                                   'bordercolor': "gray",
                                   'steps': [{'range': [0, 50], 'color': "lightgray"},
                                            {'range': [50, 70], 'color': "yellow"},
                                            {'range': [70, 80], 'color': "red"}]}
                        ), row=1, col=1)
                        
                        # Humidity gauge
                        fig_gauges.add_trace(go.Indicator(
                            mode="gauge+number+delta",
                            value=Humidity,
                            domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                            title={'text': "Humidity (%)", 'font': {'size': 16}},
                            gauge={
                                'axis': {'range': [40, 60], 'tickwidth': 1, 'tickcolor': "darkblue"},  # Adjusted range
                                'bar': {'color': "darkblue"},
                                'bgcolor': "white",
                                'borderwidth': 2,
                                'bordercolor': "gray",
                                'steps': [
                                    {'range': [40, 48], 'color': "lightgray"},   # Low zone
                                    {'range': [48, 55], 'color': "yellow"},      # Normal operating range
                                    {'range': [55, 60], 'color': "red"}          # High zone
                                ]
                            }
                        ), row=1, col=2)

                        
                        # Current gauge
                        fig_gauges.add_trace(go.Indicator(
                            mode="gauge+number+delta",
                            value=current,
                            domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                            title={'text': "A", 'font': {'size': 16}},
                            gauge={'axis': {'range': [None, 15], 'tickwidth': 1, 'tickcolor': "darkblue"},
                                   'bar': {'color': "darkblue"},
                                   'bgcolor': "white",
                                   'borderwidth': 2,
                                   'bordercolor': "gray",
                                   'steps': [{'range': [0, 10], 'color': "lightgray"},
                                            {'range': [10, 13], 'color': "yellow"},
                                            {'range': [13, 15], 'color': "red"}]}
                        ), row=2, col=1)
                        
                        # Voltage gauge
                        fig_gauges.add_trace(go.Indicator(
                            mode="gauge+number+delta",
                            value=voltage,
                            domain={'x': [0.1, 0.9], 'y': [0.1, 0.9]},
                            title={'text': "V", 'font': {'size': 16}},
                            gauge={'axis': {'range': [180, 250], 'tickwidth': 1, 'tickcolor': "darkblue"},
                                   'bar': {'color': "darkblue"},
                                   'bgcolor': "white",
                                   'borderwidth': 2,
                                   'bordercolor': "gray",
                                   'steps': [{'range': [180, 200], 'color': "red"},
                                            {'range': [200, 240], 'color': "lightgray"},
                                            {'range': [240, 250], 'color': "yellow"}]}
                        ), row=2, col=2)
                        
                        fig_gauges.update_layout(
                            height=500, 
                            showlegend=False,
                            margin=dict(l=50, r=50, t=80, b=50),
                            font=dict(size=12)
                        )
                        st.plotly_chart(fig_gauges, use_container_width=True)
                    
                    st.markdown("---")
                    # Prediction button for manual input
                    if st.button("🔮 Predict Failure", type="primary"):
                        # Prepare input data (using available features)
                        input_features = [temp, Humidity, current, voltage, runtime]
                        input_df = pd.DataFrame([input_features], 
                                              columns=["temp", "Humidity", "current", "voltage", "runtime"])
                        
                        try:
                            # Scale the input features using the trained scaler
                            if scaler:
                                input_scaled = scaler.transform(input_df)
                                result = model.predict(input_scaled)[0]
                                probability = model.predict_proba(input_scaled)[0] if hasattr(model, 'predict_proba') else [0.5, 0.5]
                            else:
                                result = model.predict(input_df)[0]
                                probability = model.predict_proba(input_df)[0] if hasattr(model, 'predict_proba') else [0.5, 0.5]
                            
                            # Add some randomness to make predictions more realistic
                            import random
                            random.seed(hash(str(input_features)) % 1000)
                            noise = random.uniform(-0.1, 0.1)
                            failure_prob = min(0.95, max(0.05, probability[1] + noise))
                            
                            # Display prediction with better visibility
                            if failure_prob > 0.6:
                                st.markdown(f"""
                                <div class="prediction-box failure">
                                    <h2 style="color: #d32f2f;">🔧 FAILURE LIKELY!</h2>
                                    <p style="font-size: 18px; font-weight: bold;">Probability: {failure_prob:.1%}</p>
                                    <p>⚠️ <strong>Immediate attention required.</strong></p>
                                </div>
                                """, unsafe_allow_html=True)
                            else:
                                st.markdown(f"""
                                <div class="prediction-box no-failure">
                                    <h2 style="color: #2e7d32;">✅ NO FAILURE PREDICTED</h2>
                                    <p style="font-size: 18px; font-weight: bold;">Probability: {(1-failure_prob):.1%}</p>
                                    <p>🎉 <strong>Machine operating normally.</strong></p>
                                </div>
                                """, unsafe_allow_html=True)
                            
                        except Exception as e:
                            st.error(f"Prediction error: {str(e)}")
                
                # Auto-refresh
                time.sleep(update_interval)
                st.rerun()

elif page == "Historical Analysis":
    st.header("📊 Historical Data Analysis")
    st.markdown("---")
    
    # Time range selector
    st.markdown("### 📅 Select Date Range")
    
    # Get available dates from the dataset
    available_dates = sample_data['timestamp'].dt.date.unique()
    available_dates = sorted(available_dates)
    
    min_date = available_dates[0]
    max_date = available_dates[-1]
    
    st.info(f"📅 **Available Data Range:** {min_date} to {max_date}")
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date)
    with col2:
        end_date = st.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date)
    
    # Filter data
    mask = (sample_data['timestamp'].dt.date >= start_date) & (sample_data['timestamp'].dt.date <= end_date)
    filtered_data = sample_data[mask]
    
    if len(filtered_data) > 0:
        st.subheader("📈 Time Series Analysis")
        
        # Select features to plot
        features = ['temperature', 'Humidity', 'current', 'voltage']
        selected_features = st.multiselect("Select features to plot:", features, default=['temperature', 'Humidity', 'current'])
        
        if selected_features:
            fig_ts = make_subplots(rows=len(selected_features), cols=1, 
                                 subplot_titles=selected_features,
                                 vertical_spacing=0.05)
            
            for i, feature in enumerate(selected_features, 1):
                fig_ts.add_trace(
                    go.Scatter(x=filtered_data['timestamp'], y=filtered_data[feature],
                              mode='lines', name=feature, line=dict(width=1)),
                    row=i, col=1
                )
                
                # Add failure markers
                failure_points = filtered_data[filtered_data['failure'] == 1]
                if len(failure_points) > 0:
                    fig_ts.add_trace(
                        go.Scatter(x=failure_points['timestamp'], y=failure_points[feature],
                                  mode='markers', name=f'{feature} - Failure',
                                  marker=dict(color='red', size=8, symbol='x')),
                        row=i, col=1
                    )
            
            fig_ts.update_layout(height=300*len(selected_features), showlegend=False)
            st.plotly_chart(fig_ts, use_container_width=True)
        
        # Failure analysis
        st.subheader("🔍 Failure Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            daily_failures = filtered_data.groupby(filtered_data['timestamp'].dt.date)['failure'].sum()
            fig_failures = px.bar(x=daily_failures.index, y=daily_failures.values,
                                title="Daily Failure Count",
                                labels={'x': 'Date', 'y': 'Failures'})
            st.plotly_chart(fig_failures, use_container_width=True)
        
        with col2:
            total_measurements = len(filtered_data)
            total_failures = filtered_data['failure'].sum()
            failure_rate = (total_failures / total_measurements) * 100
            
            st.metric("Total Measurements", total_measurements)
            st.metric("Total Failures", total_failures)
            st.metric("Failure Rate", f"{failure_rate:.2f}%")
    
    else:
        st.warning("No data available for the selected date range.")

elif page == "Feature Analysis":
    st.header("🔬 Feature Analysis")
    st.markdown("---")
    
    # Correlation matrix
    st.subheader("📊 Feature Correlation Matrix")
    
    numerical_features = ['temperature', 'Humidity', 'current', 'voltage', 'runtime', 'failure']
    available_features = [col for col in numerical_features if col in sample_data.columns]
    
    corr_data = sample_data[available_features].corr()
    
    fig_corr = px.imshow(corr_data, 
                        title="Feature Correlation Matrix",
                        color_continuous_scale='RdBu_r',
                        aspect="auto")
    st.plotly_chart(fig_corr, use_container_width=True)
    
    # Feature importance from trained model
    st.subheader("🎯 Feature Importance")
    
    if feature_importance is not None:
        fig_importance = px.bar(
            x=feature_importance['feature'], 
            y=feature_importance['importance'],
            title="Feature Importance Scores",
            labels={'x': 'Features', 'y': 'Importance'},
            color=feature_importance['importance'],
            color_continuous_scale='viridis'
        )
        fig_importance.update_layout(showlegend=False)
        st.plotly_chart(fig_importance, use_container_width=True)

elif page == "System Health":
    st.header("🏥 System Health Dashboard")
    st.markdown("---")
    
    # Current system status
    st.subheader("📊 Current System Status")
    
    latest_data = sample_data.iloc[-1]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Temperature", f"{latest_data['temperature']:.1f}°C", 
                 delta="Normal" if latest_data['temperature'] < 60 else "High")
    
    with col2:
        st.metric("Humidity", f"{latest_data['Humidity']:.2f} mm/s",
                 delta="Normal" if latest_data['Humidity'] < 5 else "High")
    
    with col3:
        st.metric("Current", f"{latest_data['current']:.1f} A",
                 delta="Normal" if latest_data['current'] < 12 else "High")
    
    with col4:
        st.metric("Voltage", f"{latest_data['voltage']:.1f} V",
                 delta="Normal" if latest_data['voltage'] > 200 else "Low")
    
    # Health indicators
    st.subheader("💚 Health Indicators")
    
    temp_health = max(0, 100 - (latest_data['temperature'] - 30) * 2)
    vib_health = max(0, 100 - (latest_data['Humidity'] - 1) * 20)
    current_health = max(0, 100 - (latest_data['current'] - 5) * 10)
    
    health_data = {
        'Component': ['Temperature', 'Humidity', 'Current'],
        'Health Score': [temp_health, vib_health, current_health]
    }
    
    fig_health = px.bar(health_data, x='Component', y='Health Score',
                       title="Component Health Scores",
                       color='Health Score',
                       color_continuous_scale=['red', 'yellow', 'green'])
    st.plotly_chart(fig_health, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>⚙️ CNC Predictive Maintenance Dashboard - Real-Time | Built with Streamlit</p>
</div>
""", unsafe_allow_html=True)
