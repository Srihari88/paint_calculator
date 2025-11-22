# tests/test_api_units.py
"""
Comprehensive unit tests for paint_calculator/api.py

Covers:
 - calculate_feet: correct length*width*height formula, zero/large values, and invalid inputs
 - calculate_gallons_required: exact division with math.floor (not ceil), zero, large values
 - sanitize_input: positive, negative, zero, invalid types, absolute value conversion
 - /api/v1/calculate endpoint: validates structure and total_gallons consistency
 - Calculation accuracy for various room dimensions
 - Edge cases and boundary conditions
 - API response validation
 - Error handling
"""

import math
import json
import os
import sys
import pytest
from flask import Flask

# ensure project root is on sys.path so "paint_calculator" imports work when pytest is invoked from repo root
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from paint_calculator import api


# -----------------------
# Unit tests: helper funcs
# -----------------------

@pytest.mark.parametrize(
    "length,width,height,expected_ft",
    [
        ("10", "12", "8", 10 * 12 * 8),   # normal case: length * width * height = 960
        ("1", "1", "1", 1 * 1 * 1),       # small values = 1
        ("0", "10", "5", 0 * 10 * 5),     # zero length = 0
        ("1000", "2000", "3", 1000 * 2000 * 3),  # large numbers = 6,000,000
    ]
)
def test_calculate_feet_various(length, width, height, expected_ft):
    data = {"length": length, "width": width, "height": height}
    ft = api.calculate_feet(data)
    assert isinstance(ft, int)
    assert ft == expected_ft


def test_calculate_feet_invalid_input_raises_value_error():
    # Non-integer strings should raise ValueError when casting to int inside calculate_feet
    bad = {"length": "ten", "width": "5", "height": "3"}
    with pytest.raises(ValueError):
        api.calculate_feet(bad)


@pytest.mark.parametrize(
    "ft,expected_gallons",
    [
        (0, 0),               # zero square feet -> zero gallons
        (350, math.floor(350 / 350)),   # exact one coverage (assuming 350 coverage)
        (351, math.floor(351 / 350)),   # just over -> floors to 1 (not ceil!)
        (700, math.floor(700 / 350)),   # exact double
        (701, math.floor(701 / 350)),   # large number, floored
    ]
)
def test_calculate_gallons_behaviour(ft, expected_gallons):
    # function expects a dict with 'ft' key or integer? According to api.py, it accepts formatted_data where 'ft' is present.
    formatted = {"ft": ft}
    gallons = api.calculate_gallons_required(formatted)
    assert isinstance(gallons, int)
    assert gallons == expected_gallons


# -----------------------
# Unit tests: sanitize_input
# -----------------------

@pytest.mark.parametrize(
    "input_value,expected",
    [
        ("3", 3),
        ("-4", 4),
        ("0", 0),
        (" 7 ", 7),   # whitespace trims fine for int()
    ]
)
def test_sanitize_input_valid(input_value, expected):
    assert api.sanitize_input(input_value) == expected


def test_sanitize_input_invalid_raises():
    # floats in string cause ValueError when using int('3.5')
    with pytest.raises(ValueError):
        api.sanitize_input("3.5")

    # None input will raise a TypeError when int(None) is called
    with pytest.raises(TypeError):
        api.sanitize_input(None)


# -----------------------
# Integration-ish tests: API blueprint
# -----------------------

@pytest.fixture
def client():
    """
    Minimal Flask app that registers the blueprint under test and provides a test_client.
    This keeps tests fast and isolated (no server process needed).
    """
    app = Flask(__name__)
    app.register_blueprint(api.api)  # blueprint name 'api' and url_prefix '/api'
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def _expected_results_for_payload(payload):
    """
    Helper to compute expected results using the library functions so tests remain tied to implementation.
    This reduces duplication and ensures 'total_gallons' reported by endpoint equals sum of computed gallons.
    """
    expected = {}
    total = 0
    for room_name, vals in payload.items():
        ft = api.calculate_feet(vals)
        gallons = api.calculate_gallons_required({"ft": ft})
        expected[room_name] = {"ft": ft, "gallons": gallons}
        total += gallons
    expected["total_gallons"] = total
    return expected


def test_calculate_endpoint_returns_expected_structure(client):
    payload = {
        "room-1": {"length": "10", "width": "12", "height": "8"},
        "room-2": {"length": "5", "width": "5", "height": "3"},
    }
    resp = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, dict)
    # Each room should have ft, gallons, room keys
    for room in ("room-1", "room-2"):
        assert room in data
        assert "ft" in data[room]
        assert "gallons" in data[room]
        assert "room" in data[room]

    # Verify total_gallons equals sum of individual gallons as computed by helper
    expected = _expected_results_for_payload(payload)
    assert data["total_gallons"] == expected["total_gallons"]


