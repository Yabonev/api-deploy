#!/usr/bin/env python3
"""
Example: Health check endpoint
Endpoint: GET /api/v1/health
"""

import requests
import json

# API configuration
API_URL = "http://localhost:9876"
HEALTH_ENDPOINT = "/api/v1/health"

def check_health():
    """Check API health status"""
    
    try:
        # Send GET request to health endpoint
        response = requests.get(f"{API_URL}{HEALTH_ENDPOINT}")
        
        # Check if request was successful
        if response.status_code == 200:
            data = response.json()
            
            print("✅ Health Check Successful")
            print("=" * 50)
            print(f"Status: {data.get('status', 'unknown')}")
            print(f"Service: {data.get('service', 'N/A')}")
            print(f"Version: {data.get('version', 'N/A')}")
            
            # Determine health status
            if data.get('status') == 'healthy':
                print("\n🟢 API is healthy and ready to accept requests")
            else:
                print(f"\n🟡 API status: {data.get('status')}")
            
            return data
        else:
            print(f"❌ Health check failed: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 9876")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def monitor_health(interval_seconds=5, max_checks=10):
    """Monitor health status over time"""
    import time
    
    print(f"\n📊 Monitoring health (checking every {interval_seconds}s for {max_checks} times)")
    print("-" * 50)
    
    healthy_count = 0
    for i in range(max_checks):
        response = requests.get(f"{API_URL}{HEALTH_ENDPOINT}")
        if response.status_code == 200:
            data = response.json()
            status = data.get('status', 'unknown')
            if status == 'healthy':
                healthy_count += 1
                print(f"Check {i+1}: 🟢 Healthy")
            else:
                print(f"Check {i+1}: 🟡 {status}")
        else:
            print(f"Check {i+1}: 🔴 Failed (HTTP {response.status_code})")
        
        if i < max_checks - 1:
            time.sleep(interval_seconds)
    
    print("-" * 50)
    print(f"Summary: {healthy_count}/{max_checks} checks were healthy")

if __name__ == "__main__":
    print("Text-to-SFX API - Health Check Example")
    print("=" * 50)
    
    # Simple health check
    check_health()
    
    # Uncomment to monitor health over time
    # monitor_health(interval_seconds=3, max_checks=5)