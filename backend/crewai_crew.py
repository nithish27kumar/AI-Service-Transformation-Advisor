"""
CrewAI Crew Implementation - Real AI agents that automate transformation analysis
"""
# Load environment variables FIRST
from dotenv import load_dotenv
import os
load_dotenv()

import json
from typing import List, Dict, Any

CREWAI_AVAILABLE = True

try:
    from crewai import Agent, Task, Crew
    from langchain.tools import tool
except Exception:
    CREWAI_AVAILABLE = False
    Agent = Task = Crew = None

    def tool(func):
        return func

try:
    from langchain_groq import ChatGroq
except Exception:
    ChatGroq = None

llm = None
if ChatGroq is not None and os.getenv('GROQ_API_KEY'):
    try:
        # Initialize Groq LLM
        llm = ChatGroq(
            temperature=0.7,
            model_name="mixtral-8x7b-32768",
            api_key=os.getenv('GROQ_API_KEY')
        )
    except Exception as exc:
        print(f"⚠️  Groq LLM unavailable, using fallback analysis mode: {exc}")
else:
    print("⚠️  Groq LLM unavailable, using fallback analysis mode")

# ============================================================================
# TOOLS FOR AGENTS
# ============================================================================

@tool
def analyze_workflow_tasks(tasks_json: str) -> str:
    """
    Analyze a list of workflow tasks to identify manual, repetitive, and high-impact work.
    Takes JSON string of tasks and returns analysis.
    """
    try:
        tasks = json.loads(tasks_json)
        manual_tasks = []
        high_impact_tasks = []
        bottleneck_tasks = []
        
        for task in tasks:
            if task.get('manual'):
                manual_tasks.append(task['name'])
            
            impact = task.get('team_size', 1) * task.get('frequency', 1) * task.get('avg_duration_hours', 1)
            if impact > 20:
                high_impact_tasks.append({
                    'name': task['name'],
                    'impact_score': impact,
                    'frequency': task.get('frequency', 1),
                    'duration': task.get('avg_duration_hours', 1),
                    'team_size': task.get('team_size', 1)
                })
            
            if task.get('frequency', 1) > 2 and task.get('avg_duration_hours', 1) > 4:
                bottleneck_tasks.append(task['name'])
        
        analysis = {
            'total_tasks': len(tasks),
            'manual_tasks': manual_tasks,
            'manual_count': len(manual_tasks),
            'high_impact_tasks': sorted(high_impact_tasks, key=lambda x: x['impact_score'], reverse=True)[:5],
            'bottleneck_tasks': bottleneck_tasks,
            'automation_potential': (len(manual_tasks) / len(tasks) * 100) if tasks else 0
        }
        
        return json.dumps(analysis)
    except Exception as e:
        return json.dumps({'error': str(e)})