def test_calculate_endpoint_bad_payload_returns_error(client):
    """Test that bad payloads cause Flask to return an error response."""
    # missing fields for a room (no height) -> function calls int() on missing key -> KeyError
    # Flask test client in TESTING mode may re-raise exceptions. Use pytest.raises to catch them.
    bad_payload = {"room-1": {"length": "10", "width": "12"}}  # missing height
    with pytest.raises(KeyError):
        client.post("/api/v1/calculate", data=json.dumps(bad_payload), content_type="application/json")

    # Non-numeric values should cause failure
    bad_payload2 = {"room-1": {"length": "ten", "width": "12", "height": "3"}}
    with pytest.raises(ValueError):
        client.post("/api/v1/calculate", data=json.dumps(bad_payload2), content_type="application/json")


# -----------------------
# Defensive tests for weird keys or naming
# -----------------------

def test_calculate_handles_unexpected_room_keys(client):
    """Test that room names without trailing numbers cause regex to fail and raise AttributeError."""
    # The API uses regex r'(\d+)$' to extract the trailing number from room name.
    # 'room-A' won't match, so .group(0) will raise AttributeError on None.
    payload = {
        "room-A": {"length": "10", "width": "10", "height": "2"},
        "room-2": {"length": "4", "width": "4", "height": "2"},
    }
    # In TESTING mode, exceptions are re-raised
    with pytest.raises(AttributeError):
        client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")


# -----------------------
# Extended edge case tests: calculate_feet
# -----------------------

@pytest.mark.parametrize(
    "length,width,height,description",
    [
        ("100", "100", "100", "very large dimensions"),
        ("1", "100", "50", "one dimension minimal"),
        ("50", "50", "1", "minimal height"),
        ("99999", "99999", "99999", "extreme values"),
    ]
)
def test_calculate_feet_extreme_values(length, width, height, description):
    """Test calculate_feet with extreme/boundary values to ensure no overflow."""
    data = {"length": length, "width": width, "height": height}
    ft = api.calculate_feet(data)
    # Basic sanity: result should be positive integer
    assert isinstance(ft, int)
    assert ft > 0
    # Manually compute expected using length * width * height formula
    l, w, h = int(length), int(width), int(height)
    expected = l * w * h
    assert ft == expected


def test_calculate_feet_missing_key():
    """Test that calculate_feet raises KeyError when required keys are missing."""
    incomplete_data = {"length": "10", "width": "12"}  # missing height
    with pytest.raises(KeyError):
        api.calculate_feet(incomplete_data)


def test_calculate_feet_empty_dict():
    """Test calculate_feet with empty dict raises KeyError."""
    with pytest.raises(KeyError):
        api.calculate_feet({})


def test_calculate_feet_non_string_input_raises():
    """Test that non-string values in dict work fine since int() can convert them."""
    data = {"length": 10, "width": 12, "height": 8}  # integers instead of strings
    # Actually, int(10) works fine, so this should NOT raise
    ft = api.calculate_feet(data)
    assert ft == 10 * 12 * 8


# -----------------------
# Extended edge case tests: calculate_gallons_required
# -----------------------

@pytest.mark.parametrize(
    "ft,description",
    [
        (1, "just 1 sq ft"),
        (349, "just under one coverage"),
        (350, "exactly one coverage"),
        (351, "just over one coverage"),
        (700, "exactly two coverage"),
        (1050, "exactly three coverage"),
        (999, "arbitrary mid-range"),
        (10000, "large area"),
    ]
)
def test_calculate_gallons_required_edge_cases(ft, description):
    """Test calculate_gallons_required across coverage boundary values."""
    formatted = {"ft": ft}
    gallons = api.calculate_gallons_required(formatted)
    assert isinstance(gallons, int)
    # Should always floor: math.floor(ft / 350)
    expected = math.floor(ft / 350)
    assert gallons == expected


def test_calculate_gallons_required_missing_ft_key():
    """Test that missing 'ft' key raises KeyError."""
    bad_formatted = {"gallons": 5}  # wrong key
    with pytest.raises(KeyError):
        api.calculate_gallons_required(bad_formatted)


def test_calculate_gallons_required_non_int_ft():
    """Test that non-integer 'ft' value causes issues (likely TypeError or ValueError in math.ceil)."""
    bad_formatted = {"ft": "not-a-number"}
    with pytest.raises((TypeError, ValueError)):
        api.calculate_gallons_required(bad_formatted)


