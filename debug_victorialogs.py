#!/usr/bin/env python3

import json
import requests
import pandas as pd
from datetime import datetime

# Test VictoriaLogs connection and data transformation
def test_victorialogs_integration():
    # Fetch data from VictoriaLogs
    url = "http://localhost:51282/select/logsql/query"
    
    params = {
        'query': '*',
        'start': '2025-10-16T10:00:00Z',
        'end': '2025-10-16T11:00:00Z',
        'limit': 10
    }
    
    print("Fetching data from VictoriaLogs...")
    response = requests.get(url, params=params)
    print(f"Response status: {response.status_code}")
    
    if response.status_code == 200:
        # VictoriaLogs returns JSONL format (one JSON object per line)
        logs = []
        for line in response.text.strip().split('\n'):
            if line.strip():
                logs.append(json.loads(line))
        print(f"Fetched {len(logs)} logs")
        
        if logs:
            print("Sample log:")
            print(json.dumps(logs[0], indent=2))
            
            # Test transformation
            print("\nTesting transformation...")
            logai_records = []
            
            for log in logs[:3]:  # Test with first 3
                record = {
                    "_time": log.get("_time", ""),
                    "_stream_id": log.get("_stream_id", ""),
                    "_stream": log.get("_stream", "{object=\"Changelog\"}"),
                    "message": log.get('_msg', log.get('msg.resourceType', 'Log entry')),
                    "labels": {}
                }
                
                # Add labels
                for key, value in log.items():
                    if key not in ['_time', '_stream_id', '_stream', '_msg']:
                        if key.startswith('msg.'):
                            clean_key = key.replace('msg.', '')
                            record["labels"][clean_key] = str(value) if value is not None else ""
                        elif key.startswith('labels.'):
                            record["labels"][key] = str(value) if value is not None else ""
                        else:
                            record["labels"][key] = str(value) if value is not None else ""
                
                # Add required fields
                record["labels"]["level"] = "Low"
                record["labels"]["eventType"] = record["message"]
                record["labels"]["severity"] = "Low"
                record["labels"]["operation"] = "Update"
                
                logai_records.append(record)
            
            print("Transformed records:")
            for i, record in enumerate(logai_records):
                print(f"Record {i+1}:")
                print(json.dumps(record, indent=2))
            
            # Test JSON writing and reading
            print("\nTesting JSON write/read...")
            with open('/tmp/test_logs.json', 'w') as f:
                for record in logai_records:
                    json.dump(record, f)
                    f.write('\n')
            
            # Test pandas reading
            try:
                df = pd.read_json('/tmp/test_logs.json', lines=True)
                print(f"Successfully read DataFrame with shape: {df.shape}")
                print(f"Columns: {list(df.columns)}")
                if 'labels' in df.columns:
                    sample_labels = df['labels'].iloc[0] if len(df) > 0 else {}
                    print(f"Sample labels keys: {list(sample_labels.keys()) if isinstance(sample_labels, dict) else 'Not a dict'}")
            except Exception as e:
                print(f"Error reading with pandas: {e}")
    else:
        print(f"Error: {response.text}")

if __name__ == "__main__":
    test_victorialogs_integration()