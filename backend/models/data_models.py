"""
Data models for AI Service Transformation Advisor
"""
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional
from datetime import datetime

@dataclass
class WorkflowTask:
    """Represents a task in the development workflow"""
    task_id: str
    name: str
    category: str  # testing, documentation, code_review, deployment, monitoring
    frequency: int  # times per week
    avg_duration_hours: float
    manual: bool
    team_size: int
    description: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class AutomationOpportunity:
    """Represents an AI automation opportunity"""
    opportunity_id: str
    task_id: str
    ai_solution: str  # automated testing, code generation, etc.
    impact_score: float  # 0-1
    time_savings_percentage: float
    cost_reduction_percentage: float
    implementation_complexity: str  # low, medium, high
    risk_level: str  # low, medium, high
    estimated_implementation_days: int
    tools_required: List[str]
    required_skills: List[str]
    description: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class ROIImpact:
    """ROI and impact calculations"""
    scenario_id: str
    opportunity_ids: List[str]
    total_hours_saved_annually: float
    total_cost_savings_annually: float
    implementation_cost: float
    break_even_months: float
    roi_percentage: float
    productivity_improvement_percentage: float
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class TransformationPhase:
    """A phase in the AI transformation roadmap"""
    phase_number: int
    phase_name: str
    duration_weeks: int
    objectives: List[str]
    opportunities_to_implement: List[str]
    team_upskilling_focus: List[str]
    success_metrics: List[str]
    resources_required: Dict[str, Any]
    risks: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class TransformationRoadmap:
    """Complete AI transformation roadmap"""
    roadmap_id: str
    organization_name: str
    created_at: str
    phases: List[TransformationPhase]
    total_timeline_months: int
    total_investment: float
    expected_annual_roi: float
    key_risks: List[str]
    success_factors: List[str]
    workforce_transition_strategy: str
    
    def to_dict(self) -> Dict[str, Any]:
        phase_dicts = [asdict(p) for p in self.phases]
        result = asdict(self)
        result['phases'] = phase_dicts
        return result

@dataclass
class WorkflowAnalysisResult:
    """Result of workflow analysis"""
    analysis_id: str
    timestamp: str
    organization_name: str
    total_tasks: int
    manual_tasks: int
    automation_score: float  # percentage of tasks that could be automated
    bottleneck_tasks: List[str]
    high_impact_tasks: List[str]
    workflow_summary: str
    recommendations_summary: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
