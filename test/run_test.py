import io
import os
import sys
import argparse
import inspect
import traceback
from test_logic import TestEAM
from common.test_reporter import TestReporter

# Force UTF-8 output to avoid console encoding errors with Vietnamese text
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except AttributeError:
    pass

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def get_test_methods(test_class):
    """
    Get all test methods from the test class.
    
    Returns:
        list: List of test method names
    """
    methods = []
    for name, method in inspect.getmembers(test_class, predicate=inspect.isfunction):
        if name.startswith("test_"):
            methods.append(name)
    return methods


def run_tests(test_names=None, verbose=False, headless=False):
    """
    Run test cases from TestEAM class.
    
    Args:
        test_names (list): Specific test names to run (e.g., ['test_add_asset'])
        verbose (bool): Enable verbose output
        headless (bool): Run browser in headless mode
    
    Returns:
        tuple: (passed_count, failed_count, errors)
    """
    # Initialize test reporter
    reporter = TestReporter(base_report_dir="reports", base_log_dir="log")
    reporter.start_test_suite()
    reporter.suite_setup()
    
    # Get all available test methods
    all_tests = get_test_methods(TestEAM)
    tests_to_run = test_names if test_names else all_tests
    
    # Filter tests
    invalid_tests = [t for t in tests_to_run if t not in all_tests]
    if invalid_tests:
        print(f"Warning: Invalid test names: {invalid_tests}")
        tests_to_run = [t for t in tests_to_run if t in all_tests]
    
    if not tests_to_run:
        print("No valid tests to run!")
        return 0, 0, []
    
    print(f"\n{'='*60}")
    print(f"Running {len(tests_to_run)} test(s):")
    for test in tests_to_run:
        print(f"  • {test}")
    print(f"{'='*60}\n")
    
    passed_count = 0
    failed_count = 0
    errors = []
    
    for test_name in tests_to_run:
        test_instance = None
        reporter.add_log_entry(f"Starting test: {test_name}")
        try:
            # Create test instance
            test_instance = TestEAM()
            test_method = getattr(test_instance, test_name)
            
            # Run setup
            reporter.add_log_entry(f"Setup begin for test: {test_name}")
            test_instance.setup_method(test_method)
            reporter.add_log_entry(f"Setup complete for test: {test_name}")
            
            # Run test
            print(f"Running {test_name}...")
            reporter.add_log_entry(f"Executing test method: {test_name}")
            test_method()
            passed_count += 1
            print(f"PASSED: {test_name}")
            reporter.add_log_entry(f"Test passed: {test_name}")
            reporter.add_test_result(test_name, "PASS")
            
        except AssertionError as e:
            failed_count += 1
            error_msg = f"FAILED: {test_name} - {str(e)}"
            errors.append(error_msg)
            print(error_msg)
            if verbose:
                traceback.print_exc()
            reporter.add_log_entry(error_msg)
            reporter.add_test_result(test_name, "FAIL", error_message=str(e))
            
        except Exception as e:
            failed_count += 1
            error_msg = f"ERROR: {test_name} - {repr(e)}"
            errors.append(error_msg)
            print(error_msg)
            traceback.print_exc()
            reporter.add_log_entry(error_msg)
            reporter.add_test_result(test_name, "FAIL", error_message=repr(e))
            
        finally:
            # Safely teardown
            if test_instance is not None:
                try:
                    reporter.add_log_entry(f"Teardown begin for test: {test_name}")
                    if hasattr(test_instance, 'driver') and test_instance.driver:
                        test_instance.teardown_method(test_method)
                    reporter.add_log_entry(f"Teardown complete for test: {test_name}")
                except Exception as e:
                    teardown_msg = f"Teardown error for {test_name}: {str(e)}"
                    print(teardown_msg)
                    reporter.add_log_entry(teardown_msg)
    
    # End test suite
    reporter.suite_teardown()
    reporter.end_test_suite()
    report_paths = reporter.save_report(report_name="test_suite", open_in_browser=False)
    
    # Print summary
    total = passed_count + failed_count
    print(f"\n{'='*60}")
    print(f"Test Results Summary:")
    print(f"  Total:  {total}")
    print(f"  Passed: {passed_count}")
    print(f"  Failed: {failed_count}")
    print(f"  Reports: {report_paths}")
    print(f"{'='*60}\n")
    
    return passed_count, failed_count, errors


def list_available_tests():
    """Display all available test methods."""
    tests = get_test_methods(TestEAM)
    print("\nAvailable test cases:")
    print("-" * 50)
    for test in tests:
        print(f"  • {test}")
    print("-" * 50 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run EAM test cases",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run all tests
  python run_test.py
  
  # Run specific tests
  python run_test.py --tests test_add_asset test_allocate_equipment
  
  # Run single test
  python run_test.py --tests test_add_asset
  
  # List available tests
  python run_test.py --list-tests
  
  # Verbose output
  python run_test.py -v
        """
    )
    
    parser.add_argument(
        "--tests",
        nargs="+",
        help="Test names to run (e.g., test_add_asset test_allocate_equipment)"
    )
    parser.add_argument(
        "--test",
        nargs="+",
        dest="tests",
        help="Alias for --tests"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser in headless mode"
    )
    parser.add_argument(
        "--list-tests",
        action="store_true",
        help="Display all available test cases"
    )
    
    args = parser.parse_args()
    
    if args.list_tests:
        list_available_tests()
    else:
        passed, failed, errors = run_tests(
            test_names=args.tests,
            verbose=args.verbose,
            headless=args.headless
        )
        sys.exit(0 if failed == 0 else 1)