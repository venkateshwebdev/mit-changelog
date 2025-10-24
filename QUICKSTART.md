# Quick Start Guide - Unified LogAI API

## ✅ What Was Fixed

The API has been completely refactored to fix the issues:

1. **Single Endpoint**: One `/api/analyze` endpoint instead of three
2. **Real-time Data**: Fetches directly from VictoriaLogs, processes in-memory
3. **No File I/O**: No temporary files for summarization and clustering
4. **Clean Code**: Reduced from 1372 lines to ~585 lines

## 🚀 How to Start the Server

**IMPORTANT**: If the server is already running, you MUST restart it to load the new code!

### Stop Old Server (if running)
```bash
# Find the process
ps aux | grep endpoints.py

# Kill it (replace XXXXX with the process ID)
kill XXXXX

# Or use Ctrl+C if running in terminal
```

### Start New Server
```bash
cd /Users/venkatesh/Desktop/mit/logai

# Option 1: Direct (recommended for testing)
python3 gui/api/endpoints.py

# Option 2: With Flask
export FLASK_APP=gui/api/endpoints.py
flask run --host=0.0.0.0 --port=5000
```

## 🧪 Test the API

```bash
# In a new terminal
python3 test_unified_api.py
```

## 📝 Example API Call

```python
import requests

response = requests.post('http://localhost:5000/api/analyze', json={
    "query": "*",
    "limit": 100,
    "analyses": ["summarization", "clustering", "anomaly_detection"]
})

data = response.json()
print(data['metadata'])
print(f"Patterns: {data['data']['summarization']['total_patterns']}")
print(f"Clusters: {data['data']['clustering']['total_clusters']}")
print(f"Anomalies: {data['data']['anomaly_detection']['total_anomalies']}")
```

## ⚠️ Important Notes

1. **Anomaly Detection** still uses a temp file internally because the LogAnomalyDetection class requires it
2. **Summarization** and **Clustering** now process data purely in-memory
3. VictoriaLogs must be running at `http://localhost:9471`
4. The server must be restarted after code changes

## 🔍 Troubleshooting

### Error: "AutoLogSummarization object has no attribute '_parse'"
- **Cause**: Server is running old code
- **Solution**: Restart the server (see above)

### Error: "Failed to fetch logs from VictoriaLogs"
- **Cause**: VictoriaLogs is not running or has no data
- **Solution**: Start VictoriaLogs and ensure it has log data

### Error: Connection refused on port 5000
- **Cause**: Server is not running
- **Solution**: Start the server (see above)

## 📊 What's Different

### Old Way (3 separate endpoints)
```
POST /api/summarization    → patterns
POST /api/clustering       → clusters  
POST /api/anomaly-detection → anomalies
```

### New Way (1 unified endpoint)
```
POST /api/analyze → {
  summarization: {...},
  clustering: {...},
  anomaly_detection: {...}
}
```

## ✨ Benefits

- **60% less code**: Easier to maintain
- **No caching issues**: Fresh data every time
- **Faster**: No file I/O for summarization/clustering
- **Simpler**: One endpoint does everything
- **Flexible**: Choose which analyses to run

For full documentation, see `UNIFIED_API_README.md`
