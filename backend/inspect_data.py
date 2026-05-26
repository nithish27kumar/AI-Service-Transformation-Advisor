import json, requests

try:
    scan_resp = requests.post('http://localhost:5000/api/security/scan-repository',
        json={'repository': 'Vijay-code-ops/Interactive-Story-Generator-For-Creative-Writers', 'organization_name': 'uip'}, timeout=60)
    scan_data = scan_resp.json().get('data', {})
    
    analysis_resp = requests.post('http://localhost:5000/api/security/analyze-vulnerabilities',
        json={'scan_data': scan_data, 'organization_name': 'uip'}, timeout=120)

    data = analysis_resp.json().get('data', {})
    print("DEBUG: Full 'data' object content:")
    print(json.dumps(data, indent=2))
except Exception as e:
    print(f"Error: {e}")
