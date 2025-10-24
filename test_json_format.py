#!/usr/bin/env python3

import json
import tempfile
import pandas as pd

def test_json_formats():
    """Test different JSON formats with pandas"""
    
    # Sample data that looks like what we create
    sample_data = [
        {
            "_time": "2025-10-16T11:00:00Z",
            "_stream_id": "test123",
            "_stream": "{object=\"Changelog\"}",
            "message": "Test message",
            "labels": {
                "level": "Low",
                "eventType": "Update",
                "severity": "Low",
                "operation": "Update"
            }
        },
        {
            "_time": "2025-10-16T11:01:00Z",
            "_stream_id": "test456",
            "_stream": "{object=\"Changelog\"}",
            "message": "Another test message",
            "labels": {
                "level": "High",
                "eventType": "Create",
                "severity": "High",
                "operation": "Create"
            }
        }
    ]
    
    print("Testing JSON formats...")
    
    # Test 1: JSON Array format (what we used to do)
    print("\n1. Testing JSON Array format:")
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(sample_data, f, indent=2)
        json_array_file = f.name
    
    try:
        df1 = pd.read_json(json_array_file)
        print(f"   ✓ JSON Array: Success - shape {df1.shape}, columns: {list(df1.columns)}")
    except Exception as e:
        print(f"   ✗ JSON Array: Failed - {e}")
    
    try:
        df1_lines = pd.read_json(json_array_file, lines=True)
        print(f"   ✓ JSON Array with lines=True: Success - shape {df1_lines.shape}")
    except Exception as e:
        print(f"   ✗ JSON Array with lines=True: Failed - {e}")
    
    # Test 2: JSONL format (what we do now)  
    print("\n2. Testing JSONL format:")
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        for record in sample_data:
            json.dump(record, f)
            f.write('\n')
        jsonl_file = f.name
    
    try:
        df2 = pd.read_json(jsonl_file)
        print(f"   ✓ JSONL: Success - shape {df2.shape}, columns: {list(df2.columns)}")
    except Exception as e:
        print(f"   ✗ JSONL: Failed - {e}")
    
    try:
        df2_lines = pd.read_json(jsonl_file, lines=True)
        print(f"   ✓ JSONL with lines=True: Success - shape {df2_lines.shape}, columns: {list(df2_lines.columns)}")
        
        # Check what attributes are available for LogAI
        if 'labels' in df2_lines.columns and len(df2_lines) > 0:
            sample_labels = df2_lines['labels'].iloc[0]
            print(f"   Sample labels keys: {list(sample_labels.keys())}")
            
            # Test if we can access attributes LogAI expects
            test_attributes = ['level', 'eventType', 'severity', 'operation']
            print(f"   Testing attribute access for {test_attributes}:")
            for attr in test_attributes:
                if attr in sample_labels:
                    print(f"     ✓ {attr}: {sample_labels[attr]}")
                else:
                    print(f"     ✗ {attr}: Missing")
            
    except Exception as e:
        print(f"   ✗ JSONL with lines=True: Failed - {e}")

if __name__ == "__main__":
    test_json_formats()