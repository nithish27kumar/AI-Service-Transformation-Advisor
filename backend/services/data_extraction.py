"""
Data Extraction Service - Converts GitHub data into workflow tasks
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
from services.github_client import GitHubClient

class DataExtractionService:
    """
    Extracts real project metrics from GitHub and converts them to workflow tasks
    """
    
    def __init__(self):
        self.github_client = None
    
    def initialize_github(self, token: str):
        """Initialize GitHub client with authentication token"""
        self.github_client = GitHubClient(token)
    
    def extract_workflows_from_github(self, repos: List[str], organization_name: str) -> Dict[str, Any]:
        """
        Extract workflow data from GitHub repositories
        
        Args:
            repos: List of repository full names (e.g., ['owner/repo1', 'owner/repo2'])
            organization_name: Name of the organization
            
        Returns:
            Dictionary containing extracted workflows and analysis
        """
        
        if not self.github_client:
            raise Exception("GitHub client not initialized. Call initialize_github() first.")
        
        workflows = []
        task_id_counter = 1001
        repository_analyses = {}
        
        print(f"\n{'='*60}")
        print(f"EXTRACTING DATA FROM {len(repos)} GITHUB REPOSITORIES")
        print(f"{'='*60}\n")
        
        # Analyze each repository
        for repo in repos:
            try:
                print(f"📊 Analyzing: {repo}")
                analysis = self.github_client.analyze_repository(repo, days=90)
                repository_analyses[repo] = analysis
                
                # Extract metrics
                pr_data = analysis['pull_requests']
                issue_data = analysis['issues']
                workflow_data = analysis['workflows']
                commits_data = analysis['commits']
                
                print(f"   ✓ {commits_data['total']} commits")
                print(f"   ✓ {pr_data['total']} pull requests (avg review: {pr_data['avg_review_hours']} hours)")
                print(f"   ✓ {issue_data['total']} issues (avg resolution: {issue_data['avg_resolution_hours']} hours)")
                print(f"   ✓ {len(workflow_data['data'])} CI/CD workflows\n")
                
                # Create workflow tasks from GitHub data
                tasks = self._create_tasks_from_github_data(
                    repo,
                    analysis,
                    task_id_counter,
                    organization_name
                )
                workflows.extend(tasks)
                task_id_counter += len(tasks)
            except Exception as e:
                print(f"   ⚠️ Error analyzing {repo}: {str(e)}")
                continue
        
        return {
            'workflows': workflows,
            'repository_analyses': repository_analyses,
            'summary': self._generate_extraction_summary(workflows, repository_analyses)
        }
    
    def _create_tasks_from_github_data(self, repo_name: str, analysis: Dict[str, Any], 
                                       task_id_start: int, org_name: str) -> List[Dict[str, Any]]:
        """Convert GitHub analysis to workflow tasks"""
        
        tasks = []
        
        # Get team size
        team_size = len(analysis['contributors']['data'])
        if team_size == 0:
            team_size = 1  # At least 1 person
        
        commits_total = analysis['commits']['total']
        pr_total = analysis['pull_requests']['total']
        issue_total = analysis['issues']['total']
        
        # Always create at least one task per repository based on general activity
        if commits_total > 0 or pr_total > 0 or issue_total > 0:
            # Task 1: General Development/Code Review
            frequency_per_week = max(1, round((commits_total / 90) * 7))
            
            tasks.append({
                'task_id': f'GITHUB-{task_id_start:04d}-DEV',
                'name': f'Development & Code Review ({repo_name})',
                'category': 'code_review',
                'frequency': frequency_per_week,
                'avg_duration_hours': 4,
                'manual': True,
                'team_size': max(2, team_size),
                'description': f'Development and code review activities on {repo_name}. '
                              f'{commits_total} commits in last 90 days. '
                              f'{pr_total} pull requests, {issue_total} issues tracked.',
                'source': 'github_repository',
                'metrics': {
                    'total_commits': commits_total,
                    'total_prs': pr_total,
                    'total_issues': issue_total,
                    'team_size': team_size,
                    'repository': repo_name
                }
            })
            
            # Task 2: Issue Management/Triage
            if issue_total > 0:
                issue_frequency = max(1, round((issue_total / 90) * 7))
                
                tasks.append({
                    'task_id': f'GITHUB-{task_id_start + 1:04d}-ISSUE',
                    'name': f'Issue Triage & Management ({repo_name})',
                    'category': 'documentation',
                    'frequency': issue_frequency,
                    'avg_duration_hours': 2,
                    'manual': True,
                    'team_size': max(1, team_size // 2),
                    'description': f'Managing and triaging issues on {repo_name}. '
                                  f'{issue_total} issues in last 90 days.',
                    'source': 'github_issues',
                    'metrics': {
                        'total_issues': issue_total,
                        'repository': repo_name
                    }
                })
            
            # Task 3: CI/CD & Testing  
            ci_cd_frequency = max(1, round((commits_total / 90) * 7 * 0.5))  # Assume CI/CD runs on 50% of commits
            
            tasks.append({
                'task_id': f'GITHUB-{task_id_start + 2:04d}-CICD',
                'name': f'Testing & CI/CD Pipeline ({repo_name})',
                'category': 'testing',
                'frequency': ci_cd_frequency,
                'avg_duration_hours': 1,
                'manual': False,
                'team_size': 1,
                'description': f'Automated testing and CI/CD pipelines on {repo_name}. '
                              f'Estimated {ci_cd_frequency} pipeline runs per week.',
                'source': 'github_workflows',
                'metrics': {
                    'estimated_runs_per_week': ci_cd_frequency,
                    'repository': repo_name
                }
            })
        else:
            # Minimal activity - create placeholder task
            tasks.append({
                'task_id': f'GITHUB-{task_id_start:04d}-MAINT',
                'name': f'Repository Maintenance ({repo_name})',
                'category': 'monitoring',
                'frequency': 1,
                'avg_duration_hours': 2,
                'manual': True,
                'team_size': 1,
                'description': f'Maintenance and oversight of {repo_name}.',
                'source': 'github_repository',
                'metrics': {
                    'repository': repo_name
                }
            })
        
        # Task 4: Documentation Updates (based on commit patterns)
        # Only add if we have commits to analyze
        if commits_total > 0 or pr_total > 0 or issue_total > 0:
            commits = analysis['commits']['data'] if commits_total > 0 else []
            doc_comments = [c for c in commits if any(
                keyword in c['message'].lower() 
                for keyword in ['doc', 'docs', 'readme', 'changelog', 'documentation']
            )] if commits else []
            
            # Calculate frequency safely - avoid division by zero
            if len(doc_comments) > 0:
                frequency_per_week = (len(doc_comments) / 90) * 7 if 90 > 0 else 0
            elif len(commits) > 0:
                frequency_per_week = (len(commits) / 90) * 7 * 0.1 if 90 > 0 else 0
            else:
                frequency_per_week = 0
            
            if frequency_per_week > 0.1:
                tasks.append({
                    'task_id': f'GITHUB-{task_id_start + 3:04d}-DOC',
                    'name': f'Documentation Updates ({repo_name})',
                    'category': 'documentation',
                    'frequency': max(1, round(frequency_per_week)),
                    'avg_duration_hours': 2,
                    'manual': True,
                    'team_size': 2,
                    'description': f'Team updates documentation for {repo_name}. '
                                  f'{len(doc_comments)} documentation-related commits in last 90 days. '
                                  f'Estimated weekly frequency: {frequency_per_week:.1f} times.',
                    'source': 'github_commits',
                    'metrics': {
                        'doc_commits': len(doc_comments),
                        'total_commits': len(commits) if commits else 0,
                        'repository': repo_name
                    }
                })
        
        return tasks
    
    def _generate_extraction_summary(self, workflows: List[Dict[str, Any]], 
                                     analyses: Dict[str, Any]) -> str:
        """Generate summary of extracted data"""
        
        total_repos = len(analyses)
        total_tasks = len(workflows)
        manual_tasks = len([w for w in workflows if w['manual']])
        
        # Calculate total effort
        total_weekly_hours = sum([w['frequency'] * w['avg_duration_hours'] for w in workflows])
        
        summary = f"""