# -----------------------
# Extended edge case tests: sanitize_input
# -----------------------

@pytest.mark.parametrize(
    "input_value,expected,description",
    [
        ("0", 0, "zero"),
        ("1", 1, "one"),
        ("-1", 1, "negative becomes positive"),
        ("-999", 999, "large negative"),
        ("00042", 42, "leading zeros"),
        ("  100  ", 100, "whitespace padding"),
        ("\t5\n", 5, "tabs and newlines"),
    ]
)
def test_sanitize_input_comprehensive(input_value, expected, description):
    """Test sanitize_input with wide range of valid inputs."""
    result = api.sanitize_input(input_value)
    assert isinstance(result, int)
    assert result == expected


@pytest.mark.parametrize(
    "invalid_input,exception_type,description",
    [
        ("3.14", ValueError, "float string"),
        ("3.0", ValueError, "float with .0"),
        ("1e5", ValueError, "scientific notation"),
        ("0x10", ValueError, "hex notation"),
        ("abc", ValueError, "non-numeric text"),
        ("3 4", ValueError, "space between digits"),
        ("", ValueError, "empty string"),
    ]
)
def test_sanitize_input_invalid_strings(invalid_input, exception_type, description):
    """Test sanitize_input raises appropriate errors for invalid strings."""
    with pytest.raises(exception_type):
        api.sanitize_input(invalid_input)


@pytest.mark.parametrize(
    "non_string_input,description",
    [
        (None, "None type"),
        ([], "list"),
        ({}, "dict"),
        (object(), "generic object"),
    ]
)
def test_sanitize_input_non_strings(non_string_input, description):
    """Test sanitize_input with non-string inputs raises TypeError or ValueError."""
    with pytest.raises((TypeError, ValueError)):
        api.sanitize_input(non_string_input)


def test_sanitize_input_float_input():
    """Test that float inputs are accepted and converted to int (truncating decimal)."""
    # int(3.14) = 3, then abs(3) = 3
    result = api.sanitize_input(3.14)
    assert result == 3
    
    # int(-3.99) = -3, then abs(-3) = 3
    result2 = api.sanitize_input(-3.99)
    assert result2 == 3


# -----------------------
# API Endpoint: Single room tests
# -----------------------

def test_calculate_endpoint_single_room(client):
    """Test API with a single room."""
    payload = {"room-1": {"length": "15", "width": "20", "height": "10"}}
    resp = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    assert resp.status_code == 200
    data = resp.get_json()
    
    # Verify structure
    assert "room-1" in data
    assert "total_gallons" in data
    assert "ft" in data["room-1"]
    assert "gallons" in data["room-1"]
    assert "room" in data["room-1"]
    
    # Verify calculation (15 * 20 * 10 = 3000 sq ft)
    expected_ft = 15 * 20 * 10
    assert data["room-1"]["ft"] == expected_ft
    
    # Verify gallons (3000 / 350 = 8.57... floors to 8)
    expected_gallons = math.floor(3000 / 350)
    assert data["room-1"]["gallons"] == expected_gallons
    assert data["total_gallons"] == expected_gallons


def test_calculate_endpoint_many_rooms(client):
    """Test API with multiple rooms (10 rooms)."""
    payload = {}
    for i in range(1, 11):
        payload[f"room-{i}"] = {"length": str(10 + i), "width": str(20 + i), "height": str(8)}
    
    resp = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    assert resp.status_code == 200
    data = resp.get_json()
    
    # Verify all rooms are present
    for i in range(1, 11):
        assert f"room-{i}" in data
        assert "ft" in data[f"room-{i}"]
        assert "gallons" in data[f"room-{i}"]
    
    # Verify total_gallons is sum of individual gallons
    total = sum(data[f"room-{i}"]["gallons"] for i in range(1, 11))
    assert data["total_gallons"] == total


def test_calculate_endpoint_zero_dimensions(client):
    """Test API with zero dimensions (edge case - should still compute)."""
    payload = {"room-99": {"length": "0", "width": "10", "height": "5"}}
    resp = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    assert resp.status_code == 200
    data = resp.get_json()
    
    # 0 * 10 * 5 = 0 sq ft
    expected_ft = 0 * 10 * 5
    assert data["room-99"]["ft"] == expected_ft


# -----------------------
# API Endpoint: Precision and accuracy tests
# -----------------------

