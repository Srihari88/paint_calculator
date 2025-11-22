#!/bin/bash
# run_tests.sh - Paint Calculator E2E Test Runner

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$SCRIPT_DIR"

echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}Paint Calculator E2E Test Runner${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

# Function to print section headers
print_section() {
    echo -e "${BLUE}\n► $1${NC}"
}

# Function to print success
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

# Function to print error
print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Function to print warning
print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Check for test dependencies
check_dependencies() {
    print_section "Checking Dependencies"
    
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed"
        exit 1
    fi
    print_success "Python 3 found"
    
    if ! python3 -c "import pytest" 2>/dev/null; then
        print_warning "pytest is not installed. Installing..."
        pip install -r "$PROJECT_DIR/requirements-test.txt"
    else
        print_success "pytest is installed"
    fi
    
    if ! python3 -c "import playwright" 2>/dev/null; then
        print_warning "Playwright is not installed. Installing..."
        pip install playwright
        playwright install
    else
        print_success "Playwright is installed"
    fi
}

# Check if app is running
check_app_running() {
    print_section "Checking Application"
    
    if timeout 2 bash -c 'exec 3<>/dev/tcp/localhost/9200' 2>/dev/null; then
        print_success "Application is running on http://localhost:9200"
    else
        print_error "Application is NOT running on http://localhost:9200"
        echo -e "${YELLOW}Please start the application with:${NC}"
        echo "    python -m paint_calculator.run"
        exit 1
    fi
}

# Run tests based on argument
run_tests() {
    local test_arg="$1"
    
    case "$test_arg" in
        all)
            print_section "Running All E2E Tests"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -v --tb=short
            ;;
        home)
            print_section "Running Home Page Tests"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -k "home_page" -v --tb=short
            ;;
        dimensions)
            print_section "Running Dimensions Page Tests"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -k "dimensions_page" -v --tb=short
            ;;
        results)
            print_section "Running Results Page Tests"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -k "results_page" -v --tb=short
            ;;
        flow)
            print_section "Running Full Flow Tests"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -k "full_flow" -v --tb=short
            ;;
        edge)
            print_section "Running Edge Case Tests"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -k "edge_case or boundary or minimum" -v --tb=short
            ;;
        api)
            print_section "Running API Integration Tests"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -k "api" -v --tb=short
            ;;
        coverage)
            print_section "Running Tests with Coverage"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -v --cov=paint_calculator --cov-report=html
            echo -e "${GREEN}Coverage report generated in htmlcov/index.html${NC}"
            ;;
        parallel)
            print_section "Running Tests in Parallel"
            if ! python3 -c "import xdist" 2>/dev/null; then
                pip install pytest-xdist
            fi
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -n auto -v
            ;;
        quick)
            print_section "Running Quick Test (First Test Only)"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -v --maxfail=1 -x
            ;;
        headful)
            print_section "Running Tests in Headful Mode (See Browser)"
            PLAYWRIGHT_HEADLESS=false pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" -v -s
            ;;
        specific)
            if [ -z "$2" ]; then
                print_error "Please specify a test name"
                echo "Usage: $0 specific <test_name>"
                exit 1
            fi
            print_section "Running Specific Test: $2"
            pytest "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py::$2" -v -s
            ;;
        *)
            print_error "Unknown option: $test_arg"
            print_usage
            exit 1
            ;;
    esac
}

# Print usage information
print_usage() {
    echo -e "${BLUE}Usage:${NC} $0 [option]"
    echo -e ""
    echo -e "${BLUE}Options:${NC}"
    echo -e "  ${GREEN}all${NC}       - Run all E2E tests (default)"
    echo -e "  ${GREEN}home${NC}      - Run home page tests only"
    echo -e "  ${GREEN}dimensions${NC}- Run dimensions page tests"
    echo -e "  ${GREEN}results${NC}   - Run results page tests"
    echo -e "  ${GREEN}flow${NC}      - Run full flow tests"
    echo -e "  ${GREEN}edge${NC}      - Run edge case tests"
    echo -e "  ${GREEN}api${NC}       - Run API integration tests"
    echo -e "  ${GREEN}coverage${NC}  - Run with coverage report"
    echo -e "  ${GREEN}parallel${NC}  - Run tests in parallel"
    echo -e "  ${GREEN}quick${NC}     - Run quick test (first only)"
    echo -e "  ${GREEN}headful${NC}   - Run with browser visible"
    echo -e "  ${GREEN}specific${NC}  - Run a specific test"
    echo -e ""
    echo -e "${BLUE}Examples:${NC}"
    echo -e "  $0 all"
    echo -e "  $0 home"
    echo -e "  $0 parallel"
    echo -e "  $0 specific test_full_flow_single_room"
    echo -e "  $0 coverage"
}

# Show test list
show_tests() {
    print_section "Available Tests"
    grep "^def test_" "$PROJECT_DIR/paint_calculator/tests/e2e_test_paint.py" | sed 's/def /  - /' | sed 's/(.*://' | head -20
    echo -e "  ${YELLOW}... and 26 more tests${NC}"
}

# Main script logic
main() {
    # Default to "all" if no argument provided
    local test_type="${1:-all}"
    
    # Handle help flag
    if [[ "$test_type" == "-h" ]] || [[ "$test_type" == "--help" ]] || [[ "$test_type" == "help" ]]; then
        print_usage
        show_tests
        exit 0
    fi
    
    # Check dependencies
    check_dependencies
    
    # Check if app is running
    check_app_running
    
    # Run tests
    run_tests "$test_type" "$2"
    
    # Success message
    if [ $? -eq 0 ]; then
        echo -e "\n${GREEN}═══════════════════════════════════════════════════════${NC}"
        echo -e "${GREEN}✓ All tests passed!${NC}"
        echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
    else
        echo -e "\n${RED}═══════════════════════════════════════════════════════${NC}"
        echo -e "${RED}✗ Some tests failed${NC}"
        echo -e "${RED}═══════════════════════════════════════════════════════${NC}"
        exit 1
    fi
}

# Run main function
main "$@"
