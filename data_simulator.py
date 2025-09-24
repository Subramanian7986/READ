import requests
import time
import json
import random
from datetime import datetime
import threading

class MotorDataSimulator:
    """
    Simulates real-time motor sensor data for testing
    Can send data to ThingSpeak, ThingsBoard, or Blynk
    """
    
    def __init__(self):
        self.running = False
        self.base_temp = 45.0
        self.base_vibration = 2.5
        self.base_current = 8.0
        self.base_voltage = 220.0
        self.runtime = 1000.0
        
    def generate_realistic_data(self):
        """Generate realistic motor sensor data with gradual changes"""
        
        # Simulate gradual temperature changes
        temp_change = random.uniform(-2, 2)
        self.base_temp = max(30, min(80, self.base_temp + temp_change))
        temp = self.base_temp + random.uniform(-1, 1)
        
        # Simulate vibration changes
        vib_change = random.uniform(-0.5, 0.5)
        self.base_vibration = max(0.1, min(8, self.base_vibration + vib_change))
        vibration = self.base_vibration + random.uniform(-0.2, 0.2)
        
        # Simulate current changes
        current_change = random.uniform(-0.5, 0.5)
        self.base_current = max(5, min(15, self.base_current + current_change))
        current = self.base_current + random.uniform(-0.3, 0.3)
        
        # Simulate voltage fluctuations
        voltage = self.base_voltage + random.uniform(-5, 5)
        
        # Increment runtime
        self.runtime += 1
        
        # Simulate occasional failures (5% chance)
        failure_conditions = [
            temp > 75 and vibration > 6,  # High temp + high vibration
            current > 14 and voltage < 200,  # High current + low voltage
            vibration > 7,  # Very high vibration
            temp > 78  # Very high temperature
        ]
        
        failure = any(failure_conditions)
        
        return {
            'temp': round(temp, 1),
            'vibration': round(vibration, 2),
            'current': round(current, 1),
            'voltage': round(voltage, 1),
            'runtime': round(self.runtime, 0),
            'failure': 1 if failure else 0
        }
    
    def send_to_thingspeak(self, channel_id, api_key, data):
        """Send data to ThingSpeak"""
        try:
            url = f"https://api.thingspeak.com/update.json"
            payload = {
                'api_key': api_key,
                'field1': data['temp'],
                'field2': data['vibration'],
                'field3': data['current'],
                'field4': data['voltage'],
                'field5': data['runtime']
            }
            
            response = requests.post(url, data=payload, timeout=10)
            if response.status_code == 200:
                print(f"✅ Data sent to ThingSpeak: {data}")
            else:
                print(f"❌ ThingSpeak error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ ThingSpeak error: {e}")
    
    def send_to_thingsboard(self, host, device_token, data):
        """Send data to ThingsBoard"""
        try:
            url = f"https://{host}/api/v1/{device_token}/telemetry"
            payload = {
                'temperature': data['temp'],
                'vibration': data['vibration'],
                'current': data['current'],
                'voltage': data['voltage'],
                'runtime': data['runtime']
            }
            
            headers = {'Content-Type': 'application/json'}
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ Data sent to ThingsBoard: {data}")
            else:
                print(f"❌ ThingsBoard error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ ThingsBoard error: {e}")
    
    def send_to_blynk(self, auth_token, server, data):
        """Send data to Blynk"""
        try:
            # Send each value to different virtual pins
            pins = {
                'V1': data['temp'],
                'V2': data['vibration'],
                'V3': data['current'],
                'V4': data['voltage'],
                'V5': data['runtime']
            }
            
            for pin, value in pins.items():
                url = f"https://{server}/external/api/update"
                params = {
                    'token': auth_token,
                    'pin': pin,
                    'value': value
                }
                
                response = requests.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    print(f"✅ Sent {pin}={value} to Blynk")
                else:
                    print(f"❌ Blynk error for {pin}: {response.status_code}")
                    
        except Exception as e:
            print(f"❌ Blynk error: {e}")
    
    def start_simulation(self, platform, config, interval=15):
        """Start continuous data simulation"""
        self.running = True
        print(f"🚀 Starting motor data simulation...")
        print(f"📡 Platform: {platform}")
        print(f"⏱️  Interval: {interval} seconds")
        print("Press Ctrl+C to stop")
        
        try:
            while self.running:
                # Generate data
                data = self.generate_realistic_data()
                
                # Send to platform
                if platform == "thingspeak":
                    self.send_to_thingspeak(config['channel_id'], config['api_key'], data)
                elif platform == "thingsboard":
                    self.send_to_thingsboard(config['host'], config['device_token'], data)
                elif platform == "blynk":
                    self.send_to_blynk(config['auth_token'], config['server'], data)
                
                # Wait for next update
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n🛑 Simulation stopped by user")
            self.running = False
        except Exception as e:
            print(f"❌ Simulation error: {e}")
            self.running = False

def main():
    """Main function to run the simulator"""
    print("🔌 Motor Data Simulator")
    print("=" * 50)
    
    # Configuration
    platform = input("Select platform (thingspeak/thingsboard/blynk): ").lower()
    
    if platform == "thingspeak":
        channel_id = input("Enter ThingSpeak Channel ID: ")
        api_key = input("Enter ThingSpeak API Key: ")
        config = {'channel_id': channel_id, 'api_key': api_key}
        
    elif platform == "thingsboard":
        host = input("Enter ThingsBoard host (e.g., demo.thingsboard.io): ")
        device_token = input("Enter device token: ")
        config = {'host': host, 'device_token': device_token}
        
    elif platform == "blynk":
        auth_token = input("Enter Blynk auth token: ")
        server = input("Enter Blynk server (default: blynk.cloud): ") or "blynk.cloud"
        config = {'auth_token': auth_token, 'server': server}
        
    else:
        print("❌ Invalid platform selected")
        return
    
    # Get update interval
    try:
        interval = int(input("Enter update interval in seconds (default: 15): ") or "15")
    except ValueError:
        interval = 15
    
    # Start simulation
    simulator = MotorDataSimulator()
    simulator.start_simulation(platform, config, interval)

if __name__ == "__main__":
    main()
