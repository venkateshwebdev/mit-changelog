#!/usr/bin/env python3
"""
Test VictoriaLogs connection and diagnose issues
"""

import requests
import json
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

VICTORIALOGS_BASE_URL = "http://localhost:9471"
VICTORIALOGS_QUERY_URL = f"{VICTORIALOGS_BASE_URL}/select/logsql/query"


def create_retry_session(retries=3, backoff_factor=0.5):
    """Create a requests session with retry logic"""
    session = requests.Session()
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=(500, 502, 503, 504),
        allowed_methods=["GET", "POST"]
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


def test_basic_connection():
    """Test basic connection to VictoriaLogs"""
    print("=" * 60)
    print("Test 1: Basic Connection")
    print("=" * 60)
    
    try:
        response = requests.get(f"{VICTORIALOGS_BASE_URL}/metrics", timeout=5)
        print(f"✓ Connected to VictoriaLogs at {VICTORIALOGS_BASE_URL}")
        print(f"  Status: {response.status_code}")
        return True
    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot connect to VictoriaLogs at {VICTORIALOGS_BASE_URL}")
        print("  → Make sure VictoriaLogs is running")
        print("  → Check if the port 9471 is correct")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_query_endpoint():
    """Test query endpoint"""
    print("\n" + "=" * 60)
    print("Test 2: Query Endpoint")
    print("=" * 60)
    
    try:
        session = create_retry_session(retries=2, backoff_factor=0.5)
        
        # Simple test query
        test_query = "* | limit 1"
        response = session.get(
            VICTORIALOGS_QUERY_URL,
            params={'query': test_query},
            timeout=10
        )
        response.raise_for_status()
        
        print(f"✓ Query endpoint is working")
        print(f"  Status: {response.status_code}")
        print(f"  Response length: {len(response.text)} bytes")
        
        # Parse response
        logs = []
        for line in response.text.strip().split('\n'):
            if line.strip():
                try:
                    logs.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        
        print(f"  Logs found: {len(logs)}")
        if logs:
            print(f"  Sample log fields: {list(logs[0].keys())}")
        
        return True
        
    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP Error: {e.response.status_code}")
        print(f"  Response: {e.response.text[:200]}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_complex_query():
    """Test a more complex query"""
    print("\n" + "=" * 60)
    print("Test 3: Complex Query (with filter)")
    print("=" * 60)
    
    try:
        session = create_retry_session(retries=2, backoff_factor=0.5)
        
        # Test query with filter
        test_query = 'object:"Changelog" | limit 10'
        print(f"  Query: {test_query}")
        
        response = session.get(
            VICTORIALOGS_QUERY_URL,
            params={'query': test_query},
            timeout=30
        )
        response.raise_for_status()
        
        print(f"✓ Complex query successful")
        print(f"  Status: {response.status_code}")
        print(f"  Response length: {len(response.text)} bytes")
        
        # Parse response
        logs = []
        for line in response.text.strip().split('\n'):
            if line.strip():
                try:
                    logs.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        
        print(f"  Logs found: {len(logs)}")
        return True
        
    except requests.exceptions.ConnectionError as e:
        print(f"✗ Connection Error: {e}")
        print("  → Server closed the connection")
        print("  → This might indicate VictoriaLogs is overloaded")
        print("  → Try reducing the limit or time range")
        return False
    except requests.exceptions.Timeout as e:
        print(f"✗ Timeout Error: {e}")
        print("  → Query took too long")
        print("  → Try a simpler query or increase timeout")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_with_time_range():
    """Test query with time range"""
    print("\n" + "=" * 60)
    print("Test 4: Query with Time Range")
    print("=" * 60)
    
    try:
        from datetime import datetime, timedelta
        
        session = create_retry_session(retries=2, backoff_factor=0.5)
        
        # Last hour
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=1)
        
        test_query = "* | limit 100"
        params = {
            'query': test_query,
            'start': start_time.isoformat() + 'Z',
            'end': end_time.isoformat() + 'Z'
        }
        
        print(f"  Query: {test_query}")
        print(f"  Time range: Last 1 hour")
        
        response = session.get(
            VICTORIALOGS_QUERY_URL,
            params=params,
            timeout=60
        )
        response.raise_for_status()
        
        print(f"✓ Time range query successful")
        print(f"  Status: {response.status_code}")
        print(f"  Response length: {len(response.text)} bytes")
        
        # Parse response
        logs = []
        for line in response.text.strip().split('\n'):
            if line.strip():
                try:
                    logs.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        
        print(f"  Logs found: {len(logs)}")
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("VictoriaLogs Connection Diagnostic Tool")
    print("=" * 60)
    print()
    
    results = []
    
    # Run tests
    results.append(("Basic Connection", test_basic_connection()))
    
    if results[0][1]:  # Only continue if basic connection works
        results.append(("Query Endpoint", test_query_endpoint()))
        results.append(("Complex Query", test_complex_query()))
        results.append(("Time Range Query", test_with_time_range()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    print(f"\n  Total: {passed}/{total} tests passed")
    
    if passed < total:
        print("\n" + "=" * 60)
        print("Troubleshooting Tips")
        print("=" * 60)
        print("  1. Make sure VictoriaLogs is running:")
        print("     ps aux | grep victoria")
        print("  2. Check VictoriaLogs logs for errors")
        print("  3. Verify port 9471 is accessible:")
        print("     curl http://localhost:9471/metrics")
        print("  4. Try reducing query complexity or limit")
        print("  5. Check system resources (CPU, memory)")
        print("  6. Restart VictoriaLogs if needed")
    
    print()


if __name__ == "__main__":
    main()
