#!/usr/bin/env python3
"""
Example: Get detailed API status
Endpoint: GET /api/v1/status
"""

import requests
import json
from datetime import timedelta

# API configuration
API_URL = "http://localhost:8765"
STATUS_ENDPOINT = "/api/v1/status"

def get_status():
    """Get detailed API status including Whisper model info"""
    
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
            print(f"Whisper Model: {data.get('whisper_model', 'N/A')}")
            print(f"Device: {data.get('device', 'N/A')}")
            print(f"Max Audio Duration: {data.get('max_audio_duration', 'N/A')} seconds")
            
            # Format uptime
            uptime_seconds = data.get('uptime', 0)
            uptime = str(timedelta(seconds=int(uptime_seconds)))
            print(f"Uptime: {uptime}")
            
            # Show supported languages
            languages = data.get('supported_languages', [])
            if languages:
                print(f"\nSupported Languages ({len(languages)}):")
                # Display in columns
                for i in range(0, len(languages), 10):
                    batch = languages[i:i+10]
                    print(f"  {', '.join(batch)}")
            
            # Check readiness
            print("\n" + "=" * 50)
            if data.get('status') == 'healthy':
                print("🟢 API is ready for audio alignment tasks")
                print(f"   Can process audio up to {data.get('max_audio_duration', 600)} seconds")
            else:
                print("🟡 API status:", data.get('status'))
            
            return data
        else:
            print(f"❌ Failed to get status: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 8765")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def check_model_capabilities():
    """Check specific model capabilities"""
    
    print("\n🔍 Checking Model Capabilities...")
    print("-" * 50)
    
    try:
        response = requests.get(f"{API_URL}{STATUS_ENDPOINT}")
        if response.status_code == 200:
            data = response.json()
            
            model = data.get('whisper_model', 'unknown')
            device = data.get('device', 'unknown')
            
            print(f"Model: {model}")
            print(f"Device: {device}")
            
            # Model size info
            model_info = {
                'tiny': {'params': '39M', 'speed': 'Fastest', 'quality': 'Basic'},
                'base': {'params': '74M', 'speed': 'Fast', 'quality': 'Good'},
                'small': {'params': '244M', 'speed': 'Moderate', 'quality': 'Better'},
                'medium': {'params': '769M', 'speed': 'Slow', 'quality': 'Very Good'},
                'large': {'params': '1550M', 'speed': 'Slowest', 'quality': 'Best'}
            }
            
            if model in model_info:
                info = model_info[model]
                print(f"\nModel Details:")
                print(f"  Parameters: {info['params']}")
                print(f"  Speed: {info['speed']}")
                print(f"  Quality: {info['quality']}")
            
            # Device performance
            if device == 'cuda':
                print(f"\n✅ GPU acceleration enabled - Fast processing")
            elif device == 'mps':
                print(f"\n✅ Apple Silicon acceleration enabled")
            else:
                print(f"\n⚠️  CPU mode - Processing may be slower")
            
            return True
        else:
            print("❌ Could not retrieve model info")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("Whisper Align API - Status Example")
    print("=" * 50)
    
    # Get detailed status
    status = get_status()
    
    # Check model capabilities
    check_model_capabilities()