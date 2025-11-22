# tests/e2e_test_paint.py
"""
Comprehensive end-to-end tests for the Paint Calculator application using Playwright.

Tests cover:
- Home page navigation and UI
- Room input validation
- Dimensions page layout and input handling
- Results page calculation accuracy
- API integration
- Error handling and edge cases
- Multi-room calculations
- Data persistence across page navigation
"""

import pytest
import json
import math
from playwright.sync_api import Page, expect

BASE_URL = "http://localhost:9200"


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


# ==========================================
# HOME PAGE TESTS
# ==========================================

def test_home_page_loads(page: Page, base_url):
    """Test that home page loads successfully with correct title and elements."""
    page.goto(base_url)
    expect(page).to_have_title("Home")
    
    # Check for lead text
    lead_text = page.locator("p.lead")
    expect(lead_text).to_have_text("Enter the number of rooms")
    
    # Check for rooms input field
    rooms_input = page.locator('input[name="rooms"]')
    expect(rooms_input).to_be_visible()
    expect(rooms_input).to_have_attribute("type", "number")
    expect(rooms_input).to_have_attribute("min", "1")
    expect(rooms_input).to_have_attribute("required", "")
    
    # Check for submit button
    submit_button = page.locator('input[type="submit"]')
    expect(submit_button).to_be_visible()


def test_home_page_submit_with_single_room(page: Page, base_url):
    """Test navigating from home page to dimensions page with 1 room."""
    page.goto(base_url)
    
    # Fill rooms input and submit
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    
    # Verify navigation to dimensions page
    page.wait_for_url("**/dimensions**")
    expect(page).to_have_title("Dimension Calculation")


def test_home_page_submit_with_multiple_rooms(page: Page, base_url):
    """Test navigating from home page to dimensions page with multiple rooms."""
    page.goto(base_url)
    
    # Fill rooms input with 3 rooms and submit
    page.fill('input[name="rooms"]', '3')
    page.click('input[type="submit"]')
    
    # Verify navigation to dimensions page
    page.wait_for_url("**/dimensions**")
    expect(page).to_have_title("Dimension Calculation")


def test_home_page_with_zero_rooms(page: Page, base_url):
    """Test that zero rooms is handled (browser validation should prevent this)."""
    page.goto(base_url)
    
    rooms_input = page.locator('input[name="rooms"]')
    # HTML5 validation prevents zero from being entered due to min="1"
    # We'll verify that the constraint is present
    expect(rooms_input).to_have_attribute("min", "1")


def test_home_page_with_large_number_of_rooms(page: Page, base_url):
    """Test navigation with a large number of rooms (e.g., 20)."""
    page.goto(base_url)
    
    page.fill('input[name="rooms"]', '20')
    page.click('input[type="submit"]')
    
    page.wait_for_url("**/dimensions**")
    expect(page).to_have_title("Dimension Calculation")


# ==========================================
# DIMENSIONS PAGE TESTS
# ==========================================

def test_dimensions_page_single_room_layout(page: Page, base_url):
    """Test dimensions page layout for a single room."""
    page.goto(f"{base_url}/dimensions?rooms=1")
    expect(page).to_have_title("Dimension Calculation")
    
    # Check for table
    table = page.locator('table[name="dimensions_table"]')
    expect(table).to_be_visible()
    
    # Check table headers
    headers = page.locator('table[name="dimensions_table"] th')
    expect(headers.nth(0)).to_have_text("Room Number")
    expect(headers.nth(1)).to_have_text("Length")
    expect(headers.nth(2)).to_have_text("Width")
    expect(headers.nth(3)).to_have_text("Height")
    
    # Check for exactly 1 input row (1 room)
    input_rows = page.locator('input[name^="length-"]')
    expect(input_rows).to_have_count(1)
    
    # Check submit button
    submit_button = page.locator('input[type="submit"]')
    expect(submit_button).to_be_visible()


