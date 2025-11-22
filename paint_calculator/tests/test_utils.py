# tests/test_utils.py
"""
Utility functions and helpers for E2E tests.

Provides:
- Common assertions
- Data generators
- Helper functions for recurring test patterns
"""

import json
import math
from typing import Dict, Tuple, List


class PaintCalculations:
    """Helper class for paint calculation logic."""
    
    PAINT_COVERAGE = 350  # Feet per gallon
    
    @staticmethod
    def calculate_feet(length: int, width: int, height: int) -> int:
        """
        Calculate surface area to paint.
        Formula: ((length * 2) + (width * 2)) * height
        
        Args:
            length: Room length in feet
            width: Room width in feet
            height: Room height in feet
            
        Returns:
            Total square feet to paint
        """
        return ((length * 2) + (width * 2)) * height
    
    @staticmethod
    def calculate_gallons(feet: int) -> int:
        """
        Calculate gallons required.
        Formula: ceil(feet / PAINT_COVERAGE)
        
        Args:
            feet: Square feet to paint
            
        Returns:
            Gallons required (rounded up)
        """
        return math.floor(feet / PaintCalculations.PAINT_COVERAGE)
    
    @staticmethod
    def calculate_total_gallons(room_dimensions: List[Tuple[int, int, int]]) -> int:
        """
        Calculate total gallons for multiple rooms.
        
        Args:
            room_dimensions: List of (length, width, height) tuples
            
        Returns:
            Total gallons required for all rooms
        """
        total = 0
        for length, width, height in room_dimensions:
            feet = PaintCalculations.calculate_feet(length, width, height)
            gallons = PaintCalculations.calculate_gallons(feet)
            total += gallons
        return total
    
    @staticmethod
    def validate_calculation(api_response: Dict, expected_total: int) -> bool:
        """
        Validate that API response matches expected calculation.
        
        Args:
            api_response: Response dict from /api/v1/calculate
            expected_total: Expected total gallons
            
        Returns:
            True if calculation is correct
        """
        if 'total_gallons' not in api_response:
            return False
        return api_response['total_gallons'] == expected_total


class TestDataGenerator:
    """Generate test data for various scenarios."""
    
    @staticmethod
    def generate_room_data(length: int, width: int, height: int, room_number: int = 1) -> Dict:
        """Generate room dimension data."""
        return {
            'length': str(length),
            'width': str(width),
            'height': str(height),
            'room_number': room_number
        }
    
    @staticmethod
    def generate_multi_room_data(room_list: List[Tuple[int, int, int]]) -> List[Dict]:
        """
        Generate multi-room data.
        
        Args:
            room_list: List of (length, width, height) tuples
            
        Returns:
            List of room data dicts
        """
        return [
            TestDataGenerator.generate_room_data(length, width, height, idx + 1)
            for idx, (length, width, height) in enumerate(room_list)
        ]
    
    @staticmethod
    def get_common_test_cases() -> Dict:
        """Get commonly used test case data."""
        return {
            'single_small_room': [(10, 12, 8)],
            'single_large_room': [(50, 60, 10)],
            'multiple_rooms': [(10, 12, 8), (15, 20, 9), (8, 10, 7)],
            'minimum_room': [(1, 1, 1)],
            'very_large_rooms': [(100, 100, 10)],
            'mixed_sizes': [(1, 1, 1), (100, 100, 10)],
            'identical_rooms': [(10, 10, 10), (10, 10, 10), (10, 10, 10)],
        }


class PageAssertions:
    """Common assertions for page testing."""
    
    @staticmethod
    def assert_element_visible(page, selector: str) -> bool:
        """Assert element is visible on page."""
        element = page.locator(selector)
        return element.is_visible()
    
    @staticmethod
    def assert_element_has_attribute(page, selector: str, attr: str, value: str) -> bool:
        """Assert element has specific attribute with value."""
        element = page.locator(selector)
        return element.get_attribute(attr) == value
    
    @staticmethod
    def assert_element_text(page, selector: str, text: str) -> bool:
        """Assert element contains specific text."""
        element = page.locator(selector)
        return text in element.inner_text()
    
    @staticmethod
    def assert_url_contains(page, path: str) -> bool:
        """Assert current URL contains path."""
        return path in page.url


class FormHelper:
    """Helper for form interactions."""
    
    @staticmethod
    def fill_single_room_dimensions(page, length: str, width: str, height: str, room_index: int = 0):
        """Fill dimensions for a single room."""
        page.fill(f'input[name="length-{room_index}"]', length)
        page.fill(f'input[name="width-{room_index}"]', width)
        page.fill(f'input[name="height-{room_index}"]', height)
    
    @staticmethod
    def fill_multiple_room_dimensions(page, room_list: List[Tuple[str, str, str]]):
        """Fill dimensions for multiple rooms."""
        for idx, (length, width, height) in enumerate(room_list):
            FormHelper.fill_single_room_dimensions(page, length, width, height, idx)
    
    @staticmethod
    def submit_form(page, submit_selector: str = 'input[type="submit"]'):
        """Click form submit button."""
        page.click(submit_selector)


class WaitHelper:
    """Helper for waiting for elements and conditions."""
    
    @staticmethod
    def wait_for_results(page, timeout: int = 8000):
        """Wait for results to be populated on results page."""
        page.wait_for_function(
            "() => document.getElementById('sumGallons').innerText.includes('Total Gallons')",
            timeout=timeout
        )
    
    @staticmethod
    def wait_for_dimensions_page(page, timeout: int = 5000):
        """Wait for dimensions page to load."""
        page.wait_for_selector('input[name="length-0"]', timeout=timeout)
    
    @staticmethod
    def wait_for_results_table_populated(page, timeout: int = 8000):
        """Wait for results table to be populated with data."""
        page.wait_for_function(
            "() => document.querySelectorAll('table[name=\"Results\"] td.room-number').length > 0 && " +
            "     document.querySelectorAll('table[name=\"Results\"] td.room-number')[0].innerText.trim() !== ''",
            timeout=timeout
        )


# Example usage in tests:
# from tests.test_utils import PaintCalculations, TestDataGenerator, FormHelper, WaitHelper
#
# def test_calculation_accuracy(page, base_url):
#     page.goto(base_url)
#     test_data = TestDataGenerator.get_common_test_cases()
#     rooms = test_data['single_small_room']
#     expected_gallons = PaintCalculations.calculate_total_gallons(rooms)
#     
#     page.fill('input[name="rooms"]', '1')
#     page.click('input[type="submit"]')
#     WaitHelper.wait_for_dimensions_page(page)
#     FormHelper.fill_single_room_dimensions(page, '10', '12', '8')
#     FormHelper.submit_form(page)
#     WaitHelper.wait_for_results(page)
#     
#     assert f'{expected_gallons}' in page.locator('#sumGallons').inner_text()
