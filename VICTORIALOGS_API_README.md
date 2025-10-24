# LogAI VictoriaLogs Integration API

A comprehensive REST API that integrates Salesforce's LogAI framework with VictoriaLogs for real-time log analysis, anomaly detection, clustering, parsing, and summarization.

## 🚀 Overview

This API acts as a bridge between your applications and VictoriaLogs, providing advanced log analysis capabilities through LogAI's machine learning algorithms. You can send custom LogsQL queries, and the API will fetch data from VictoriaLogs, process it through LogAI, and return structured analysis results.

## 🏗️ Architecture

```
Your Frontend/Application → LogAI API → VictoriaLogs → LogAI Analysis → Results
```

The API is designed to:
1. **Accept custom LogsQL queries** from your application
2. **Execute queries against VictoriaLogs** at `http://localhost:51282`
3. **Process results through LogAI** algorithms
4. **Return structured analysis** (anomalies, clusters, patterns, summaries)

## 📋 Prerequisites

- VictoriaLogs running on `http://localhost:51282`
- LogAI API server running on `http://localhost:5000`
- Python environment with LogAI dependencies

## 🔧 Starting the API Server

```bash
cd /path/to/logai
source /path/to/your/venv/bin/activate
python gui/api/endpoints.py
```

The server will start on `http://localhost:5000`

## 📚 API Endpoints

### 🟢 VictoriaLogs Integration Status

| Endpoint | VictoriaLogs Support | Status | Notes |
|----------|---------------------|---------|--------|
| `/api/anomaly-detection` | ✅ Fully Working | 🟢 Dynamic data | Returns dynamic logs from VictoriaLogs |
| `/api/summarization` | ✅ Fully Working | 🟢 Dynamic data | Returns dynamic patterns from VictoriaLogs |
| `/api/clustering` | ✅ Available | 🔵 Not in use | VictoriaLogs support implemented but not currently used |
| `/api/anomaly-detection/filter` | N/A | 🟢 Functional | Filters existing anomaly results locally |
| `/api/summarization/pattern/<id>` | N/A | � Functional | Retrieves specific pattern details |

**Note**: All main analysis endpoints now support VictoriaLogs. Add `"use_victorialogs": true` to use dynamic data from VictoriaLogs instead of static test data.

### 1. Health Check
Check if VictoriaLogs connection is working.

```bash
GET http://localhost:5000/api/victorialogs/health
```

**Response:**
```json
{
  "status": "success",
  "victorialogs_status": "healthy",
  "url": "http://localhost:51282"
}
```

### 2. Anomaly Detection
Detect anomalies in log data using machine learning algorithms.

```bash
POST http://localhost:5000/api/anomaly-detection
```

**Request Body:**
```json
{
  "use_victorialogs": true,
  "start_time": "2025-10-17T00:00:00Z",
  "end_time": "2025-10-17T23:59:59Z",
  "query": "*",
  "limit": 1000
}
```

**Custom Query Examples:**
```json
{
  "query": "labels.severity:High OR labels.severity:Critical"
}
```
```json
{
  "query": "labels.eventType:Failed"
}
```
```json
{
  "query": "_msg:contains(error) AND _time:>2025-10-17T10:00:00Z"
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "anomalies": [
      {
        "anomaly_score": 0.95,
        "labels.eventType": "Failed",
        "labels.severity": "High",
        "level": "High",
        "logline": "Failed to connect to database",
        "timestamp": "2025-10-17T10:14:56.150Z"
      }
    ],
    "anomaly_percentage": 15.2,
    "total_anomalies": 152,
    "total_logs": 1000,
    "attributes": {
      "labels.eventType": ["Update", "Failed", "NetworkNotReady"],
      "labels.severity": ["Low", "High", "Critical"]
    },
    "timeline": {
      "timestamps": ["2025-10-17T10:00:00Z", ...],
      "anomaly_counts": [5, 8, 12, ...],
      "normal_counts": [95, 92, 88, ...]
    }
  }
}
```

### 3. Log Clustering
Group similar log entries into clusters.

```bash
POST http://localhost:5000/api/clustering
```

