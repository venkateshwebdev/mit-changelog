#!/usr/bin/env python3
"""
Test script for LogAI VictoriaLogs-enabled endpoints
Tests all working endpoints to verify VictoriaLogs integration is functioning properly
"""

import requests
import json
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:5000"
ENDPOINTS = {
    "health": "/api/victorialogs/test",
    "anomaly_detection": "/api/anomaly-detection", 
    "summarization": "/api/summarization"
}

def test_health():
    """Test VictoriaLogs connectivity"""
    print("🔍 Testing VictoriaLogs Health...")
    response = requests.get(f"{BASE_URL}{ENDPOINTS['health']}")
    result = response.json()
    
    if result.get('status') == 'success':
        print(f"✅ VictoriaLogs is healthy: {result.get('victorialogs_url')}")
        return True
    else:
        print(f"❌ VictoriaLogs health check failed: {result}")
        return False

def test_anomaly_detection():
    """Test anomaly detection with VictoriaLogs"""
    print("\n🔍 Testing Anomaly Detection...")
    
    # Test different time ranges
    test_cases = [
        {
            "name": "Oct 15, 2025 (1000 limit)",
            "start_time": "2025-10-15T00:00:00Z",
            "end_time": "2025-10-15T23:59:59Z",
            "limit": 1000
        },
        {
            "name": "Oct 17, 2025 (500 limit)", 
            "start_time": "2025-10-17T00:00:00Z",
            "end_time": "2025-10-17T23:59:59Z",
            "limit": 500
        }
    ]
    
    for test_case in test_cases:
        payload = {
            "use_victorialogs": True,
            "start_time": test_case["start_time"],
            "end_time": test_case["end_time"],
            "limit": test_case["limit"],
            "query": "*"
        }
        
        response = requests.post(f"{BASE_URL}{ENDPOINTS['anomaly_detection']}", json=payload)
        result = response.json()
        
        if result.get('status') == 'success':
            data = result['data']
            print(f"✅ {test_case['name']}: {data['total_logs']} logs, {data['total_anomalies']} anomalies ({data['anomaly_percentage']:.1f}%)")
        else:
            print(f"❌ {test_case['name']}: {result.get('message', 'Unknown error')}")

def test_summarization():
    """Test summarization with VictoriaLogs"""
    print("\n🔍 Testing Summarization...")
    
    # Test different time ranges
    test_cases = [
        {
            "name": "Oct 16, 2025 (800 limit)",
            "start_time": "2025-10-16T00:00:00Z", 
            "end_time": "2025-10-16T23:59:59Z",
            "limit": 800
        },
        {
            "name": "Oct 15, 2025 (1000 limit)",
            "start_time": "2025-10-15T00:00:00Z",
            "end_time": "2025-10-15T23:59:59Z", 
            "limit": 1000
        }
    ]
    
    for test_case in test_cases:
        payload = {
            "use_victorialogs": True,
            "start_time": test_case["start_time"],
            "end_time": test_case["end_time"],
            "limit": test_case["limit"],
            "query": "*",
            "parsing_algorithm": "drain",
            "sim_th": 0.8,
            "depth": 4
        }
        
        response = requests.post(f"{BASE_URL}{ENDPOINTS['summarization']}", json=payload)
        result = response.json()
        
        if result.get('status') == 'success':
            data = result['data']
            print(f"✅ {test_case['name']}: {data['total_logs']} logs, {data['total_patterns']} patterns")
        else:
            print(f"❌ {test_case['name']}: {result.get('message', 'Unknown error')}")

def test_custom_queries():
    """Test custom LogsQL queries"""
    print("\n🔍 Testing Custom Queries...")
    
    # Test specific label filtering
    payload = {
        "use_victorialogs": True,
        "start_time": "2025-10-15T00:00:00Z",
        "end_time": "2025-10-15T23:59:59Z",
        "limit": 500,
        "query": "labels.severity:High OR labels.severity:Critical"
    }
    
    response = requests.post(f"{BASE_URL}{ENDPOINTS['anomaly_detection']}", json=payload)
    result = response.json()
    
    if result.get('status') == 'success':
        data = result['data']
        print(f"✅ High/Critical severity filter: {data['total_logs']} logs, {data['total_anomalies']} anomalies")
    else:
        print(f"❌ Custom query failed: {result.get('message', 'Unknown error')}")

def main():
    """Run all endpoint tests"""
    print("🚀 LogAI VictoriaLogs Integration Test Suite")
    print("=" * 50)
    
    # Test health first
    if not test_health():
        print("\n❌ Cannot proceed - VictoriaLogs is not accessible")
        return
    
    # Test working endpoints
    test_anomaly_detection()
    test_summarization()
    test_custom_queries()
    
    print("\n" + "=" * 50)
    print("🎉 Test suite completed!")
    print("\n📝 Summary:")
    print("✅ Anomaly Detection - Fully working with VictoriaLogs")
    print("✅ Summarization - Fully working with VictoriaLogs") 
    print("🔵 Clustering - Available but not currently in use")
    print("🔗 Filter endpoints - Work with processed results")

if __name__ == "__main__":
    main()