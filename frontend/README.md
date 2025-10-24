# LogAI React Frontend

This directory contains the React frontend for LogAI Changelog Analysis.

## Features

### 1. Log Summarization Page
- View log pattern distribution
- Interactive pie/bar charts
- Click on patterns to see detailed logs
- Timeline visualization

### 2. Clustering Page
- View log clusters
- Interactive cluster visualization
- Click on clusters to see member logs
- Cluster distribution charts

### 3. Anomaly Detection Page
- View detected anomalies
- Timeline with normal vs anomaly counts
- Interactive anomaly list
- Detailed anomaly information

## Setup

1. Install dependencies:
```bash
npm install
```

2. Start development server:
```bash
npm start
```

3. Build for production:
```bash
npm run build
```

## API Integration

The React app connects to the LogAI API at `http://localhost:5000/api`

Endpoints:
- `POST /api/summarization` - Get log patterns
- `GET /api/summarization/pattern/:id` - Get pattern details
- `POST /api/clustering` - Get log clusters
- `GET /api/clustering/cluster/:id` - Get cluster details
- `POST /api/anomaly-detection` - Detect anomalies
