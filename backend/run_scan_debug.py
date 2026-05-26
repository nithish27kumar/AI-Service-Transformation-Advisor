import json
import sys
import os

sys.path.append(os.getcwd())

try:
    from services.vulnerability_scanner import VulnerabilityScanner
    from app import _analyze_security_scan
except ImportError as e:
    print(f"Import Error: {e}")
    sys.exit(1)

try:
    s = VulnerabilityScanner()
    scan = s.scan_repository('Vijay-code-ops/Interactive-Story-Generator-For-Creative-Writers','uip')
    analysis = _analyze_security_scan(scan, 'uip')
    
    print("\n" + "="*60)
    print("DEBUG: Analysis Return Type and Value")
    print(f"Type: {type(analysis)}")
    print(f"Value: {json.dumps(analysis, indent=2) if isinstance(analysis, (dict, list)) else analysis}")
    print("="*60)
    
except Exception as e:
    import traceback
    traceback.print_exc()
