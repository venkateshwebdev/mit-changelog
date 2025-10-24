#
# Copyright (c) 2023 Salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause
#
#
"""
REST API Endpoint for LogAI Log Analysis
Provides a single unified endpoint:
/api/analyze - Complete log analysis (summarization, clustering, anomaly detection)
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
from datetime import datetime
import requests
import json
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Lazy imports
def lazy_import():
    """Import LogAI modules only when needed"""
    global AutoLogSummarization, LogClustering, LogAnomalyDetection
    global WorkFlowConfig, OpenSetDataLoaderConfig, LogParserConfig
    global VectorizerConfig, DrainParams, PreprocessorConfig
    global ClusteringConfig, AnomalyDetectionConfig
    global CategoricalEncoderConfig, FeatureExtractorConfig
    
    from logai.applications.auto_log_summarization import AutoLogSummarization
    from logai.applications.log_clustering import LogClustering
    from logai.applications.log_anomaly_detection import LogAnomalyDetection
    from logai.applications.application_interfaces import WorkFlowConfig
    from logai.dataloader.openset_data_loader import OpenSetDataLoaderConfig
    from logai.information_extraction.log_parser import LogParserConfig
    from logai.information_extraction.log_vectorizer import VectorizerConfig
    from logai.algorithms.parsing_algo.drain import DrainParams
    from logai.preprocess.preprocessor import PreprocessorConfig
    from logai.analysis.clustering import ClusteringConfig
    from logai.analysis.anomaly_detector import AnomalyDetectionConfig
    from logai.information_extraction.categorical_encoder import CategoricalEncoderConfig
    from logai.information_extraction.feature_extractor import FeatureExtractorConfig

app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"],
        "supports_credentials": False,
        "max_age": 3600
    }
})

# VictoriaLogs configuration
VICTORIALOGS_BASE_URL = "http://localhost:9471"
VICTORIALOGS_QUERY_URL = f"{VICTORIALOGS_BASE_URL}/select/logsql/query"


def create_retry_session(retries=3, backoff_factor=0.5, status_forcelist=(500, 502, 503, 504)):
    """
    Create a requests session with retry logic
    
    Args:
        retries: Number of retry attempts
        backoff_factor: Backoff factor for exponential backoff
        status_forcelist: HTTP status codes to retry on
    
    Returns:
        requests.Session with retry adapter
    """
    session = requests.Session()
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
        allowed_methods=["GET", "POST"]
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


def fetch_logs_from_victorialogs(query="*", limit=1000, start_time=None, end_time=None):
    """
    Fetch logs from VictoriaLogs with retry logic
    
    Args:
        query: LogsQL query (default: "*" for all logs)
        limit: Maximum number of logs to fetch (default: 1000)
        start_time: Start time for filtering (ISO 8601 format)
        end_time: End time for filtering (ISO 8601 format)
    
    Returns:
        Tuple of (logs_list, error_message) where logs_list is None if error occurred
    """
    try:
        # Clean up query: remove leading/trailing spaces and fix common syntax issues
        query = query.strip()
        
        # Fix "*field:" or "* field:" patterns - should be just "field:"
        # Remove leading * followed by optional space
        if query.startswith('*'):
            query = query[1:].lstrip()  # Remove * and any following spaces
        
        logsql_query = f'{query} | limit {limit}'
        params = {'query': logsql_query}
        
        # Add time range parameters if provided
        if start_time:
            params['start'] = start_time
        if end_time:
            params['end'] = end_time
        
        print(f"Querying VictoriaLogs: {logsql_query}")
        if start_time or end_time:
            print(f"Time range: {start_time} to {end_time}")
        
        # Increase timeout for large queries (especially with time ranges)
        timeout = 120 if (start_time or end_time) else 60
        print(f"Using timeout: {timeout}s")
        
        # Create session with retry logic
        session = create_retry_session(retries=3, backoff_factor=1.0)
        
        # Try to fetch with retries
        response = session.get(VICTORIALOGS_QUERY_URL, params=params, timeout=timeout)
        print(f"VictoriaLogs response status: {response.status_code}")
        response.raise_for_status()
        
        print(f"VictoriaLogs response length: {len(response.text)} bytes")
        
        # Parse JSONL format
        logs = []
        for line in response.text.strip().split('\n'):
            if line.strip():
                try:
                    logs.append(json.loads(line))
                except json.JSONDecodeError as e:
                    print(f"JSON decode error: {e}")
                    continue
        
        print(f"Fetched {len(logs)} log entries")
        return (logs if len(logs) > 0 else None, None)
        
    except requests.exceptions.ConnectionError as e:
        error_msg = f"Connection error: VictoriaLogs may not be running or is unreachable. Please check if VictoriaLogs is running at {VICTORIALOGS_BASE_URL}"
        print(f"Connection error: {e}")
        import traceback
        traceback.print_exc()
        return (None, error_msg)
    
    except requests.exceptions.Timeout as e:
        error_msg = f"Request timeout: Query took longer than {timeout}s. Try reducing the limit or time range."
        print(f"Timeout error: {e}")
        return (None, error_msg)
    
    except requests.exceptions.HTTPError as e:
        error_msg = f"HTTP error from VictoriaLogs: {e.response.status_code} - {e.response.text[:200]}"
        print(f"HTTP error: {e}")
        return (None, error_msg)
    
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(f"Error fetching logs: {e}")
        import traceback
        traceback.print_exc()
        return (None, error_msg)


def prepare_dataframe_from_logs(logs):
    """
    Convert VictoriaLogs data to LogAI-compatible DataFrame
    
    Args:
        logs: List of log records from VictoriaLogs
        
    Returns:
        pandas DataFrame ready for LogAI processing
    """
    if not logs:
        return pd.DataFrame()
    
    # Flatten nested dictionaries
    def flatten_dict(d, parent_key='', sep='.'):
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(flatten_dict(v, new_key, sep=sep).items())
            elif isinstance(v, list):
                items.append((new_key, json.dumps(v)))
            else:
                items.append((new_key, v))
        return dict(items)
    
    records = []
    for log in logs:
        flat = flatten_dict(log)
        
        # Find message content
        message = None
        for field in ['_msg', 'message', 'msg', 'log', 'content']:
            if field in flat and flat[field]:
                message = flat[field]
                break
        if not message:
            message = 'Log entry'
        
        # Create standardized record
        record = {
            'timestamp': flat.get('_time', ''),
            'logline': message,
            'level': flat.get('level', 'Low'),
            'labels.eventType': flat.get('labels.eventType', message),
            'labels.severity': flat.get('labels.severity', 'Low'),
            'labels.operation': flat.get('labels.operation', 'Update'),
        }
        
        # Add all other flattened fields
        for k, v in flat.items():
            if k not in record:
                record[k] = v
        
        records.append(record)
    
    df = pd.DataFrame(records)
    
    # Convert timestamp to datetime
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    
    return df


def safe_convert_value(value):
    """Safely convert a value to JSON-serializable format"""
    if pd.isna(value):
        return ''
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat() if not pd.isna(value) else ''
    if isinstance(value, (int, float)):
        return value
    return str(value)


def convert_time_interval_to_pandas_freq(interval_str):
    """
    Convert various time interval formats to pandas-compatible frequency strings.
    
    Args:
        interval_str: Time interval string (e.g., '5m', '1h', '30s', '1d')
        
    Returns:
        Pandas-compatible frequency string (e.g., '5min', '1h', '30s', '1d')
    """
    if not interval_str:
        return '1min'
    
    # Already in correct format
    if interval_str.endswith(('min', 'H', 'D', 'W', 'M', 'Y', 'S', 'T', 'ms', 'us', 'ns')):
        return interval_str
    
    # Convert common formats
    interval_str = str(interval_str).strip()
    
    # Extract number and unit
    import re
    match = re.match(r'^(\d+)([a-zA-Z]+)$', interval_str)
    if not match:
        return '1min'  # Default fallback
    
    number, unit = match.groups()
    
    # Map common units to pandas frequency codes
    unit_mapping = {
        's': 's',      # seconds
        'sec': 's',
        'second': 's',
        'seconds': 's',
        'm': 'min',    # minutes (not months!)
        'min': 'min',
        'minute': 'min',
        'minutes': 'min',
        'h': 'h',      # hours
        'hr': 'h',
        'hour': 'h',
        'hours': 'h',
        'd': 'D',      # days
        'day': 'D',
        'days': 'D',
        'w': 'W',      # weeks
        'week': 'W',
        'weeks': 'W',
        'mo': 'ME',    # month end (use ME for months to avoid ambiguity)
        'month': 'ME',
        'months': 'ME',
        'y': 'YE',     # year end
        'year': 'YE',
        'years': 'YE',
    }
    
    unit_lower = unit.lower()
    pandas_unit = unit_mapping.get(unit_lower, 'min')  # Default to minutes
    
    return f'{number}{pandas_unit}'


def process_summarization(df, parsing_algo='drain', sim_th=0.8, depth=4):
    """Process log summarization"""
    lazy_import()
    
    from logai.dataloader.data_model import LogRecordObject
    from logai.preprocess.preprocessor import Preprocessor
    from logai.information_extraction.log_parser import LogParser
    
    # Create LogRecordObject from DataFrame
    body_df = pd.DataFrame({'logline': df['logline']})
    timestamp_df = pd.DataFrame({'timestamp': df['timestamp']}) if 'timestamp' in df.columns else pd.DataFrame()
    attr_cols = [col for col in df.columns if col not in ['logline', 'timestamp']]
    attributes_df = df[attr_cols] if attr_cols else pd.DataFrame()
    
    logrecord = LogRecordObject(
        body=body_df,
        timestamp=timestamp_df,
        attributes=attributes_df
    )
    
    # Preprocess
    preprocessor = Preprocessor(PreprocessorConfig(custom_delimiters_regex=[]))
    preprocessed = preprocessor.clean_log(logrecord.body['logline'])
    
    # Parse
    parser_config = LogParserConfig(
        parsing_algorithm=parsing_algo,
        parsing_algo_params=DrainParams(sim_th=sim_th, depth=depth)
    )
    parser = LogParser(parser_config)
    
    # Handle preprocessed result (could be Series or tuple)
    if isinstance(preprocessed, tuple):
        preprocessed_series = preprocessed[0]
    else:
        preprocessed_series = preprocessed
    
    parsed_results = parser.parse(preprocessed_series.dropna())
    
    # Combine results - avoid duplicate columns
    results = parsed_results.copy()
    
    # Add original logline if not already present
    if 'logline' not in results.columns and 'logline' in logrecord.body.columns:
        results = results.join(logrecord.body)
    
    # Add timestamp if available
    if not logrecord.timestamp.empty:
        results = results.join(logrecord.timestamp)
    
    # Add attributes if available
    if not logrecord.attributes.empty:
        results = results.join(logrecord.attributes)
    
    # Generate pattern statistics
    count_table = results['parsed_logline'].value_counts()
    total_logs = len(results)
    
    patterns = []
    for order, (pattern, count) in enumerate(count_table.items()):
        percentage = (count / total_logs) * 100
        
        # Get ALL logs for this pattern (not just samples)
        pattern_logs = results[results['parsed_logline'] == pattern]
        
        # Convert all logs to list of dictionaries
        logs = []
        for _, row in pattern_logs.iterrows():
            log_entry = {col: safe_convert_value(row[col]) for col in results.columns}
            logs.append(log_entry)
        
        patterns.append({
            'order': order,
            'pattern': pattern,
            'count': int(count),
            'percentage': round(percentage, 2),
            'logs': logs  # All logs for this pattern
        })
    
    # Timeline
    timeline = {'timestamps': [], 'counts': []}
    if 'timestamp' in results.columns:
        try:
            timeline_df = results.groupby(
                pd.Grouper(key='timestamp', freq='1min')
            ).size().reset_index(name='count')
            timeline_df = timeline_df[timeline_df['count'] > 0]
            
            if len(timeline_df) > 500:
                timeline_df = timeline_df.iloc[::max(1, len(timeline_df)//500)]
            
            timeline = {
                'timestamps': [safe_convert_value(ts) for ts in timeline_df['timestamp']],
                'counts': timeline_df['count'].tolist()
            }
        except Exception as e:
            print(f"Timeline error: {e}")
    
    return {
        'total_logs': total_logs,
        'total_patterns': len(count_table),
        'patterns': patterns,
        'timeline': timeline
    }, results


def process_clustering(df, parsing_algo='drain', clustering_algo='kmeans', vectorization_algo='tfidf'):
    """Process log clustering"""
    lazy_import()
    
    from logai.dataloader.data_model import LogRecordObject
    from logai.preprocess.preprocessor import Preprocessor
    from logai.information_extraction.log_parser import LogParser
    from logai.information_extraction.log_vectorizer import LogVectorizer
    from logai.analysis.clustering import Clustering
    
    # Create LogRecordObject from DataFrame
    body_df = pd.DataFrame({'logline': df['logline']})
    timestamp_df = pd.DataFrame({'timestamp': df['timestamp']}) if 'timestamp' in df.columns else pd.DataFrame()
    
    logrecord = LogRecordObject(
        body=body_df,
        timestamp=timestamp_df
    )
    
    # Preprocess
    preprocessor = Preprocessor(PreprocessorConfig(custom_delimiters_regex=[]))
    preprocessed = preprocessor.clean_log(logrecord.body['logline'])
    
    # Parse
    parser_config = LogParserConfig(
        parsing_algorithm=parsing_algo,
        parsing_algo_params=DrainParams(sim_th=0.8, depth=4)
    )
    parser = LogParser(parser_config)
    
    # Handle preprocessed result (could be Series or tuple)
    if isinstance(preprocessed, tuple):
        preprocessed_series = preprocessed[0]
    else:
        preprocessed_series = preprocessed
    
    parsed_results = parser.parse(preprocessed_series.dropna())
    
    # Vectorize
    vectorizer_config = VectorizerConfig(algo_name=vectorization_algo)
    vectorizer = LogVectorizer(vectorizer_config)
    log_vectors = vectorizer.fit_transform(parsed_results['parsed_logline'])
    
    # Cluster
    clustering_config = ClusteringConfig(algo_name=clustering_algo)
    clustering = Clustering(clustering_config)
    cluster_results = clustering.fit(log_vectors)
    
    # Combine results - avoid duplicate columns
    results = parsed_results.copy()
    results['cluster_id'] = cluster_results['cluster_id']
    
    # Add original logline if not already present
    if 'logline' not in results.columns and 'logline' in logrecord.body.columns:
        results = results.join(logrecord.body)
    
    # Add timestamp if available
    if not logrecord.timestamp.empty:
        results = results.join(logrecord.timestamp)
    
    # Generate cluster statistics
    cluster_counts = results.groupby('cluster_id').size().reset_index(name='size')
    cluster_counts = cluster_counts.sort_values('size', ascending=False)
    
    total_logs = len(results)
    clusters = []
    
    for _, row in cluster_counts.iterrows():
        cluster_id = int(row['cluster_id'])
        size = int(row['size'])
        percentage = (size / total_logs) * 100
        
        cluster_data = results[results['cluster_id'] == cluster_id]
        col_name = 'parsed_logline' if 'parsed_logline' in cluster_data.columns else 'logline'
        top_patterns = cluster_data[col_name].value_counts().head(3).index.tolist()
        
        clusters.append({
            'cluster_id': cluster_id,
            'size': size,
            'percentage': round(percentage, 2),
            'top_patterns': top_patterns
        })
    
    return {
        'total_logs': total_logs,
        'total_clusters': len(cluster_counts),
        'clusters': clusters,
        'cluster_distribution': {
            'labels': [f'Cluster {i}' for i in cluster_counts['cluster_id'].tolist()],
            'sizes': cluster_counts['size'].tolist()
        }
    }, results


def process_anomaly_detection(df, parsing_algo='drain', vectorization_algo='tfidf', 
                             anomaly_algo='lof', time_interval='1min', 
                             group_by_attributes=None, anomaly_params=None):
    """Process anomaly detection"""
    lazy_import()
    
    from logai.dataloader.data_model import LogRecordObject
    import tempfile
    import os
    
    if group_by_attributes is None:
        group_by_attributes = ['level', 'labels.eventType', 'labels.severity', 'labels.operation']
    
    # Convert time interval to pandas-compatible format
    pandas_time_interval = convert_time_interval_to_pandas_freq(time_interval)
    print(f"Converted time_interval '{time_interval}' to pandas frequency '{pandas_time_interval}'")
    
    # Save DataFrame to temporary file for LogAnomalyDetection
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
    try:
        df.to_json(temp_file.name, orient='records', date_format='iso')
        temp_file.close()
        
        config_dict = {
            "open_set_data_loader_config": {
                "dataset_name": "changelog",
                "filepath": temp_file.name
            },
            "preprocessor_config": {"custom_delimiters_regex": []},
            "log_parser_config": {
                "parsing_algorithm": parsing_algo,
                "parsing_algo_params": {"sim_th": 0.8, "depth": 4}
            },
            "log_vectorizer_config": {"algo_name": vectorization_algo},
            "feature_extractor_config": {
                "group_by_time": pandas_time_interval,
                "group_by_category": group_by_attributes
            },
            "categorical_encoder_config": {"name": "label_encoder"},
            "anomaly_detection_config": {
                "algo_name": anomaly_algo,
                "algo_params": anomaly_params
            }
        }
        config = WorkFlowConfig.from_dict(config_dict)
        
        # Execute anomaly detection
        try:
            app_instance = LogAnomalyDetection(config)
            app_instance.execute()
            results = app_instance.results
        except Exception as e:
            # Check if it's a time interval related error
            error_msg = str(e)
            if 'non-fixed frequency' in error_msg or 'MonthEnds' in error_msg:
                print(f"Time interval error detected. Original interval: '{time_interval}', converted to: '{pandas_time_interval}'")
                print(f"Error: {error_msg}")
                # Try to provide helpful feedback
                raise ValueError(f"Invalid time interval format. Please use formats like '5m' (5 minutes), '1h' (1 hour), '30s' (30 seconds). Original error: {error_msg}")
            else:
                raise
    finally:
        # Clean up temp file
        try:
            os.unlink(temp_file.name)
        except OSError:
            pass
    
    # Generate statistics
    total_logs = len(results)
    anomaly_logs = results[results['is_anomaly'] == True]
    total_anomalies = len(anomaly_logs)
    anomaly_percentage = (total_anomalies / total_logs) * 100 if total_logs > 0 else 0
    
    total_groups = len(results['group_id'].unique()) if 'group_id' in results.columns else 0
    total_anomaly_groups = len(anomaly_logs['group_id'].unique()) if 'group_id' in anomaly_logs.columns else 0
    
    # Get attributes
    attributes_dict = {}
    if hasattr(app_instance, 'attributes') and app_instance.attributes is not None:
        for col in app_instance.attributes.columns:
            if col in results.columns:
                unique_vals = results[col].dropna().unique().tolist()
                attributes_dict[col] = [str(v) for v in unique_vals]
    
    # Anomalies list - merge with original DataFrame to get full VictoriaLogs data
    anomalies = []
    
    # Add an index column to help merge
    if '_id' not in df.columns:
        df_with_index = df.copy()
        df_with_index['_original_index'] = range(len(df_with_index))
    else:
        df_with_index = df.copy()
        df_with_index['_original_index'] = df_with_index.index
    
    # If results has _id, use it to merge, otherwise use index
    if '_id' in results.columns and '_id' in anomaly_logs.columns:
        # Merge anomaly results with original full data
        for _, row in anomaly_logs.head(200).iterrows():
            row_id = row['_id']
            # Get the full original log data
            original_log = df_with_index.iloc[row_id] if row_id < len(df_with_index) else None
            
            if original_log is not None:
                # Start with ALL original VictoriaLogs data
                anomaly_entry = {col: safe_convert_value(original_log[col]) for col in df_with_index.columns if col != '_original_index'}
                # Add anomaly detection results
                anomaly_entry['is_anomaly'] = True
                anomaly_entry['group_id'] = int(row['group_id']) if 'group_id' in row else None
                anomalies.append(anomaly_entry)
            else:
                # Fallback to just the processed data
                anomaly_entry = {col: safe_convert_value(row[col]) for col in results.columns}
                anomalies.append(anomaly_entry)
    else:
        # Fallback: just use processed data
        for _, row in anomaly_logs.head(200).iterrows():
            anomaly_entry = {col: safe_convert_value(row[col]) for col in results.columns}
            anomalies.append(anomaly_entry)
    
    # Timeline
    timeline = {'timestamps': [], 'normal_counts': [], 'anomaly_counts': []}
    if 'timestamp' in results.columns:
        try:
            timeline_df = results.groupby([
                pd.Grouper(key='timestamp', freq=pandas_time_interval),  # Use converted interval
                'is_anomaly'
            ]).size().unstack(fill_value=0).reset_index()
            
            if len(timeline_df) > 500:
                timeline_df = timeline_df.iloc[::max(1, len(timeline_df)//500)]
            
            timestamps = [safe_convert_value(ts) for ts in timeline_df['timestamp']]
            normal_counts = timeline_df[False].tolist() if False in timeline_df.columns else [0] * len(timeline_df)
            anomaly_counts = timeline_df[True].tolist() if True in timeline_df.columns else [0] * len(timeline_df)
            
            timeline = {
                'timestamps': timestamps,
                'normal_counts': normal_counts,
                'anomaly_counts': anomaly_counts
            }
        except Exception as e:
            print(f"Timeline error: {e}")
    
    return {
        'total_logs': total_logs,
        'total_groups': total_groups,
        'total_anomaly_groups': total_anomaly_groups,
        'total_anomalies': total_anomalies,
        'anomaly_percentage': round(anomaly_percentage, 2),
        'attributes': attributes_dict,
        'anomalies': anomalies,
        'timeline': timeline
    }, results


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'LogAI Unified API'
    })


@app.route('/api/analyze', methods=['POST'])
def analyze_logs():
    """
    Unified Log Analysis Endpoint - Processes logs in real-time and returns all results
    
    Request Body:
    {
        "query": "*",
        "limit": 1000,
        "analyses": ["summarization", "clustering", "anomaly_detection"],
        "parsing_algorithm": "drain",
        "clustering_algorithm": "kmeans",
        "vectorization_algorithm": "tfidf",
        "anomaly_algorithm": "lof",
        "time_interval": "1min"
    }
    
    Response: All analysis results in a single response
    """
    try:
        data = request.get_json() or {}
        
        # Extract parameters
        query = data.get('query', '*')
        limit = data.get('limit', 1000)
        analyses = data.get('analyses', ['summarization', 'clustering', 'anomaly_detection'])
        
        # Algorithm parameters
        parsing_algo = data.get('parsing_algorithm', 'drain')
        sim_th = data.get('sim_th', 0.8)
        depth = data.get('depth', 4)
        clustering_algo = data.get('clustering_algorithm', 'kmeans')
        vectorization_algo = data.get('vectorization_algorithm', 'tfidf')
        anomaly_algo = data.get('anomaly_algorithm', 'lof')
        time_interval = data.get('time_interval', '1min')
        group_by_attributes = data.get('group_by_attributes', 
                                      ['level', 'labels.eventType', 'labels.severity', 'labels.operation'])
        anomaly_params = data.get('anomaly_params', {})
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        
        print(f"Analyze request - query: {query}, limit: {limit}, analyses: {analyses}")
        if start_time or end_time:
            print(f"Time range: {start_time} to {end_time}")
        
        # Fetch logs from VictoriaLogs in real-time
        logs, error_msg = fetch_logs_from_victorialogs(query=query, limit=limit, start_time=start_time, end_time=end_time)
        
        if logs is None:
            return jsonify({
                'status': 'error',
                'message': error_msg or 'Failed to fetch logs from VictoriaLogs',
                'victorialogs_url': VICTORIALOGS_BASE_URL
            }), 503
        
        if len(logs) == 0:
            return jsonify({
                'status': 'error',
                'message': 'No logs found matching the query',
                'query': query
            }), 404
        
        print(f"Fetched {len(logs)} logs, preparing DataFrame...")
        
        # Convert to DataFrame for processing (no file I/O)
        df = prepare_dataframe_from_logs(logs)
        
        if df.empty:
            return jsonify({
                'status': 'error',
                'message': 'No valid data to process'
            }), 400
        
        print(f"DataFrame prepared with {len(df)} rows, running analyses...")
        
        # Run requested analyses
        results = {}
        
        if 'summarization' in analyses:
            print("Running summarization...")
            sum_data, _ = process_summarization(df, parsing_algo, sim_th, depth)
            results['summarization'] = sum_data
        
        if 'clustering' in analyses:
            print("Running clustering...")
            clust_data, _ = process_clustering(df, parsing_algo, clustering_algo, vectorization_algo)
            results['clustering'] = clust_data
        
        if 'anomaly_detection' in analyses:
            print("Running anomaly detection...")
            anom_data, _ = process_anomaly_detection(
                df, parsing_algo, vectorization_algo, anomaly_algo, 
                time_interval, group_by_attributes, anomaly_params
            )
            results['anomaly_detection'] = anom_data
        
        print("All analyses complete!")
        
        return jsonify({
            'status': 'success',
            'data': results,
            'metadata': {
                'total_logs_fetched': len(logs),
                'total_logs_processed': len(df),
                'timestamp': datetime.now().isoformat(),
                'query': query
            }
        }), 200
        
    except Exception as e:
        print(f"Error in analyze_logs: {e}")
        import traceback
        traceback.print_exc()
        
        error_msg = str(e)
        # Provide more helpful error messages for common issues
        if 'non-fixed frequency' in error_msg or 'MonthEnds' in error_msg:
            return jsonify({
                'status': 'error',
                'message': 'Invalid time interval format',
                'details': f'The time_interval parameter "{time_interval}" caused an error. Please use formats like: 5m (5 minutes), 1h (1 hour), 30s (30 seconds), 1d (1 day).',
                'original_error': error_msg
            }), 400
        
        return jsonify({
            'status': 'error',
            'message': 'Failed to analyze logs',
            'details': error_msg
        }), 500


@app.route('/api/victorialogs/health', methods=['GET'])
@app.route('/api/victorialogs/test', methods=['GET'])
def test_victorialogs():
    """Test VictoriaLogs connectivity and health"""
    try:
        # Try multiple endpoints to check health
        session = create_retry_session(retries=2, backoff_factor=0.3)
        
        # First try metrics endpoint
        response = session.get(f"{VICTORIALOGS_BASE_URL}/metrics", timeout=5)
        response.raise_for_status()
        
        # Try a simple query to ensure query endpoint works
        test_query = "* | limit 1"
        test_response = session.get(
            VICTORIALOGS_QUERY_URL,
            params={'query': test_query},
            timeout=5
        )
        test_response.raise_for_status()
        
        return jsonify({
            'status': 'success',
            'message': 'VictoriaLogs is accessible and responding',
            'victorialogs_url': VICTORIALOGS_BASE_URL,
            'query_endpoint': VICTORIALOGS_QUERY_URL
        }), 200
        
    except requests.exceptions.ConnectionError as e:
        return jsonify({
            'status': 'error',
            'message': f'Cannot connect to VictoriaLogs at {VICTORIALOGS_BASE_URL}. Please ensure VictoriaLogs is running.',
            'victorialogs_url': VICTORIALOGS_BASE_URL,
            'error_details': str(e)
        }), 503
    
    except requests.exceptions.Timeout as e:
        return jsonify({
            'status': 'error',
            'message': 'VictoriaLogs connection timeout. Service may be overloaded.',
            'victorialogs_url': VICTORIALOGS_BASE_URL,
            'error_details': str(e)
        }), 503
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error checking VictoriaLogs health: {str(e)}',
            'victorialogs_url': VICTORIALOGS_BASE_URL,
            'error_details': str(e)
        }), 503


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