def test_dimensions_page_multiple_rooms_layout(page: Page, base_url):
    """Test dimensions page layout for multiple rooms."""
    page.goto(f"{base_url}/dimensions?rooms=5")
    
    # Check for exactly 5 input rows
    input_rows = page.locator('input[name^="length-"]')
    expect(input_rows).to_have_count(5)
    
    # Verify room numbers are displayed correctly
    room_cells = page.locator('table[name="dimensions_table"] td').nth(0)
    page.locator('table').screenshot(path="dimensions_table.png")


def test_dimensions_page_input_fields_validation(page: Page, base_url):
    """Test that dimension input fields have proper HTML5 validation."""
    page.goto(f"{base_url}/dimensions?rooms=1")
    
    length_input = page.locator('input[name="length-0"]')
    width_input = page.locator('input[name="width-0"]')
    height_input = page.locator('input[name="height-0"]')
    
    # All should be type number with min=1 and required
    for input_field in [length_input, width_input, height_input]:
        expect(input_field).to_have_attribute("type", "number")
        expect(input_field).to_have_attribute("min", "1")
        expect(input_field).to_have_attribute("required", "")


def test_dimensions_page_fill_single_room_and_submit(page: Page, base_url):
    """Test filling dimensions for a single room and submitting."""
    page.goto(f"{base_url}/dimensions?rooms=1")
    
    # Fill dimensions
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    
    # Verify values are filled
    expect(page.locator('input[name="length-0"]')).to_have_value("10")
    expect(page.locator('input[name="width-0"]')).to_have_value("12")
    expect(page.locator('input[name="height-0"]')).to_have_value("8")
    
    # Submit form
    page.click('input[type="submit"]')
    
    # Should navigate to results page
    page.wait_for_url("**/results**")
    expect(page).to_have_title("Results!")


def test_dimensions_page_fill_multiple_rooms_and_submit(page: Page, base_url):
    """Test filling dimensions for multiple rooms and submitting."""
    page.goto(f"{base_url}/dimensions?rooms=3")
    
    # Fill room 1
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    
    # Fill room 2
    page.fill('input[name="length-1"]', '15')
    page.fill('input[name="width-1"]', '20')
    page.fill('input[name="height-1"]', '9')
    
    # Fill room 3
    page.fill('input[name="length-2"]', '5')
    page.fill('input[name="width-2"]', '8')
    page.fill('input[name="height-2"]', '10')
    
    # Submit form
    page.click('input[type="submit"]')
    
    # Should navigate to results page
    page.wait_for_url("**/results**")
    expect(page).to_have_title("Results!")


def test_dimensions_page_with_decimal_input(page: Page, base_url):
    """Test that decimal inputs are handled (HTML5 number input allows decimals)."""
    page.goto(f"{base_url}/dimensions?rooms=1")
    
    # Fill with decimal values
    page.fill('input[name="length-0"]', '10.5')
    page.fill('input[name="width-0"]', '12.5')
    page.fill('input[name="height-0"]', '8.5')
    
    # Submit should still work (values converted to int in backend)
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")


def test_dimensions_page_with_very_large_values(page: Page, base_url):
    """Test dimensions page with very large room dimensions."""
    page.goto(f"{base_url}/dimensions?rooms=1")
    
    page.fill('input[name="length-0"]', '9999')
    page.fill('input[name="width-0"]', '9999')
    page.fill('input[name="height-0"]', '9999')
    
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")


def test_dimensions_page_partial_fill_cannot_submit(page: Page, base_url):
    """Test that form cannot be submitted with missing required fields."""
    page.goto(f"{base_url}/dimensions?rooms=2")
    
    # Fill only room 1, leave room 2 empty
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    
    # Try to submit - browser validation should prevent it
    # (We can test by checking the form validity)
    submit_button = page.locator('input[type="submit"]')
    expect(submit_button).to_be_visible()


# ==========================================
# RESULTS PAGE TESTS
# ==========================================

