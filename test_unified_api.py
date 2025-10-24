#!/usr/bin/env python3
"""
Test script for the unified LogAI API endpoint
"""

import requests
import json

API_URL = "http://localhost:5000"

def test_health():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{API_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")

def test_victorialogs_connection():
    """Test VictoriaLogs connectivity"""
    print("Testing VictoriaLogs connection...")
    response = requests.get(f"{API_URL}/api/victorialogs/test")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")

def test_analyze_all():
    """Test the unified /api/analyze endpoint with all analyses"""
    print("Testing unified analyze endpoint (all analyses)...")
    
    payload = {
        "query": "*",
        "limit": 100,
        "analyses": ["summarization", "clustering", "anomaly_detection"],
        "parsing_algorithm": "drain",
        "clustering_algorithm": "kmeans",
        "vectorization_algorithm": "tfidf",
        "anomaly_algorithm": "lof",
        "time_interval": "1min"
    }
    
    response = requests.post(f"{API_URL}/api/analyze", json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\nMetadata:")
        print(f"  Total logs fetched: {data['metadata']['total_logs_fetched']}")
        print(f"  Total logs processed: {data['metadata']['total_logs_processed']}")
        print(f"  Timestamp: {data['metadata']['timestamp']}")
        
        if 'summarization' in data['data']:
            print(f"\nSummarization Results:")
            sum_data = data['data']['summarization']
            print(f"  Total logs: {sum_data['total_logs']}")
            print(f"  Total patterns: {sum_data['total_patterns']}")
            print(f"  Top 3 patterns:")
            for pattern in sum_data['patterns'][:3]:
                print(f"    - {pattern['pattern']}: {pattern['count']} ({pattern['percentage']}%)")
        
        if 'clustering' in data['data']:
            print(f"\nClustering Results:")
            clust_data = data['data']['clustering']
            print(f"  Total logs: {clust_data['total_logs']}")
            print(f"  Total clusters: {clust_data['total_clusters']}")
            print(f"  Cluster sizes: {clust_data['cluster_distribution']['sizes'][:5]}")
        
        if 'anomaly_detection' in data['data']:
            print(f"\nAnomaly Detection Results:")
            anom_data = data['data']['anomaly_detection']
            print(f"  Total logs: {anom_data['total_logs']}")
            print(f"  Total anomalies: {anom_data['total_anomalies']}")
            print(f"  Anomaly percentage: {anom_data['anomaly_percentage']}%")
            print(f"  Total groups: {anom_data['total_groups']}")
            print(f"  Total anomaly groups: {anom_data['total_anomaly_groups']}")
    else:
        print(f"Error: {response.text}")

def test_analyze_summarization_only():
    """Test the unified endpoint with only summarization"""
    print("\n\nTesting unified analyze endpoint (summarization only)...")
    
    payload = {
        "query": "*",
        "limit": 50,
        "analyses": ["summarization"]
    }
    
    response = requests.post(f"{API_URL}/api/analyze", json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total logs processed: {data['metadata']['total_logs_processed']}")
        print(f"Total patterns found: {data['data']['summarization']['total_patterns']}")
    else:
        print(f"Error: {response.text}")

if __name__ == "__main__":
    print("=" * 60)
    print("LogAI Unified API Test Suite")
    print("=" * 60 + "\n")
    
    try:
        test_health()
        test_victorialogs_connection()
        test_analyze_all()
        test_analyze_summarization_only()
        
        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)
    except Exception as e:
        print(f"\nError running tests: {e}")
        import traceback
        traceback.print_exc()
