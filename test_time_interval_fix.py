#!/usr/bin/env python3
"""
Test script to verify time interval conversion fix
"""

import sys
import re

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


def test_conversion():
    """Test various time interval formats"""
    test_cases = [
        ('5m', '5min'),
        ('1h', '1h'),
        ('30s', '30s'),
        ('1d', '1D'),
        ('2w', '2W'),
        ('1min', '1min'),  # Already correct
        ('10minutes', '10min'),
        ('3hours', '3h'),
        ('7days', '7D'),
        ('invalid', '1min'),  # Should fallback to default
    ]
    
    print("Testing time interval conversion:")
    print("-" * 60)
    
    all_passed = True
    for input_val, expected in test_cases:
        result = convert_time_interval_to_pandas_freq(input_val)
        status = "✓ PASS" if result == expected else "✗ FAIL"
        if result != expected:
            all_passed = False
        print(f"{status}: '{input_val}' -> '{result}' (expected: '{expected}')")
    
    print("-" * 60)
    
    # Test with pandas to ensure it works
    try:
        import pandas as pd
        print("\nTesting with pandas pd.Grouper:")
        print("-" * 60)
        
        # Create sample data
        dates = pd.date_range('2025-01-01', periods=100, freq='1min')
        df = pd.DataFrame({'timestamp': dates, 'value': range(100)})
        
        # Test the problematic case that was failing
        test_interval = '5m'
        converted = convert_time_interval_to_pandas_freq(test_interval)
        print(f"Testing interval '{test_interval}' converted to '{converted}':")
        
        try:
            grouped = df.groupby(pd.Grouper(key='timestamp', freq=converted)).size()
            print(f"✓ SUCCESS: Grouping worked! Got {len(grouped)} groups")
        except Exception as e:
            print(f"✗ FAILED: {e}")
            all_passed = False
    
    except ImportError:
        print("\nSkipping pandas test (pandas not installed)")
    
    print("-" * 60)
    if all_passed:
        print("✓ All tests PASSED!")
        return 0
    else:
        print("✗ Some tests FAILED!")
        return 1


if __name__ == '__main__':
    sys.exit(test_conversion())