GITHUB DATA EXTRACTION SUMMARY
==============================

Repositories Analyzed: {total_repos}
Workflows Extracted: {total_tasks}
Manual Workflows: {manual_tasks}

EXTRACTED WORKFLOW TYPES:
"""
        
        categories = {}
        for w in workflows:
            cat = w['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        for cat, count in categories.items():
            summary += f"  • {cat.replace('_', ' ').title()}: {count}\n"
        
        summary += f"""
EFFORT METRICS:
  Total Weekly Manual Effort: {total_weekly_hours:.1f} hours
  Estimated Annual Effort: {total_weekly_hours * 52:.0f} hours

TEAM METRICS:
"""
        
        all_team_sizes = [w['team_size'] for w in workflows if w['team_size'] > 0]
        avg_team = sum(all_team_sizes) / len(all_team_sizes) if all_team_sizes else 1
        summary += f"  Average Team Size: {avg_team:.1f} people\n"
        
        summary += f"""
NEXT STEPS:
1. Review extracted workflows
2. Validate frequency and duration estimates
3. Run analysis to identify AI opportunities
4. Generate transformation roadmap
"""
        
        return summary.strip()


class DataExtractionServiceFactory:
    """Factory for creating data extraction service"""
    
    @staticmethod
    def create():
        """Create a new data extraction service"""
        return DataExtractionService()
