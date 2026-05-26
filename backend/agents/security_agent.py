"""
Security analysis agent that uses Groq directly for real AI recommendations.
"""
import json
import os
from datetime import datetime
from typing import Any, Dict, List


class SecurityAIAgents:
    """Single-responsibility security analysis service with real Groq-backed analysis."""

    def __init__(self):
        self.api_key = os.getenv('GROQ_API_KEY')
        self.model_name = os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')
        self.client = self._create_client()

    def _create_client(self):
        if not self.api_key:
            raise RuntimeError('GROQ_API_KEY is required for security analysis')

        try:
            from groq import Groq
            return Groq(api_key=self.api_key)
        except Exception as exc:
            raise RuntimeError(f'Groq client unavailable: {exc}')

    def analyze_vulnerabilities(self, scan_data: dict, org_name: str) -> dict:
        """Analyze vulnerability scan results with Groq."""
        print(f"\n{'='*80}")
        print(f"🔬 AI VULNERABILITY ANALYSIS FOR: {org_name}")
        print(f"{'='*80}\n")

        if self.client:
            return self._analyze_with_groq(scan_data, org_name)

        raise RuntimeError('Groq client is not available')

    def _analyze_with_groq(self, scan_data: dict, org_name: str) -> dict:
        prompt = {
            'organization': org_name,
            'instructions': [
                'Review the security scan data and return a JSON object only.',
                'The JSON must include vulnerability_assessment, risk_assessment, remediation_strategy, and devsecops_recommendations.',
                'Keep recommendations concrete, prioritized, and tied to the provided scan findings.',
                'Include immediate_actions, short_term_fixes, and an implementation_roadmap.',
                'Do not include markdown or explanatory text outside JSON.'
            ],
            'scan_data': scan_data,
        }

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                    'role': 'system',
                    'content': 'You are a senior AppSec and DevSecOps expert. Return strict JSON only.'
                },
                {
                    'role': 'user',
                    'content': json.dumps(prompt, indent=2)
                }
            ],
            temperature=0.2,
            max_tokens=2500,
        )

        content = response.choices[0].message.content.strip()
        analysis = self._parse_model_output(content)

        return {
            'status': 'success',
            'analysis': analysis,
            'timestamp': datetime.now().isoformat(),
            'organization': org_name,
            'analysis_mode': 'groq',
        }

    def _parse_model_output(self, content: str) -> Dict[str, Any]:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            start = content.find('{')
            end = content.rfind('}')

    def _parse_model_output(self, content: str) -> Dict[str, Any]:
            raise

    def _analyze_locally(self, scan_data: dict, org_name: str) -> dict:
        vulnerabilities = self._collect_vulnerabilities(scan_data)
        critical_items = [item for item in vulnerabilities if item.get('severity', '').upper() == 'CRITICAL']
        high_items = [item for item in vulnerabilities if item.get('severity', '').upper() == 'HIGH']

        top_findings = critical_items[:3] or vulnerabilities[:3]

        critical_items = [item for item in vulnerabilities if item.get('severity', '').upper() == 'CRITICAL']