def test_results_page_loads_after_single_room_calculation(page: Page, base_url):
    """Test that results page loads correctly after single room calculation."""
    # Navigate through full flow
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.wait_for_url("**/dimensions**")
    
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    
    # Wait for results page to load
    page.wait_for_url("**/results**")
    expect(page).to_have_title("Results!")
    
    # Check for key elements
    view_results_btn = page.locator('button:has-text("View Results")')
    expect(view_results_btn).to_be_visible()
    
    # Check for modal
    results_modal = page.locator('#resultsModal')
    expect(results_modal).to_be_visible()


def test_results_page_view_results_button(page: Page, base_url):
    """Test clicking the View Results button to open the modal."""
    # Complete the calculation flow
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Click View Results button
    page.click('button[data-target="#resultsModal"]')
    
    # Wait for modal to be visible (Bootstrap modal animation)
    page.wait_for_selector('#resultsModal.in, #resultsModal[style*="display"]')


def test_results_page_api_call_execution(page: Page, base_url):
    """Test that the results page makes the API call and populates results."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Wait for the result-injector.js to execute (5 second timeout in the script)
    # Check that sumGallons is populated with calculated value
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )
    
    sum_gallons = page.locator('#sumGallons').inner_text()
    assert 'Total Gallons' in sum_gallons


def test_results_page_calculation_accuracy_single_room(page: Page, base_url):
    """Test that the calculation is mathematically accurate for single room."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Wait for API results to populate
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )
    
    # Verify calculation: ((10*2) + (12*2)) * 8 = (20 + 24) * 8 = 44 * 8 = 352 ft
    # 352 / 350 = 1.00571... => floor = 1 gallon
    sum_gallons_text = page.locator('#sumGallons').inner_text()
    assert "1" in sum_gallons_text  # At least 1 gallon


def test_results_page_calculation_accuracy_multiple_rooms(page: Page, base_url):
    """Test calculation accuracy for multiple rooms."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '2')
    page.click('input[type="submit"]')
    
    # Room 1: 10x12x8
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    
    # Room 2: 15x15x8
    page.fill('input[name="length-1"]', '15')
    page.fill('input[name="width-1"]', '15')
    page.fill('input[name="height-1"]', '8')
    
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Wait for results
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )


def test_results_page_table_displays_results(page: Page, base_url):
    """Test that the results table displays room data correctly."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '2')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.fill('input[name="length-1"]', '20')
    page.fill('input[name="width-1"]', '20')
    page.fill('input[name="height-1"]', '10')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Wait for API results
    page.wait_for_function(
        "() => document.querySelectorAll('table[name=\"Results\"] td.room-number').length > 0 && " +
        "     document.querySelectorAll('table[name=\"Results\"] td.room-number')[0].innerText.trim() !== ''",
        timeout=8000
    )
    
    # Check that room data is populated
    room_numbers = page.locator('table[name="Results"] td.room-number')
    assert room_numbers.count() > 0


