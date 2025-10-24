# Time Interval Format Fix

## Issue
When making API requests with `time_interval` parameter set to `"5m"`, the system was throwing an error:
```
"<5 * MonthEnds> is a non-fixed frequency","status":"error"
```

## Root Cause
The `time_interval` parameter (e.g., `"5m"`) was being passed directly to pandas' `pd.Grouper(freq=...)` function. Pandas interprets:
- `"m"` as **months** (MonthEnds), which is a non-fixed frequency
- `"min"` as **minutes**, which is a fixed frequency

When users specified `"5m"` meaning "5 minutes", pandas was treating it as "5 months", causing the error.

## Solution
Added a `convert_time_interval_to_pandas_freq()` function that:
1. Converts common time interval formats to pandas-compatible frequency strings
2. Maps ambiguous units to their intended meanings:
   - `m` → `min` (minutes, not months)
   - `h` → `h` (hours)
   - `s` → `s` (seconds)
   - `d` → `D` (days)
   - `w` → `W` (weeks)
   - `mo` → `ME` (month end, for actual months)

## Changes Made

### 1. Added conversion function in `gui/api/endpoints.py`:
```python
def convert_time_interval_to_pandas_freq(interval_str):
    """Convert various time interval formats to pandas-compatible frequency strings."""
    # Maps 5m → 5min, 1h → 1h, 30s → 30s, etc.
```

### 2. Updated `process_anomaly_detection()` function:
- Converts `time_interval` parameter before using it
- Uses converted interval in both `FeatureExtractorConfig` and `pd.Grouper`

```python
# Convert time interval to pandas-compatible format
pandas_time_interval = convert_time_interval_to_pandas_freq(time_interval)

# Use in configuration
feature_extractor_config=FeatureExtractorConfig(
    group_by_time=pandas_time_interval,  # Use converted interval
    ...
)

# Use in timeline generation
pd.Grouper(key='timestamp', freq=pandas_time_interval)
```

## Supported Time Interval Formats

Now supports all these formats:
- **Seconds**: `30s`, `5sec`, `10seconds`
- **Minutes**: `5m`, `1min`, `15minute`, `30minutes`
- **Hours**: `1h`, `2hr`, `3hour`, `4hours`
- **Days**: `1d`, `7day`, `14days`
- **Weeks**: `1w`, `2week`, `4weeks`
- **Months**: `1mo`, `3month`, `6months` (converted to MonthEnd)
- **Years**: `1y`, `2year`, `3years` (converted to YearEnd)

## API Request Example

Now this works correctly:
```json
{
  "query": "*object:\"Changelog\"",
  "limit": 1000,
  "analyses": ["summarization", "anomaly_detection"],
  "start_time": "2025-10-23T06:06:15.112Z",
  "end_time": "2025-10-23T10:06:15.112Z",
  "vectorization_algorithm": "word2vec",
  "anomaly_algorithm": "lof",
  "time_interval": "5m"  ← Now correctly interpreted as 5 minutes
}
```

## Testing
Created `test_time_interval_fix.py` to verify:
- Conversion logic for various formats
- Integration with pandas `pd.Grouper`
- All tests pass ✓

## Backward Compatibility
The fix maintains backward compatibility:
- If interval is already in pandas format (e.g., `"5min"`), it's used as-is
- Invalid formats fallback to `"1min"` default
- No breaking changes to existing API contracts
