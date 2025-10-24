#!/usr/bin/env python3
"""
Test script to verify the API time interval conversion is working
"""
import requests
import json

API_URL = "http://localhost:5000/api/analyze"

# Test request with 5m time interval
test_request = {
    "query": "*object:\"Changelog\"",
    "limit": 100,  # Use smaller limit for testing
    "analyses": ["anomaly_detection"],  # Only test anomaly detection
    "start_time": "2025-10-23T06:06:15.112Z",
    "end_time": "2025-10-23T10:06:15.112Z",
    "vectorization_algorithm": "word2vec",
    "anomaly_algorithm": "lof",
    "time_interval": "5m"  # This should be converted to 5min
}

print("Testing API with time_interval='5m'...")
print("=" * 60)
print(f"Request: {json.dumps(test_request, indent=2)}")
print("=" * 60)

try:
    response = requests.post(API_URL, json=test_request, timeout=180)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response:")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code == 200:
        print("\n✓ SUCCESS: API request completed successfully!")
    else:
        print(f"\n✗ FAILED: API returned status {response.status_code}")
        if 'MonthEnds' in response.text:
            print("⚠️  The MonthEnds error is still occurring - the fix may not be applied")
        
except requests.exceptions.ConnectionError:
    print("\n✗ ERROR: Could not connect to API server")
    print("Make sure the server is running: python gui/api/endpoints.py")
except requests.exceptions.Timeout:
    print("\n✗ ERROR: Request timed out (>180s)")
except Exception as e:
    print(f"\n✗ ERROR: {e}")

print("=" * 60)
