"""
AI-Generated Project Documentation
Auto-generated comprehensive documentation for the project
"""

# Project Structure Analysis


## Python Files Needing Documentation (34 files)

- `check_app.py`
  ```python
#!/usr/bin/env python
"""Check what app.py is actually doing"""
import sys
import os
sys.path.insert(0, '.')

# Import app
import app

# Get the scan_repository_security function
scan_func = app.scan_repository_security

# Print its source location
import inspect
print(f"scan_repository_security is defined at:")
print(inspect.getfile(scan_func))
print(f"Line: {inspect.getsourcelines(scan_func)[1]}")

# Print first few lines of the function
lines = inspect.getsourcelines(scan_func)[0]
  ```

- `dbg_test.py`
  ```python
﻿import json
import requests

def run_test():
    try:
        scan_payload = {
            "repository": "Vijay-code-ops/Interactive-Story-Generator-For-Creative-Writers",
            "organization_name": "uip"
        }
        print("Sending scan request...")
        scan_resp = requests.post('http://localhost:5000/api/security/scan-repository', json=scan_payload, timeout=60)
        scan_data = scan_resp.json().get('data', {})
        
        print("Sending analysis request...")
        analysis_payload = {
            "scan_data": scan_data,
            "organization_name": "uip"
        }
        analysis_resp = requests.post('http://localhost:5000/api/security/analyze-vulnerabilities', json=analysis_payload, timeout=120)
        
  ```

- `debug_launcher.py`
  ```python
﻿import sys
import os
try:
    print('Python interpreter:', sys.executable)
    print('Current Working Directory:', os.getcwd())
    import flask
    print('Flask version:', flask.__version__)
    from app import app
    print('Imported app successfully')
    app.run(port=5000, debug=False)
except Exception as e:
    import traceback
    print('ERROR OCCURRED:')
    traceback.print_exc()
  ```

- `debug_scanner.py`
  ```python
#!/usr/bin/env python
"""Debug script to verify scanner behavior"""
import os
import sys
sys.path.insert(0, '.')
from services.vulnerability_scanner import VulnerabilityScanner

scanner = VulnerabilityScanner()
repo = r'c:\Users\vijay prasanth\Desktop\p (3)\p\ai-transformation-advisor\backend'

print(f"\n📁 Checking repo: {repo}")
print(f"✅ Repo exists: {os.path.isdir(repo)}")

# Get source files
files = scanner._iter_source_files(repo, ('.py', '.js', '.ts'))
print(f'\n📂 Found {len(files)} source files')
for f in files[:10]:
    print(f'  ✓ {os.path.relpath(f, repo)}')

# Now run the patterns analyzer
  ```

- `demo_full_transformation.py`
  ```python
#!/usr/bin/env python3
"""
Demo - Full AI Transformation with Automatic Implementation
Shows how CrewAI analyzes AND automatically implements AI solutions
"""
# Load environment variables FIRST
from dotenv import load_dotenv
load_dotenv()

import json
from services.orchestrator import AITransformationOrchestrator

def main():
    print("\n" + "="*80)
    print("🤖 FULL AI TRANSFORMATION DEMO - Analysis + Automatic Implementation")
    print("="*80 + "\n")
    
    # Sample workflow data
    workflows = [
        {
  ```


## Test Files (10 test files)

- `test_ai_generated.py`
- `test_crewai.py`
- `test_cycle.py`
- `test_domain_files.py`
- `test_full_analysis.py`
- `test_full_flow.py`
- `test_full_scan.py`
- `test_github.py`
- `test_jira.py`
- `test_real_analyzer.py`


## Getting Started
1. Review the files listed above
2. Run: `pip install -r requirements.txt`
3. Run tests: `pytest`
4. Check coverage: Open htmlcov/index.html

## Best Practices
- Add docstrings to all functions and classes
- Keep documentation up-to-date with code
- Use type hints for better clarity
- Write meaningful test cases