@tool
def identify_ai_solutions(task_analysis: str) -> str:
    """
    Given analyzed tasks, identify AI and automation solutions that can be applied.
    Returns recommended solutions with estimated savings.
    """
    try:
        analysis = json.loads(task_analysis)
        manual_tasks = analysis.get('manual_tasks', [])
        
        solutions = []
        
        # Map task types to AI solutions
        for task_name in manual_tasks[:10]:  # Top 10 tasks
            task_lower = task_name.lower()
            
            if 'test' in task_lower:
                solutions.append({
                    'task': task_name,
                    'solution': 'AI Test Generation & Execution',
                    'tools': ['TestGen AI', 'GitHub Copilot', 'AI Test Runner'],
                    'time_savings_percent': 70,
                    'cost_reduction_percent': 60,
                    'implementation_days': 14,
                    'complexity': 'medium',
                    'skills': ['Test automation', 'CI/CD']
                })
            elif 'document' in task_lower or 'report' in task_lower:
                solutions.append({
                    'task': task_name,
                    'solution': 'Automated Documentation Generation',
                    'tools': ['GitHub Copilot', 'Document AI'],
                    'time_savings_percent': 75,
                    'cost_reduction_percent': 65,
                    'implementation_days': 7,
                    'complexity': 'low',
                    'skills': ['Technical writing']
                })
            elif 'review' in task_lower or 'code' in task_lower:
                solutions.append({
                    'task': task_name,
                    'solution': 'AI Code Review & Generation',
                    'tools': ['GitHub Copilot', 'CodeRabbit', 'AWS CodeWhisperer'],
                    'time_savings_percent': 65,
                    'cost_reduction_percent': 55,
                    'implementation_days': 10,
                    'complexity': 'medium',
                    'skills': ['Software engineering', 'AI tools']
                })
            elif 'deploy' in task_lower or 'release' in task_lower:
                solutions.append({
                    'task': task_name,
                    'solution': 'Intelligent Deployment Automation',
                    'tools': ['ArgoCD', 'GitHub Actions', 'AI DevOps'],
                    'time_savings_percent': 80,
                    'cost_reduction_percent': 70,
                    'implementation_days': 14,
                    'complexity': 'medium',
                    'skills': ['DevOps', 'CI/CD']
                })
            else:
                solutions.append({
                    'task': task_name,
                    'solution': 'RPA + AI Automation',
                    'tools': ['UiPath', 'Blue Prism', 'AI Agents'],
                    'time_savings_percent': 60,
                    'cost_reduction_percent': 50,
                    'implementation_days': 21,
                    'complexity': 'high',
                    'skills': ['RPA', 'Process automation']
                })
        
        return json.dumps({
            'opportunities_count': len(solutions),
            'solutions': solutions,
            'total_potential_time_savings_percent': sum(s['time_savings_percent'] for s in solutions) / len(solutions) if solutions else 0
        })
    except Exception as e:
        return json.dumps({'error': str(e)})

@tool
def calculate_roi_impact(solutions_json: str, tasks_json: str, hourly_rate: float = 75) -> str:
    """
    Calculate ROI, cost savings, and financial impact of implementing AI solutions.
    """
    try:
        solutions = json.loads(solutions_json)
        tasks = json.loads(tasks_json)
        
        # Calculate hours saved annually
        total_hours_saved = 0
        solutions_list = solutions.get('solutions', [])
        
        for solution in solutions_list[:5]:  # Top 5 for ROI calc
            # Find matching task to get frequency and duration
            matching_task = next((t for t in tasks if t['name'] == solution['task']), None)
            if matching_task:
                weekly_hours = matching_task.get('frequency', 1) * matching_task.get('avg_duration_hours', 1)
                time_factor = solution['time_savings_percent'] / 100
                hours_saved_weekly = weekly_hours * time_factor
                total_hours_saved += hours_saved_weekly * 52  # Annualize
        
        # Calculate costs and ROI
        implementation_cost = sum(s['implementation_days'] for s in solutions_list) * 150 * 8  # Days * $ per day * hours
        annual_cost_savings = total_hours_saved * hourly_rate
        net_first_year_savings = annual_cost_savings - implementation_cost
        break_even_months = (implementation_cost / (annual_cost_savings / 12)) if annual_cost_savings > 0 else 0
        roi_percentage = (net_first_year_savings / implementation_cost * 100) if implementation_cost > 0 else 0
        
        return json.dumps({
            'implementation_cost': round(implementation_cost, 2),
            'annual_cost_savings': round(annual_cost_savings, 2),
            'net_first_year_savings': round(net_first_year_savings, 2),
            'annual_hours_saved': round(total_hours_saved, 1),
            'break_even_months': round(break_even_months, 1),
            'roi_percentage': round(roi_percentage, 1),
            'payback_period_months': round(break_even_months, 1),
            'three_year_savings': round(net_first_year_savings + (annual_cost_savings * 2), 2)
        })
    except Exception as e:
        return json.dumps({'error': str(e)})

