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
    print("FINAL ANALYSIS SUMMARY")
    print("="*60)
    
    if isinstance(analysis, dict):
        va = analysis.get('vulnerability_assessment', {})
        print(f"Overall Risk Score: {va.get('overall_risk_score', 'N/A')}")
        sb = va.get('severity_breakdown', {})
        print(f"Severity Breakdown: Critical: {sb.get('critical', 0)}, High: {sb.get('high', 0)}, Medium: {sb.get('medium', 0)}, Low: {sb.get('low', 0)}")
        
        ra = analysis.get('risk_assessment', {})
        print(f"Total Issues: {ra.get('total_issues', 0)}")
        print(f"Security Trend: {ra.get('security_trend', 'N/A')}")
        
        rs = analysis.get('remediation_strategy', [])
        print(f"Number of Remediation Steps: {len(rs) if isinstance(rs, list) else 'N/A'}")
            
        ds = analysis.get('devsecops_recommendations', {})
        if isinstance(ds, dict):
            print(f"Outdated Packages found: {len(ds.get('outdated_packages', []))}")
            print(f"Dependency Vulnerabilities found: {len(ds.get('dependency_vulnerabilities', []))}")
        elif isinstance(ds, list):
             print(f"DevSecOps Recommendations (List): {len(ds)}")
    else:
        print(f"Analysis returned unexpected type: {type(analysis)}")
        print(analysis)
    
    print("="*60)
    
except Exception as e:
    import traceback
    traceback.print_exc()
