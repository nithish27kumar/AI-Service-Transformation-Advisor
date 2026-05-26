import json
import sys
import os

# Set working directory to the script's directory to ensure relative imports work if any
sys.path.append(os.getcwd())

try:
    from services.vulnerability_scanner import VulnerabilityScanner
    from app import _analyze_security_scan
except ImportError as e:
    print(f"Import Error: {e}")
    sys.exit(1)

try:
    print("="*60)
    print("SCANNING REPOSITORY...")
    print("="*60)
    s = VulnerabilityScanner()
    # Mocking the use_case_id as it was provided in the query
    scan = s.scan_repository('Vijay-code-ops/Interactive-Story-Generator-For-Creative-Writers','uip')
    
    print("\nScan Summary:")
    print(f"  Total vulnerabilities: {len(scan.get('vulnerabilities',[]))}")
    print(f"  Insecure patterns: {len(scan.get('insecure_patterns',[]))}")
    print(f"  Exposed secrets: {len(scan.get('exposed_secrets',[]))}")
    print(f"  Risk score: {scan.get('overall_risk_score')}")
    
    print("\n" + "="*60)
    print("RUNNING AI ANALYSIS...")
    print("="*60)
    analysis = _analyze_security_scan(scan, 'uip')
    
    print("\nAnalysis Summary:")
    print(f"  Critical issues: {len(analysis.get('vulnerability_assessment',{}).get('critical_issues',[]))}")
    print(f"  Risk level: {analysis.get('risk_assessment',{}).get('overall_risk_level')}")
    print(f"  Immediate actions: {len(analysis.get('remediation_strategy',{}).get('immediate_actions',[]))}")
    print(f"  Short-term fixes: {len(analysis.get('remediation_strategy',{}).get('short_term_fixes',[]))}")
    print(f"  DevSecOps tools recommended: {len(analysis.get('devsecops_recommendations',{}).get('security_automation',[]))}")
    
except Exception as e:
    import traceback
    traceback.print_exc()
