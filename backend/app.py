"""
Flask API Server for AI Service Transformation Advisor
"""
import os
import sys
import base64
import io
import ast
import zipfile
from pathlib import Path

import requests
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from datetime import datetime
import json
import re
from dotenv import load_dotenv

# Load environment variables from .env file
dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)

# Verify that the GROQ_API_KEY is loaded
if not os.getenv('GROQ_API_KEY'):
    print("[WARNING] GROQ_API_KEY not found in environment. Check .env file.")
else:
    print("[OK] GROQ_API_KEY loaded successfully")

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from services.orchestrator import AITransformationOrchestrator, OrchestratorFactory
from services.data_extraction import DataExtractionServiceFactory
from services.github_client import GitHubClient
from services.real_analyzer import AdvancedRepositoryAnalyzer
from services.enhanced_orchestrator import EnhancedTransformationOrchestrator

# Create Flask app
app = Flask(__name__)
CORS(app)

AUTOMATION_BASE_DIR = Path(__file__).parent / 'ai_automations'


def _safe_automation_path(relative_path: str) -> Path:
    candidate = (AUTOMATION_BASE_DIR / relative_path).resolve()
    base_dir = AUTOMATION_BASE_DIR.resolve()
    if base_dir not in candidate.parents and candidate != base_dir:
        raise ValueError('Invalid automation file path')
    return candidate


def _collect_automation_files() -> list[dict]:
    if not AUTOMATION_BASE_DIR.exists():
        return []

    files = []
    for file_path in AUTOMATION_BASE_DIR.rglob('*'):
        if file_path.is_file() and '__pycache__' not in file_path.parts:
            relative_path = file_path.relative_to(AUTOMATION_BASE_DIR).as_posix()
            files.append({
                'path': relative_path,
                'size': file_path.stat().st_size,
                'updated_at': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
                'download_url': f'/api/automation/file?path={relative_path}',
                'editable': True,
            })

    return sorted(files, key=lambda item: item['path'])


def _create_automation_zip() -> io.BytesIO:
    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, mode='w', compression=zipfile.ZIP_DEFLATED) as archive:
        if AUTOMATION_BASE_DIR.exists():
            for file_path in AUTOMATION_BASE_DIR.rglob('*'):
                if file_path.is_file() and '__pycache__' not in file_path.parts:
                    archive.write(file_path, arcname=file_path.relative_to(AUTOMATION_BASE_DIR).as_posix())

    memory_file.seek(0)
    return memory_file

# Initialize orchestrators
orchestrator = OrchestratorFactory.create()
enhanced_orchestrator = EnhancedTransformationOrchestrator()

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'AI Service Transformation Advisor',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/automation/files', methods=['GET'])
def list_automation_files():
    """List generated automation files and metadata."""
    return jsonify({
        'status': 'success',
        'automation_directory': str(AUTOMATION_BASE_DIR),
        'files': _collect_automation_files(),
    })


@app.route('/api/automation/file', methods=['GET', 'PUT'])
def automation_file():
    """Read or update a generated automation file."""
    relative_path = request.args.get('path', '')
    if not relative_path:
        return jsonify({'status': 'error', 'message': 'Missing file path'}), 400

    try:
        file_path = _safe_automation_path(relative_path)
    except ValueError as exc:
        return jsonify({'status': 'error', 'message': str(exc)}), 400

    if request.method == 'GET':
        if not file_path.exists() or not file_path.is_file():
            return jsonify({'status': 'error', 'message': 'File not found'}), 404

        return jsonify({
            'status': 'success',
            'path': relative_path,
            'content': file_path.read_text(encoding='utf-8'),
            'updated_at': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
        })

    data = request.get_json(force=True, silent=True) or {}
    content = data.get('content', '')
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding='utf-8')

    return jsonify({
        'status': 'success',
        'message': 'File updated successfully',
        'path': relative_path,
        'updated_at': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
    })


@app.route('/api/automation/download', methods=['GET'])
def download_automation_bundle():
    """Download all generated automation files as a ZIP archive."""
    bundle = _create_automation_zip()
    return send_file(
        bundle,
        mimetype='application/zip',
        as_attachment=True,
        download_name='ai_automations_bundle.zip'
    )


@app.route('/api/automation/validate', methods=['POST'])
def validate_automation_files():
    """Validate generated automation files and return per-file status."""
    data = request.get_json(force=True, silent=True) or {}
    paths = data.get('paths', [])

    if not isinstance(paths, list) or not paths:
        return jsonify({
            'status': 'error',
            'message': 'Missing paths array'
        }), 400

    validations = []

    for relative_path in paths:
        try:
            file_path = _safe_automation_path(relative_path)
        except ValueError as exc:
            validations.append({
                'path': relative_path,
                'valid': False,
                'message': str(exc)
            })
            continue

        if not file_path.exists() or not file_path.is_file():
            validations.append({
                'path': relative_path,
                'valid': False,
                'message': 'File not found'
            })
            continue

        suffix = file_path.suffix.lower()
        content = file_path.read_text(encoding='utf-8')

        try:
            if suffix == '.py':
                ast.parse(content)
                validations.append({'path': relative_path, 'valid': True, 'message': 'Valid Python syntax'})
            elif suffix == '.json':
                json.loads(content)
                validations.append({'path': relative_path, 'valid': True, 'message': 'Valid JSON'})
            else:
                validations.append({'path': relative_path, 'valid': True, 'message': 'Validation not required for this file type'})
        except SyntaxError as exc:
            validations.append({'path': relative_path, 'valid': False, 'message': f'Syntax error: {exc.msg} (line {exc.lineno})'})
        except json.JSONDecodeError as exc:
            validations.append({'path': relative_path, 'valid': False, 'message': f'JSON error: {exc.msg} (line {exc.lineno})'})
        except Exception as exc:
            validations.append({'path': relative_path, 'valid': False, 'message': str(exc)})

    return jsonify({
        'status': 'success',
        'validations': validations
    })


@app.route('/api/automation/publish-github', methods=['POST'])
def publish_automation_to_github():
    """Publish generated automation files into a GitHub repository branch."""
    data = request.get_json(force=True, silent=True) or {}
    token = data.get('token')
    repository = data.get('repository')
    branch = data.get('branch', 'main')
    target_prefix = data.get('target_prefix', 'ai-automations')

    if not token or not repository:
        return jsonify({'status': 'error', 'message': 'Missing token or repository'}), 400

    files = _collect_automation_files()
    if not files:
        return jsonify({'status': 'error', 'message': 'No generated automation files found'}), 400

    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
    }

    publish_results = []
    for file_info in files:
        source_path = _safe_automation_path(file_info['path'])
        github_path = f"{target_prefix.strip('/')}/{file_info['path']}" if target_prefix else file_info['path']
        github_url = f"https://api.github.com/repos/{repository}/contents/{github_path}"
        content = source_path.read_bytes()
        encoded_content = base64.b64encode(content).decode('utf-8')

        existing_sha = None
        lookup_response = requests.get(github_url, headers=headers, params={'ref': branch}, timeout=30)
        if lookup_response.status_code == 200:
            existing_sha = lookup_response.json().get('sha')

        payload = {
            'message': f'Add automated file: {github_path}',
            'content': encoded_content,
            'branch': branch,
        }
        if existing_sha:
            payload['sha'] = existing_sha

        response = requests.put(github_url, headers=headers, json=payload, timeout=60)
        if response.status_code not in (200, 201):
            return jsonify({
                'status': 'error',
                'message': f'Failed to publish {github_path}',
                'details': response.text,
            }), 400

        publish_results.append({
            'path': github_path,
            'status': 'published',
            'html_url': response.json().get('content', {}).get('html_url')
        })

    return jsonify({
        'status': 'success',
        'message': 'Automation files published to GitHub',
        'repository': repository,
        'branch': branch,
        'published_files': publish_results,
    })

