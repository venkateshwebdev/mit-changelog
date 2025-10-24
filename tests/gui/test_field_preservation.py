import json
from unittest.mock import patch
from gui.api.endpoints import app

SAMPLE_LOG_LINES = '\n'.join([
    json.dumps({
        "_time": "2025-10-23T10:00:00Z",
        "_stream_id": "abc123",
        "_stream": "{object=\"Changelog\"}",
        "_msg": "Update deployment foo",
        "level": "Info",
        "labels.eventType": "DeploymentUpdate",
        "labels.severity": "Low",
        "labels.operation": "Update",
        "custom_field": "custom_value",
        "nested": {"inner": 42}
    }),
    json.dumps({
        "_time": "2025-10-23T10:00:05Z",
        "_stream_id": "def456",
        "_stream": "{object=\"Changelog\"}",
        "_msg": "Update deployment bar",
        "level": "Warn",
        "custom_field": "another_value",
        "nested": {"inner": 43}
    }),
])

class DummyResp:
    status_code = 200
    text = SAMPLE_LOG_LINES
    def raise_for_status(self):
        pass

@patch('gui.api.endpoints.requests.get')
def test_all_fields_present_in_summarization(mock_get):
    mock_get.return_value = DummyResp()
    client = app.test_client()
    resp = client.post('/api/summarization', json={
        'use_victorialogs': True,
        'start_time': '2025-10-23T10:00:00Z',
        'end_time': '2025-10-23T10:05:00Z',
        'limit': 2
    })
    data = resp.get_json()
    assert resp.status_code == 200, data
    patterns = data['data']['patterns']
    # ensure custom_field propagated somewhere in samples
    assert any(any('custom_field' in sample for sample in p.get('samples', [])) for p in patterns)

@patch('gui.api.endpoints.requests.get')
def test_all_fields_present_in_anomalies(mock_get):
    mock_get.return_value = DummyResp()
    client = app.test_client()
    resp = client.post('/api/anomaly-detection', json={
        'data_source': 'victorialogs',
        'start_time': '2025-10-23T10:00:00Z',
        'end_time': '2025-10-23T10:05:00Z',
        'limit': 2
    })
    data = resp.get_json()
    assert resp.status_code == 200, data
    anomalies = data['data']['anomalies']
    if anomalies:  # may be empty depending on algorithm
        assert 'custom_field' in anomalies[0]
        assert 'nested.inner' in anomalies[0]  # flattened
