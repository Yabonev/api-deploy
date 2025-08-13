#!/usr/bin/env python3
"""
TUTORIAL: Getting Started with Text-to-SFX API
==============================================
This tutorial demonstrates the most basic API interaction: retrieving API information.

LEARNING OBJECTIVES:
- Understand API base URL structure
- Make a simple GET request
- Parse JSON responses
- Handle connection errors gracefully

ENDPOINT: GET /
- Purpose: Returns basic API information and available endpoints
- Authentication: None required
- Response: JSON object with API metadata
"""

import requests  # HTTP library for making API calls
import json      # For parsing JSON responses (though requests does this automatically)

# API CONFIGURATION
# The base URL where your Text-to-SFX API is running
# Default port is 9876 (can be configured via environment variables)
API_URL = "http://localhost:9876"

def get_api_info():
    """
    Get basic API information from root endpoint.
    
    This function demonstrates:
    1. How to construct the full URL from base URL
    2. Making a GET request without parameters
    3. Checking HTTP status codes
    4. Extracting data from JSON responses
    5. Handling various error scenarios
    """
    
    try:
        # STEP 1: Construct the full URL
        # We append "/" to the base URL to hit the root endpoint
        # In production, you might use urllib.parse.urljoin() for safer URL construction
        full_url = f"{API_URL}/"
        
        # STEP 2: Make the HTTP GET request
        # requests.get() sends an HTTP GET request to the specified URL
        # This is a synchronous/blocking call that waits for the response
        response = requests.get(full_url)
        
        # STEP 3: Check if the request was successful
        # HTTP status code 200 means "OK" - the request succeeded
        # Other common codes: 404 (not found), 500 (server error), 503 (service unavailable)
        if response.status_code == 200:
            # STEP 4: Parse JSON response
            # response.json() automatically parses the JSON string into a Python dictionary
            # This is equivalent to: json.loads(response.text)
            data = response.json()
            
            # STEP 5: Extract and display relevant information
            # We use .get() method with default values to handle missing keys gracefully
            print("✅ API Information Retrieved Successfully")
            print("=" * 50)
            
            # Extract key API metadata
            # These fields help you understand what API you're connected to
            print(f"Name: {data.get('name', 'N/A')}")          # API name/title
            print(f"Version: {data.get('version', 'N/A')}")    # API version for compatibility
            print(f"Service: {data.get('service', 'N/A')}")    # Service identifier
            
            # Extract endpoint URLs
            # These tell you where to find documentation and other resources
            print(f"Documentation: {API_URL}{data.get('docs', '/docs')}")  # Swagger/OpenAPI docs
            print(f"Web UI: {API_URL}{data.get('ui', '/ui')}")            # Web interface if available
            
            # Extract health check endpoints
            # These are useful for monitoring and automation
            print(f"Health endpoint: {data.get('health', 'N/A')}")  # For basic health checks
            print(f"Status endpoint: {data.get('status', 'N/A')}")  # For detailed status info
            
            # Return the full data dictionary for further processing
            return data
        else:
            print(f"❌ Failed to get API info: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        # This exception occurs when the API server is not running or not reachable
        # Common causes: server is down, wrong port, firewall blocking connection
        print("❌ Could not connect to API. Make sure it's running on port 9876")
        print("   Troubleshooting tips:")
        print("   1. Check if the API is running: ps aux | grep 'api.main'")
        print("   2. Verify the port: lsof -i:9876")
        print("   3. Try: curl http://localhost:9876/")
        return None
        
    except requests.exceptions.Timeout:
        # This occurs if the server doesn't respond within the timeout period
        print("❌ Request timed out. The server might be overloaded.")
        return None
        
    except Exception as e:
        # Catch-all for any other unexpected errors
        # In production, you might want to log these for debugging
        print(f"❌ Unexpected error: {e}")
        print(f"   Error type: {type(e).__name__}")
        return None

if __name__ == "__main__":
    """
    Main execution block - runs when script is executed directly.
    
    USAGE:
        python 01_root_info.py
    
    EXPECTED OUTPUT:
        - Success: Shows API name, version, and available endpoints
        - Failure: Shows error message with troubleshooting tips
    
    NEXT STEPS:
        After confirming the API is reachable, try:
        - 02_health_check.py to verify API health
        - 03_status.py for detailed status information
    """
    print("Text-to-SFX API - Root Information Tutorial")
    print("=" * 50)
    
    # Call our function and store the result
    api_info = get_api_info()
    
    # You can use the returned data for further processing
    if api_info:
        print("\n💡 TIP: The API returned a dictionary with these keys:")
        print(f"   {list(api_info.keys())}")
        print("\n   You can access these in your code like:")
        print("   api_info['name'], api_info['version'], etc.")