@tool
def create_implementation_roadmap(solutions_json: str, roi_json: str, org_name: str = "Organization") -> str:
    """
    Create a phased implementation roadmap with milestones, timelines, and success metrics.
    """
    try:
        solutions = json.loads(solutions_json)['solutions'][:5]  # Top 5 solutions
        roi = json.loads(roi_json)
        
        phases = []
        
        # Phase 1: Foundation (Weeks 1-4)
        phases.append({
            'phase': 1,
            'name': 'Foundation & Team Enablement',
            'duration_weeks': 4,
            'focus': 'AI & Automation Fundamentals',
            'activities': [
                'Assess current state and identify quick wins',
                'Train team on AI tools (GitHub Copilot, Groq, CrewAI)',
                'Select 1-2 pilot projects for low-risk testing',
                'Set up AI development environment'
            ],
            'success_metrics': [
                'Team completes AI fundamentals training',
                'Pilot project environment ready',
                'Quick win delivered (5-10% time savings)'
            ],
            'investment': 15000
        })
        
        # Phase 2: Quick Wins (Weeks 5-12)
        phases.append({
            'phase': 2,
            'name': 'Quick Wins Implementation',
            'duration_weeks': 8,
            'focus': 'Deploy High-Impact Low-Complexity Solutions',
            'activities': [
                'Implement automated testing (AI Test Generation)',
                'Deploy AI-powered documentation automation',
                'Set up intelligent code review processes',
                'Measure and communicate early wins'
            ],
            'success_metrics': [
                '30-40% time savings in testing',
                '50% reduction in documentation time',
                'Team adoption rate > 80%'
            ],
            'investment': 45000
        })
        
        # Phase 3: Strategic Scaling (Weeks 13-24)
        phases.append({
            'phase': 3,
            'name': 'Strategic Scaling',
            'duration_weeks': 12,
            'focus': 'Expand to Complex Workflows',
            'activities': [
                'Deploy intelligent deployment automation',
                'Implement RPA + AI for repetitive processes',
                'Create custom AI agents for domain-specific tasks',
                'Build internal AI capability center'
            ],
            'success_metrics': [
                'Additional 40-50% time savings achieved',
                'ROI break-even reached',
                'Custom AI solution for 1-2 critical processes'
            ],
            'investment': 80000
        })
        
        # Phase 4: Optimization (Weeks 25+)
        phases.append({
            'phase': 4,
            'name': 'Continuous Optimization',
            'duration_weeks': 8,
            'focus': 'Fine-tune and Expand',
            'activities': [
                'Optimize AI model performance',
                'Expand successful solutions organization-wide',
                'Build predictive analytics capabilities',
                'Establish AI governance and best practices'
            ],
            'success_metrics': [
                'Organization-wide adoption of AI tools',
                'Maximum ROI realized',
                'Foundation for AI innovation center'
            ],
            'investment': 30000
        })
        
        roadmap = {
            'organization': org_name,
            'total_phases': len(phases),
            'total_duration_weeks': sum(p['duration_weeks'] for p in phases),
            'total_investment': sum(p['investment'] for p in phases),
            'expected_first_year_roi': roi.get('roi_percentage', 0),
            'expected_annual_savings': roi.get('annual_cost_savings', 0),
            'break_even_month': roi.get('break_even_months', 0),
            'phases': phases,
            'key_risks': [
                'Resistance to change from legacy mindset',
                'Skills gap in AI technologies',
                'Integration with existing systems',
                'Data quality and governance issues'
            ],
            'success_factors': [
                'Executive sponsorship and commitment',
                'Continuous team training and upskilling',
                'Quick wins to build momentum',
                'Clear communication of benefits',
                'Flexible roadmap for adjustments'
            ]
        }
        
        return json.dumps(roadmap)
    except Exception as e:
        return json.dumps({'error': str(e)})

# ============================================================================
# CREWAI AGENTS
# ============================================================================

