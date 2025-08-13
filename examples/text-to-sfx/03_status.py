#!/usr/bin/env python3
"""
Example: Get detailed API status
Endpoint: GET /api/v1/status
"""

import requests
import json
from datetime import timedelta

# API configuration
API_URL = "http://localhost:9876"
STATUS_ENDPOINT = "/api/v1/status"

def get_status():
    """Get detailed API status including Modal connection"""
    
    try:
        # Send GET request to status endpoint
        response = requests.get(f"{API_URL}{STATUS_ENDPOINT}")
        
        # Check if request was successful
        if response.status_code == 200:
            data = response.json()
            
            print("✅ Status Retrieved Successfully")
            print("=" * 50)
            print(f"Status: {data.get('status', 'unknown')}")
            print(f"API Version: {data.get('api_version', 'N/A')}")
            print(f"Modal Connected: {'✅ Yes' if data.get('modal_connected') else '❌ No'}")
            print(f"Modal Endpoint: {data.get('modal_endpoint', 'N/A')}")
            
            # Format uptime
            uptime_seconds = data.get('uptime', 0)
            uptime = str(timedelta(seconds=int(uptime_seconds)))
            print(f"Uptime: {uptime}")
            
            # Check if ready for generation
            print("\n" + "=" * 50)
            if data.get('modal_connected'):
                print("🟢 API is ready to generate sound effects")
            else:
                print("🟡 API is running but Modal backend is not connected")
                print("   Sound generation may not work properly")
            
            return data
        else:
            print(f"❌ Failed to get status: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 9876")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def check_readiness():
    """Check if API is fully ready for sound generation"""
    
    print("\n🔍 Checking API Readiness...")
    print("-" * 50)
    
    try:
        # Check health
        health_response = requests.get(f"{API_URL}/api/v1/health")
        health_ok = health_response.status_code == 200 and \
                   health_response.json().get('status') == 'healthy'
        
        # Check status
        status_response = requests.get(f"{API_URL}{STATUS_ENDPOINT}")
        status_data = status_response.json() if status_response.status_code == 200 else {}
        modal_connected = status_data.get('modal_connected', False)
        
        print(f"✓ Health Check: {'Pass' if health_ok else 'Fail'}")
        print(f"✓ Modal Backend: {'Connected' if modal_connected else 'Disconnected'}")
        
        if health_ok and modal_connected:
            print("\n✅ API is fully ready for sound generation!")
            return True
        elif health_ok:
            print("\n⚠️  API is healthy but Modal backend is not connected")
            print("    Sound generation may fail")
            return False
        else:
            print("\n❌ API is not ready")
            return False
            
    except Exception as e:
        print(f"❌ Error checking readiness: {e}")
        return False

if __name__ == "__main__":
    print("Text-to-SFX API - Status Example")
    print("=" * 50)
    
    # Get detailed status
    status = get_status()
    
    # Check readiness
    check_readiness()