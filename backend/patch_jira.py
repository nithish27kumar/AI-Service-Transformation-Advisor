import re

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

jira_routes = """
# ============================================================================
# JIRA INTEGRATION ROUTES
# ============================================================================

from services.jira_client import JiraClient

@app.route('/api/jira/verify-token', methods=['POST'])
def verify_jira_configuration():
    \"\"\"
    Verify Jira configuration and get projects
    \"\"\"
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
    \"\"\"
    Analyze a Jira project and return metrics
    \"\"\"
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

@app.errorhandler(404)"""

if '@app.errorhandler(404)' in content:
    new_content = content.replace('@app.errorhandler(404)', jira_routes, 1)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('Successfully patched app.py with Jira routes!')
else:
    print('Failed to find @app.errorhandler(404) in app.py')
