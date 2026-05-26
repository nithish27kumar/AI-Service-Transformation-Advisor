#!/usr/bin/env python3
"""
Quick Validation - Verify all imports and basic functionality
"""
# Load environment variables FIRST
from dotenv import load_dotenv
load_dotenv()

import sys
import os

print("\n" + "="*80)
print("🔍 QUICK VALIDATION - Checking System Setup")
print("="*80 + "\n")

# Step 1: Check Python
print("1️⃣  Python Version:")
print(f"   ✅ {sys.version}")

# Step 2: Check .env
print("\n2️⃣  Environment Variables:")
from dotenv import load_dotenv
load_dotenv()
groq_key = os.getenv('GROQ_API_KEY')
if groq_key and len(groq_key) > 10:
    print(f"   ✅ GROQ_API_KEY: {groq_key[:20]}...***")
else:
    print(f"   ❌ GROQ_API_KEY: Not found or invalid")
    sys.exit(1)

# Step 3: Check imports
print("\n3️⃣  Module Imports:")
try:
    print("   - Checking crewai...")
    from crewai import Agent, Task, Crew
    print("   ✅ crewai imported")
    
    print("   - Checking langchain...")
    from langchain.tools import tool
    print("   ✅ langchain.tools imported")
    
    print("   - Checking crewai_crew...")
    from crewai_crew import TransformationCrew
    print("   ✅ crewai_crew imported")
    
    print("   - Checking orchestrator...")
    from services.orchestrator import AITransformationOrchestrator
    print("   ✅ orchestrator imported")
    
    print("   - Checking automation_executor...")
    from automation_executor import AutomationImplementer
    print("   ✅ automation_executor imported")
    
except ImportError as e:
    print(f"   ❌ Import failed: {e}")
    sys.exit(1)

# Step 4: Check files
print("\n4️⃣  Generated Files Check:")
from pathlib import Path
test_files = [
    'test_ai_generated.py',
    'ai_doc_generator.py', 
    'ai_code_reviewer.py',
    'ai_smart_deployment.py',
    'ai_monitoring.py',
    'AI_IMPLEMENTATION_REPORT.md'
]
for f in test_files:
    exists = " ✅ " if Path(f).exists() else " 🆕 "
    print(f"   {exists}{f}")

# Step 5: Verify classes
print("\n5️⃣  Class Verification:")
try:
    crew = TransformationCrew()
    print("   ✅ TransformationCrew instantiated")
    
    orchestrator = AITransformationOrchestrator()
    print("   ✅ AITransformationOrchestrator instantiated")
    
    implementer = AutomationImplementer("TestOrg")
    print("   ✅ AutomationImplementer instantiated")
    
except Exception as e:
    print(f"   ❌ Instantiation failed: {e}")
    sys.exit(1)

print("\n" + "="*80)
print("✅ ALL SYSTEMS READY!")
print("="*80)
print("\n📊 Next Steps:")
print("   1. Run: python demo_full_transformation.py (This will call CrewAI)")
print("   2. Or start Flask: python app.py")
print("   3. Or test directly: See QUICK-TEST-NOW.md")
print("\n")
