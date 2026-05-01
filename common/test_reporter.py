import json
import os
import webbrowser
from datetime import datetime
from pathlib import Path


class TestReporter:
    """Generate test execution reports with pass/fail status, timestamps, and details."""
    
    def __init__(self, base_report_dir="reports", base_log_dir="log"):
        self.base_report_dir = Path(base_report_dir)
        self.base_log_dir = Path(base_log_dir)
        self.report_dir = None
        self.log_dir = None
        self.test_results = []
        self._log_entries = []
        self.start_time = None
        self.end_time = None
        self.suite_timestamp = None
        
    def start_test_suite(self):
        """Mark the start of test execution and create timestamped directories."""
        self.suite_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.report_dir = self.base_report_dir / f"run_{self.suite_timestamp}"
        self.log_dir = self.base_log_dir / f"run_{self.suite_timestamp}"
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.start_time = datetime.now()
        self.test_results = []
        self._log_entries = []
        self.add_log_entry("Test suite started")
        
    def suite_setup(self):
        """Suite-level setup that runs once per test suite."""
        self.add_log_entry("Suite setup executed")
        
    def suite_teardown(self):
        """Suite-level teardown that runs once per test suite."""
        self.add_log_entry("Suite teardown executed")
        
    def end_test_suite(self):
        """Mark the end of test execution."""
        self.end_time = datetime.now()
        self.add_log_entry("Test suite ended")
        
    def add_log_entry(self, message):
        """Add an entry to the execution log."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self._log_entries.append(log_entry)
        print(log_entry)
        
    def add_test_result(self, test_name, status, error_message="", details=""):
        """Add a single test result with step tracking."""
        result = {
            "test_name": test_name,
            "status": status,  # "PASS", "FAIL", "SKIP"
            "timestamp": datetime.now().isoformat(),
            "error_message": error_message,
            "details": details,
            "steps": []  # Track individual steps within the test
        }
        self.test_results.append(result)
        return result
    
    def add_test_step(self, test_name, step_name, status, details="", error=""):
        """Add a step result to the last test with matching name."""
        # Find the last test with the given name
        for result in reversed(self.test_results):
            if result["test_name"] == test_name:
                step = {
                    "step_name": step_name,
                    "status": status,  # "PASS", "FAIL"
                    "timestamp": datetime.now().isoformat(),
                    "details": details,
                    "error": error
                }
                result["steps"].append(step)
                self.add_log_entry(
                    f"Step '{step_name}' for test '{test_name}' status={status}; error={error}; details={details}"
                )
                return step
        
        # If no test found, create one
        test_result = self.add_test_result(test_name, "PASS")
        step = {
            "step_name": step_name,
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "details": details,
            "error": error
        }
        test_result["steps"].append(step)
        self.add_log_entry(
            f"Step '{step_name}' for test '{test_name}' status={status}; error={error}; details={details}"
        )
        return step
        
    def generate_text_report(self):
        """Generate a human-readable text report."""
        if not self.start_time:
            return "No test results available."
            
        duration = self.end_time - self.start_time if self.end_time else datetime.now() - self.start_time
        total_tests = len(self.test_results)
        passed = sum(1 for r in self.test_results if r["status"] == "PASS")
        failed = sum(1 for r in self.test_results if r["status"] == "FAIL")
        skipped = sum(1 for r in self.test_results if r["status"] == "SKIP")
        
        report = []
        report.append("=" * 70)
        report.append("TEST EXECUTION REPORT")
        report.append("=" * 70)
        report.append(f"Start Time: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"End Time: {self.end_time.strftime('%Y-%m-%d %H:%M:%S') if self.end_time else 'N/A'}")
        report.append(f"Duration: {str(duration).split('.')[0]}")
        report.append("")
        report.append("SUMMARY")
        report.append("-" * 70)
        report.append(f"Total Tests: {total_tests}")
        report.append(f"Passed: {passed} ✓")
        report.append(f"Failed: {failed} ✗")
        report.append(f"Skipped: {skipped}")
        report.append(f"Success Rate: {(passed/total_tests*100):.1f}%" if total_tests > 0 else "N/A")
        report.append("")
        report.append("DETAILED RESULTS")
        report.append("-" * 70)
        
        for result in self.test_results:
            status_symbol = "✓" if result["status"] == "PASS" else "✗" if result["status"] == "FAIL" else "○"
            report.append(f"{status_symbol} {result['test_name']} [{result['status']}]")
            if result["error_message"]:
                report.append(f"  Error: {result['error_message']}")
            if result["details"]:
                report.append(f"  Details: {result['details']}")
            report.append(f"  Time: {result['timestamp']}")
        
        report.append("")
        report.append("=" * 70)
        
        return "\n".join(report)
    
    def generate_json_report(self):
        """Generate a JSON report."""
        report = {
            "test_suite": {
                "start_time": self.start_time.isoformat() if self.start_time else None,
                "end_time": self.end_time.isoformat() if self.end_time else None,
                "duration_seconds": (self.end_time - self.start_time).total_seconds() if self.end_time and self.start_time else 0,
                "total_tests": len(self.test_results),
                "passed": sum(1 for r in self.test_results if r["status"] == "PASS"),
                "failed": sum(1 for r in self.test_results if r["status"] == "FAIL"),
                "skipped": sum(1 for r in self.test_results if r["status"] == "SKIP"),
            },
            "test_results": self.test_results
        }
        return json.dumps(report, indent=2)
    
    def generate_html_report(self):
        """Generate an interactive HTML report."""
        if not self.start_time:
            return "<html><body>No test results available.</body></html>"
            
        duration = self.end_time - self.start_time if self.end_time else datetime.now() - self.start_time
        total_tests = len(self.test_results)
        passed = sum(1 for r in self.test_results if r["status"] == "PASS")
        failed = sum(1 for r in self.test_results if r["status"] == "FAIL")
        skipped = sum(1 for r in self.test_results if r["status"] == "SKIP")
        success_rate = (passed / total_tests * 100) if total_tests > 0 else 0
        
        # Build test results HTML rows with steps
        test_rows = []
        for i, result in enumerate(self.test_results):
            status_class = "status-pass" if result["status"] == "PASS" else "status-fail" if result["status"] == "FAIL" else "status-skip"
            status_icon = "✓" if result["status"] == "PASS" else "✗" if result["status"] == "FAIL" else "○"
            
            # Build steps HTML
            steps_html = ""
            if result.get("steps"):
                steps_html = '<div class="steps-container">'
                for step in result["steps"]:
                    step_status_class = "step-pass" if step["status"] == "PASS" else "step-fail"
                    step_icon = "✓" if step["status"] == "PASS" else "✗"
                    steps_html += f"""
                    <div class="step-item {step_status_class}">
                        <div class="step-header">
                            <span class="step-icon">{step_icon}</span>
                            <span class="step-name">{step['step_name']}</span>
                            <span class="step-status">{step['status']}</span>
                            <span class="step-time">{step['timestamp'].split('T')[1][:8]}</span>
                        </div>
                        <div class="step-body">
                            {f'<div class="step-details">{step["details"]}</div>' if step.get("details") else ''}
                            {f'<div class="step-error">Error: {step["error"]}</div>' if step.get("error") else ''}
                        </div>
                    </div>
                    """
                steps_html += '</div>'
            
            test_rows.append(f"""
            <tr class="{status_class}">
                <td class="test-name">{result['test_name']}</td>
                <td class="status"><span class="status-badge {status_class}">{status_icon} {result['status']}</span></td>
                <td class="timestamp">{result['timestamp']}</td>
                <td class="error">
                    {result['error_message'] if result['error_message'] else '—'}
                </td>
                <td class="details">
                    {result['details'] if result['details'] else '—'}
                </td>
            </tr>
            {f'<tr class="steps-row"><td colspan="5">{steps_html}</td></tr>' if steps_html else ''}
            """)
        
        html = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Test Execution Report</title>
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px;
                    min-height: 100vh;
                }}
                
                .container {{
                    max-width: 1400px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 10px;
                    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
                    overflow: hidden;
                }}
                
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    text-align: center;
                }}
                
                .header h1 {{
                    font-size: 32px;
                    margin-bottom: 10px;
                }}
                
                .header p {{
                    opacity: 0.9;
                    font-size: 14px;
                }}
                
                .summary {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
                    gap: 20px;
                    padding: 30px;
                    background: #f8f9fa;
                    border-bottom: 1px solid #dee2e6;
                }}
                
                .summary-card {{
                    text-align: center;
                    padding: 20px;
                    background: white;
                    border-radius: 8px;
                    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
                }}
                
                .summary-card h3 {{
                    font-size: 24px;
                    margin-bottom: 5px;
                    color: #333;
                }}
                
                .summary-card p {{
                    color: #666;
                    font-size: 12px;
                    text-transform: uppercase;
                    letter-spacing: 1px;
                }}
                
                .summary-card.passed h3 {{
                    color: #28a745;
                }}
                
                .summary-card.failed h3 {{
                    color: #dc3545;
                }}
                
                .summary-card.skipped h3 {{
                    color: #ffc107;
                }}
                
                .progress-bar {{
                    margin: 30px;
                }}
                
                .progress-label {{
                    display: flex;
                    justify-content: space-between;
                    margin-bottom: 10px;
                    font-size: 12px;
                    color: #666;
                }}
                
                .progress {{
                    height: 30px;
                    background: #e9ecef;
                    border-radius: 15px;
                    overflow: hidden;
                    display: flex;
                }}
                
                .progress-fill {{
                    background: linear-gradient(90deg, #28a745, #20c997);
                    height: 100%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-weight: bold;
                    font-size: 12px;
                }}
                
                .content {{
                    padding: 30px;
                }}
                
                .content h2 {{
                    color: #333;
                    margin-bottom: 20px;
                    border-bottom: 2px solid #667eea;
                    padding-bottom: 10px;
                }}
                
                .table-wrapper {{
                    overflow-x: auto;
                    border-radius: 8px;
                    border: 1px solid #dee2e6;
                }}
                
                table {{
                    width: 100%;
                    border-collapse: collapse;
                }}
                
                thead {{
                    background: #f8f9fa;
                }}
                
                th {{
                    padding: 15px;
                    text-align: left;
                    font-weight: 600;
                    color: #333;
                    border-bottom: 2px solid #dee2e6;
                    font-size: 12px;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }}
                
                td {{
                    padding: 15px;
                    border-bottom: 1px solid #dee2e6;
                    font-size: 13px;
                }}
                
                .test-name {{
                    font-weight: 600;
                    color: #333;
                    word-break: break-word;
                }}
                
                .status-badge {{
                    display: inline-block;
                    padding: 5px 12px;
                    border-radius: 20px;
                    font-size: 11px;
                    font-weight: 600;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }}
                
                .status-badge.status-pass {{
                    background: #d4edda;
                    color: #155724;
                }}
                
                .status-badge.status-fail {{
                    background: #f8d7da;
                    color: #721c24;
                }}
                
                .status-badge.status-skip {{
                    background: #fff3cd;
                    color: #856404;
                }}
                
                .error {{
                    color: #dc3545;
                    font-size: 12px;
                    max-width: 200px;
                    word-break: break-word;
                }}
                
                .details {{
                    color: #666;
                    font-size: 12px;
                    max-width: 250px;
                    word-break: break-word;
                }}
                
                .timestamp {{
                    color: #999;
                    font-size: 11px;
                    white-space: nowrap;
                }}
                
                tr.status-pass {{
                    background: #f0f8f5;
                }}
                
                tr.status-fail {{
                    background: #faf5f5;
                }}
                
                tr.status-skip {{
                    background: #fffbf0;
                }}
                
                .footer {{
                    background: #f8f9fa;
                    padding: 20px 30px;
                    text-align: center;
                    color: #666;
                    font-size: 12px;
                    border-top: 1px solid #dee2e6;
                }}
                
                .timing {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 20px;
                    padding: 0 30px 30px;
                }}
                
                .timing-item {{
                    background: #f8f9fa;
                    padding: 15px;
                    border-radius: 8px;
                    border-left: 4px solid #667eea;
                }}
                
                .timing-label {{
                    color: #666;
                    font-size: 12px;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                    margin-bottom: 5px;
                }}
                
                .timing-value {{
                    color: #333;
                    font-weight: 600;
                    font-size: 14px;
                }}
                
                .steps-row {{
                    background: #f9f9f9 !important;
                    padding: 0 !important;
                }}
                
                .steps-row td {{
                    padding: 0 !important;
                    border: none !important;
                }}
                
                .steps-container {{
                    padding: 20px;
                    background: white;
                }}
                
                .step-item {{
                    margin-bottom: 15px;
                    border-left: 4px solid #28a745;
                    padding: 12px;
                    background: #f0f8f5;
                    border-radius: 4px;
                }}
                
                .step-item.step-fail {{
                    border-left-color: #dc3545;
                    background: #faf5f5;
                }}
                
                .step-header {{
                    display: flex;
                    align-items: center;
                    gap: 12px;
                    font-weight: 600;
                    margin-bottom: 8px;
                    font-size: 13px;
                }}
                
                .step-icon {{
                    font-size: 16px;
                    font-weight: bold;
                }}
                
                .step-item.step-fail .step-icon {{
                    color: #dc3545;
                }}
                
                .step-item.step-pass .step-icon {{
                    color: #28a745;
                }}
                
                .step-name {{
                    flex-grow: 1;
                    color: #333;
                }}
                
                .step-status {{
                    padding: 3px 8px;
                    border-radius: 3px;
                    font-size: 11px;
                    font-weight: 600;
                    text-transform: uppercase;
                    background: rgba(255, 255, 255, 0.7);
                }}
                
                .step-item.step-pass .step-status {{
                    color: #155724;
                    background: rgba(212, 237, 218, 0.7);
                }}
                
                .step-item.step-fail .step-status {{
                    color: #721c24;
                    background: rgba(248, 215, 218, 0.7);
                }}
                
                .step-time {{
                    color: #999;
                    font-size: 11px;
                    font-weight: normal;
                }}
                
                .step-body {{
                    color: #555;
                    font-size: 12px;
                    line-height: 1.5;
                }}
                
                .step-details {{
                    margin-bottom: 5px;
                    padding: 8px;
                    background: white;
                    border-radius: 3px;
                    border-left: 2px solid #667eea;
                    padding-left: 10px;
                }}
                
                .step-error {{
                    color: #dc3545;
                    padding: 8px;
                    background: #fff5f5;
                    border-radius: 3px;
                    border-left: 2px solid #dc3545;
                    padding-left: 10px;
                }}
                
                .steps-toggle-container {{
                    margin: 10px 0;
                }}
                
                .steps-toggle-btn {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    border: none;
                    padding: 10px 15px;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 13px;
                    font-weight: 600;
                    display: flex;
                    align-items: center;
                    gap: 8px;
                    transition: all 0.3s ease;
                }}
                
                .steps-toggle-btn:hover {{
                    transform: translateY(-1px);
                    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
                }}
                
                .toggle-icon {{
                    font-size: 12px;
                    transition: transform 0.3s ease;
                }}
                
                .steps-toggle-btn.collapsed .toggle-icon {{
                    transform: rotate(0deg);
                }}
                
                .steps-toggle-btn.expanded .toggle-icon {{
                    transform: rotate(90deg);
                }}
                
                .steps-container {{
                    margin-top: 15px;
                    padding: 20px;
                    background: white;
                    border-radius: 8px;
                    border: 1px solid #e9ecef;
                    animation: slideDown 0.3s ease-out;
                }}
                
                @keyframes slideDown {{
                    from {{
                        opacity: 0;
                        transform: translateY(-10px);
                    }}
                    to {{
                        opacity: 1;
                        transform: translateY(0);
                    }}
                }}
            </style>
            <script>
                function toggleSteps(stepsId) {{
                    const container = document.getElementById(stepsId);
                    const button = container.previousElementSibling;
                    
                    if (container.style.display === 'none') {{
                        container.style.display = 'block';
                        button.classList.add('expanded');
                        button.classList.remove('collapsed');
                    }} else {{
                        container.style.display = 'none';
                        button.classList.add('collapsed');
                        button.classList.remove('expanded');
                    }}
                }}
                
                // Auto-open Chrome if not already in Chrome
                if (!navigator.userAgent.includes('Chrome')) {{
                    // Try to open in Chrome
                    if (window.chrome) {{
                        // Already in Chrome
                    }} else {{
                        // Attempt to redirect to Chrome
                        var url = window.location.href;
                        window.location.href = 'googlechrome://' + url.replace('file://', '');
                    }}
                }}
            </script>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🧪 Test Execution Report</h1>
                    <p>Automated Test Results</p>
                </div>
                
                <div class="summary">
                    <div class="summary-card">
                        <h3>{total_tests}</h3>
                        <p>Total Tests</p>
                    </div>
                    <div class="summary-card passed">
                        <h3>{passed}</h3>
                        <p>Passed</p>
                    </div>
                    <div class="summary-card failed">
                        <h3>{failed}</h3>
                        <p>Failed</p>
                    </div>
                    <div class="summary-card skipped">
                        <h3>{skipped}</h3>
                        <p>Skipped</p>
                    </div>
                </div>
                
                <div class="progress-bar">
                    <div class="progress-label">
                        <span>Success Rate</span>
                        <span>{success_rate:.1f}%</span>
                    </div>
                    <div class="progress">
                        <div class="progress-fill" style="width: {success_rate}%;">
                            {success_rate:.1f}%
                        </div>
                    </div>
                </div>
                
                <div class="timing">
                    <div class="timing-item">
                        <div class="timing-label">Start Time</div>
                        <div class="timing-value">{self.start_time.strftime('%Y-%m-%d %H:%M:%S')}</div>
                    </div>
                    <div class="timing-item">
                        <div class="timing-label">End Time</div>
                        <div class="timing-value">{self.end_time.strftime('%Y-%m-%d %H:%M:%S') if self.end_time else 'N/A'}</div>
                    </div>
                    <div class="timing-item">
                        <div class="timing-label">Duration</div>
                        <div class="timing-value">{str(duration).split('.')[0]}</div>
                    </div>
                </div>
                
                <div class="content">
                    <h2>Test Results</h2>
                    <div class="table-wrapper">
                        <table>
                            <thead>
                                <tr>
                                    <th>Test Name</th>
                                    <th>Status</th>
                                    <th>Timestamp</th>
                                    <th>Error</th>
                                    <th>Details</th>
                                </tr>
                            </thead>
                            <tbody>
                                {''.join(test_rows)}
                            </tbody>
                        </table>
                    </div>
                </div>
                
                <div class="footer">
                    <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def save_log_report(self, report_name="test_report"):
        """Save a plain text execution log in the log directory."""
        log_file = self.log_dir / f"{report_name}_{self.suite_timestamp}.log"
        log_text = "\n".join(self._log_entries)
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(log_text)
        print(f"\n📝 Execution log saved: {log_file}")
        return log_file

    def save_report(self, report_name="test_report", open_in_browser=True):
        """Save reports and optionally open HTML report in browser."""
        
        # Save text report
        text_report = self.generate_text_report()
        text_file = self.report_dir / f"{report_name}_{self.suite_timestamp}.txt"
        with open(text_file, "w", encoding="utf-8") as f:
            f.write(text_report)
        
        # Save JSON report
        json_report = self.generate_json_report()
        json_file = self.report_dir / f"{report_name}_{self.suite_timestamp}.json"
        with open(json_file, "w", encoding="utf-8") as f:
            f.write(json_report)
        
        # Save HTML report
        html_report = self.generate_html_report()
        html_file = self.report_dir / f"{report_name}_{self.suite_timestamp}.html"
        with open(html_file, "w", encoding="utf-8") as f:
            f.write(html_report)
        
        # Save plain log report
        log_file = self.save_log_report(report_name=report_name)
        
        # Print summary to console
        print("\n" + text_report)
        print(f"\n📄 Text report saved: {text_file}")
        print(f"📄 JSON report saved: {json_file}")
        print(f"📊 HTML report saved: {html_file}")
        print(f"📝 Execution log saved: {log_file}")
        
        # Open HTML report in browser
        if open_in_browser:
            # Convert to absolute path
            html_file_abs = html_file.resolve()
            html_file_url = html_file_abs.as_uri()
            print(f"\n🌐 Opening report in default browser...")
            webbrowser.open(html_file_url)
        
        return {
            "text": text_file,
            "json": json_file,
            "html": html_file,
            "log": log_file
        }