def create_workflow_analyst_agent():
    """Creates the Workflow Analysis Agent"""
    return Agent(
        role="Workflow Analysis Specialist",
        goal="Analyze organizational workflows to identify manual, repetitive, and inefficient tasks that can be automated with AI",
        backstory="""You are an expert workflow analyst with 15+ years analyzing business processes.
        You excel at identifying bottlenecks, redundancies, and opportunities for AI automation.
        You understand process optimization and know exactly where AI can provide maximum impact.""",
        tools=[analyze_workflow_tasks],
        llm=llm,
        verbose=True
    )

def create_automation_strategist_agent():
    """Creates the Automation Strategy Agent"""
    return Agent(
        role="AI Automation Strategist",
        goal="Identify and recommend specific AI and automation solutions tailored to organizational needs",
        backstory="""You are a leading AI solutions architect who has successfully implemented
        automation across Fortune 500 companies. You know the latest AI tools, techniques, and best practices.
        You can match any workflow to the perfect AI solution with estimated implementation timeline and impact.""",
        tools=[identify_ai_solutions],
        llm=llm,
        verbose=True
    )

def create_roi_analyst_agent():
    """Creates the ROI Analysis Agent"""
    return Agent(
        role="Financial Impact Analyst",
        goal="Calculate ROI, cost savings, and financial benefits of AI transformation initiatives",
        backstory="""You are a financial analyst specializing in technology ROI calculations.
        You understand implementation costs, time savings valuation, and how to present financial
        projections to executives. Your calculations are accurate and backed by industry benchmarks.""",
        tools=[calculate_roi_impact],
        llm=llm,
        verbose=True
    )

def create_roadmap_strategist_agent():
    """Creates the Implementation Roadmap Agent"""
    return Agent(
        role="Transformation Roadmap Strategist",
        goal="Create comprehensive, phased implementation roadmaps for AI transformation",
        backstory="""You are an expert project manager and transformation strategist with a track record
        of successfully delivering large-scale organizational transformation initiatives.
        You know how to sequence projects for maximum impact and minimal disruption.""",
        tools=[create_implementation_roadmap],
        llm=llm,
        verbose=True
    )

# ============================================================================
# CREWAI TASKS
# ============================================================================

def create_tasks(workflow_data: List[dict], org_name: str):
    """Creates all tasks for the crew"""
    tasks = []
    
    # Task 1: Analyze Workflows
    task1 = Task(
        description=f"""Analyze the following workflows for the organization '{org_name}':
        {json.dumps(workflow_data, indent=2)}
        
        Identify:
        1. All manual tasks
        2. High-impact tasks (high frequency + long duration)
        3. Bottleneck processes
        4. Automation potential percentage
        
        Use the analyze_workflow_tasks tool to perform this analysis.
        Return a detailed analysis highlighting key opportunities.""",
        agent=create_workflow_analyst_agent(),
        expected_output="Detailed workflow analysis with identified manual tasks, bottlenecks, and automation opportunities"
    )
    tasks.append(task1)
    
    # Task 2: Identify AI Solutions
    task2 = Task(
        description="""Based on the workflow analysis from the previous task, identify specific AI and automation solutions.
        
        For each manual task identified:
        1. Recommend specific AI tools or automation approaches
        2. Estimate time savings percentage
        3. Estimate cost reduction percentage
        4. Estimate implementation timeline
        5. Identify required skills
        
        Use the identify_ai_solutions tool and return actionable recommendations.""",
        agent=create_automation_strategist_agent(),
        expected_output="Comprehensive list of AI solutions with detailed implementation guidance"
    )
    tasks.append(task2)
    
    # Task 3: Calculate ROI
    task3 = Task(
        description="""Calculate the financial impact and ROI of implementing the identified AI solutions.
        
        Determine:
        1. Total implementation cost
        2. Annual cost savings potential
        3. Time savings (hours annually)
        4. Break-even timeline
        5. First-year ROI percentage
        6. 3-year total savings
        
        Use the calculate_roi_impact tool. Return a clear financial business case.""",
        agent=create_roi_analyst_agent(),
        expected_output="Financial analysis with ROI projections, cost-benefit analysis, and payback period"
    )
    tasks.append(task3)
    
    # Task 4: Create Implementation Roadmap
    task4 = Task(
        description=f"""Create a comprehensive 6-month AI transformation roadmap for '{org_name}'.
        
        The roadmap should include:
        1. 4 phases with clear timelines (weeks)
        2. Specific objectives for each phase
        3. Key activities and deliverables
        4. Success metrics
        5. Resource requirements
        6. Risk mitigation strategies
        
        Use the create_implementation_roadmap tool to generate the roadmap.""",
        agent=create_roadmap_strategist_agent(),
        expected_output="Detailed phased implementation roadmap with milestones, timelines, and success criteria"
    )
    tasks.append(task4)
    
    return tasks

