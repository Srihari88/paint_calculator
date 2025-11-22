# tests/conftest.py
"""
Pytest configuration and fixtures for the paint calculator application.

Provides:
- System path configuration for imports
- Playwright browser fixtures
- Application startup/shutdown
"""

import sys
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright

# Add project root to sys.path for imports
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def browser():
    """
    Provide a Playwright browser instance for the entire test session.
    Uses Chromium browser by default.
    """
    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(headless=True)
    yield browser
    browser.close()
    playwright.stop()


@pytest.fixture
def context(browser):
    """
    Provide a new browser context for each test.
    Each context is isolated and doesn't share cookies/storage with others.
    """
    context = browser.new_context()
    yield context
    context.close()


@pytest.fixture
def page(context):
    """
    Provide a new page for each test within a context.
    This is the main fixture used in tests.
    """
    page = context.new_page()
    yield page
    page.close()