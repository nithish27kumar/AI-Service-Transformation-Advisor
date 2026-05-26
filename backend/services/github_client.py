"""
GitHub API Client - Extracts real project data from GitHub
"""
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json

class GitHubClient:
    """
    Client for interacting with GitHub API to extract project data
    """
    
    def __init__(self, token: str):
        """
        Initialize GitHub client with authentication token
        
        Args:
            token: GitHub personal access token or OAuth token
        """
        self.token = token
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def get_repositories(self, username: str) -> List[Dict[str, Any]]:
        """Get all repositories for a user/organization"""
        try:
            url = f"{self.base_url}/users/{username}/repos"
            response = self.session.get(url, params={"per_page": 100})
            response.raise_for_status()
            
            repos = []
            for repo in response.json():
                repos.append({
                    'id': repo['id'],
                    'name': repo['name'],
                    'full_name': repo['full_name'],
                    'url': repo['html_url'],
                    'description': repo['description'],
                    'language': repo['language'],
                    'stars': repo['stargazers_count'],
                    'forks': repo['forks_count']
                })
            return repos
        except Exception as e:
            print(f"Error fetching repositories: {str(e)}")
            return []
    
    def get_commits(self, repo_full_name: str, days: int = 90) -> List[Dict[str, Any]]:
        """Get commit data for a repository"""
        try:
            since = (datetime.now() - timedelta(days=days)).isoformat()
            url = f"{self.base_url}/repos/{repo_full_name}/commits"
            
            commits = []
            page = 1
            
            while page <= 3:  # Limit to first 3 pages
                response = self.session.get(url, params={
                    "since": since,
                    "per_page": 100,
                    "page": page
                })
                response.raise_for_status()
                
                if not response.json():
                    break
                
                for commit in response.json():
                    commits.append({
                        'sha': commit['sha'],
                        'message': commit['commit']['message'],
                        'author': commit['commit']['author']['name'] if commit['commit']['author'] else 'Unknown',
                        'date': commit['commit']['author']['date'] if commit['commit']['author'] else None,
                        'url': commit['html_url']
                    })
                
                page += 1
            
            return commits
        except Exception as e:
            print(f"Error fetching commits: {str(e)}")
            return []
    
    def get_pull_requests(self, repo_full_name: str, days: int = 90) -> List[Dict[str, Any]]:
        """Get pull request data including review time"""
        try:
            since = (datetime.now() - timedelta(days=days)).isoformat()
            url = f"{self.base_url}/repos/{repo_full_name}/pulls"
            
            prs = []
            
            # Get closed PRs
            response = self.session.get(url, params={
                "state": "closed",
                "per_page": 100,
                "sort": "updated",
                "direction": "desc"
            })
            response.raise_for_status()
            
            for pr in response.json():
                # Calculate review time
                created_at = datetime.fromisoformat(pr['created_at'].replace('Z', '+00:00'))
                closed_at = datetime.fromisoformat(pr['closed_at'].replace('Z', '+00:00'))
                review_hours = (closed_at - created_at).total_seconds() / 3600
                
                prs.append({
                    'number': pr['number'],
                    'title': pr['title'],
                    'author': pr['user']['login'],
                    'created_at': pr['created_at'],
                    'closed_at': pr['closed_at'],
                    'review_hours': round(review_hours, 1),
                    'additions': pr['additions'],
                    'deletions': pr['deletions'],
                    'comments': pr['comments'],
                    'url': pr['html_url']
                })
            
            return prs
        except Exception as e:
            print(f"Error fetching pull requests: {str(e)}")
            return []
    
    def get_issues(self, repo_full_name: str, days: int = 90) -> List[Dict[str, Any]]:
        """Get issue data including resolution time"""
        try:
            since = (datetime.now() - timedelta(days=days)).isoformat()
            url = f"{self.base_url}/repos/{repo_full_name}/issues"
            
            issues = []
            
            response = self.session.get(url, params={
                "state": "closed",
                "per_page": 100,
                "since": since,
                "sort": "updated",
                "direction": "desc"
            })
            response.raise_for_status()
            
            for issue in response.json():
                if 'pull_request' in issue:
                    continue  # Skip PRs
                
                # Calculate resolution time
                created_at = datetime.fromisoformat(issue['created_at'].replace('Z', '+00:00'))
                closed_at = datetime.fromisoformat(issue['closed_at'].replace('Z', '+00:00'))
                resolution_hours = (closed_at - created_at).total_seconds() / 3600
                
                issues.append({
                    'number': issue['number'],
                    'title': issue['title'],
                    'labels': [label['name'] for label in issue['labels']],
                    'created_at': issue['created_at'],
                    'closed_at': issue['closed_at'],
                    'resolution_hours': round(resolution_hours, 1),
                    'comments': issue['comments'],
                    'url': issue['html_url']
                })
            
            return issues
        except Exception as e:
            print(f"Error fetching issues: {str(e)}")
            return []
    
    def get_workflows(self, repo_full_name: str) -> List[Dict[str, Any]]:
        """Get GitHub Actions workflow data"""
        try:
            url = f"{self.base_url}/repos/{repo_full_name}/actions/workflows"
            
            response = self.session.get(url)
            response.raise_for_status()
            
            workflows = []
            for workflow in response.json().get('workflows', []):
                workflows.append({
                    'id': workflow['id'],
                    'name': workflow['name'],
                    'path': workflow['path'],
                    'state': workflow['state'],
                    'url': workflow['html_url']
                })
            
            return workflows
        except Exception as e:
            print(f"Error fetching workflows: {str(e)}")
            return []
    
    def get_workflow_runs(self, repo_full_name: str, workflow_id: int, days: int = 90) -> List[Dict[str, Any]]:
        """Get workflow run metrics"""
        try:
            url = f"{self.base_url}/repos/{repo_full_name}/actions/workflows/{workflow_id}/runs"
            
            runs = []
            response = self.session.get(url, params={
                "per_page": 100,
                "status": "completed"
            })
            response.raise_for_status()
            
            for run in response.json().get('workflow_runs', [])[:50]:
                if run['conclusion']:
                    created_at = datetime.fromisoformat(run['created_at'].replace('Z', '+00:00'))
                    updated_at = datetime.fromisoformat(run['updated_at'].replace('Z', '+00:00'))
                    duration_minutes = (updated_at - created_at).total_seconds() / 60
                    
                    runs.append({
                        'id': run['id'],
                        'name': run['name'],
                        'conclusion': run['conclusion'],
                        'status': run['status'],
                        'duration_minutes': round(duration_minutes, 1),
                        'created_at': run['created_at'],
                        'url': run['html_url']
                    })
            
            return runs
        except Exception as e:
            print(f"Error fetching workflow runs: {str(e)}")
            return []
    
    def get_contributors(self, repo_full_name: str) -> List[Dict[str, Any]]:
        """Get contributor statistics"""
        try:
            url = f"{self.base_url}/repos/{repo_full_name}/contributors"
            
            response = self.session.get(url, params={"per_page": 100})
            response.raise_for_status()
            
            contributors = []
            for contributor in response.json():
                contributors.append({
                    'login': contributor['login'],
                    'contributions': contributor['contributions'],
                    'avatar_url': contributor['avatar_url'],
                    'profile_url': contributor['html_url']
                })
            
            return contributors
        except Exception as e:
            print(f"Error fetching contributors: {str(e)}")
            return []
    
    def analyze_repository(self, repo_full_name: str, days: int = 90) -> Dict[str, Any]:
        """Comprehensive repository analysis"""
        print(f"Analyzing repository: {repo_full_name}")
        
        commits = self.get_commits(repo_full_name, days)
        pull_requests = self.get_pull_requests(repo_full_name, days)
        issues = self.get_issues(repo_full_name, days)
        workflows = self.get_workflows(repo_full_name)
        contributors = self.get_contributors(repo_full_name)
        
        # Get workflow runs for each workflow
        workflow_runs = {}
        for workflow in workflows:
            workflow_runs[workflow['id']] = self.get_workflow_runs(repo_full_name, workflow['id'], days)
        
        return {
            'repository': repo_full_name,
            'analysis_date': datetime.now().isoformat(),
            'period_days': days,
            'commits': {
                'total': len(commits),
                'data': commits
            },
            'pull_requests': {
                'total': len(pull_requests),
                'avg_review_hours': round(sum([pr['review_hours'] for pr in pull_requests]) / len(pull_requests), 1) if pull_requests else 0,
                'data': pull_requests
            },
            'issues': {
                'total': len(issues),
                'avg_resolution_hours': round(sum([i['resolution_hours'] for i in issues]) / len(issues), 1) if issues else 0,
                'data': issues
            },
            'workflows': {
                'total': len(workflows),
                'data': workflows,
                'runs': workflow_runs
            },
            'contributors': {
                'total': len(contributors),
                'data': contributors
            }
        }


class GitHubClientFactory:
    """Factory for creating GitHub clients"""
    
    @staticmethod
    def create(token: str):
        """Create a new GitHub client"""
        return GitHubClient(token)
