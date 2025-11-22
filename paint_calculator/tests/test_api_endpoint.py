# tests/test_api_endpoint.py
import json
import pytest

from paint_calculator import api
from flask import Flask

@pytest.fixture
def client():
    # create a minimal app and register the blueprint
    app = Flask(__name__)
    app.register_blueprint(api.api)
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c

def test_calculate_endpoint_happy_path(client):
    payload = {
        "room-1": {"length": "10", "width": "12", "height": "8"},
        "room-2": {"length": "5", "width": "5", "height": "3"}
    }
    resp = client.post('/api/v1/calculate', data=json.dumps(payload), content_type='application/json')
    assert resp.status_code == 200
    data = resp.get_json()
    # check keys exist
    assert 'room-1' in data
    assert 'ft' in data['room-1']
    assert 'gallons' in data['room-1']
    assert 'total_gallons' in data

def test_calculate_endpoint_bad_input(client):
    # missing height should raise a ValueError inside calculate_feet -> 500 or 400? Expect 500 or 400-level
    bad_payload = {"room-1": {"length": "10", "width": "12"}}
    resp = client.post('/api/v1/calculate', data=json.dumps(bad_payload), content_type='application/json')
    # The app currently will likely cause a KeyError -> we assert a 500 (server error) so failures are detected
    assert resp.status_code in (400, 500)
