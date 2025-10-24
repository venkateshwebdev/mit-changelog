# Unified LogAI API

## Overview

This is a simplified, unified API for LogAI log analysis. Instead of multiple endpoints with complex caching and file I/O, there's now a **single endpoint** that:

- Fetches logs from VictoriaLogs in real-time
- Processes data entirely in-memory (no temp files)
- Returns all analysis results in one response
- No caching or state management

## Key Improvements

1. **Single Unified Endpoint**: `/api/analyze` replaces `/api/summarization`, `/api/clustering`, and `/api/anomaly-detection`
2. **Real-time Processing**: Data flows directly from VictoriaLogs → DataFrame → Analysis → Response
3. **No File I/O**: All processing happens in memory
4. **No Caching**: Fresh data on every request
5. **Cleaner Code**: Reduced from 1372 lines to ~600 lines

## API Endpoints

### 1. Health Check
```
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-10-23T...",
  "service": "LogAI Unified API"
}
```

### 2. Test VictoriaLogs Connection
```
GET /api/victorialogs/test
```

**Response:**
```json
{
  "status": "success",
  "message": "VictoriaLogs is accessible",
  "victorialogs_url": "http://localhost:9471"
}
```

### 3. Unified Log Analysis
```
POST /api/analyze
```

**Request Body:**
```json
{
  "query": "*",
  "limit": 1000,
  "analyses": ["summarization", "clustering", "anomaly_detection"],
  "parsing_algorithm": "drain",
  "sim_th": 0.8,
  "depth": 4,
  "clustering_algorithm": "kmeans",
  "vectorization_algorithm": "tfidf",
  "anomaly_algorithm": "lof",
  "time_interval": "1min",
  "group_by_attributes": ["level", "labels.eventType", "labels.severity", "labels.operation"]
}
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | string | `"*"` | LogsQL query for VictoriaLogs |
| `limit` | integer | `1000` | Maximum logs to fetch |
| `analyses` | array | All | Which analyses to run: `["summarization", "clustering", "anomaly_detection"]` |
| `parsing_algorithm` | string | `"drain"` | Parsing algorithm |
| `sim_th` | float | `0.8` | Similarity threshold for Drain |
| `depth` | integer | `4` | Depth parameter for Drain |
| `clustering_algorithm` | string | `"kmeans"` | Clustering algorithm |
| `vectorization_algorithm` | string | `"tfidf"` | Vectorization algorithm |
| `anomaly_algorithm` | string | `"lof"` | Anomaly detection algorithm |
| `time_interval` | string | `"1min"` | Time grouping interval |
| `group_by_attributes` | array | See default | Attributes for grouping |

**Response:**
```json
{
  "status": "success",
  "data": {
    "summarization": {
      "total_logs": 1000,
      "total_patterns": 35,
      "patterns": [
        {
          "order": 0,
          "pattern": "Update",
          "count": 850,
          "percentage": 85.0,
          "samples": [...]
        }
      ],
      "timeline": {
        "timestamps": [...],
        "counts": [...]
      }
    },
    "clustering": {
      "total_logs": 1000,
      "total_clusters": 5,
      "clusters": [
        {
          "cluster_id": 0,
          "size": 800,
          "percentage": 80.0,
          "top_patterns": ["Update", "Create", "Delete"]
        }
      ],
      "cluster_distribution": {
        "labels": ["Cluster 0", "Cluster 1", ...],
        "sizes": [800, 150, ...]
      }
    },
    "anomaly_detection": {
      "total_logs": 1000,
      "total_groups": 320,
      "total_anomaly_groups": 250,
      "total_anomalies": 750,
      "anomaly_percentage": 75.0,
      "attributes": {
        "level": ["Low", "High"],
        "labels.eventType": ["Update", "Delete"]
      },
      "anomalies": [...],
      "timeline": {
        "timestamps": [...],
        "normal_counts": [...],
        "anomaly_counts": [...]
      }
    }
  },
  "metadata": {
    "total_logs_fetched": 1000,
    "total_logs_processed": 1000,
    "timestamp": "2025-10-23T...",
    "query": "*"
  }
}
```

## Usage Examples

### Python

```python
import requests

# Run all analyses
response = requests.post('http://localhost:5000/api/analyze', json={
    "query": "*",
    "limit": 1000,
    "analyses": ["summarization", "clustering", "anomaly_detection"]
})

data = response.json()
print(f"Total logs: {data['metadata']['total_logs_fetched']}")
print(f"Patterns found: {data['data']['summarization']['total_patterns']}")
```

### cURL

```bash
# Run only summarization
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "query": "*",
    "limit": 500,
    "analyses": ["summarization"]
  }'
```

### JavaScript/Fetch

```javascript
const response = await fetch('http://localhost:5000/api/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    query: '*',
    limit: 1000,
    analyses: ['summarization', 'clustering', 'anomaly_detection']
  })
});

const data = await response.json();
console.log('Results:', data);
```

## Testing

Run the test script:

```bash
# Make sure the API server is running first
python gui/api/endpoints.py

# In another terminal, run tests
python test_unified_api.py
```

## Running the Server

```bash
# Option 1: Direct
python gui/api/endpoints.py

# Option 2: With Flask
export FLASK_APP=gui/api/endpoints.py
flask run --host=0.0.0.0 --port=5000

# Option 3: With gunicorn (production)
gunicorn -w 4 -b 0.0.0.0:5000 gui.api.endpoints:app
```

## Configuration

Update these constants in `endpoints.py` if needed:

```python
VICTORIALOGS_BASE_URL = "http://localhost:9471"
VICTORIALOGS_QUERY_URL = f"{VICTORIALOGS_BASE_URL}/select/logsql/query"
```

## Architecture

```
┌─────────────────┐
│  Client/Frontend│
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│  POST /api/analyze  │
└────────┬────────────┘
         │
         ▼
┌──────────────────────┐
│  Fetch from          │
│  VictoriaLogs        │
│  (Real-time)         │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│  Convert to          │
│  DataFrame           │
│  (In-memory)         │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│  Run Selected        │
│  Analyses:           │
│  - Summarization     │
│  - Clustering        │
│  - Anomaly Detection │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│  Return All Results  │
│  (Single Response)   │
└──────────────────────┘
```

## Migration from Old API

### Before (3 separate endpoints)
```python
# Step 1: Summarization
response1 = requests.post('/api/summarization', json={...})
patterns = response1.json()

# Step 2: Clustering  
response2 = requests.post('/api/clustering', json={...})
clusters = response2.json()

# Step 3: Anomaly Detection
response3 = requests.post('/api/anomaly-detection', json={...})
anomalies = response3.json()
```

### After (1 unified endpoint)
```python
# All in one call!
response = requests.post('/api/analyze', json={
    "analyses": ["summarization", "clustering", "anomaly_detection"]
})

data = response.json()
patterns = data['data']['summarization']
clusters = data['data']['clustering']
anomalies = data['data']['anomaly_detection']
```

## Benefits

1. **Simpler**: One endpoint instead of three
2. **Faster**: No file I/O overhead
3. **Cleaner**: No caching bugs or stale data
4. **Flexible**: Choose which analyses to run
5. **Real-time**: Always fresh data from VictoriaLogs
6. **Maintainable**: 50% less code

## Notes

- All processing is done in-memory using pandas DataFrames
- No temporary files are created
- No caching or state between requests
- Each request is independent and stateless
- VictoriaLogs must be running at `http://localhost:9471`