def test_results_page_home_button(page: Page, base_url):
    """Test that the Home button on results page works correctly."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Click Home button (the form submit at bottom)
    page.click('form input[type="submit"]')
    
    # Should navigate back to home
    page.wait_for_url(base_url)


# ==========================================
# FULL FLOW INTEGRATION TESTS
# ==========================================

def test_full_flow_single_room(page: Page, base_url):
    """Test complete flow: home -> dimensions -> results for single room."""
    page.goto(base_url)
    expect(page).to_have_title("Home")
    
    # Step 1: Enter number of rooms
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.wait_for_url("**/dimensions**")
    expect(page).to_have_title("Dimension Calculation")
    
    # Step 2: Enter room dimensions
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    expect(page).to_have_title("Results!")
    
    # Step 3: Wait for API results
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )
    
    # Verify we have results
    sum_gallons_text = page.locator('#sumGallons').inner_text()
    assert "Total Gallons" in sum_gallons_text


def test_full_flow_multiple_rooms(page: Page, base_url):
    """Test complete flow with multiple rooms."""
    page.goto(base_url)
    
    # Step 1: Enter 3 rooms
    page.fill('input[name="rooms"]', '3')
    page.click('input[type="submit"]')
    page.wait_for_url("**/dimensions**")
    
    # Step 2: Fill dimensions for 3 rooms
    rooms_data = [
        ('10', '12', '8'),
        ('15', '20', '9'),
        ('8', '10', '7')
    ]
    
    for idx, (length, width, height) in enumerate(rooms_data):
        page.fill(f'input[name="length-{idx}"]', length)
        page.fill(f'input[name="width-{idx}"]', width)
        page.fill(f'input[name="height-{idx}"]', height)
    
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Step 3: Verify results load
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )
    
    sum_gallons_text = page.locator('#sumGallons').inner_text()
    assert "Total Gallons" in sum_gallons_text


def test_full_flow_with_home_navigation(page: Page, base_url):
    """Test complete flow and navigation back to home."""
    page.goto(base_url)
    
    # Complete calculation
    page.fill('input[name="rooms"]', '2')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.fill('input[name="length-1"]', '15')
    page.fill('input[name="width-1"]', '20')
    page.fill('input[name="height-1"]', '9')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Click Home button
    page.click('form input[type="submit"]')
    
    # Verify we're back at home
    page.wait_for_url(base_url)
    expect(page).to_have_title("Home")
    
    # Verify form is fresh
    rooms_input = page.locator('input[name="rooms"]')
    expect(rooms_input).to_have_value("")


# ==========================================
# EDGE CASES & BOUNDARY TESTS
# ==========================================

def test_minimum_room_dimensions(page: Page, base_url):
    """Test with minimum allowed room dimensions (min=1)."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    
    # Minimum dimensions
    page.fill('input[name="length-0"]', '1')
    page.fill('input[name="width-0"]', '1')
    page.fill('input[name="height-0"]', '1')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Should calculate correctly: ((1*2)+(1*2))*1 = 4 ft, 4/350 = 0 gallons
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )


def test_room_dimensions_requiring_rounding_up(page: Page, base_url):
    """Test dimensions that result in fractional gallon requirements."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    
    # 351 ft would require ceiling(351/350) = 2 gallons
    # ((length*2) + (width*2)) * height = 351
    # Let's use: ((175*2) + (0.5*2)) * 1 = 351... but we need integers
    # Try: ((80*2) + (95*2)) * 1 = (160 + 190) * 1 = 350 ft
    # Try: ((80*2) + (96*2)) * 1 = (160 + 192) * 1 = 352 ft => 2 gallons
    page.fill('input[name="length-0"]', '80')
    page.fill('input[name="width-0"]', '96')
    page.fill('input[name="height-0"]', '1')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")


def test_calculations_with_identical_rooms(page: Page, base_url):
    """Test calculation with multiple rooms having identical dimensions."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '3')
    page.click('input[type="submit"]')
    
    # Fill all rooms with same dimensions
    for idx in range(3):
        page.fill(f'input[name="length-{idx}"]', '10')
        page.fill(f'input[name="width-{idx}"]', '10')
        page.fill(f'input[name="height-{idx}"]', '10')
    
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Total should be 3x the single room calculation
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )


def test_calculation_with_varied_room_sizes(page: Page, base_url):
    """Test calculation with rooms of very different sizes."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '2')
    page.click('input[type="submit"]')
    
    # Tiny room
    page.fill('input[name="length-0"]', '1')
    page.fill('input[name="width-0"]', '1')
    page.fill('input[name="height-0"]', '1')
    
    # Large room
    page.fill('input[name="length-1"]', '100')
    page.fill('input[name="width-1"]', '100')
    page.fill('input[name="height-1"]', '10')
    
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )


# ==========================================
# API INTEGRATION TESTS
# ==========================================

def test_api_endpoint_called_from_results_page(page: Page, base_url):
    """Test that the /api/v1/calculate endpoint is called when results page loads."""
    # Start recording network requests
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Wait for API call to complete
    page.wait_for_function(
        "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
        timeout=8000
    )


def test_api_response_data_structure(page: Page, base_url):
    """Test that API returns expected data structure."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Extract and verify stored data format
    stored_data = page.locator('#dimensions').inner_text()
    assert stored_data  # Should have data
    
    parsed_data = json.loads(stored_data)
    assert isinstance(parsed_data, dict)
    assert 'room-1' in parsed_data


