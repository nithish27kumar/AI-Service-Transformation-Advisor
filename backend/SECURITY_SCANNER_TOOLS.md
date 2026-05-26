# Security Scanner Tooling

The repository scanner now supports two modes:

1. Heuristics mode (always available)
2. External scanner mode (auto-enabled when tools are installed)

## Auto-detected external tools

The backend checks PATH at runtime and runs available tools:

- `bandit` for Python SAST findings
- `semgrep` for multi-language SAST findings
- `trivy` for filesystem dependency/container findings
- `grype` for dependency vulnerability findings

If a tool is missing, scanning continues using heuristics only.

## Install commands (Windows PowerShell)

```powershell
# Python-based scanners (inside your venv recommended)
pip install bandit semgrep

# Native scanners (Chocolatey)
choco install aquasecurity-trivy -y
choco install anchore-grype -y

# Verify
bandit --version
semgrep --version
trivy --version
grype version
```

## Output behavior

- Heuristic findings are always included.
- External findings are merged into existing response sections:
  - `insecure_patterns` (Bandit + Semgrep)
  - `dependency_vulnerabilities` (Trivy + Grype)
- Existing API response shape is preserved.