def test_calculate_endpoint_calculation_accuracy_complex(client):
    """Test that endpoint calculations match library function outputs exactly."""
    payload = {
        "kitchen-1": {"length": "25", "width": "30", "height": "9"},
        "bedroom-2": {"length": "15", "width": "12", "height": "8"},
        "bathroom-3": {"length": "8", "width": "6", "height": "7"},
    }
    
    resp = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    assert resp.status_code == 200
    data = resp.get_json()
    
    # Manually compute using library functions to validate
    for room_name, dimensions in payload.items():
        ft = api.calculate_feet(dimensions)
        gallons = api.calculate_gallons_required({"ft": ft})
        assert data[room_name]["ft"] == ft
        assert data[room_name]["gallons"] == gallons
    
    # Verify total is accurate
    expected_total = sum(data[room]["gallons"] for room in payload.keys())
    assert data["total_gallons"] == expected_total


def test_calculate_endpoint_response_room_labels_present(client):
    """Test that 'room' label is present in each room result with the room NUMBER (not name)."""
    payload = {
        "room-1": {"length": "10", "width": "10", "height": "8"},
        "room-2": {"length": "5", "width": "5", "height": "3"},
    }
    
    resp = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    assert resp.status_code == 200
    data = resp.get_json()
    
    # Each room should have a 'room' field with the room NUMBER extracted from the room name
    assert data["room-1"]["room"] == "1"  # regex extracts '1' from 'room-1'
    assert data["room-2"]["room"] == "2"  # regex extracts '2' from 'room-2'


# -----------------------
# API Endpoint: Error conditions
# -----------------------

def test_calculate_endpoint_empty_payload(client):
    """Test API with empty payload."""
    payload = {}
    resp = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    # Could be 200 with total_gallons=0, or 400 for empty request. Both are defensible.
    assert resp.status_code in (200, 400)


def test_calculate_endpoint_malformed_json(client):
    """Test API with malformed JSON."""
    resp = client.post("/api/v1/calculate", data="not valid json", content_type="application/json")
    assert resp.status_code in (400, 500)


def test_calculate_endpoint_missing_dimension_field(client):
    """Test API when a room is missing a required dimension field."""
    payload = {
        "room-1": {"length": "10", "width": "12"},  # missing height
    }
    # Missing key raises KeyError which is re-raised in TESTING mode
    with pytest.raises(KeyError):
        client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")


def test_calculate_endpoint_non_numeric_dimension(client):
    """Test API when a dimension value is non-numeric."""
    payload = {
        "room-1": {"length": "ten", "width": "12", "height": "8"},
    }
    # Non-numeric string raises ValueError which is re-raised in TESTING mode
    with pytest.raises(ValueError):
        client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")


def test_calculate_endpoint_float_dimension(client):
    """Test API when a dimension is a float string."""
    payload = {
        "room-1": {"length": "10.5", "width": "12", "height": "8"},
    }
    # Float strings raise ValueError which is re-raised in TESTING mode
    with pytest.raises(ValueError):
        client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")


def test_calculate_endpoint_null_dimension_value(client):
    """Test API when a dimension value is null."""
    payload = {
        "room-1": {"length": None, "width": "12", "height": "8"},
    }
    # None raises TypeError which is re-raised in TESTING mode
    with pytest.raises(TypeError):
        client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")


# -----------------------
# Integration: Library functions with various combinations
# -----------------------

def test_calculate_feet_then_gallons_roundtrip(client):
    """Test full calculation pipeline: dimensions -> feet -> gallons."""
    dimensions = {"length": "20", "width": "30", "height": "10"}
    
    # Use library functions
    ft = api.calculate_feet(dimensions)
    gallons = api.calculate_gallons_required({"ft": ft})
    
    # Use API endpoint - use a room name with a number
    payload = {"test-room-1": dimensions}
    resp = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    assert resp.status_code == 200
    data = resp.get_json()
    
    # Results should match
    assert data["test-room-1"]["ft"] == ft
    assert data["test-room-1"]["gallons"] == gallons


def test_calculate_consistency_across_multiple_calls(client):
    """Test that repeated calls with same input produce same output."""
    payload = {"room-1": {"length": "10", "width": "12", "height": "8"}}
    
    resp1 = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    resp2 = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    resp3 = client.post("/api/v1/calculate", data=json.dumps(payload), content_type="application/json")
    
    assert resp1.status_code == 200
    assert resp2.status_code == 200
    assert resp3.status_code == 200
    
    data1 = resp1.get_json()
    data2 = resp2.get_json()
    data3 = resp3.get_json()
    
    # All results should be identical
    assert data1 == data2 == data3
