"""
Workflow Analysis Agent - Analyzes development processes to identify manual tasks
"""
from typing import List
from models.data_models import WorkflowTask

class WorkflowAnalysisAgent:
    """
    Analyzes project workflows to detect manual and repetitive tasks
    """
    
    def __init__(self):
        self.name = "Workflow Analysis Agent"
        self.role = "Workflow Analyst"
        self.goal = "Identify manual, repetitive, and inefficient tasks in development workflows"
    
    def analyze_workflow(self, workflow_data: List[dict]) -> dict:
        """
        Analyze provided workflow data and identify manual tasks and bottlenecks
        
        Args:
            workflow_data: List of workflow task dictionaries
            
        Returns:
            Analysis result with identified tasks and bottlenecks
        """
        tasks = []
        manual_tasks = []
        bottleneck_tasks = []
        high_impact_tasks = []
        
        for task_data in workflow_data:
            task = self._parse_task(task_data)
            tasks.append(task)
            
            # Identify manual tasks
            if task.manual:
                manual_tasks.append(task.name)
            
            # Identify bottlenecks (high frequency + long duration)
            if task.frequency > 2 and task.avg_duration_hours > 4:
                bottleneck_tasks.append(task.name)
            
            # Identify high-impact tasks (team_size * frequency * duration > threshold)
            impact_score = task.team_size * task.frequency * task.avg_duration_hours
            if impact_score > 20:
                high_impact_tasks.append(task.name)
        
        analysis_result = {
            "total_tasks": len(tasks),
            "manual_tasks_count": len(manual_tasks),
            "manual_tasks": manual_tasks,
            "bottleneck_tasks": bottleneck_tasks,
            "high_impact_tasks": high_impact_tasks,
            "automation_potential_percentage": (len(manual_tasks) / len(tasks)) * 100 if tasks else 0,
            "workflow_summary": self._generate_summary(tasks, manual_tasks, bottleneck_tasks),
            "analysis_details": {
                "manual_hours_weekly": sum([t.avg_duration_hours * t.frequency for t in [tk for tk in tasks if tk.manual]]),
                "bottleneck_count": len(bottleneck_tasks),
                "high_impact_count": len(high_impact_tasks)
            }
        }
        
        return analysis_result
    
    def _parse_task(self, task_data: dict) -> WorkflowTask:
        """Convert raw task data to WorkflowTask object"""
        return WorkflowTask(
            task_id=task_data.get('task_id', ''),
            name=task_data.get('name', ''),
            category=task_data.get('category', ''),
            frequency=task_data.get('frequency', 1),
            avg_duration_hours=task_data.get('avg_duration_hours', 1),
            manual=task_data.get('manual', False),
            team_size=task_data.get('team_size', 1),
            description=task_data.get('description', '')
        )
    
    def _generate_summary(self, tasks: List[WorkflowTask], manual_tasks: List[str], 
                         bottleneck_tasks: List[str]) -> str:
        """Generate a human-readable workflow summary"""
        total_manual_hours = sum([t.avg_duration_hours * t.frequency for t in tasks if t.manual])
        
        summary = f"""
WORKFLOW ANALYSIS SUMMARY
========================

Organization Process Overview:
- Total identified processes: {len(tasks)}
- Manual processes: {len(manual_tasks)} ({(len(manual_tasks)/len(tasks)*100):.1f}%)
- Bottleneck processes: {len(bottleneck_tasks)}

Manual Processes Identified:
{chr(10).join([f"  • {task}" for task in manual_tasks])}

Key Bottlenecks (High Frequency + Long Duration):
{chr(10).join([f"  • {task}" for task in bottleneck_tasks])}

Weekly Manual Effort: {total_manual_hours:.1f} hours
Annual Manual Effort (estimated): {total_manual_hours * 52:.0f} hours

IMPACT OF CURRENT PROCESSES:
- These manual processes consume significant team resources
- Repetitive nature creates opportunity for automation
- High frequency tasks are ideal automation candidates
- Team bandwidth could be freed for strategic initiatives
"""
        return summary.strip()
    
    def explain_process(self, task_name: str, task_data: dict) -> str:
        """
        Explain what a manual process currently does
        
        Args:
            task_name: Name of the task
            task_data: Task data dictionary
            
        Returns:
            Detailed explanation of the process
        """
        return f"""
CURRENT PROCESS EXPLANATION: {task_name}
=====================================

What it does currently (Manual Process):
1. Team members manually perform {task_name}
2. Category: {task_data.get('category', 'N/A')}
3. Frequency: {task_data.get('frequency', 1)} times per week
4. Time per execution: {task_data.get('avg_duration_hours', 1)} hours
5. Team involved: {task_data.get('team_size', 1)} people
6. Description: {task_data.get('description', 'N/A')}

Current Pain Points:
- Time-consuming and repetitive nature
- Error-prone due to manual execution
- Diverts resources from higher-value activities
- Inconsistent quality across executions
- Difficult to scale with team growth
"""


class WorkflowAnalysisAgentFactory:
    """Factory for creating workflow analysis agents"""
    
    @staticmethod
    def create():
        """Create a new workflow analysis agent"""
        return WorkflowAnalysisAgent()
