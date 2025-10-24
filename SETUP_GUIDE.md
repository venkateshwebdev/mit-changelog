# LogAI Changelog Analysis - Complete Setup Guide

This is a comprehensive log analysis system for changelog data with:
- **3 React Pages** for visualization
- **3 REST API Endpoints** for data processing
- **Interactive Features** with click-to-detail functionality

---

## 📋 Table of Contents
1. [System Architecture](#system-architecture)
2. [Quick Start](#quick-start)
3. [API Documentation](#api-documentation)
4. [Frontend Pages](#frontend-pages)
5. [Features](#features)

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────┐
│                   React Frontend                     │
│  (Port 3000)                                        │
│  ┌─────────────┐ ┌─────────────┐ ┌──────────────┐ │
│  │Summarization│ │ Clustering  │ │   Anomaly    │ │
│  │    Page     │ │    Page     │ │  Detection   │ │
│  └─────────────┘ └─────────────┘ └──────────────┘ │
└───────────────────────┬─────────────────────────────┘
                        │ HTTP/REST
                        ▼
┌─────────────────────────────────────────────────────┐
│                Flask API Server                      │
│  (Port 5000)                                        │
│  ┌──────────────────────────────────────────────┐  │
│  │  /api/summarization                          │  │
│  │  /api/clustering                             │  │
│  │  /api/anomaly-detection                      │  │
│  └──────────────────────────────────────────────┘  │
└───────────────────────┬─────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────┐
│              LogAI Core Engine                       │
│  ┌──────────────────────────────────────────────┐  │
│  │ - Drain/AEL/IPLoM Parsing                    │  │
│  │ - K-Means/DBSCAN/BIRCH Clustering           │  │
│  │ - LOF/Isolation Forest Anomaly Detection     │  │
│  └──────────────────────────────────────────────┘  │
└───────────────────────┬─────────────────────────────┘
                        │
                        ▼
                  CHANGE_LOGS_1500.json
```

---

## 🚀 Quick Start

### Step 1: Install Backend Dependencies
```bash
cd /Users/venkatesh/Desktop/mit/logai
pip install flask flask-cors
```

### Step 2: Start the API Server
```bash
python gui/api/endpoints.py
```
✅ API will be running at `http://localhost:5000`

### Step 3: Install Frontend Dependencies (if not done)
```bash
cd frontend
npm install
```

### Step 4: Start the React App
```bash
npm start
```
✅ React app will open at `http://localhost:3000`

---

## 📡 API Documentation

### Base URL: `http://localhost:5000/api`

### 1. Log Summarization API

**Endpoint:** `POST /api/summarization`

**Request Body:**
```json
{
  "filepath": "path/to/changelog.json",  // optional
  "parsing_algorithm": "drain",          // optional: drain, ael, iplom
  "sim_th": 0.8,                        // optional: 0-1
  "depth": 4                            // optional: 1-10
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "total_logs": 1699,
    "total_patterns": 38,
    "patterns": [
      {
        "pattern": "Update",
        "count": 1636,
        "percentage": 96.3,
        "sample_logs": ["Update", "Update", ...]
      }
    ],
    "pattern_distribution": {
      "labels": ["Update", "Unhealthy", ...],
      "counts": [1636, 3, ...]
    },
    "timeline": {
      "timestamps": ["2025-10-13T10:00:00Z", ...],
      "counts": [100, 150, ...]
    }
  }
}
```

**Get Pattern Details:**
```bash
GET /api/summarization/pattern/{pattern_id}
```

---

### 2. Clustering API

**Endpoint:** `POST /api/clustering`

**Request Body:**
```json
{
  "filepath": "path/to/changelog.json",      // optional
  "parsing_algorithm": "drain",              // optional
  "clustering_algorithm": "kmeans",          // optional: kmeans, dbscan, birch
  "vectorization_algorithm": "tfidf"         // optional: tfidf, word2vec, fasttext
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "total_logs": 1699,
    "total_clusters": 5,
    "clusters": [
      {
        "cluster_id": 0,
        "size": 1636,
        "percentage": 96.3,
        "top_patterns": ["Update", "Sync", ...]
      }
    ],
    "cluster_distribution": {
      "labels": ["Cluster 0", "Cluster 1", ...],
      "sizes": [1636, 30, ...]
    }
  }
}
```

**Get Cluster Details:**
```bash
GET /api/clustering/cluster/{cluster_id}
```

---

### 3. Anomaly Detection API

**Endpoint:** `POST /api/anomaly-detection`

**Request Body:**
```json
{
  "filepath": "path/to/changelog.json",      // optional
  "parsing_algorithm": "drain",              // optional
  "vectorization_algorithm": "tfidf",        // optional
  "anomaly_algorithm": "lof",                // optional: lof, isolation_forest, one_class_svm
  "time_interval": "1min"                    // optional: 1s, 1min, 1h, 1d
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "total_logs": 1699,
    "total_anomalies": 50,
    "anomaly_percentage": 2.94,
    "anomalies": [
      {
        "timestamp": "2025-10-13T10:00:00Z",
        "logline": "FailedToUpdateEndpointSlices",
        "anomaly_score": 0.95,
        "level": "High",
        "labels.eventType": "FailedToUpdateEndpointSlices",
        "labels.severity": "High"
      }
    ],
    "timeline": {
      "timestamps": ["2025-10-13T10:00:00Z", ...],
      "normal_counts": [100, 150, ...],
      "anomaly_counts": [0, 5, ...]
    }
  }
}
```

---

## 🎨 Frontend Pages

### 1. Log Summarization Page (`/summarization`)

**Features:**
- 📊 **Interactive Pie Chart** - Click on pattern slices to see details
- 📈 **Bar Chart** - Click on bars to see pattern details
- ⏱️ **Timeline Chart** - View log activity over time
- 📋 **Patterns Table** - Sortable, searchable table
- 🔍 **Detail Modal** - Click "View Details" to see all logs for a pattern

**What You Can Do:**
1. Configure parsing algorithm parameters
2. Click on any chart element to drill down
3. Sort patterns by count or percentage
4. View individual logs within each pattern

---

### 2. Clustering Page (`/clustering`)

**Features:**
- 🥧 **Cluster Distribution Pie Chart** - Click on clusters to see members
- 📊 **Scatter Plot** - Visual representation of cluster sizes
- 📋 **Clusters Table** - Shows top patterns per cluster
- 🔍 **Detail Modal** - View all logs in a cluster

**What You Can Do:**
1. Choose clustering algorithm (K-Means, DBSCAN, BIRCH)
2. Select vectorization method
3. Click on any cluster to see detailed logs
4. Compare cluster sizes and compositions

---

### 3. Anomaly Detection Page (`/anomaly-detection`)

**Features:**
- 📊 **Stacked Area Chart** - Normal vs Anomaly over time
- 📈 **Line Chart** - Multiple metrics visualization
- ⚠️ **Anomaly Table** - Detailed anomaly information with severity tags
- 🎯 **Statistics Cards** - Real-time metrics
- 🎨 **Color-coded Rows** - High/Medium severity highlighting

**What You Can Do:**
1. Configure anomaly detection algorithm
2. Set time interval for grouping
3. View anomaly timeline trends
4. Sort anomalies by score, time, or severity
5. Filter by severity level

---

## ✨ Interactive Features

### Click-to-Detail Functionality

**Summarization:**
- Click pie chart slice → See all logs with that pattern
- Click bar in chart → Open pattern detail modal
- Click "View Details" button → Full log list

**Clustering:**
- Click pie chart slice → See all logs in cluster
- Click scatter plot point → Open cluster modal
- Click "View Details" button → Full cluster contents

**Anomaly Detection:**
- View color-coded severity (Red = High, Orange = Medium)
- Sort by anomaly score to find most unusual logs
- Filter timeline by time interval

---

## 🎯 Features Summary

### ✅ What's Working:

1. **Backend API** (Flask)
   - 3 main endpoints fully functional
   - Changelog dataset integration
   - Error handling and validation
   - CORS enabled for React

2. **Frontend** (React)
   - 3 complete pages with routing
   - Interactive charts (Recharts)
   - Ant Design components
   - Responsive layout
   - Loading states and error handling

3. **Data Processing**
   - JSON changelog parsing
   - Multiple algorithm support
   - Real-time analysis
   - Detailed results

### 🎨 Visualizations:

- **Pie Charts** - Distribution visualization
- **Bar Charts** - Comparative analysis
- **Line Charts** - Timeline trends
- **Area Charts** - Stacked metrics
- **Scatter Plots** - Cluster visualization
- **Tables** - Detailed data view

---

## 🐛 Troubleshooting

### API Server Issues:
```bash
# Check if port 5000 is in use
lsof -i :5000

# Try different port
python gui/api/endpoints.py --port 5001
```

### React Build Issues:
```bash
# Clear node modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

### Data File Issues:
- Ensure `CHANGE_LOGS_1500.json` exists in `gui/uploaded_files/`
- Check JSON format is valid
- Verify file permissions

---

## 📈 Next Steps

### Potential Enhancements:
1. **Export functionality** - Download results as CSV/JSON
2. **Real-time updates** - WebSocket for live data
3. **Custom filters** - Advanced filtering options
4. **Comparison view** - Compare multiple analyses
5. **Saved configurations** - Store favorite settings
6. **User authentication** - Multi-user support

---

## 📝 Notes

- Default changelog file: `gui/uploaded_files/CHANGE_LOGS_1500.json`
- API automatically loads this file if no filepath provided
- All algorithms work with the changelog structure
- Interactive features work best with moderate dataset sizes (1000-5000 logs)

---

## 🎉 You're All Set!

Your LogAI Changelog Analysis system is ready to use. Start the API server, launch the React app, and begin analyzing your changelog data!
