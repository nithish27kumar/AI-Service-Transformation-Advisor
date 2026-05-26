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
    
    va = analysis.get('vulnerability_assessment', {})
    print(f"Overall Risk Score: {va.get('overall_risk_score')}")
    sb = va.get('severity_breakdown', {})
    print(f"Severity Breakdown: Critical: {sb.get('critical')}, High: {sb.get('high')}, Medium: {sb.get('medium')}, Low: {sb.get('low')}")
    
    ra = analysis.get('risk_assessment', {})
    print(f"Total Issues: {ra.get('total_issues')}")
    print(f"Security Trend: {ra.get('security_trend')}")
    
    rs = analysis.get('remediation_strategy', [])
    print(f"Number of Remediation Steps: {len(rs)}")
    if len(rs) > 0:
        print("Top remediation task:", rs[0].get('name'))
        
    ds = analysis.get('devsecops_recommendations', {})
    print(f"Outdated Packages found: {len(ds.get('outdated_packages', []))}")
    print(f"Dependency Vulnerabilities found: {len(ds.get('dependency_vulnerabilities', []))}")
    
    print("="*60)
    
except Exception as e:
    import traceback
    traceback.print_exc()
