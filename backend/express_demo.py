#!/usr/bin/env python3
"""
Express Demo - Fast test without waiting for full CrewAI execution
Shows the automation framework generating files
"""
import json
from automation_executor import AutomationImplementer

def main():
    print("\n" + "="*80)
    print("⚡ EXPRESS DEMO - Automatic Implementation in Action")
    print("="*80 + "\n")
    
    mocked_analysis = {
        "organization": "TechInnovation Corp",
        "opportunities": [
            {
                "task_id": "OPP-001",
                "opportunity_title": "AI Testing Automation",
                "ai_solution": "AI Test Generation",
                "category": "testing",
                "potential_savings": 15000,
                "implementation_effort": "Medium"
            },
            {
                "task_id": "OPP-002",
                "opportunity_title": "Automated Documentation",
                "ai_solution": "Auto Documentation",
                "category": "documentation",
                "potential_savings": 10000,
                "implementation_effort": "Low"
            }
        ]
    }
    
    print("📊 Sample Analysis Results:")
    print(f"   Organization: {mocked_analysis['organization']}")
    print(f"   Opportunities Found: {len(mocked_analysis['opportunities'])}\n")
    
    # NOW: Automatic Implementation
    print("🤖 NOW IMPLEMENTING AUTOMATICALLY...\n")
    
    implementer = AutomationImplementer("TechInnovation Corp")
    results = implementer.execute_transformations(mocked_analysis)
    
    print("\n" + "="*80)
    print("📋 IMPLEMENTATION RESULTS")
    print("="*80 + "\n")
    
    print(f"✅ Implementations Completed: {results['success_count']}")
    print(f"❌ Failed: {results['failed_count']}\n")
    
    print("📁 Files Created:")
    for impl in results.get('implementations', []):
        status_emoji = "✅" if impl['status'] == 'implemented' else "❌"
        print(f"   {status_emoji} {impl['solution']}")
        if 'files_created' in impl:
            for f in impl['files_created']:
                print(f"      → {f}")
    
    print("\n" + "="*80)
    print(f"📊 Report Location: {results.get('report_path', 'AI_IMPLEMENTATION_REPORT.md')}")
    print("="*80 + "\n")
    
    # Show report content
    if results.get('report_path'):
        try:
            with open(results['report_path'], 'r') as f:
                report_content = f.read()
                print("📄 IMPLEMENTATION REPORT:")
                print("-" * 80)
                print(report_content[:2000])  # First 2000 chars
                if len(report_content) > 2000:
                    print("\n... (truncated, see full file for details)")
                print("-" * 80)
        except:
            print("(Report file being written...)")

if __name__ == "__main__":
    main()
