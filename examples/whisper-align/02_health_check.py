#!/usr/bin/env python3
"""
Example: Health check endpoint
Endpoint: GET /api/v1/health
"""

import requests
import json

# API configuration
API_URL = "http://localhost:8765"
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
            print(f"Model: {data.get('model', 'N/A')}")
            print(f"Device: {data.get('device', 'N/A')}")
            
            # Determine health status
            if data.get('status') == 'healthy':
                print("\n🟢 API is healthy and ready for alignment tasks")
            else:
                print(f"\n🟡 API status: {data.get('status')}")
            
            return data
        else:
            print(f"❌ Health check failed: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 8765")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("Whisper Align API - Health Check Example")
    print("=" * 50)
    check_health()