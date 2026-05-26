"""
Jira API Client - Extracts real project data from Jira
"""
import requests
from typing import List, Dict, Any, Optional
from requests.auth import HTTPBasicAuth
import json

class JiraClient:
    """
    Client for interacting with Jira API to extract project data
    """
    
    def __init__(self, domain: str, email: str, token: str):
        """
        Initialize Jira client with authentication details
        
        Args:
            domain: Jira domain (e.g., your-domain.atlassian.net)
            email: Jira account email
            token: Jira API token
        """
        self.domain = domain
        self.email = email
        self.token = token
        # Ensure domain doesn't have https:// prefix if user included it
        clean_domain = domain.replace('https://', '').replace('http://', '')
        self.base_url = f"https://{clean_domain}/rest/api/3"
        self.headers = {
            "Accept": "application/json"
        }
        self.auth = HTTPBasicAuth(email, token)
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update(self.headers)
    
    def get_projects(self) -> List[Dict[str, Any]]:
        """
        Get all projects visible to the user
        """
        url = f"{self.base_url}/project"
        response = self.session.get(url)
        
        if response.status_code != 200:
            print(f"Error fetching Jira projects: {response.status_code} - {response.text}")
            return []
            
        return response.json()

    def get_issues(self, project_key: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Get issues for a specific project
        
        Args:
            project_key: Key of the project (e.g., SCRUM)
            max_results: Maximum number of issues to return
        """
        url = f"{self.base_url}/search/jql"
        jql = f"project = {project_key} ORDER BY created DESC"
        
        params = {
            "jql": jql,
            "maxResults": max_results,
            "fields": "summary,status,assignee,created,updated,issuetype,priority"
        }
        
        response = self.session.get(url, params=params)
        
        if response.status_code != 200:
            print(f"Error fetching issues for project {project_key}: {response.status_code} - {response.text}")
            return []
            
        data = response.json()
        return data.get('issues', [])
    
    def get_project_metrics(self, project_key: str) -> Dict[str, Any]:
        """
        Calculate metrics for a project
        """
        issues = self.get_issues(project_key, 100)
        
        if not issues:
            return {"error": "No issues found or error fetching issues"}
            
        # Basic metrics
        status_counts = {}
        type_counts = {}
        
        for issue in issues:
            fields = issue.get('fields', {})
            
            # Status
            status = fields.get('status', {}).get('name', 'Unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
            
            # Type
            issue_type = fields.get('issuetype', {}).get('name', 'Unknown')
            type_counts[issue_type] = type_counts.get(issue_type, 0) + 1
            
        return {
            "project_key": project_key,
            "total_issues_analyzed": len(issues),
            "status_distribution": status_counts,
            "type_distribution": type_counts
        }