**Request Body:**
```json
{
  "use_victorialogs": true,
  "start_time": "2025-10-17T00:00:00Z",
  "end_time": "2025-10-17T23:59:59Z",
  "query": "labels.severity:High",
  "limit": 500
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "clusters": [
      {
        "cluster_id": 0,
        "cluster_size": 45,
        "representative": "Failed to connect to service X",
        "template": "Failed to connect to service *",
        "logs": [...]
      }
    ],
    "total_clusters": 12,
    "total_logs": 500
  }
}
```

### 4. Log Parsing (Pattern Analysis)
Extract structured patterns and templates from logs.

```bash
POST http://localhost:5000/api/summarization
```

**Request Body:**
```json
{
  "use_victorialogs": true,
  "start_time": "2025-10-17T00:00:00Z",
  "end_time": "2025-10-17T23:59:59Z",
  "query": "*",
  "limit": 1000,
  "parsing_algorithm": "drain",
  "sim_th": 0.8,
  "depth": 4
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "total_logs": 1000,
    "total_patterns": 15,
    "patterns": [
      {
        "pattern": "Update",
        "count": 890,
        "percentage": 89.0,
        "sample_logs": ["Update", "Update", ...]
      }
    ],
    "pattern_distribution": {
      "labels": ["Update", "Failed", ...],
      "counts": [890, 50, ...]
    }
  }
}
```

### 5. Log Summarization
Generate summaries and insights from log data.

```bash
POST http://localhost:5000/api/summarization
```

**Request Body:**
```json
{
  "use_victorialogs": true,
  "start_time": "2025-10-17T00:00:00Z",
  "end_time": "2025-10-17T23:59:59Z",
  "query": "*",
  "limit": 1000
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "summary": {
      "total_logs": 1000,
      "log_rate": 16.67,
      "top_sources": ["kubernetes", "nginx", "mysql"],
      "error_rate": 5.2,
      "key_insights": [
        "High error rate detected in database connections",
        "Network timeouts increased by 40%"
      ]
    },
    "time_distribution": {...},
    "severity_breakdown": {...}
  }
}
```

## 🔍 Custom LogsQL Queries

The API supports any valid LogsQL query. Here are examples:

### Filter by Time Range
```json
{
  "query": "_time:[2025-10-17T10:00:00Z TO 2025-10-17T11:00:00Z]"
}
```

### Filter by Labels (VictoriaLogs Query - NOT for local filtering)
```json
{
  "query": "labels.severity:(High OR Critical)"
}
```

