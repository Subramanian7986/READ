#!/usr/bin/env python3
"""
Test script for Real-Time Motor Failure Prediction System
This script tests all components to ensure everything works correctly.
"""

import sys
import os
import pickle
import pandas as pd
import numpy as np
import requests
from datetime import datetime

def test_model_loading():
    """Test if the ML model can be loaded correctly"""
    print("🔍 Testing ML Model Loading...")
    
    try:
        with open("model.pkl", "rb") as f:
            model_data = pickle.load(f)
        
        model = model_data['model']
        scaler = model_data['scaler']
        features = model_data['features']
        
        print(f"✅ Model loaded successfully!")
        print(f"   - Model type: {type(model).__name__}")
        print(f"   - Features: {features}")
        print(f"   - Scaler: {type(scaler).__name__}")
        
        return True
        
    except FileNotFoundError:
        print("❌ Model file 'model.pkl' not found!")
        print("   Run 'python create_model.py' to create the model")
        return False
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return False

def test_data_loading():
    """Test if the dataset can be loaded correctly"""
    print("\n🔍 Testing Dataset Loading...")
    
    try:
        df = pd.read_csv("large_motor_dataset.csv")
        print(f"✅ Dataset loaded successfully!")
        print(f"   - Records: {len(df)}")
        print(f"   - Columns: {list(df.columns)}")
        print(f"   - Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        print(f"   - Failure rate: {(df['failure'].sum() / len(df)) * 100:.2f}%")
        
        return True
        
    except FileNotFoundError:
        print("❌ Dataset file 'large_motor_dataset.csv' not found!")
        return False
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return False

def test_prediction():
    """Test if the model can make predictions"""
    print("\n🔍 Testing Model Predictions...")
    
    try:
        # Load model
        with open("model.pkl", "rb") as f:
            model_data = pickle.load(f)
        
        model = model_data['model']
        scaler = model_data['scaler']
        features = model_data['features']
        
        # Test data
        test_data = {
            'temp': 45.0,
            'vibration': 2.5,
            'current': 8.0,
            'voltage': 220.0,
            'runtime': 100.0
        }
        
        # Prepare input
        input_data = [test_data[feature] for feature in features]
        input_df = pd.DataFrame([input_data], columns=features)
        
        # Make prediction
        if scaler:
            input_scaled = scaler.transform(input_df)
            prediction = model.predict(input_scaled)[0]
            probability = model.predict_proba(input_scaled)[0]
        else:
            prediction = model.predict(input_df)[0]
            probability = model.predict_proba(input_df)[0]
        
        print(f"✅ Prediction successful!")
        print(f"   - Input: {test_data}")
        print(f"   - Prediction: {'FAILURE' if prediction == 1 else 'NO FAILURE'}")
        print(f"   - Probability: {probability[1]:.1%} (failure)")
        
        return True
        
    except Exception as e:
        print(f"❌ Prediction error: {e}")
        return False

def test_iot_connection():
    """Test basic internet connectivity for IoT platforms"""
    print("\n🔍 Testing IoT Platform Connectivity...")
    
    platforms = {
        'ThingSpeak': 'https://api.thingspeak.com',
        'ThingsBoard': 'https://demo.thingsboard.io',
        'Blynk': 'https://blynk.cloud'
    }
    
    results = {}
    
    for platform, url in platforms.items():
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {platform}: Connected")
                results[platform] = True
            else:
                print(f"⚠️  {platform}: Status {response.status_code}")
                results[platform] = False
        except Exception as e:
            print(f"❌ {platform}: Connection failed - {e}")
            results[platform] = False
    
    return results

def test_dependencies():
    """Test if all required packages are installed"""
    print("\n🔍 Testing Dependencies...")
    
    required_packages = [
        'streamlit', 'pandas', 'numpy', 'plotly', 
        'seaborn', 'matplotlib', 'sklearn', 'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - Missing!")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {missing_packages}")
        print("   Run: pip install -r requirements.txt")
        return False
    else:
        print("✅ All dependencies installed!")
        return True

def test_data_simulator():
    """Test the data simulator"""
    print("\n🔍 Testing Data Simulator...")
    
    try:
        from data_simulator import MotorDataSimulator
        
        simulator = MotorDataSimulator()
        data = simulator.generate_realistic_data()
        
        print(f"✅ Data simulator working!")
        print(f"   - Generated data: {data}")
        print(f"   - Data types: {type(data)}")
        print(f"   - Keys: {list(data.keys())}")
        
        return True
        
    except Exception as e:
        print(f"❌ Data simulator error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Real-Time Motor Failure Prediction System - Test Suite")
    print("=" * 60)
    
    tests = [
        ("Dependencies", test_dependencies),
        ("Dataset Loading", test_data_loading),
        ("Model Loading", test_model_loading),
        ("Model Predictions", test_prediction),
        ("Data Simulator", test_data_simulator),
        ("IoT Connectivity", test_iot_connection)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_name == "IoT Connectivity":
                results[test_name] = test_func()
            else:
                results[test_name] = test_func()
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(tests)
    
    for test_name, result in results.items():
        if isinstance(result, dict):  # IoT connectivity test
            iot_passed = sum(result.values())
            iot_total = len(result)
            print(f"{'✅' if iot_passed > 0 else '❌'} {test_name}: {iot_passed}/{iot_total} platforms working")
            if iot_passed > 0:
                passed += 1
        else:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} {test_name}")
            if result:
                passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your system is ready to use.")
        print("\n🚀 Next steps:")
        print("   1. Run: streamlit run app_with_realtime.py")
        print("   2. Configure your IoT platform")
        print("   3. Start real-time monitoring!")
    else:
        print("⚠️  Some tests failed. Please fix the issues before proceeding.")
        print("\n🔧 Common fixes:")
        print("   - Run: pip install -r requirements.txt")
        print("   - Run: python create_model.py")
        print("   - Check your internet connection")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
