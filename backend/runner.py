import subprocess
import time
import requests
import json
import os
import signal

# Start the server
proc = subprocess.Popen(['python', 'app.py'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')
time.sleep(10)

headers = {'Content-Type': 'application/json'}

print("--- Request 1 (Local) ---")
body1 = {"repository": os.getcwd(), "organization_name": "Local Test"}
try:
    r1 = requests.post("http://127.0.0.1:5000/api/security/scan-repository", headers=headers, json=body1, timeout=60)
    print(f"Status: {r1.status_code}")
    print(r1.json())
except Exception as e:
    print(f"Error: {e}")

print("\n--- Request 2 (GitHub) ---")
body2 = {"repository": "Vijay-code-ops/Interactive-Story-Generator-For-Creative-Writers", "organization_name": "GitHub Test"}
try:
    r2 = requests.post("http://127.0.0.1:5000/api/security/scan-repository", headers=headers, json=body2, timeout=60)
    print(f"Status: {r2.status_code}")
    print(r2.json())
except Exception as e:
    print(f"Error: {e}")

# Shutdown
os.kill(proc.pid, signal.SIGTERM)
out, err = proc.communicate()
print("\n--- Server Logs ---")
print(out)
print(err)
