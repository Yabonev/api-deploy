#!/usr/bin/env python3
"""
Example: Get API root information
Endpoint: GET /
"""

import requests
import json

# API configuration
API_URL = "http://localhost:8765"

def get_api_info():
    """Get basic API information from root endpoint"""
    
    try:
        # Send GET request to root endpoint
        response = requests.get(f"{API_URL}/")
        
        # Check if request was successful
        if response.status_code == 200:
            data = response.json()
            
            print("✅ API Information Retrieved Successfully")
            print("=" * 50)
            print(f"Name: {data.get('name', 'N/A')}")
            print(f"Version: {data.get('version', 'N/A')}")
            print(f"Service: {data.get('service', 'N/A')}")
            print(f"Documentation: {API_URL}{data.get('docs', '/docs')}")
            
            print("\nEndpoints:")
            print(f"  Health: {data.get('health', 'N/A')}")
            print(f"  Status: {data.get('status', 'N/A')}")
            print(f"  Align: {data.get('align_endpoint', 'N/A')}")
            
            print("\nCapabilities:")
            print(f"  Supported formats: {', '.join(data.get('supported_formats', []))}")
            print(f"  Max upload size: {data.get('max_upload_size_mb', 'N/A')} MB")
            
            return data
        else:
            print(f"❌ Failed to get API info: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 8765")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("Whisper Align API - Root Information Example")
    print("=" * 50)
    get_api_info()