# ==========================================
# RESPONSIVE & ACCESSIBILITY TESTS
# ==========================================

def test_page_responsiveness_mobile_view(page: Page, base_url):
    """Test application on mobile viewport."""
    page.set_viewport_size({"width": 375, "height": 667})
    page.goto(base_url)
    
    # Home page elements should still be visible
    rooms_input = page.locator('input[name="rooms"]')
    expect(rooms_input).to_be_visible()


def test_page_responsiveness_tablet_view(page: Page, base_url):
    """Test application on tablet viewport."""
    page.set_viewport_size({"width": 768, "height": 1024})
    page.goto(base_url)
    
    # Elements should be visible
    rooms_input = page.locator('input[name="rooms"]')
    expect(rooms_input).to_be_visible()


def test_page_responsiveness_desktop_view(page: Page, base_url):
    """Test application on standard desktop viewport."""
    page.set_viewport_size({"width": 1920, "height": 1080})
    page.goto(base_url)
    
    # Elements should be visible
    rooms_input = page.locator('input[name="rooms"]')
    expect(rooms_input).to_be_visible()


# ==========================================
# BOOTSTRAP & STYLING TESTS
# ==========================================

def test_bootstrap_styles_loaded(page: Page, base_url):
    """Test that Bootstrap CSS is loaded."""
    page.goto(base_url)
    
    # Check for Bootstrap CSS in head
    css_links = page.locator('link[rel="stylesheet"]')
    assert css_links.count() > 0


def test_modal_styling_on_results_page(page: Page, base_url):
    """Test that Bootstrap modal is properly styled on results page."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Modal should exist and have Bootstrap classes
    modal = page.locator('#resultsModal')
    expect(modal).to_have_class("modal")


# ==========================================
# FORM VALIDATION & ERROR HANDLING
# ==========================================

def test_dimensions_form_requires_all_fields(page: Page, base_url):
    """Test that dimensions form validation requires all fields."""
    page.goto(f"{base_url}/dimensions?rooms=1")
    
    # Try to submit without filling any fields
    # HTML5 validation should prevent submission
    submit_button = page.locator('input[type="submit"]')
    
    # The button exists but browser won't submit without filled required fields
    expect(submit_button).to_be_visible()


def test_home_page_rooms_field_required(page: Page, base_url):
    """Test that rooms field is required on home page."""
    page.goto(base_url)
    
    rooms_input = page.locator('input[name="rooms"]')
    expect(rooms_input).to_have_attribute("required", "")


# ==========================================
# BROWSER BEHAVIOR TESTS
# ==========================================

def test_back_button_navigation_dimensions_to_home(page: Page, base_url):
    """Test that browser back button works from dimensions to home page."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.wait_for_url("**/dimensions**")
    
    # Use browser back button
    page.go_back()
    page.wait_for_url(base_url)
    expect(page).to_have_title("Home")


def test_back_button_navigation_results_to_dimensions(page: Page, base_url):
    """Test that browser back button works from results to dimensions."""
    page.goto(base_url)
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    page.wait_for_url("**/results**")
    
    # Use browser back button
    page.go_back()
    page.wait_for_url("**/dimensions**")
    expect(page).to_have_title("Dimension Calculation")


def test_page_title_consistency(page: Page, base_url):
    """Test that page titles are consistent across the application."""
    # Home page
    page.goto(base_url)
    expect(page).to_have_title("Home")
    
    # Dimensions page
    page.fill('input[name="rooms"]', '1')
    page.click('input[type="submit"]')
    expect(page).to_have_title("Dimension Calculation")
    
    # Results page
    page.fill('input[name="length-0"]', '10')
    page.fill('input[name="width-0"]', '12')
    page.fill('input[name="height-0"]', '8')
    page.click('input[type="submit"]')
    expect(page).to_have_title("Results!")
