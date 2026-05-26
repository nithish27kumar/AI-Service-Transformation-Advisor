import requests

try:
    print("Testing API with restarted backend...\n")
    scan_resp = requests.post("http://localhost:5000/api/security/scan-repository",
        json={"repository": "Vijay-code-ops/Interactive-Story-Generator-For-Creative-Writers", "organization_name": "uip"}, timeout=45)
    scan_data = scan_resp.json().get("data", {})
    
    analysis_resp = requests.post("http://localhost:5000/api/security/analyze-vulnerabilities",
        json={"scan_data": scan_data, "organization_name": "uip"}, timeout=15)
    
    data = analysis_resp.json().get("data", {})
    ra = data.get("risk_assessment", {})
    
    print(f"[CHECK] overall_risk_level: {ra.get('overall_risk_level', 'MISSING')}")
    print(f"[CHECK] risk_scores keys: {list(ra.get('risk_scores', {}).keys()) if ra.get('risk_scores') else 'MISSING'}")
    print(f"[CHECK] critical_issues: {len(data.get('vulnerability_assessment', {}).get('critical_issues', []))}")
    
    if ra.get('overall_risk_level') and ra.get('risk_scores'):
        print("\n[OK] All expected fields present!")
    else:
        print("\n[ERROR] Fields still missing")
except Exception as e:
    print(f"Error: {e}")
