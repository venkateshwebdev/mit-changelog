# Time Interval Fix - Complete Guide

## Problem Summary

When sending API requests with `time_interval` values like `"5m"`, `"1m"`, `"10s"`, the system was throwing an error:

```json
{
    "error": "Failed to analyze logs",
    "details": "{\"message\":\"<5 * MonthEnds> is a non-fixed frequency\",\"status\":\"error\"}\n",
    "status": 500
}
```

## Root Cause Analysis

### The Error Chain:

1. **Frontend** sends: `"time_interval": "5m"` (meaning 5 minutes)
2. **API Endpoint** receives: `"5m"` and passes to `process_anomaly_detection()`
3. **FeatureExtractorConfig** gets: `group_by_time="5m"`
4. **FeatureExtractor** calls: `.dt.floor(freq="5m")` at line 259
5. **Pandas interprets**: `"5m"` as "5 MonthEnds" (not "5 minutes")
6. **Error thrown**: "MonthEnds is a non-fixed frequency"

### Why This Happens:

Pandas datetime frequency notation:
- `"m"` = **MonthEnd** (variable, non-fixed)
- `"min"` or `"T"` = **Minutes** (fixed)
- `"s"` or `"S"` = **Seconds** (fixed)  
- `"h"` or `"H"` = **Hours** (fixed)
- `"d"` or `"D"` = **Days** (fixed)

## The Solution

Added a conversion function that translates user-friendly time formats to pandas-compatible ones:

### 1. New Function: `convert_time_interval_to_pandas_freq()`

Located in: `gui/api/endpoints.py` (lines 253-317)

```python
def convert_time_interval_to_pandas_freq(interval_str):
    """
    Convert various time interval formats to pandas-compatible frequency strings.
    
    Examples:
        '5m' → '5min'  # 5 minutes
        '1h' → '1h'    # 1 hour  
        '30s' → '30s'  # 30 seconds
        '1d' → '1D'    # 1 day
    """
```

### 2. Applied in `process_anomaly_detection()`

Located in: `gui/api/endpoints.py` (lines 529-530)

```python
# Convert time interval to pandas-compatible format
pandas_time_interval = convert_time_interval_to_pandas_freq(time_interval)
print(f"Converted time_interval '{time_interval}' to pandas frequency '{pandas_time_interval}'")
```

### 3. Used in Configuration

```python
feature_extractor_config=FeatureExtractorConfig(
    group_by_time=pandas_time_interval,  # ← Uses converted interval
    group_by_category=group_by_attributes
)
```

### 4. Enhanced Error Handling

Added specific error detection and helpful messages for time interval errors.

## Supported Formats

### From Frontend (User-Friendly):
- **Seconds**: `1s`, `10s`, `30s`, `5sec`, `10seconds`
- **Minutes**: `1m`, `5m`, `10m`, `15min`, `30minutes`
- **Hours**: `1h`, `2h`, `6h`, `12hr`, `24hours`
- **Days**: `1d`, `7d`, `14days`
- **Weeks**: `1w`, `2w`, `4weeks`

### Converted To (Pandas-Compatible):
- `1s` → `1s`
- `5m` → `5min` ✓ (This was the fix!)
- `1h` → `1h`
- `1d` → `1D`
- `1w` → `1W`

## Testing

### 1. Unit Test

Run the conversion test:

```bash
cd /Users/venkatesh/Desktop/mit/logai
python3 test_time_interval_fix.py
```

Expected output:
```
✓ PASS: '5m' -> '5min' (expected: '5min')
✓ SUCCESS: Grouping worked! Got 20 groups
✓ All tests PASSED!
```

### 2. API Integration Test

Make sure your API server is running, then:

```bash
python3 test_api_time_interval.py
```

This will test the full API with `time_interval="5m"`.

### 3. Manual Frontend Test

Send this request from your frontend:

```json
{
  "query": "*object:\"Changelog\"",
  "limit": 1000,
  "analyses": ["summarization", "anomaly_detection"],
  "start_time": "2025-10-23T06:06:15.112Z",
  "end_time": "2025-10-23T10:06:15.112Z",
  "vectorization_algorithm": "word2vec",
  "anomaly_algorithm": "lof",
  "time_interval": "5m"  ← Should work now!
}
```

## How to Verify the Fix is Working

### Check Server Logs

When the API processes a request, you should see:

```
Converted time_interval '5m' to pandas frequency '5min'
```

### Successful Response

Instead of the MonthEnds error, you should get:

```json
{
  "status": "success",
  "data": {
    "anomaly_detection": {
      "total_logs": ...,
      "total_anomalies": ...,
      ...
    }
  }
}
```

### If Error Still Occurs

1. **Restart the API server** - Make sure you're running the updated code
2. **Check imports** - Ensure the conversion function is properly defined
3. **Verify the flow** - Add print statements to trace the time_interval value
4. **Check logs** - Look for the "Converted time_interval..." message

## Files Modified

1. **`gui/api/endpoints.py`**
   - Added `convert_time_interval_to_pandas_freq()` function (line 253)
   - Updated `process_anomaly_detection()` to use conversion (line 529)
   - Enhanced error handling in `analyze_logs()` endpoint (line 794)

2. **`test_time_interval_fix.py`** (NEW)
   - Unit tests for time interval conversion
   - Validates pandas compatibility

3. **`test_api_time_interval.py`** (NEW)
   - Integration test for full API flow
   - Tests actual API endpoint with 5m interval

4. **`TIME_INTERVAL_FIX.md`** (Documentation)
   - Explains the issue and solution

## Backward Compatibility

✅ **Fully backward compatible:**
- If `time_interval` is already in pandas format (e.g., `"5min"`), it's used as-is
- Invalid formats fallback to `"1min"` default
- No changes to API request/response structure
- Works with all existing frontend code

## Next Steps for Frontend

You can continue sending these user-friendly formats from the frontend:
- `1s`, `10s`, `30s` for seconds
- `1m`, `5m`, `10m`, `15m`, `30m` for minutes
- `1h`, `2h`, `6h`, `12h` for hours
- `1d`, `7d` for days

The backend will automatically convert them to pandas-compatible formats! 🎉