**Note**: This filters at the VictoriaLogs level. For local frontend filtering of results, see the [Frontend Filtering](#frontend-filtering) section.

### Text Search
```json
{
  "query": "_msg:contains(error) OR _msg:contains(failed)"
}
```

### Complex Queries
```json
{
  "query": "labels.eventType:Failed AND labels.severity:High AND _time:>2025-10-17T10:00:00Z"
}
```

### Regex Patterns
```json
{
  "query": "_msg:regex('\\berror\\b.*database')"
}
```

## 🔗 Integration Examples

### JavaScript/React
```javascript
const LogAIClient = {
  baseUrl: 'http://localhost:5000',
  
  async analyzeAnomalies(startTime, endTime, customQuery = "*") {
    const response = await fetch(`${this.baseUrl}/api/anomaly-detection`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        use_victorialogs: true,
        start_time: startTime,
        end_time: endTime,
        query: customQuery,
        limit: 1000
      })
    });
    return response.json();
  },
  
  async clusterLogs(startTime, endTime, customQuery = "*") {
    const response = await fetch(`${this.baseUrl}/api/clustering`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        use_victorialogs: true,
        start_time: startTime,
        end_time: endTime,
        query: customQuery,
        limit: 1000
      })
    });
    return response.json();
  }
};

// Usage Examples
const analyzeErrors = async () => {
  const endTime = new Date().toISOString();
  const startTime = new Date(Date.now() - 60*60*1000).toISOString(); // Last hour
  
  // Analyze only error logs
  const errorAnomalies = await LogAIClient.analyzeAnomalies(
    startTime, 
    endTime, 
    "labels.severity:High OR labels.severity:Critical"
  );
  
  console.log(`Found ${errorAnomalies.data.total_anomalies} error anomalies`);
};

const analyzeFailedConnections = async () => {
  const endTime = new Date().toISOString();
  const startTime = new Date(Date.now() - 24*60*60*1000).toISOString(); // Last 24h
  
  // Analyze failed connection events
  const clusters = await LogAIClient.clusterLogs(
    startTime,
    endTime,
    "_msg:contains(failed) AND _msg:contains(connection)"
  );
  
  console.log(`Created ${clusters.data.total_clusters} failure pattern clusters`);
};
```

### Python
```python
import requests
from datetime import datetime, timedelta

class LogAIVictoriaLogsClient:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
    
    def health_check(self):
        """Check VictoriaLogs connectivity"""
        response = requests.get(f"{self.base_url}/api/victorialogs/health")
        return response.json()
    
    def analyze_anomalies(self, start_time, end_time, query="*", limit=1000):
        """Detect anomalies with custom LogsQL query"""
        payload = {
            "use_victorialogs": True,
            "start_time": start_time,
            "end_time": end_time,
            "query": query,
            "limit": limit
        }
        response = requests.post(f"{self.base_url}/api/anomaly-detection", json=payload)
        return response.json()
    
    def cluster_logs(self, start_time, end_time, query="*", limit=1000):
        """Cluster logs with custom LogsQL query"""
        payload = {
            "use_victorialogs": True,
            "start_time": start_time,
            "end_time": end_time,
            "query": query,
            "limit": limit
        }
        response = requests.post(f"{self.base_url}/api/clustering", json=payload)
        return response.json()

# Usage Examples
client = LogAIVictoriaLogsClient()

# Check connectivity
health = client.health_check()
print(f"VictoriaLogs status: {health['victorialogs_status']}")

# Analyze database errors in the last hour
end_time = datetime.utcnow().isoformat() + "Z"
start_time = (datetime.utcnow() - timedelta(hours=1)).isoformat() + "Z"

database_errors = client.analyze_anomalies(
    start_time, 
    end_time, 
    query="_msg:contains(database) AND labels.severity:High",
    limit=500
)

print(f"Database error anomalies: {database_errors['data']['total_anomalies']}")

# Cluster network-related logs
network_clusters = client.cluster_logs(
    start_time,
    end_time,
    query="labels.eventType:NetworkNotReady OR _msg:contains(network)",
    limit=1000
)

print(f"Network issue clusters: {network_clusters['data']['total_clusters']}")
```

### cURL Examples
```bash
# Analyze critical security events
curl -X POST "http://localhost:5000/api/anomaly-detection" \
  -H "Content-Type: application/json" \
  -d '{
    "use_victorialogs": true,
    "start_time": "2025-10-17T00:00:00Z",
    "end_time": "2025-10-17T23:59:59Z",
    "query": "labels.severity:Critical AND (_msg:contains(security) OR _msg:contains(auth))",
    "limit": 500
  }'

# Cluster application errors
curl -X POST "http://localhost:5000/api/clustering" \
  -H "Content-Type: application/json" \
  -d '{
    "use_victorialogs": true,
    "start_time": "2025-10-17T00:00:00Z",
    "end_time": "2025-10-17T23:59:59Z",
    "query": "labels.eventType:Failed OR _msg:contains(exception)",
    "limit": 1000
  }'
```

## 📊 Response Formats

### Success Response
```json
{
  "status": "success",
  "data": {
    // Analysis results specific to the endpoint
  }
}
```

### Error Response
```json
{
  "status": "error",
  "message": "Error description"
}
```

## ⚠️ Error Handling

Common error scenarios:
- **VictoriaLogs connection failure**: Check if VictoriaLogs is running on port 51282
- **Invalid LogsQL query**: Verify query syntax
- **No data found**: Check time range and query filters
- **Timeout**: Reduce query scope or increase limit

## 🎯 Use Cases

### 1. Real-time Monitoring Dashboard
```javascript
// Monitor critical events every minute
setInterval(async () => {
  const result = await LogAIClient.analyzeAnomalies(
    new Date(Date.now() - 60000).toISOString(),
    new Date().toISOString(),
    "labels.severity:Critical"
  );
  
  if (result.data.total_anomalies > 0) {
    triggerAlert(result.data.anomalies);
  }
}, 60000);
```

### 2. Application Performance Analysis
```python
# Analyze application performance issues
performance_issues = client.cluster_logs(
    start_time,
    end_time,
    query="_msg:contains(slow) OR _msg:contains(timeout) OR _msg:contains(latency)",
    limit=2000
)
```

### 3. Security Event Analysis
```javascript
// Daily security summary
const securityAnomalies = await LogAIClient.analyzeAnomalies(
  todayStart,
  todayEnd,
  "labels.severity:(High OR Critical) AND (_msg:contains(security) OR _msg:contains(unauthorized) OR _msg:contains(breach))"
);
```

## 🔧 Configuration

### Environment Variables
- `VICTORIALOGS_URL`: VictoriaLogs endpoint (default: http://localhost:51282)
- `API_PORT`: API server port (default: 5000)

### Custom VictoriaLogs URL
If your VictoriaLogs runs on a different URL, update the `VICTORIALOGS_QUERY_URL` in `endpoints.py`:

```python
VICTORIALOGS_QUERY_URL = "http://your-victorialogs-host:port/select/logsql/query"
```

## 📈 Performance Tips

1. **Optimize Queries**: Use specific filters to reduce data volume
2. **Appropriate Limits**: Set reasonable limits based on your analysis needs
3. **Time Range**: Use smaller time ranges for faster responses
4. **Caching**: Consider caching results for frequently accessed data

## 🤝 Support

For issues or questions:
1. Check VictoriaLogs connectivity: `GET /api/victorialogs/health`
2. Verify LogsQL query syntax in VictoriaLogs documentation
3. Monitor API server logs for detailed error information

## � Frontend Migration Guide

If you're using this API in an existing frontend project, here are the changes you may need to make:

### ✅ What DOESN'T Need to Change

- **API Endpoints**: All endpoint URLs remain the same
- **Request Format**: Same JSON structure for all API calls
- **Response Format**: Same JSON structure with `status` and `data` fields
- **Authentication**: No changes to authentication (if any)

### 🔧 Required Updates

#### 1. Update VictoriaLogs Port References
If your frontend has any hardcoded VictoriaLogs port references:

```javascript
// ❌ OLD (if you had this)
const VICTORIALOGS_URL = "http://localhost:57939";

// ✅ NEW 
const VICTORIALOGS_URL = "http://localhost:51282";
```

#### 2. Enhanced Error Handling
Add handling for new error scenarios:

```javascript
const analyzeAnomalies = async (params) => {
  try {
    const response = await fetch('/api/anomaly-detection', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        use_victorialogs: true,
        ...params
      })
    });
    
    const result = await response.json();
    
    if (result.status === 'error') {
      // ✅ NEW: Handle specific error types
      if (result.message.includes('n_neighbors')) {
        throw new Error('Not enough data for analysis. Try a larger time range or increase the limit.');
      } else if (result.message.includes('VictoriaLogs')) {
        throw new Error('VictoriaLogs connection failed. Please check if VictoriaLogs is running on port 51282.');
      } else {
        throw new Error(result.message);
      }
    }
    
    return result.data;
  } catch (error) {
    console.error('Analysis failed:', error);
    throw error;
  }
};
```

#### 3. Optimized Time Range Selection
Since the API now fetches real data, optimize time ranges for better performance:

```javascript
// ✅ NEW: Smart time range selection
const getOptimalTimeRange = (analysisType) => {
  const now = new Date();
  
  switch (analysisType) {
    case 'real-time':
      return {
        start_time: new Date(now - 15 * 60 * 1000).toISOString(), // Last 15 min
        end_time: now.toISOString(),
        limit: 500
      };
    case 'hourly':
      return {
        start_time: new Date(now - 60 * 60 * 1000).toISOString(), // Last hour
        end_time: now.toISOString(),
        limit: 1000
      };
    case 'daily':
      return {
        start_time: new Date(now - 24 * 60 * 60 * 1000).toISOString(), // Last 24h
        end_time: now.toISOString(),
        limit: 2000
      };
    default:
      return {
        start_time: new Date(now - 60 * 60 * 1000).toISOString(),
        end_time: now.toISOString(),
        limit: 1000
      };
  }
};
```

### 🚀 Recommended Enhancements

#### 1. Advanced Query Builder
Take advantage of sophisticated LogsQL queries:

```javascript
// ✅ NEW: Query builder functionality
const buildLogQuery = (filters) => {
  let queryParts = [];
  
  if (filters.severity && filters.severity !== 'all') {
    queryParts.push(`labels.severity:${filters.severity}`);
  }
  
  if (filters.eventType && filters.eventType !== 'all') {
    queryParts.push(`labels.eventType:${filters.eventType}`);
  }
  
  if (filters.searchText) {
    queryParts.push(`_msg:contains(${filters.searchText})`);
  }
  
  if (filters.timeFilter) {
    queryParts.push(`_time:>${filters.timeFilter}`);
  }
  
  return queryParts.length > 0 ? queryParts.join(' AND ') : '*';
};

// Usage example
const filters = {
  severity: 'High',
  eventType: 'Failed',
  searchText: 'database'
};

const results = await LogAIClient.analyzeAnomalies(
  startTime,
  endTime,
  buildLogQuery(filters)
);
```

#### 2. Enhanced LogAI Client
Updated client with better error handling and features:

```javascript
// ✅ UPDATED: Enhanced LogAI client
class LogAIClient {
  constructor(baseUrl = 'http://localhost:5000') {
    this.baseUrl = baseUrl;
  }

  async analyzeAnomalies(startTime, endTime, options = {}) {
    const payload = {
      use_victorialogs: true,
      start_time: startTime,
      end_time: endTime,
      query: options.query || "*",
      limit: options.limit || 1000,
      ...options
    };

    const response = await fetch(`${this.baseUrl}/api/anomaly-detection`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    const result = await response.json();
    
    if (result.status === 'error') {
      if (result.message.includes('n_neighbors')) {
        throw new Error('Insufficient data for analysis. Try increasing the time range or limit.');
      }
      if (result.message.includes('VictoriaLogs')) {
        throw new Error('VictoriaLogs connection failed. Check if it\'s running on port 51282.');
      }
      throw new Error(result.message);
    }

    return result.data;
  }

  // ✅ NEW: Health check method
  async checkVictoriaLogsHealth() {
    try {
      const response = await fetch(`${this.baseUrl}/api/victorialogs/health`);
      const result = await response.json();
      return result.victorialogs_status === 'healthy';
    } catch (error) {
      console.error('Health check failed:', error);
      return false;
    }
  }

  // ✅ NEW: Real-time monitoring
  async startRealTimeMonitoring(callback, interval = 60000) {
    const monitor = async () => {
      try {
        const endTime = new Date().toISOString();
        const startTime = new Date(Date.now() - interval).toISOString();
        
        const results = await this.analyzeAnomalies(startTime, endTime, {
          query: "labels.severity:(High OR Critical)",
          limit: 100
        });
        
        callback(results);
      } catch (error) {
        console.error('Real-time monitoring error:', error);
      }
    };

    // Initial check
    await monitor();
    
    // Set up interval
    return setInterval(monitor, interval);
  }
}
```

#### 3. React Hook Example
For React applications:

```javascript
// ✅ NEW: Custom React hook
import { useState, useEffect, useCallback } from 'react';

const useLogAIAnalysis = (initialTimeRange = 'hourly') => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [client] = useState(() => new LogAIClient());

  const analyze = useCallback(async (analysisType = 'anomaly', customQuery = '*') => {
    setLoading(true);
    setError(null);
    
    try {
      const timeRange = getOptimalTimeRange(initialTimeRange);
      let results;
      
      switch (analysisType) {
        case 'anomaly':
          results = await client.analyzeAnomalies(
            timeRange.start_time,
            timeRange.end_time,
            { query: customQuery, limit: timeRange.limit }
          );
          break;
        case 'clustering':
          results = await client.clusterLogs(
            timeRange.start_time,
            timeRange.end_time,
            { query: customQuery, limit: timeRange.limit }
          );
          break;
        default:
          throw new Error('Unknown analysis type');
      }
      
      setData(results);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [client, initialTimeRange]);

  return { data, loading, error, analyze };
};

// Usage in component
const LogAnalysisDashboard = () => {
  const { data, loading, error, analyze } = useLogAIAnalysis('hourly');
  
  useEffect(() => {
    analyze('anomaly', 'labels.severity:High');
  }, [analyze]);

  if (loading) return <div>Analyzing logs...</div>;
  if (error) return <div>Error: {error}</div>;
  
  return (
    <div>
      {data && (
        <div>
          <h2>Analysis Results</h2>
          <p>Total Logs: {data.total_logs}</p>
          <p>Anomalies: {data.total_anomalies}</p>
          <p>Anomaly Rate: {data.anomaly_percentage}%</p>
        </div>
      )}
    </div>
  );
};
```

### 📋 Migration Checklist

For existing frontend projects, verify these items:

- [ ] **Port Updates**: Update any hardcoded VictoriaLogs port references (57939 → 51282)
- [ ] **Error Handling**: Add handling for "insufficient data" and connection errors
- [ ] **Data Volume**: Test UI with various data sizes (real data may be larger/smaller than test data)
- [ ] **Loading States**: Ensure loading indicators work with potentially slower real data fetching
- [ ] **Query Validation**: Add client-side validation for LogsQL queries if users input custom queries
- [ ] **Performance**: Test with different time ranges to ensure acceptable response times
- [ ] **Real-time Features**: Consider implementing real-time monitoring capabilities
- [ ] **Health Checks**: Add VictoriaLogs connectivity checks to your application

### � Frontend Filtering

For **local filtering** in your webapp (not VictoriaLogs queries), filter the API response data:

```javascript
// ✅ LOCAL FILTERING: Filter API results in your frontend
const filterResultsByAttributes = (apiResponse, filters) => {
  if (!apiResponse.data || !apiResponse.data.anomalies) return apiResponse;
  
  let filteredAnomalies = apiResponse.data.anomalies;
  
  // Filter by severity locally
  if (filters.severity && filters.severity !== 'all') {
    filteredAnomalies = filteredAnomalies.filter(anomaly => 
      anomaly['labels.severity'] === filters.severity
    );
  }
  
  // Filter by event type locally  
  if (filters.eventType && filters.eventType !== 'all') {
    filteredAnomalies = filteredAnomalies.filter(anomaly => 
      anomaly['labels.eventType'] === filters.eventType
    );
  }
  
  // Filter by level locally
  if (filters.level && filters.level !== 'all') {
    filteredAnomalies = filteredAnomalies.filter(anomaly => 
      anomaly.level === filters.level
    );
  }
  
  return {
    ...apiResponse,
    data: {
      ...apiResponse.data,
      anomalies: filteredAnomalies,
      total_anomalies: filteredAnomalies.length,
      anomaly_percentage: (filteredAnomalies.length / apiResponse.data.total_logs) * 100
    }
  };
};

// Usage Example
const analyzeAndFilter = async () => {
  // 1. Get all data from API (broad query)
  const rawResults = await LogAIClient.analyzeAnomalies(
    startTime,
    endTime,
    "*" // Get all data, don't filter at VictoriaLogs level
  );
  
  // 2. Apply local filtering in frontend
  const localFilters = {
    severity: 'High',
    eventType: 'Failed',
    level: 'High'
  };
  
  const filteredResults = filterResultsByAttributes(rawResults, localFilters);
  
  // 3. Use filtered results in your UI
  displayResults(filteredResults);
};
```

### �🚨 Important Considerations

1. **Data Variability**: Real VictoriaLogs data varies by time range - ensure your UI handles empty results gracefully
2. **Performance**: Larger time ranges = more data = slower responses. Implement pagination or limits as needed
3. **Error Recovery**: Add retry mechanisms for transient VictoriaLogs connection issues
4. **User Experience**: Consider adding query suggestions or a query builder UI for complex LogsQL queries
5. **Filtering Strategy**: Use VictoriaLogs queries for data reduction, local filtering for UI interactivity

## �📝 Notes

- All timestamps should be in ISO 8601 format with 'Z' suffix
- The API automatically handles LogAI algorithm selection and configuration
- Results are returned in JSON format for easy integration
- Custom queries allow full flexibility in data selection and filtering