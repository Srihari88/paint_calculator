# Paint Calculator - Complete Testing Setup

## Overview

The Paint Calculator is an application that calculates how many gallons of paint are required to paint multiple rooms. This project includes a Flask web application, comprehensive unit tests (67 tests), and end-to-end tests using Playwright (46 tests).

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Terminal/Command line access

## Setup Instructions

### Step 1: Create Virtual Environment

Navigate to the project root and create a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows, use: `venv\Scripts\activate`

### Step 2: Install Dependencies

Install the application and all testing dependencies:

```bash
pip install -e .
pip install -r requirements-test.txt
```

### Step 3: Install Playwright Browsers (For E2E Tests Only)

Install browser binaries needed for automated browser testing:

```bash
playwright install
```

This is a one-time setup. Skip if you only plan to run unit tests.

## Running the Application

Start the Flask application:

```bash
python paint_calculator/run.py
```

The app will be available at: `http://localhost:9200`

## Running Tests

### Quick Start - All Tests

Run both unit and E2E tests:

```bash
pytest
```

### Unit Tests Only (Recommended First)

Unit tests are fast and don't require the app running:

```bash
pytest paint_calculator/tests/test_api_units.py -v
```

**Expected result**: 67 tests pass in ~0.1 seconds

### E2E Tests Only

First, ensure the Flask app is running in another terminal (see "Running the Application" above), then:

```bash
pytest paint_calculator/tests/e2e_test_paint.py -v
```

**Expected result**: 46 tests pass in ~2-5 minutes

### Run Specific Tests

```bash
# Test a single function
pytest paint_calculator/tests/test_api_units.py::test_calculate_feet_various -v

# Run tests matching a keyword
pytest -k "calculate_feet" -v

# Run with coverage report
pytest --cov=paint_calculator --cov-report=html
```

## Test Structure

### Unit Tests (paint_calculator/tests/test_api_units.py)

67 tests covering:

- __calculate_feet()__ - Tests room dimension calculations with normal, small, zero, and extreme values
- __calculate_gallons_required()__ - Tests paint gallon calculations with various footage amounts
- __sanitize_input()__ - Tests input validation (positive, negative, invalid types)
- **API Endpoint** - Tests /api/v1/calculate with single/multiple rooms, error handling, and edge cases
- **Error Handling** - Tests that invalid inputs raise appropriate exceptions
- **Consistency** - Tests that repeated calls produce identical results

### E2E Tests (paint_calculator/tests/e2e_test_paint.py)

46 tests covering:

- **Page Navigation** - Tests moving between home, dimensions, and results pages
- **Form Input** - Tests that forms accept and submit data correctly
- **Calculations** - Tests that results displayed match actual calculations
- **Edge Cases** - Tests unusual inputs and room configurations
- **Responsive Design** - Tests layout at different screen sizes
- **API Integration** - Tests the backend API from the browser perspective

### Test Utilities (paint_calculator/tests/test_utils.py)

Helper classes for testing:

- PaintCalculations - Methods for paint calculation logic
- TestDataGenerator - Generates test data
- FormHelper - Interacts with HTML forms
- WaitHelper - Waits for page elements

## Project Structure

```ini
paint_calculator/
├── __init__.py              # Flask app initialization
├── api.py                   # API endpoints and core calculation functions
├── config.py                # Configuration
├── run.py                   # Application entry point
├── static/                  # CSS, JavaScript
├── templates/               # HTML templates
└── tests/                   # Test files
    ├── conftest.py          # Pytest fixtures
    ├── test_api_units.py    # 67 unit tests
    ├── e2e_test_paint.py    # 46 E2E tests
    └── test_utils.py        # Helper classes
```

## Common Issues and Solutions

### "ModuleNotFoundError: No module named 'paint_calculator'"

Solution: Ensure you're in the virtual environment and ran `pip install -e .`

```bash
source venv/bin/activate
pip install -e .
```

### Port 9200 Already in Use

Solution: Kill the process using the port:

```bash
# Mac/Linux
lsof -i :9200 | grep -v COMMAND | awk '{print $2}' | xargs kill -9

# Windows
netstat -ano | findstr :9200
taskkill /PID <PID> /F
```

### Connection Refused When Running E2E Tests

Solution: Make sure Flask app is running:

```bash
python paint_calculator/run.py
```

### Playwright Tests Timeout

Solution: Reinstall Playwright with dependencies:

```bash
playwright install --with-deps
```

## What Was Implemented

### Bug Fix

Fixed import error in paint_calculator/__init__.py. Changed from `app.config.from_object('config')` to `app.config.from_object('paint_calculator.config')`

### Unit Tests (67 Tests)

- __Basic calculations__: Tests for calculate_feet() function
- **Gallon requirements**: Tests for paint gallon calculations
- __Input validation__: Tests for sanitize_input() function
- **Extreme values**: Tests with very large numbers
- **Error handling**: Tests for missing/bad input
- **API endpoints**: Tests for /api/v1/calculate endpoint
- **Integration**: Roundtrip tests verifying end-to-end flows

### E2E Tests (46 Tests)

- Home page navigation and interaction
- Dimensions page form input
- Results page display and calculations
- Full user workflows
- Edge cases with unusual inputs
- Responsive design at different screen sizes
- Form validation
- API integration from browser

## Test Execution Results

```sh
paint_calculator/tests/test_api_units.py .... 67 passed in 0.11s
paint_calculator/tests/e2e_test_paint.py .... 46 passed in ~5m
```

All 113 tests pass successfully.

## Test Summary

| Test Suite | Count | Time | Requires App |
|-----------|-------|------|--------------|
| Unit Tests | 67 | ~0.1s | No |
| E2E Tests | 46 | ~2-5m | Yes |
| Total | 113 | ~3-10m | Partial |

## Running Tests Step by Step

1. **Activate virtual environment**:

```bash
source venv/bin/activate
```

2. **Run unit tests** (fast, no app needed):

```bash
pytest paint_calculator/tests/test_api_units.py -v
```

3. **Start the app** (in another terminal):

```bash
python paint_calculator/run.py
```

4. **Run E2E tests** (in the first terminal):

```bash
pytest paint_calculator/tests/e2e_test_paint.py -v
```

## Key Test Features

- **Parametrized tests** - Run same test logic with different data
- **Error testing** - Validates that invalid inputs raise appropriate exceptions
- **Edge case coverage** - Tests zero values, extreme numbers, malformed input
- **Integration tests** - Verifies complete workflows from input to output
- **Isolated tests** - Each test runs independently without side effects

## Troubleshooting

### Test fails with "Connection refused"

Ensure Flask app is running: `python paint_calculator/run.py`

### Test timeout

Increase timeout or check if app is responsive

### Module import errors

Run `pip install -e .` from project root

### Playwright browser issues

Run `playwright install --with-deps`

## Summary

## Screenshots

### Application Home Page
![Home Page](./screenshots/report1.png)

### Test Report
![Test Report](./screenshots/report2.png)

This project includes:

- ✅ Complete test coverage (113 total tests)
- ✅ Working application with no import errors
- ✅ Fast unit tests (67 tests, <1s execution time)
- ✅ Comprehensive E2E tests (46 tests covering all workflows)
- ✅ Error handling and edge case validation
- ✅ Clear, well-documented README

__To get started__: Run `pytest paint_calculator/tests/test_api_units.py -v`