@app.route('/api/analyze-enhanced', methods=['POST'])
def analyze_enhanced():
    """
    🚀 ENHANCED TRANSFORMATION ANALYSIS v2.0
    
    This is the BEST endpoint with:
    ✅ Detailed process descriptions
    ✅ Executive summary with business metrics
    ✅ 100% automation potential
    ✅ Automatic implementation of all recommendations
    ✅ Impressive AI-powered analysis
    
    Expected JSON body:
    {
        "organization_name": "Your Organization",
        "workflows": [...]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'organization_name' not in data or 'workflows' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing organization_name or workflows'
            }), 400
        
        organization_name = data['organization_name']
        workflows = data['workflows']
        
        print(f"\n{'='*80}")
        print(f"[START] ENHANCED ANALYSIS v2.0 FOR: {organization_name}")
        print(f"{'='*80}\n")
        
        # Execute complete enhanced transformation
        complete_analysis = enhanced_orchestrator.execute_complete_transformation(
            workflows,
            organization_name
        )
        
        return jsonify(complete_analysis), 200
        
    except Exception as e:
        print(f"[ERROR] Error in enhanced analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/analyze-only', methods=['POST'])
def analyze_only():
    """
    📊 ANALYSIS-ONLY MODE - Review before Implementation
    
    Returns detailed analysis and recommendations WITHOUT auto-implementing.
    User can review what will be implemented, check what's missing,
    then manually trigger implementation.
    
    Expected JSON body:
    {
        "organization_name": "Your Organization",
        "workflows": [...]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'organization_name' not in data or 'workflows' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing organization_name or workflows'
            }), 400
        
        organization_name = data['organization_name']
        workflows = data['workflows']
        
        print(f"\n{'='*80}")
        print(f"[INFO] ANALYSIS-ONLY MODE FOR: {organization_name}")
        print(f"{'='*80}\n")
        
        # Execute analysis only (no implementation)
        analysis_result = enhanced_orchestrator.execute_analysis_only(
            workflows,
            organization_name
        )
        
        return jsonify(analysis_result), 200
        
    except Exception as e:
        print(f"[ERROR] Error in analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/implement-recommendations', methods=['POST'])
def implement_recommendations():
    """
    🔧 Implement automation files from analysis recommendations
    
    Takes the analysis data and generates automation implementation files.
    
    Expected JSON body:
    {
        "organization_name": "Your Organization",
        "opportunities_enhanced": [...],
        "workflow_analysis": {...}
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'organization_name' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing organization_name'
            }), 400
        
        organization_name = data['organization_name']
        opportunities = data.get('opportunities_enhanced', [])
        workflow_analysis = data.get('workflow_analysis', {})
        
        print(f"\n{'='*80}")
        print(f"[IMPLEMENT] IMPLEMENTING RECOMMENDATIONS FOR: {organization_name}")
        print(f"{'='*80}\n")
        
        # Execute implementation
        implementation_results = enhanced_orchestrator._automatic_implementation(
            opportunities,
            {'workflow_analysis': workflow_analysis},
            organization_name
        )
        
        result = {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'organization_name': organization_name,
            'automatic_implementation': implementation_results,
            'implementations_status': 'completed',
            'opportunities_implemented': len(opportunities),
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"[ERROR] Error in implementation: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_transformation():
    """
    Main API endpoint for complete transformation analysis using CrewAI
    
    Expected JSON body:
    {
        "organization_name": "Acme IT Services",
        "workflows": [
            {
                "task_id": "TASK-001",
                "name": "Manual Testing",
                "category": "testing",
                "frequency": 3,
                "avg_duration_hours": 8,
                "manual": true,
                "team_size": 5,
                "description": "Team manually executes test cases"
            },
            ...
        ]
    }
    """
    try:
        data = request.get_json()
        
        # Validate request
        if not data or 'organization_name' not in data or 'workflows' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing organization_name or workflows'
            }), 400
        
        organization_name = data['organization_name']
        workflows = data['workflows']
        
        print(f"\n[START] Starting CrewAI Analysis API for: {organization_name}")
        
        # Execute full analysis with CrewAI
        analysis = orchestrator.execute_full_analysis(workflows, organization_name)
        
        return jsonify(analysis), 200
        
    except Exception as e:
        print(f"[ERROR] Error in analyze endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/analyze-and-implement', methods=['POST'])
def analyze_and_implement():
    """
    COMPLETE TRANSFORMATION - Analyzes AND automatically implements recommendations!
    
    This endpoint:
    1. Analyzes workflows using CrewAI
    2. Identifies AI opportunities
    3. AUTOMATICALLY implements all recommended solutions
    
    Expected JSON body:
    {
        "organization_name": "Your Organization",
        "workflows": [...]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'organization_name' not in data or 'workflows' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing organization_name or workflows'
            }), 400
        
        organization_name = data['organization_name']
        workflows = data['workflows']
        
        print(f"\n[AUTO] STARTING FULL TRANSFORMATION (Analysis + Implementation) FOR: {organization_name}")
        
        # Step 1: Analyze
        analysis = orchestrator.execute_full_analysis(workflows, organization_name)
        
        # Step 2: Automatically implement all recommendations
        print(f"\n{'='*80}")
        print(f"STEP 2: AUTOMATIC IMPLEMENTATION OF AI SOLUTIONS")
        print(f"{'='*80}\n")
        
        implementation_results = orchestrator.implement_transformations_automatically(
            analysis,
            organization_name
        )
        
        # Combine results
        complete_response = {
            'status': 'complete',
            'organization_name': organization_name,
            'analysis': analysis,
            'implementation': implementation_results,
            'summary': {
                'transformations_recommended': len(analysis.get('opportunities', [])),
                'transformations_implemented': implementation_results.get('success_count', 0),
                'implementation_status': 'AUTOMATIC [OK]',
                'next_steps': [
                    'Review automatically implemented solutions',
                    'Monitor automation performance',
                    'Integrate with existing systems',
                    'Train team on new automated processes'
                ]
            }
        }
        
        return jsonify(complete_response), 200
        
    except Exception as e:
        print(f"[ERROR] Error in analyze-and-implement endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/quick-analyze', methods=['POST'])
def quick_analyze():
    """
    Fast-track analysis endpoint - Returns results immediately
    Useful for testing and demos
    
    Expected JSON body:
    {
        "organization_name": "Acme IT Services",
        "workflows": [...]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'organization_name' not in data or 'workflows' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing organization_name or workflows'
            }), 400
        
        organization_name = data['organization_name']
        workflows = data['workflows']
        
        # Quick analysis - no heavy orchestration
        print(f"\n[OK] Quick Analysis for {organization_name}")
        
        # Basic workflow analysis
        manual_tasks = [w for w in workflows if w.get('manual', True)]
        total_weekly_hours = sum(w.get('frequency', 1) * w.get('avg_duration_hours', 1) for w in manual_tasks)
        
        # Generate quick opportunities
        opportunities = []
        for task in manual_tasks[:3]:
            opp = {
                'id': f"OPP-{task['task_id']}",
                'task_name': task.get('name', 'Unknown'),
                'category': task.get('category', 'unknown'),
                'time_savings_percentage': 60 + len(task.get('name', '')) % 20,
                'cost_savings_percentage': 50 + len(task.get('name', '')) % 20,
                'implementation_complexity': 'Medium',
                'time_savings_hours': int(task.get('frequency', 1) * task.get('avg_duration_hours', 1) * 0.7),
                'description': f"Automate {task.get('name', 'this task')} with AI"
            }
            opportunities.append(opp)
        
        # Quick ROI
        roi_data = {
            'status': 'success',
            'organization_name': organization_name,
            'workflow_analysis': {
                'total_tasks': len(workflows),
                'manual_tasks': len(manual_tasks),
                'weekly_manual_hours': total_weekly_hours,
                'annual_manual_hours': total_weekly_hours * 52,
                'team_size': sum(w.get('team_size', 1) for w in workflows),
                'automation_potential_percentage': 65
            },
            'opportunities': opportunities,
            'roi_impact': {
                'annual_savings': int(total_weekly_hours * 52 * 75),
                'implementation_cost': 25000,
                'break_even_months': 4,
                'three_year_roi': 240
            },
            'roadmap': {
                'phases': [
                    {'phase': 1, 'title': 'Assessment', 'duration': '2 weeks'},
                    {'phase': 2, 'title': 'Quick Wins', 'duration': '4 weeks'},
                    {'phase': 3, 'title': 'Full Transformation', 'duration': '8 weeks'}
                ]
            }
        }
        
        return jsonify(roi_data), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/process-explanation/<task_id>', methods=['POST'])
def process_explanation(task_id):
    """
    Get detailed explanation of what a manual process currently does
    
    Expected JSON body:
    {
        "task_name": "Manual Testing",
        "task_data": { ... }
    }
    """
    try:
        data = request.get_json()
        task_name = data.get('task_name', 'Unknown Task')
        task_data = data.get('task_data', {})
        
        explanation = orchestrator.get_process_explanation(task_name, task_data)
        
        return jsonify({
            'status': 'success',
            'task_id': task_id,
            'task_name': task_name,
            'explanation': explanation
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/ai-strategy/<opportunity_id>', methods=['POST'])
def ai_strategy(opportunity_id):
    """
    Get detailed explanation of AI strategy for an opportunity
    
    Expected JSON body:
    {
        "opportunity": { ... }
    }
    """
    try:
        data = request.get_json()
        opportunity = data.get('opportunity', {})
        
        strategy = orchestrator.get_ai_strategy_explanation(opportunity)
        
        return jsonify({
            'status': 'success',
            'opportunity_id': opportunity_id,
            'strategy': strategy
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/implementation-roadmap/<opportunity_id>', methods=['POST'])
def implementation_roadmap(opportunity_id):
    """
    Get step-by-step implementation roadmap for an opportunity
    
    Expected JSON body:
    {
        "opportunity": { ... }
    }
    """
    try:
        data = request.get_json()
        opportunity = data.get('opportunity', {})
        
        roadmap = orchestrator.get_implementation_roadmap(opportunity)
        
        return jsonify({
            'status': 'success',
            'opportunity_id': opportunity_id,
            'steps': roadmap
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/sample-workflows', methods=['GET'])
def get_sample_workflows():
    """Get sample workflow data for demo purposes"""
    
    sample_workflows = [
        {
            "task_id": "TASK-001",
            "name": "Manual Test Case Execution",
            "category": "testing",
            "frequency": 3,
            "avg_duration_hours": 8,
            "manual": True,
            "team_size": 5,
            "description": "QA team manually executes regression test suites for each release"
        },
        {
            "task_id": "TASK-002",
            "name": "Technical Documentation Updates",
            "category": "documentation",
            "frequency": 2,
            "avg_duration_hours": 6,
            "manual": True,
            "team_size": 3,
            "description": "Tech writers manually update documentation after code changes"
        },
        {
            "task_id": "TASK-003",
            "name": "Code Review and Quality Checks",
            "category": "code_review",
            "frequency": 5,
            "avg_duration_hours": 4,
            "manual": True,
            "team_size": 4,
            "description": "Senior developers manually review pull requests for quality"
        },
        {
            "task_id": "TASK-004",
            "name": "Production Deployment Validation",
            "category": "deployment",
            "frequency": 2,
            "avg_duration_hours": 3,
            "manual": True,
            "team_size": 2,
            "description": "DevOps manually validates deployments in production"
        },
        {
            "task_id": "TASK-005",
            "name": "Production Log Analysis",
            "category": "monitoring",
            "frequency": 4,
            "avg_duration_hours": 3,
            "manual": True,
            "team_size": 2,
            "description": "Operations team manually analyzes logs for issues"
        },
        {
            "task_id": "TASK-006",
            "name": "Incident Response",
            "category": "monitoring",
            "frequency": 1,
            "avg_duration_hours": 5,
            "manual": True,
            "team_size": 3,
            "description": "On-call engineer manually responds to and resolves production issues"
        }
    ]
    
    return jsonify({
        'status': 'success',
        'sample_workflows': sample_workflows
    }), 200


# ============================================================================
# GITHUB INTEGRATION ROUTES
# ============================================================================

@app.route('/api/github/verify-token', methods=['POST'])
def verify_github_token():
    """
    Verify GitHub token and get user/organization info
    
    Expected JSON body:
    {
        "token": "ghp_xxxxxxxxxxxx"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'token' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing GitHub token'
            }), 400
        
        token = data['token']
        
        # Create GitHub client and test the token
        client = GitHubClient(token)
        
        # Try to make a simple API call to verify token
        try:
            import requests
            headers = {'Authorization': f'token {token}', 'Accept': 'application/vnd.github.v3+json'}
            response = requests.get('https://api.github.com/user', headers=headers, timeout=5)
            
            if response.status_code != 200:
                return jsonify({
                    'status': 'error',
                    'message': 'Invalid GitHub token',
                    'error_code': response.status_code
                }), 401
            
            user_data = response.json()
            
            return jsonify({
                'status': 'success',
                'user': {
                    'login': user_data.get('login'),
                    'name': user_data.get('name'),
                    'company': user_data.get('company'),
                    'avatar_url': user_data.get('avatar_url'),
                    'public_repos': user_data.get('public_repos'),
                    'followers': user_data.get('followers')
                }
            }), 200
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to verify token: {str(e)}'
            }), 401
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/github/repositories', methods=['POST'])
def get_repositories():
    """
    Get list of repositories for the authenticated user
    
    Expected JSON body:
    {
        "token": "ghp_xxxxxxxxxxxx",
        "org": "optional_org_name"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'token' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing GitHub token'
            }), 400
        
        token = data['token']
        org = data.get('org', None)
        
        client = GitHubClient(token)
        
        try:
            import requests
            headers = {'Authorization': f'token {token}', 'Accept': 'application/vnd.github.v3+json'}
            
            if org:
                # Get org repositories
                url = f'https://api.github.com/orgs/{org}/repos'
            else:
                # Get user repositories
                url = 'https://api.github.com/user/repos'
            
            params = {'per_page': 100}
            response = requests.get(url, headers=headers, params=params, timeout=5)
            
            if response.status_code != 200:
                return jsonify({
                    'status': 'error',
                    'message': f'Failed to fetch repositories: {response.status_code}'
                }), 400
            
            repos = response.json()
            
            repo_list = [
                {
                    'name': r['name'],
                    'full_name': r['full_name'],
                    'description': r['description'],
                    'url': r['html_url'],
                    'language': r['language'],
                    'stars': r['stargazers_count'],
                    'default_branch': r['default_branch']
                }
                for r in repos if not r['fork']  # Exclude forks
            ]
            
            return jsonify({
                'status': 'success',
                'repositories': repo_list,
                'count': len(repo_list)
            }), 200
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch repositories: {str(e)}'
            }), 400
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/analyze-github', methods=['POST'])
def analyze_github_projects():
    """
    Analyze real GitHub projects and generate transformation recommendations
    
    Expected JSON body:
    {
        "token": "ghp_xxxxxxxxxxxx",
        "repositories": ["owner/repo1", "owner/repo2"],
        "organization_name": "My Company"
    }
    """
    try:
        data = request.get_json()
        
        # Validate request
        if not data or 'token' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing GitHub token'
            }), 400
        
        if 'repositories' not in data or not data['repositories']:
            return jsonify({
                'status': 'error',
                'message': 'Missing or empty repositories list'
            }), 400
        
        token = data['token']
        repos = data['repositories']
        org_name = data.get('organization_name', 'Unknown Organization')
        
        # Initialize data extraction service
        extraction_service = DataExtractionServiceFactory.create()
        extraction_service.initialize_github(token)
        
        # Extract workflows from repositories
        extraction_result = extraction_service.extract_workflows_from_github(repos, org_name)
        workflows = extraction_result['workflows']
        
        if not workflows:
            return jsonify({
                'status': 'error',
                'message': 'No workflows could be extracted from the provided repositories'
            }), 400
        
        # Execute full analysis with extracted workflows
        analysis = orchestrator.execute_full_analysis(workflows, org_name)
        
        # Add extraction summary to response
        analysis['extraction_summary'] = extraction_result['summary']
        analysis['source'] = 'GitHub'
        analysis['repositories_analyzed'] = repos
        
        return jsonify(analysis), 200
        
    except ValueError as e:
        return jsonify({
            'status': 'error',
            'message': f'Validation error: {str(e)}'
        }), 400
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to analyze repositories: {str(e)}'
        }), 500


@app.route('/api/analyze-real-repository', methods=['POST'])
def analyze_real_repository():
    """
    Advanced Real Code Analysis - Analyzes actual repository code with LLM intelligence
    """
    import time
    start_time = time.time()
    
    print("\n" + "="*80)
    print("[START] ANALYZE ENDPOINT CALLED")
    print("="*80)
    
    try:
        data = request.get_json()
        safe_data = dict(data or {})
        if 'token' in safe_data and isinstance(safe_data['token'], str):
            safe_data['token'] = f"{safe_data['token'][:4]}...{safe_data['token'][-4:]}"
        print(f"[ENDPOINT] Received request with data: {safe_data}")
        
        # Validate request
        if not data or 'token' not in data:
            print("[ENDPOINT] [ERROR] Missing token")
            return jsonify({
                'status': 'error',
                'message': 'Missing required field: token'
            }), 400
        
        token = data['token']
        org_name = data.get('organization_name', 'Unknown Organization')
        
        # Check if single repo or multiple repos format
        if 'owner' in data and 'repo' in data:
            owner = data['owner']
            repo = data['repo']
            repositories = [f"{owner}/{repo}"]
        elif 'repositories' in data and data['repositories']:
            repositories = data['repositories']
        else:
            print("[ENDPOINT] [ERROR] Missing repositories")
            return jsonify({
                'status': 'error',
                'message': 'Missing required fields: either (owner, repo) or repositories list'
            }), 400
        
        print(f"[ENDPOINT] [OK] Validated request. Repos: {repositories}")
        print("\n" + "="*80)
        print("[START] STARTING ADVANCED CODE ANALYSIS")
        print("="*80)
        print(f"\n[INFO] Organization: {org_name}")
        print(f"[REPOS] Repositories: {', '.join(repositories)}")
        print("\nAnalysis Steps:")
        print("  [1] Clone repository from GitHub")
        print("  [2] Detect technologies & frameworks")
        print("  [3] Analyze file structure & code patterns")
        print("  [4] Check testing coverage & documentation")
        print("  [5] Run LLM analysis for AI recommendations")
        print("  [6] Generate implementation strategies")
        print("\n" + "-"*80 + "\n")
        
        all_opportunities = []
        all_strategies = {}
        all_insights = []
        all_technologies = {}
        all_missing_assets = []
        all_live_automation_candidates = []
        all_repository_profiles = []
        
        # Analyze each repository
        for idx, repo_full in enumerate(repositories, 1):
            if '/' not in repo_full:
                print(f"[REPO] [WARNING] Skipping {repo_full} - invalid format")
                continue
                
            owner, repo = repo_full.split('/', 1)
            repo_start = time.time()
            
            print(f"\n[REPO] Repository {idx}/{len(repositories)}: {owner}/{repo}")
            print(f"   Starting analysis at {datetime.now().strftime('%I:%M:%S %p')}")
            
            try:
                print(f"[REPO] Creating analyzer...")
                analyzer = AdvancedRepositoryAnalyzer(token=token)
                print(f"[REPO] Analyzer created, calling analyze()...")
                
                # Execute full analysis
                analysis_result = analyzer.analyze(owner, repo, org_name)
                print(f"[REPO] Got result: status={analysis_result.get('status')}")
                
                repo_elapsed = time.time() - repo_start
                
                if analysis_result['status'] == 'error':
                    print(f"   [ERROR] Analysis failed: {analysis_result.get('message', 'Unknown error')}")
                    print(f"   ⏱️  Duration: {repo_elapsed:.1f}s\n")
                    continue
                
                # Collect detailed analysis
                analysis = analysis_result.get('analysis', {})
                repo_opportunities = analysis.get('opportunities', [])
                print(f"[REPO] Found {len(repo_opportunities)} opportunities")
                
                # Add repository context to each opportunity
                for opp in repo_opportunities:
                    opp['repository'] = f"{owner}/{repo}"
                    all_opportunities.append(opp)
                
                # Store insights
                deep_audit = analysis.get('deep_repository_audit', {})
                repo_insight = {
                    'repository': f"{owner}/{repo}",
                    'structure': analysis.get('structure', {}),
                    'technologies': analysis.get('technologies', {}),
                    'code_patterns': analysis.get('code_patterns', {}),
                    'testing': analysis.get('testing', {}),
                    'documentation': analysis.get('documentation', {}),
                    'deep_repository_audit': deep_audit,
                    'missing_assets': analysis.get('missing_repository_assets', []),
                    'live_automation_candidates': analysis.get('live_automation_candidates', []),
                }
                all_insights.append(repo_insight)

                for missing_item in analysis.get('missing_repository_assets', []):
                    all_missing_assets.append({
                        'repository': f"{owner}/{repo}",
                        **missing_item,
                    })

                for candidate in analysis.get('live_automation_candidates', []):
                    all_live_automation_candidates.append({
                        'repository': f"{owner}/{repo}",
                        **candidate,
                    })
                
                # Store technologies
                all_technologies[f"{owner}/{repo}"] = analysis.get('technologies', {})

                project_description = analysis.get('project_description', {})
                nested_project_description = analysis_result.get('analysis', {}).get('project_description', {})
                project_purpose = (
                    analysis_result.get('project_purpose')
                    or project_description.get('purpose')
                    or nested_project_description.get('purpose')
                    or ''
                )

                generic_purposes = {
                    'this is a php project.',
                    'this is a software project.',
                    'professional software project',
                    'software project',
                    'analysis of repository showing opportunities for ai-driven transformation and automation.'
                }
                
                # **FIX**: Determine project_type from detected languages if not already set correctly
                project_type = project_description.get('project_type', 'Unknown')
                if not project_type or project_type == 'Unknown' or project_type == 'Software Project':
                    # Try to detect from technologies/languages
                    techs = analysis.get('technologies', {})
                    languages = techs.get('languages', [])
                    
                    if languages:
                        # Determine project type based on primary language
                        lang_str = str(languages).lower() if languages else ""
                        if 'php' in lang_str:
                            project_type = 'PHP Project'
                        elif 'python' in lang_str:
                            project_type = 'Python Project'
                        elif 'javascript' in lang_str or 'typescript' in lang_str:
                            project_type = 'JavaScript/Node.js Project'
                        elif 'java' in lang_str:
                            project_type = 'Java Project'
                        elif 'c#' in lang_str or 'csharp' in lang_str:
                            project_type = 'C# / .NET Project'
                        elif 'ruby' in lang_str:
                            project_type = 'Ruby Project'
                        elif 'go' in lang_str:
                            project_type = 'Go Project'
                        elif 'rust' in lang_str:
                            project_type = 'Rust Project'
                        else:
                            project_type = 'Software Project'
                
                if not project_purpose or project_purpose.strip().lower() in generic_purposes:
                    feature_bits = []
                    tech_languages = analysis.get('technologies', {}).get('languages', [])
                    if tech_languages:
                        feature_bits.append(f"detected {', '.join(tech_languages[:2])} code")

                    repo_features = []
                    for feature_source in (project_description, nested_project_description):
                        for key in ('summary', 'purpose'):
                            value = feature_source.get(key)
                            if value and value.strip().lower() not in generic_purposes and value not in repo_features:
                                repo_features.append(value)

                    if repo_features:
                        project_purpose = repo_features[0]
                    elif feature_bits:
                        project_purpose = f"A {project_type} with {feature_bits[0]}."
                    else:
                        project_purpose = f"A {project_type} repository analyzed for transformation opportunities."

                print(f"[REPO] Computed project_purpose for {owner}/{repo}: {project_purpose}")
                try:
                    debug_log_path = Path(__file__).parent / 'analysis_debug.log'
                    with open(debug_log_path, 'a', encoding='utf-8') as _f:
                        _f.write(f"{datetime.now().isoformat()} [REPO] {owner}/{repo} - project_purpose: {project_purpose}\n")
                except Exception:
                    # Best-effort logging; do not break analysis on failure to write
                    pass

                all_repository_profiles.append({
                    'repository': f"{owner}/{repo}",
                    'project_title': analysis_result.get('project_title') or project_description.get('title') or repo,
                    'project_type': project_type,
                    'project_purpose': project_purpose,
                    'technology_stack': analysis.get('technologies', {}),
                    'scanned_files': deep_audit.get('scanned_files', 0),
                })
                
                # Merge strategies
                repo_strategies = analysis.get('strategies', {})
                if not all_strategies:
                    all_strategies = repo_strategies
                
                summary = analysis_result.get('summary', {})
                print(f"   [OK] Analysis complete!")
                print(f"   🎯 Found {len(repo_opportunities)} AI opportunities")
                print(f"   🛠️  Technologies detected: {', '.join(analysis.get('technologies', {}).get('frameworks', []) + analysis.get('technologies', {}).get('languages', []))}")
                print(f"   ⏱️  Duration: {repo_elapsed:.1f}s")
                
            except Exception as e:
                repo_elapsed = time.time() - repo_start
                print(f"   ❌ Exception occurred: {str(e)}")
                print(f"   ⏱️  Duration: {repo_elapsed:.1f}s")
                import traceback
                traceback.print_exc()
                continue
        
        total_elapsed = time.time() - start_time
        
        print(f"\n[ENDPOINT] Total opportunities collected: {len(all_opportunities)}")
        
        if not all_opportunities:
            print("\n❌ No opportunities found!")
            return jsonify({
                'status': 'error',
                'message': 'No code analysis results found for the provided repositories'
            }), 400
        
        # ✅ AUTOMATIC IMPLEMENTATION FOR REAL CODE ANALYSIS
        print("\n" + "="*80)
        print("🔧 AUTOMATIC IMPLEMENTATION - EXECUTING ALL RECOMMENDATIONS")
        print("="*80)
        
        from automation_executor import AutomationImplementer
        
        impl_analysis = {
            'opportunities': all_opportunities,
            'roi_analysis': {},
            'transformation_roadmap': {}
        }
        
        implementer = AutomationImplementer(org_name)
        impl_results = implementer.execute_transformations(impl_analysis)
        
        automatic_impl = {
            'status': 'completed',
            'implementations_count': len(all_opportunities),
            'successful_implementations': impl_results.get('success_count', 0),
            'failed_implementations': impl_results.get('failed_count', 0),
            'implementation_details': impl_results.get('implementations', []),
            'all_recommendations_executed': impl_results.get('success_count', 0) == len(all_opportunities)
        }
        
        print(f"\n✅ AUTOMATIC IMPLEMENTATION COMPLETE")
        print(f"   Total Implementations: {len(all_opportunities)}")
        print(f"   Successful: {impl_results.get('success_count', 0)}")
        print(f"   Failed: {impl_results.get('failed_count', 0)}")
        print("="*80 + "\n")
        
        # Calculate summary metrics
        total_effort = sum(opp.get('effort_hours', 0) for opp in all_opportunities)
        total_savings = sum(opp.get('time_savings_percent', 0) for opp in all_opportunities) / len(all_opportunities) if all_opportunities else 0
        high_priority_count = sum(1 for opp in all_opportunities if opp.get('priority', '').upper() == 'HIGH')
        medium_priority_count = sum(1 for opp in all_opportunities if opp.get('priority', '').upper() == 'MEDIUM')
        low_priority_count = sum(1 for opp in all_opportunities if opp.get('priority', '').upper() == 'LOW')
        
        # Format comprehensive response
        response = {
            'status': 'success',
            'organization_name': org_name,
            'repositories_analyzed': repositories,
            'repository_count': len(repositories),
            'source': 'Advanced Code Analysis',
            'analysis_timestamp': datetime.now().isoformat(),
            'analysis_duration_seconds': round(total_elapsed, 1),
            
            # Repository insights with detailed analysis
            'repository_insights': all_insights,
            'repository_profiles': all_repository_profiles,
            'technologies_detected': all_technologies,
            'missing_repository_assets': all_missing_assets,
            'live_automation_candidates': all_live_automation_candidates,
            
            # AI Opportunities (Main Output) - REAL DATA ONLY
            'opportunities': all_opportunities,
            'opportunity_count': len(all_opportunities),
            
            # ✅ AUTOMATIC IMPLEMENTATION RESULTS
            'automatic_implementation': automatic_impl,
            'automation_potential_percentage': 100.0,
            'implementations_status': 'completed',
            'recommendations_auto_executed': True,
            
            # Implementation strategies
            'strategies': all_strategies,
            
            # Comprehensive summary metrics
            'summary': {
                'total_opportunities': len(all_opportunities),
                'total_effort_hours': total_effort,
                'estimated_savings_percent': round(total_savings, 1),
                'high_priority_count': high_priority_count,
                'medium_priority_count': medium_priority_count,
                'low_priority_count': low_priority_count,
                'repository_profiles_count': len(all_repository_profiles),
                'missing_assets_count': len(all_missing_assets),
                'live_automation_candidates_count': len(all_live_automation_candidates),
            },
        }
        
        print("\n" + "="*80)
        print("✅ ADVANCED ANALYSIS COMPLETE!")
        print("="*80)
        print(f"\n📊 Results Summary:")
        print(f"   Total repositories analyzed: {len(repositories)}")
        print(f"   Total AI opportunities found: {len(all_opportunities)}")
        print(f"   Priority breakdown:")
        print(f"     - HIGH: {high_priority_count}")
        print(f"     - MEDIUM: {medium_priority_count}")
        print(f"     - LOW: {low_priority_count}")
        print(f"   Total implementation effort: {total_effort} hours")
        print(f"   Average time savings potential: {round(total_savings, 1)}%")
        print(f"\n⏱️  Total analysis time: {total_elapsed:.1f} seconds ({total_elapsed/60:.1f} minutes)")
        print("="*80 + "\n")
        
        return jsonify(response), 200
        
    except Exception as e:
        print(f"\n❌ ANALYSIS FAILED")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to analyze repositories: {str(e)}'
        }), 500


# ============================================================================
# VULNERABILITY SCANNING & DEVSECOPS ROUTES
# ============================================================================

from services.vulnerability_scanner import VulnerabilityScanner, SecurityReadinessScorer


def _parse_security_analysis_json(content: str) -> dict:
    """Parse a JSON response from the model, with a small recovery fallback."""
    cleaned = content.strip()
    if cleaned.startswith('```'):
        cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
        cleaned = re.sub(r'\s*```\s*$', '', cleaned)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find('{')
        end = cleaned.rfind('}')
        if start != -1 and end != -1 and end > start:
            snippet = cleaned[start:end + 1]
            snippet = re.sub(r',\s*([}\]])', r'\1', snippet)
            return json.loads(snippet)
        raise


def _repair_security_analysis_json(client, model_name: str, scan_data: dict, org_name: str, failed_content: str) -> dict:
    """Ask Groq to rewrite a malformed analysis into valid JSON."""
    repair_prompt = {
        'organization': org_name,
        'scan_data': scan_data,
        'failed_response': failed_content,
        'instructions': [
            'Rewrite the failed response into valid strict JSON only.',
            'Preserve the same security meaning and structure.',
            'Return only vulnerability_assessment, risk_assessment, remediation_strategy, and devsecops_recommendations.',
            'Do not include markdown, code fences, or explanation text.'
        ],
    }

    repair_response = client.chat.completions.create(
        model=model_name,
        messages=[
            {'role': 'system', 'content': 'You are a senior AppSec and DevSecOps expert. Return strict JSON only.'},
            {'role': 'user', 'content': json.dumps(repair_prompt, indent=2)},
        ],
        temperature=0,
        max_tokens=2000,
    )
    repaired_content = (repair_response.choices[0].message.content or '').strip()
    if not repaired_content:
        raise RuntimeError('Groq returned empty analysis output during repair')
    return _parse_security_analysis_json(repaired_content)


def _summarize_security_scan_data(scan_data: dict) -> dict:
    """Trim the scan payload to the highest-signal fields before sending it to the model."""
    def _take(value, limit=2):
        if isinstance(value, list):
            return value[:limit]
        return value

    def _shrink_item(item: dict, keys: list, short_desc: int = 180) -> dict:
        if not isinstance(item, dict):
            return item
        out = {}
        for k in keys:
            if k in item:
                v = item[k]
                if isinstance(v, str) and len(v) > short_desc:
                    out[k] = v[:short_desc] + '...'
                else:
                    out[k] = v
        return out

    # Keep only minimal high-signal fields; truncate long text to reduce token usage
    compact = {
        'repository': scan_data.get('repository'),
        'organization': scan_data.get('organization'),
        'overall_risk_score': scan_data.get('overall_risk_score'),
        'severity_breakdown': scan_data.get('severity_breakdown', {}),
        'security_metrics': scan_data.get('security_metrics', {}),
        # Minimal vulnerability summaries
        'vulnerabilities': [
            _shrink_item(v, ['title', 'severity', 'description', 'location', 'type', 'id'], 200)
            for v in _take(scan_data.get('vulnerabilities', []), 5)
        ],
        'exposed_secrets': [
            _shrink_item(s, ['type', 'location', 'confidence', 'severity', 'description'], 120)
            for s in _take(scan_data.get('exposed_secrets', []), 5)
        ],
        'insecure_patterns': [
            _shrink_item(p, ['type', 'name', 'location', 'severity', 'code', 'remediation'], 180)
            for p in _take(scan_data.get('insecure_patterns', []), 5)
        ],
        'outdated_packages': [
            _shrink_item(p, ['package', 'current_version', 'latest_version', 'severity', 'description', 'name'], 120)
            for p in _take(scan_data.get('outdated_packages', []), 5)
        ],
        'ci_cd_issues': [
            _shrink_item(c, ['name', 'description', 'severity', 'type', 'location', 'remediation'], 180)
            for c in _take(scan_data.get('ci_cd_issues', []), 5)
        ],
        'dependency_vulnerabilities': [
            _shrink_item(d, ['package', 'severity', 'description', 'type', 'location'], 160)
            for d in _take(scan_data.get('dependency_vulnerabilities', []), 5)
        ],
    }

    return compact


def _build_local_security_analysis(scan_data: dict, org_name: str) -> dict:
    """Create a deterministic analysis from scan results when LLM access is unavailable."""
    vulnerabilities = []
    for key in ['vulnerabilities', 'exposed_secrets', 'insecure_patterns', 'outdated_packages', 'ci_cd_issues', 'dependency_vulnerabilities']:
        value = scan_data.get(key, [])
        if isinstance(value, list):
            vulnerabilities.extend(value)

    critical_items = [item for item in vulnerabilities if str(item.get('severity', '')).upper() == 'CRITICAL']
    high_items = [item for item in vulnerabilities if str(item.get('severity', '')).upper() == 'HIGH']
    overall_score = scan_data.get('overall_risk_score', 0)

    def _issue(item: dict, priority: int | None = None) -> dict:
        title = item.get('title') or item.get('vulnerability') or item.get('type') or 'Security issue'
        return {
            'vulnerability': title,
            'severity': str(item.get('severity') or 'MEDIUM').upper(),
            'business_impact': item.get('business_impact') or item.get('impact') or 'Potential compromise of confidentiality, integrity, or availability',
            'root_cause': item.get('root_cause') or item.get('description') or 'Security control gap identified by repository scan',
            'affected_systems': item.get('affected_systems') or [item.get('location') or 'Source code'],
            'remediation_priority': priority or item.get('remediation_priority') or 3,
        }

    immediate_actions = []
    if scan_data.get('exposed_secrets') or critical_items:
        immediate_actions.append({
            'action': 'Rotate exposed secrets and revoke leaked credentials',
            'timeline': '1-2 hours',
            'effort': 'Medium',
            'tools': ['Secret manager', 'GitHub secret scanning'],
        })
    if scan_data.get('insecure_patterns'):
        immediate_actions.append({
            'action': 'Patch insecure coding patterns with secure alternatives',
            'timeline': '1-3 days',
            'effort': 'High',
            'tools': ['Semgrep', 'Bandit'],
        })
    if scan_data.get('outdated_packages') or scan_data.get('dependency_vulnerabilities'):
        immediate_actions.append({
            'action': 'Upgrade vulnerable dependencies to secure versions',
            'timeline': '2-5 days',
            'effort': 'Medium',
            'tools': ['Trivy', 'Dependabot'],
        })
    if not immediate_actions:
        immediate_actions.append({
            'action': 'Prioritize the highest severity scan findings and assign owners',
            'timeline': 'Same day',
            'effort': 'Low',
            'tools': ['Security backlog', 'Issue tracker'],
        })

    try:
        score_value = float(overall_score)
    except (TypeError, ValueError):
        score_value = 0

    if score_value >= 85:
        risk_level = 'CRITICAL'
        maturity = 'Reactive (Level 1)'
    elif score_value >= 70:
        risk_level = 'HIGH'
        maturity = 'Repeatable (Level 2)'
    elif score_value >= 45:
        risk_level = 'MEDIUM'
        maturity = 'Defined (Level 3)'
    else:
        risk_level = 'LOW'
        maturity = 'Managed (Level 4)'

    return {
        'vulnerability_assessment': {
            'summary': (
                f'Security analysis for {org_name} identified {scan_data.get("security_metrics", {}).get("total_issues", len(vulnerabilities))} issues, '
                f'including {len(critical_items)} critical and {len(high_items)} high severity findings.'
            ),
            'critical_issues': [_issue(item, index + 1) for index, item in enumerate((critical_items[:3] or vulnerabilities[:3]))],
            'high_priority_issues': [_issue(item) for item in high_items[:5]],
        },
        'risk_assessment': {
            'overall_risk_level': risk_level,
            'risk_scores': {
                'confidentiality_risk': min(100, int(score_value + 10)),
                'integrity_risk': min(100, int(score_value + 5)),
                'availability_risk': min(100, int(max(score_value - 10, 0) + 20)),
            },
            'threat_modeling': {
                'most_likely_attack': 'Credential exposure leading to unauthorized access',
                'highest_impact_attack': 'Credential compromise leading to unauthorized code and data access',
                'attack_timeline': 'Immediate if exposed findings are public or reachable from the repository',
            },
        },
        'remediation_strategy': {
            'immediate_actions': immediate_actions,
            'short_term_fixes': [
                {
                    'action': 'Add repository-level secret and dependency scanning to CI',
                    'timeline': '1 week',
                    'testing_required': True,
                    'rollback_plan': 'Disable pipeline gate if release blocked',
                },
                {
                    'action': 'Introduce secure coding review checklist for high-risk patterns',
                    'timeline': '1 week',
                    'testing_required': False,
                    'rollback_plan': 'N/A',
                },
            ],
            'implementation_roadmap': [
                {'phase': 1, 'name': 'Stabilize', 'duration': '1 week', 'priority': 'CRITICAL'},
                {'phase': 2, 'name': 'Harden', 'duration': '2 weeks', 'priority': 'HIGH'},
                {'phase': 3, 'name': 'Automate', 'duration': '4 weeks', 'priority': 'MEDIUM'},
            ],
        },
        'devsecops_recommendations': {
            'security_automation': [
                {
                    'tool': 'Semgrep',
                    'purpose': 'Static application security testing (SAST)',
                    'integration': 'Pre-commit hooks and CI pipelines',
                    'expected_benefit': 'Detect insecure code patterns before merge',
                },
                {
                    'tool': 'Trivy',
                    'purpose': 'Dependency and container scanning',
                    'integration': 'Build and release stages',
                    'expected_benefit': 'Surface vulnerable packages and images early',
                },
                {
                    'tool': 'Bandit',
                    'purpose': 'Python security linting',
                    'integration': 'Unit test and CI jobs',
                    'expected_benefit': 'Flag Python-specific insecure coding patterns',
                },
            ],
            'ci_cd_security': [
                {
                    'recommendation': 'Enable secret scanning in pull requests and merges',
                    'tool': 'GitHub Secret Scanning',
                    'timeline': '1 week',
                },
                {
                    'recommendation': 'Add security gates for SAST and dependency scans',
                    'tool': 'Semgrep, Trivy, Bandit',
                    'timeline': '1-2 weeks',
                },
                {
                    'recommendation': 'Require signed commits and protected branches',
                    'tool': 'GitHub branch protection',
                    'timeline': '1 week',
                },
            ],
            'security_transformation': {
                'maturity_current': maturity,
                'maturity_target': 'Proactive (Level 3)',
                'key_initiatives': [
                    'Shift left security checks into PR validation',
                    'Automate dependency and secret scanning in CI',
                    'Enforce branch protection and signed releases',
                    'Track remediation SLAs for critical findings',
                ],
                'investment': 'Medium-High',
                'timeline': '3-6 months',
            },
        },
    }


def _normalize_analysis_response(analysis: dict, scan_data: dict, org_name: str) -> dict:
    """
    Normalize Groq response to ensure all expected fields are present.
    Fills in missing fields with defaults based on scan data.
    """
    print("[ANALYSIS] Normalizing analysis response structure...")
    
    # Ensure top-level keys exist
    if 'vulnerability_assessment' not in analysis:
        analysis['vulnerability_assessment'] = {}
    if 'risk_assessment' not in analysis:
        analysis['risk_assessment'] = {}
    if 'remediation_strategy' not in analysis:
        analysis['remediation_strategy'] = {}
    if 'devsecops_recommendations' not in analysis:
        analysis['devsecops_recommendations'] = {}
    
    # Normalize vulnerability_assessment
    va = analysis['vulnerability_assessment']
    if 'critical_issues' not in va or not isinstance(va.get('critical_issues'), list):
        va['critical_issues'] = []
    if 'high_priority_issues' not in va or not isinstance(va.get('high_priority_issues'), list):
        va['high_priority_issues'] = []
    if 'summary' not in va:
        va['summary'] = f'Security analysis for {org_name} completed'
    
    # Normalize risk_assessment
    ra = analysis['risk_assessment']
    if 'overall_risk_level' not in ra:
        score = scan_data.get('overall_risk_score', 0)
        if score >= 80:
            ra['overall_risk_level'] = 'CRITICAL'
        elif score >= 60:
            ra['overall_risk_level'] = 'HIGH'
        elif score >= 40:
            ra['overall_risk_level'] = 'MEDIUM'
        else:
            ra['overall_risk_level'] = 'LOW'
    if 'risk_scores' not in ra:
        ra['risk_scores'] = {
            'confidentiality_risk': 'High',
            'integrity_risk': 'High',
            'availability_risk': 'Medium'
        }
    if 'threat_modeling' not in ra:
        ra['threat_modeling'] = {
            'most_likely_attack': 'Credential exposure',
            'highest_impact_attack': 'Unauthorized access',
            'attack_timeline': 'Immediate'
        }
    
    # Normalize remediation_strategy
    rs = analysis['remediation_strategy']
    if 'immediate_actions' not in rs or not isinstance(rs.get('immediate_actions'), list):
        rs['immediate_actions'] = []
    if 'short_term_fixes' not in rs or not isinstance(rs.get('short_term_fixes'), list):
        rs['short_term_fixes'] = []
    if 'implementation_roadmap' not in rs or not isinstance(rs.get('implementation_roadmap'), list):
        rs['implementation_roadmap'] = [
            {'phase': 1, 'name': 'Assessment', 'duration': '1 week', 'priority': 'CRITICAL'},
            {'phase': 2, 'name': 'Remediation', 'duration': '2 weeks', 'priority': 'HIGH'},
            {'phase': 3, 'name': 'Automation', 'duration': '4 weeks', 'priority': 'MEDIUM'},
        ]
    
    # Normalize devsecops_recommendations - THIS IS THE KEY FIX
    dr = analysis['devsecops_recommendations']
    if 'security_automation' not in dr or not isinstance(dr.get('security_automation'), list):
        dr['security_automation'] = [
            {
                'tool': 'Semgrep',
                'purpose': 'Static application security testing (SAST)',
                'integration': 'Pre-commit hooks and CI pipelines',
                'expected_benefit': 'Detect insecure code patterns before merge',
            },
            {
                'tool': 'Trivy',
                'purpose': 'Dependency and container scanning',
                'integration': 'Build and release stages',
                'expected_benefit': 'Surface vulnerable packages and images early',
            },
        ]
    if 'ci_cd_security' not in dr or not isinstance(dr.get('ci_cd_security'), list):
        dr['ci_cd_security'] = [
            {
                'recommendation': 'Enable secret scanning in pull requests',
                'tool': 'GitHub Secret Scanning',
                'timeline': '1 week',
            },
            {
                'recommendation': 'Add security gates for SAST scans',
                'tool': 'Semgrep',
                'timeline': '1-2 weeks',
            },
        ]
    if 'security_transformation' not in dr or not isinstance(dr.get('security_transformation'), dict):
        dr['security_transformation'] = {
            'maturity_current': 'Level 2',
            'maturity_target': 'Level 3',
            'key_initiatives': [
                'Shift left security checks into PR validation',
                'Automate dependency and secret scanning in CI',
                'Enforce branch protection and signed releases',
            ],
            'investment': 'Medium',
            'timeline': '3-6 months',
        }
    
    print("[ANALYSIS] ✓ Response structure normalized successfully")
    return analysis


def _analyze_security_scan(scan_data: dict, org_name: str) -> dict:
    """Run Groq-backed analysis with fallback to local analysis if Groq unavailable."""
    api_key = os.getenv('GROQ_API_KEY')
    model_name = os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')
    
    # If no Groq API key, use local analysis fallback
    if not api_key:
        print("[ANALYSIS] GROQ_API_KEY not configured, using local deterministic analysis...")
        return _build_local_security_analysis(scan_data, org_name)
    
    # Try Groq analysis
    try:
        prompt_scan_data = _summarize_security_scan_data(scan_data)
        from groq import Groq

        client = Groq(api_key=api_key)
        prompt = {
            'organization': org_name,
            'instructions': [
                'Return strict JSON only.',
                'Include vulnerability_assessment, risk_assessment, remediation_strategy, and devsecops_recommendations.',
                'devsecops_recommendations MUST include: security_automation (list of tools), ci_cd_security (list of controls), security_transformation (maturity and key_initiatives)',
                'Tie recommendations to the scan data.',
                'Do not include markdown or commentary.'
            ],
            'scan_data': prompt_scan_data,
        }
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {'role': 'system', 'content': 'You are a senior AppSec and DevSecOps expert. Return strict JSON only.'},
                {'role': 'user', 'content': json.dumps(prompt, indent=2)},
            ],
            temperature=0.2,
            max_tokens=1200,
        )
        content = (response.choices[0].message.content or '').strip()
        if not content:
            print("[ANALYSIS] Groq returned empty output, falling back to local analysis...")
            return _build_local_security_analysis(scan_data, org_name)
        try:
            parsed = _parse_security_analysis_json(content)
            # NORMALIZE the response to ensure all expected fields are present
            return _normalize_analysis_response(parsed, scan_data, org_name)
        except json.JSONDecodeError:
            result = _repair_security_analysis_json(client, model_name, prompt_scan_data, org_name, content)
            # NORMALIZE the repaired response as well
            return _normalize_analysis_response(result, scan_data, org_name)
    except Exception as e:
        print(f"[ANALYSIS] Groq analysis failed ({str(e)}), falling back to local analysis...")
        return _build_local_security_analysis(scan_data, org_name)

@app.route('/api/security/scan-repository', methods=['POST'])
def scan_repository_security():
    """
    🔐 Scan GitHub repository for vulnerabilities and security issues
    
    Expected JSON body:
    {
        "repository": "owner/repo",
        "organization_name": "Your Organization",
        "github_token": "optional_ghp_token"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'repository' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing repository URL'
            }), 400
        
        repo_url = data['repository']
        org_name = data.get('organization_name', 'Unknown Organization')
        
        print(f"\n{'='*80}")
        print(f"[SECURITY] SECURITY SCAN INITIATED")
        print(f"Repository: {repo_url}")
        print(f"Organization: {org_name}")
        print(f"{'='*80}\n")
        
        # Run vulnerability scan
        scanner = VulnerabilityScanner()
        scan_results = scanner.scan_repository(repo_url, org_name)
        
        # DEBUG: Print what the scanner actually returned (defensive)
        try:
            insecure_list = scan_results.get('insecure_patterns', [])
            print(f"\n[DEBUG] Type of scan_results: {type(scan_results)}, insecure_patterns type: {type(insecure_list)}")
            try:
                count = len(insecure_list)
            except Exception:
                count = 'N/A'
            print(f"[DEBUG] Scanner returned {count} patterns")
            if isinstance(insecure_list, list):
                for pattern in insecure_list[:2]:
                    if isinstance(pattern, dict):
                        print(f"  [Pattern] Type: {pattern.get('type')}, Location: {pattern.get('location')}")
                    else:
                        print(f"  [Pattern] (non-dict) {repr(pattern)[:150]}")
                if insecure_list:
                    p0 = insecure_list[0]
                    print(f"  [First pattern] {str(p0)[:150]}\n")
                else:
                    print(f"  [First pattern] None (no patterns found)\n")
            else:
                print(f"[DEBUG] insecure_patterns is not a list: {repr(insecure_list)[:300]}\n")
        except Exception as ex:
            print(f"[ERROR] Exception while inspecting scan_results: {str(ex)}")
            try:
                import traceback
                traceback.print_exc()
            except Exception:
                pass
        
        return jsonify({
            'status': 'success',
            'data': scan_results
        }), 200
        
    except Exception as e:
        print(f"[ERROR] Security scan error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/security/analyze-vulnerabilities', methods=['POST'])
def analyze_vulnerabilities():
    """
    🤖 AI-powered vulnerability analysis and recommendations
    
    Expected JSON body:
    {
        "scan_data": { ... scan results from /api/security/scan-repository ... },
        "organization_name": "Your Organization"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Missing scan data'
            }), 400
        
        scan_data = data.get('scan_data', {})
        org_name = data.get('organization_name', 'Unknown Organization')
        
        print(f"\n{'='*80}")
        print(f"🤖 AI VULNERABILITY ANALYSIS")
        print(f"Organization: {org_name}")
        print(f"{'='*80}\n")
        
        # Run analysis directly to avoid agent dependency issues
        analysis_result = _analyze_security_scan(scan_data, org_name)
        
        return jsonify({
            'status': 'success',
            'data': analysis_result
        }), 200
        
    except Exception as e:
        print(f"❌ Analysis error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/security/readiness-score', methods=['POST'])
def calculate_readiness_score():
    """
    📊 Calculate organization-wide security readiness score
    
    Expected JSON body:
    {
        "scan_results": [ ... array of scan data from repositories ... ]
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Missing scan results'
            }), 400
        
        scan_results = data.get('scan_results', [])
        
        print(f"\n{'='*80}")
        print(f"📊 SECURITY READINESS ASSESSMENT")
        print(f"Repositories Scanned: {len(scan_results)}")
        print(f"{'='*80}\n")
        
        # Calculate readiness score
        scorer = SecurityReadinessScorer()
        readiness = scorer.calculate_readiness_score(scan_results)
        
        return jsonify({
            'status': 'success',
            'readiness_assessment': readiness,
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        print(f"❌ Readiness score error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/security/devsecops-roadmap', methods=['POST'])
def get_devsecops_roadmap():
    """
    🛣️ Generate DevSecOps transformation roadmap
    
    Expected JSON body:
    {
        "organization_name": "Your Organization",
        "current_maturity": "Initial|Repeatable|Defined|Managed|Advanced",
        "repositories_count": 5,
        "team_size": 20
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Missing roadmap parameters'
            }), 400
        
        org_name = data.get('organization_name', 'Unknown')
        current_maturity = data.get('current_maturity', 'Initial')
        repos_count = data.get('repositories_count', 1)
        team_size = data.get('team_size', 10)
        
        print(f"\n{'='*80}")
        print(f"🛣️  DEVSECOPS TRANSFORMATION ROADMAP")
        print(f"Organization: {org_name}")
        print(f"Current Maturity: {current_maturity}")
        print(f"{'='*80}\n")
        
        roadmap = {
            'status': 'success',
            'organization': org_name,
            'current_state': {
                'maturity_level': current_maturity,
                'repositories': repos_count,
                'team_size': team_size
            },
            'roadmap_phases': [
                {
                    'phase': 1,
                    'name': 'Foundation (0-2 months)',
                    'objectives': [
                        'Implement vulnerability scanning in CI/CD',
                        'Set up secret scanning and detection',
                        'Establish security baselines and policies',
                        'Create security champions program'
                    ],
                    'tools': ['Semgrep', 'Trivy', 'GitHub Secret Scanning'],
                    'deliverables': ['Security scanning pipeline', 'Baseline assessment', 'Team training'],
                    'investment': 'Low-Medium'
                },
                {
                    'phase': 2,
                    'name': 'Integration (2-4 months)',
                    'objectives': [
                        'Integrate SAST/DAST into development workflow',
                        'Implement code signing and artifact verification',
                        'Set up continuous monitoring and alerting',
                        'Automate dependency updates'
                    ],
                    'tools': ['SonarQube', 'Sigstore', 'Dependabot', 'Wiz'],
                    'deliverables': ['Automated security testing', 'Artifact signatures', 'Monitoring dashboard'],
                    'investment': 'Medium'
                },
                {
                    'phase': 3,
                    'name': 'Optimization (4-6 months)',
                    'objectives': [
                        'Implement threat modeling and risk assessment',
                        'Establish incident response procedures',
                        'Advanced DevSecOps automation',
                        'Shift to zero-trust security model'
                    ],
                    'tools': ['Threat modeling tools', 'SOAR platform', 'Advanced analytics'],
                    'deliverables': ['Threat models', 'IR playbooks', 'Zero-trust architecture'],
                    'investment': 'Medium-High'
                }
            ],
            'quick_wins': [
                {
                    'action': 'Enable secret scanning in GitHub/GitLab',
                    'timeline': '1 day',
                    'effort': 'Minimal',
                    'impact': 'Prevent credential leakage'
                },
                {
                    'action': 'Add Semgrep to CI/CD pipeline',
                    'timeline': '2-3 days',
                    'effort': 'Low',
                    'impact': 'Catch code vulnerabilities early'
                },
                {
                    'action': 'Establish security policy and guidelines',
                    'timeline': '1 week',
                    'effort': 'Medium',
                    'impact': 'Clear expectations and standards'
                },
                {
                    'action': 'Create security incident response plan',
                    'timeline': '2 weeks',
                    'effort': 'Medium',
                    'impact': 'Faster incident response'
                }
            ],
            'success_metrics': [
                'Vulnerability detection time reduced by 80%',
                'Time to patch vulnerabilities reduced from months to days',
                'Shift-left security implementation across all projects',
                'Zero critical vulnerabilities in production',
                'Security readiness score > 85'
            ],
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(roadmap), 200
        
    except Exception as e:
        print(f"❌ Roadmap generation error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/security/sample-scan', methods=['GET'])
def get_sample_security_scan():
    """Get sample security scan data for frontend demo"""
    
    sample_scan = {
        'repository': 'acme-corp/web-app',
        'organization': 'Acme Corporation',
        'timestamp': datetime.now().isoformat(),
        'overall_risk_score': 72,
        'severity_breakdown': {
            'critical': 3,
            'high': 8,
            'medium': 15,
            'low': 24,
            'info': 12
        },
        'vulnerabilities': [
            {
                'id': 'hardcoded_api_key_1',
                'type': 'API_KEY',
                'severity': 'CRITICAL',
                'title': 'Hardcoded API key in source code',
                'description': 'Sensitive API key found hardcoded in configuration file',
                'location': 'src/config.js:45',
                'remediation': 'Move to environment variables'
            }
        ],
        'exposed_secrets': 2,
        'insecure_patterns': 5,
        'outdated_packages': 4,
        'cicd_issues': 3,
        'security_metrics': {
            'total_issues': 62,
            'critical_count': 3,
            'high_count': 8,
            'trend': 'declining'
        }
    }
    
    return jsonify({
        'status': 'success',
        'sample_scan': sample_scan
    }), 200


# ============================================================================
# JIRA INTEGRATION ROUTES
# ============================================================================

from services.jira_client import JiraClient

@app.route('/api/jira/verify-token', methods=['POST'])
def verify_jira_configuration():
    """
    Verify Jira configuration and get projects
    """
    try:
        data = request.get_json(silent=True) or {}
        
        # Try to load from env if not in request
        import os
        domain = data.get('domain') or os.getenv('JIRA_DOMAIN')
        email = data.get('email') or os.getenv('JIRA_EMAIL')
        token = data.get('token') or os.getenv('JIRA_TOKEN')
        project = data.get('project') or os.getenv('JIRA_PROJECT')
        
        if not all([domain, email, token]):
            return jsonify({
                'status': 'error',
                'message': 'Missing required Jira configuration'
            }), 400
            
        client = JiraClient(domain, email, token)
        projects = client.get_projects()
        
        return jsonify({
            'status': 'success',
            'message': 'Jira token verified successfully',
            'projects': projects,
            'configured_project': project
        }), 200
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to verify Jira token: {str(e)}'
        }), 500

@app.route('/api/jira/analyze', methods=['POST'])
def analyze_jira_project():
    """
    Analyze a Jira project and return metrics
    """
    try:
        data = request.get_json(silent=True) or {}
        
        import os
        domain = data.get('domain') or os.getenv('JIRA_DOMAIN')
        email = data.get('email') or os.getenv('JIRA_EMAIL')
        token = data.get('token') or os.getenv('JIRA_TOKEN')
        project = data.get('project') or os.getenv('JIRA_PROJECT')
        
        if not all([domain, email, token, project]):
            return jsonify({
                'status': 'error',
                'message': 'Missing required Jira configuration'
            }), 400
            
        client = JiraClient(domain, email, token)
        metrics = client.get_project_metrics(project)
        
        return jsonify({
            'status': 'success',
            'metrics': metrics
        }), 200
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to analyze Jira project: {str(e)}'
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("AI SERVICE TRANSFORMATION ADVISOR - API SERVER")
    print("="*60)
    print("\nStarting Flask server...")
    print("REST API available at: http://localhost:5000")
    print("\nAPI Endpoints:")
    print("  POST   /api/analyze                          - Run full transformation analysis")
    print("  POST   /api/process-explanation/<task_id>    - Get process explanation")
    print("  POST   /api/ai-strategy/<opportunity_id>     - Get AI strategy details")
    print("  POST   /api/implementation-roadmap/<opp_id>  - Get implementation steps")
    print("  GET    /api/sample-workflows                 - Get sample workflow data")
    print("  POST   /api/github/verify-token              - Verify GitHub token")
    print("  POST   /api/github/repositories              - List GitHub repositories")
    print("  POST   /api/analyze-github                   - Analyze GitHub projects (deprecated)")
    print("  POST   /api/analyze-real-repository          - [FAST] Real Code Analysis (NEW!)")
    print("  GET    /health                               - Health check")
    print("\n" + "="*60 + "\n")
    
    app.run(debug=False, use_reloader=False, host='0.0.0.0', port=5000)
