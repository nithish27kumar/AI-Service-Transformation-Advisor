filename = 'app.py'
with open(filename, 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_line = -1
for i, line in enumerate(lines):
    if "def _build_local_security_analysis" in line:
        start_line = i
        break

if start_line != -1:
    print(f"DEBUG: Found _build_local_security_analysis at line {start_line + 1}")
    end_line = min(start_line + 150, len(lines))
    for i in range(start_line, end_line):
        print(f"{i+1:4}: {lines[i]}", end="")
else:
    print("Function not found")