# ============================================================================
# CREWAI CREW FACTORY
# ============================================================================

class TransformationCrew:
    """Factory for creating and executing the AI Transformation Crew"""
    
    @staticmethod
    def create_crew(workflow_data: List[dict], org_name: str) -> Crew:
        """Create a CrewAI crew for transformation analysis"""
        
        # Create agents
        workflow_agent = create_workflow_analyst_agent()
        automation_agent = create_automation_strategist_agent()
        roi_agent = create_roi_analyst_agent()
        roadmap_agent = create_roadmap_strategist_agent()
        
        # Create tasks
        tasks = create_tasks(workflow_data, org_name)
        
        # Create crew
        crew = Crew(
            agents=[workflow_agent, automation_agent, roi_agent, roadmap_agent],
            tasks=tasks,
            verbose=True,
            max_retries=2
        )
        
        return crew
    
    @staticmethod
    def execute_analysis(workflow_data: List[dict], org_name: str) -> Dict[str, Any]:
        """Execute the complete transformation analysis"""
        if not CREWAI_AVAILABLE or llm is None:
            return TransformationCrew.execute_fallback_analysis(workflow_data, org_name)

        crew = TransformationCrew.create_crew(workflow_data, org_name)
        result = crew.kickoff()
        return result

    @staticmethod
    def execute_fallback_analysis(workflow_data: List[dict], org_name: str) -> Dict[str, Any]:
        """Execute a deterministic local analysis when CrewAI/Groq is unavailable."""
        tasks_json = json.dumps(workflow_data)
        workflow_analysis_json = analyze_workflow_tasks(tasks_json)
        opportunities_json = identify_ai_solutions(workflow_analysis_json)
        roi_json = calculate_roi_impact(opportunities_json, tasks_json)
        roadmap_json = create_implementation_roadmap(opportunities_json, roi_json, org_name)

        return {
            'status': 'success',
            'analysis_engine': 'fallback-local',
            'organization_name': org_name,
            'workflow_analysis': json.loads(workflow_analysis_json),
            'opportunities': json.loads(opportunities_json).get('solutions', []),
            'roi_analysis': json.loads(roi_json),
            'transformation_roadmap': json.loads(roadmap_json),
            'summary': {
                'total_tasks': len(workflow_data),
                'manual_tasks': len([task for task in workflow_data if task.get('manual', True)]),
                'fallback_mode': True,
            },
            'crew_output': 'Fallback analysis generated locally because CrewAI/Groq was unavailable.'
        }

if __name__ == "__main__":
    # Test the crew locally
    sample_data = [
        {
            "task_id": "TASK-001",
            "name": "Manual Testing",
            "category": "testing",
            "frequency": 3,
            "avg_duration_hours": 8,
            "manual": True,
            "team_size": 5,
            "description": "Team manually executes test cases"
        },
        {
            "task_id": "TASK-002",
            "name": "Code Review",
            "category": "code_review",
            "frequency": 5,
            "avg_duration_hours": 4,
            "manual": True,
            "team_size": 3,
            "description": "Manual peer code review"
        }
    ]
    
    print("Starting CrewAI Transformation Analysis...")
    result = TransformationCrew.execute_analysis(sample_data, "Acme Tech Corp")
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)
    print(result)
