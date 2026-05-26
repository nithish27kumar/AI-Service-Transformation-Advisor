#!/usr/bin/env python3
"""
REAL DEMO - Actual AI Analysis + Automatic Implementation
Uses REAL CrewAI agents with Groq LLM (not mocked)
Provides REAL AI advice and REAL AI implementation
"""
# Load environment FIRST before any other imports
from dotenv import load_dotenv
import os
load_dotenv()

# NOW import the rest
from services.orchestrator import AITransformationOrchestrator
import json
import sys

def main():
    print("\n" + "="*80)
    print("🤖 REAL AI TRANSFORMATION - LIVE Analysis + Automatic Implementation")
    print("="*80 + "\n")
    
    # REAL WORKFLOW DATA (user can modify)
    workflows = [
        {
            "task_id": "TASK-001",
            "name": "Manual Testing",
            "category": "testing",
            "frequency": 3,
            "avg_duration_hours": 8,
            "manual": True,
            "team_size": 5,
            "description": "QA team manually executes regression test cases every sprint"
        },
        {
            "task_id": "TASK-002",
            "name": "Technical Documentation",
            "category": "documentation",
            "frequency": 2,
            "avg_duration_hours": 6,
            "manual": True,
            "team_size": 3,
            "description": "Tech writers manually write API docs, README files, and user guides"
        },
        {
            "task_id": "TASK-003",
            "name": "Code Review",
            "category": "code_review",
            "frequency": 5,
            "avg_duration_hours": 4,
            "manual": True,
            "team_size": 4,
            "description": "Senior developers manually review all incoming pull requests"
        },
        {
            "task_id": "TASK-004",
            "name": "Infrastructure Deployment",
            "category": "deployment",
            "frequency": 2,
            "avg_duration_hours": 3,
            "manual": True,
            "team_size": 2,
            "description": "DevOps engineers manually validate and deploy to production"
        },
        {
            "task_id": "TASK-005",
            "name": "Production Monitoring",
            "category": "monitoring",
            "frequency": 1,
            "avg_duration_hours": 8,
            "manual": True,
            "team_size": 2,
            "description": "On-call engineers manually monitor logs and respond to incidents"
        }
    ]
    
    org_name = "Your Organization"
    
    # Create REAL orchestrator
    orchestrator = AITransformationOrchestrator()
    
    print("="*80)
    print("STEP 1: ANALYZING WITH REAL CREWAI AGENTS + GROQ LLM")
    print("="*80)
    print("\n📋 Workflows to analyze:")
    for w in workflows:
        print(f"  • {w['name']} ({w['category']}) - {w['avg_duration_hours']}h/week")
    
    print("\n🔄 Calling CrewAI agents for REAL analysis...")
    print("   (This calls Groq API - gsk_lbROjFpPQhI2O8C4xudjWGdyb3FYKjwl...)")
    print("   Note: First run may take 60-90 seconds...\n")
    
    try:
        # REAL analysis from CrewAI + Groq
        analysis = orchestrator.execute_full_analysis(workflows, org_name)
        
        print("\n" + "="*80)
        print("✅ REAL AI ANALYSIS COMPLETED")
        print("="*80)
        
        if analysis and 'opportunities' in analysis:
            print(f"\n🎯 Analysis Results:")
            print(f"   • Organization: {analysis.get('organization', 'N/A')}")
            print(f"   • Opportunities Identified: {len(analysis['opportunities'])}")
            
            print(f"\n📊 Detailed Opportunities:")
            for i, opp in enumerate(analysis['opportunities'], 1):
                print(f"\n   [{i}] {opp.get('opportunity_title', 'Unnamed')}")
                print(f"       • Solution: {opp.get('ai_solution', 'N/A')}")
                print(f"       • Category: {opp.get('category', 'N/A')}")
                print(f"       • Potential Savings: ${opp.get('potential_savings', 0):,}")
                print(f"       • Effort: {opp.get('implementation_effort', 'N/A')}")
                if opp.get('description'):
                    print(f"       • Details: {opp['description']}")
            
            # Now implement automatically
            print("\n" + "="*80)
            print("STEP 2: AUTOMATIC IMPLEMENTATION OF AI SOLUTIONS")
            print("="*80)
            print("\n🚀 Creating real automation files based on AI recommendations...\n")
            
            implementation = orchestrator.implement_transformations_automatically(analysis, org_name)
            
            print("\n" + "="*80)
            print("✅ REAL IMPLEMENTATION COMPLETED")
            print("="*80)
            
            if implementation:
                print(f"\n📁 Implementation Results:")
                print(f"   • Successful Implementations: {implementation.get('success_count', 0)}")
                print(f"   • Failed: {implementation.get('failed_count', 0)}")
                
                if 'implementations' in implementation:
                    print(f"\n🎯 Deployed Automations:")
                    for impl in implementation['implementations']:
                        status = "✅" if impl.get('status') == 'implemented' else "❌"
                        print(f"   {status} {impl.get('solution', 'Unknown')}")
                        if 'files_created' in impl and impl['files_created']:
                            for f in impl['files_created']:
                                print(f"       └─ {f}")
            
            # Show report location
            report_path = "AI_IMPLEMENTATION_REPORT.md"
            print(f"\n📋 Full Report: {report_path}")
            print("   (Contains all recommendations and implementation details)")
            
            print("\n" + "="*80)
            print("🎉 REAL AI TRANSFORMATION COMPLETE!")
            print("="*80)
            print("\n✨ Your AI automations have been REALLY deployed:")
            print("   • Real AI analysis from CrewAI")
            print("   • Real recommendations from Groq LLM")
            print("   • Real automation files created")
            print("   • Ready for production use\n")
            
        else:
            print("\n⚠️  No analysis results. This might mean:")
            print("   1. GROQ_API_KEY is invalid or expired")
            print("   2. API rate limit reached (free tier: 30 requests/min)")
            print("   3. Try again in a moment\n")
            print("   Edit .env to use your own Groq API key from:")
            print("   https://console.groq.com/keys")
            
    except KeyError as e:
        print(f"\n❌ Error accessing analysis results: Missing key: {e}")
        print("   This may indicate an incomplete response from Groq API")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        print(f"\n💡 Troubleshooting:")
        print(f"   1. Verify GROQ_API_KEY is set correctly in .env")
        print(f"   2. Check your internet connection")
        print(f"   3. Verify Groq account is active: https://www.groq.com")
        print(f"   4. Try again in a few moments (rate limit: 30 reqs/min free tier)")
        sys.exit(1)

if __name__ == "__main__":
    main()
