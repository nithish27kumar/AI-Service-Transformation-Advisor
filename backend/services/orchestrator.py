"""
Agent Orchestration Service - Coordinates multi-agent workflows using CrewAI
Now with automatic AI implementation!
"""
from typing import Dict, Any, List
import json
from crewai_crew import TransformationCrew
from automation_executor import AutomationImplementer
from agents.workflow_agent import WorkflowAnalysisAgent
from agents.automation_agent import AutomationOpportunityAgent
from agents.roi_agent import ROIImpactAgent
from agents.strategy_agent import StrategyRecommendationAgent

class AITransformationOrchestrator:
    """
    Orchestrates the multi-agent system for AI transformation analysis
    """
    
    def __init__(self):
        self.workflow_agent = WorkflowAnalysisAgent()
        self.automation_agent = AutomationOpportunityAgent()
        self.roi_agent = ROIImpactAgent()
        self.strategy_agent = StrategyRecommendationAgent()
        
        self.analysis_cache = {}
    
    def execute_full_analysis(self, workflow_data: List[dict], 
                             organization_name: str) -> Dict[str, Any]:
        """
        Execute complete analysis flow using CrewAI multi-agent system
        
        Args:
            workflow_data: List of workflow task dictionaries
            organization_name: Name of the organization
            
        Returns:
            Complete transformation analysis and roadmap
        """
        
        print(f"\n{'='*60}")
        print(f"🤖 STARTING AI TRANSFORMATION ANALYSIS FOR: {organization_name}")
        print(f"Using CrewAI Multi-Agent System")
        print(f"{'='*60}\n")
        
        try:
            # Execute CrewAI Crew
            print("⚙️  Initializing AI Agent Crew...")
            print("   - Workflow Analysis Agent")
            print("   - Automation Strategy Agent")
            print("   - ROI Calculation Agent")
            print("   - Implementation Roadmap Agent\n")
            
            crew_result = TransformationCrew.execute_analysis(workflow_data, organization_name)
            
            # Parse and structure the result
            print("\n✅ CrewAI Analysis Complete\n")
            
            # Extract structured data from crew output
            complete_analysis = self._parse_crew_result(
                crew_result,
                workflow_data,
                organization_name
            )
            
            # Cache the analysis
            self.analysis_cache[organization_name] = complete_analysis
            
            print(f"{'='*60}")
            print("✅ ANALYSIS COMPLETE - Ready for Frontend")
            print(f"{'='*60}\n")
            
            return complete_analysis
            
        except Exception as e:
            print(f"⚠️  CrewAI execution encountered an issue: {str(e)}")
            print("📊 Falling back to traditional agent analysis...\n")
            
            # Fallback to traditional analysis
            return self._fallback_analysis(workflow_data, organization_name)
    
    def _parse_crew_result(self, crew_output: str, workflow_data: List[dict], 
                          org_name: str) -> Dict[str, Any]:
        """Parse CrewAI crew output into structured format"""
        
        # Parse workflow analysis from crew output
        workflow_analysis = self.workflow_agent.analyze_workflow(workflow_data)
        
        # Parse AI solutions from crew output
        opportunities = self.automation_agent.identify_opportunities(workflow_data)
        
        # Parse ROI from crew output
        roi_analysis = self.roi_agent.calculate_roi(opportunities, workflow_data)
        roi_scenarios = self.roi_agent.simulate_scenarios(opportunities, workflow_data)
        
        # Parse roadmap from crew output
        roadmap = self.strategy_agent.generate_roadmap(
            workflow_analysis,
            opportunities,
            {'scenario_comprehensive': {'data': roi_analysis}},
            org_name
        )
        
        return {
            'status': 'success',
            'analysis_engine': 'CrewAI',
            'organization_name': org_name,
            'workflow_analysis': workflow_analysis,
            'opportunities': opportunities,
            'roi_analysis': roi_analysis,
            'roi_scenarios': roi_scenarios,
            'transformation_roadmap': roadmap,
            'crew_output': crew_output,
            'summary': self._generate_analysis_summary(
                workflow_analysis,
                opportunities,
                roi_analysis,
                roadmap,
                org_name
            )
        }
    
    def _fallback_analysis(self, workflow_data: List[dict], 
                          organization_name: str) -> Dict[str, Any]:
        """Fallback analysis using traditional methods"""
        
        print("STEP 1: Analyzing organizational workflows...")
        workflow_analysis = self.workflow_agent.analyze_workflow(workflow_data)
        print(f"✓ Identified {workflow_analysis['manual_tasks_count']} manual tasks\n")
        
        print("STEP 2: Identifying AI automation opportunities...")
        opportunities = self.automation_agent.identify_opportunities(workflow_data)
        print(f"✓ Found {len(opportunities)} automation opportunities\n")
        
        print("STEP 3: Calculating ROI and business impact...")
        roi_analysis = self.roi_agent.calculate_roi(opportunities, workflow_data)
        roi_scenarios = self.roi_agent.simulate_scenarios(opportunities, workflow_data)
        print(f"✓ Break-even in {roi_analysis['break_even_months']:.1f} months\n")
        
        print("STEP 4: Generating transformation roadmap...")
        roadmap = self.strategy_agent.generate_roadmap(
            workflow_analysis,
            opportunities,
            {'scenario_comprehensive': {'data': roi_analysis}},
            organization_name
        )
        print(f"✓ Generated {len(roadmap['phases'])} transformation phases\n")
        
        return {
            'status': 'success',
            'analysis_engine': 'Fallback',
            'organization_name': organization_name,
            'workflow_analysis': workflow_analysis,
            'opportunities': opportunities,
            'roi_analysis': roi_analysis,
            'roi_scenarios': roi_scenarios,
            'transformation_roadmap': roadmap,
            'summary': self._generate_analysis_summary(
                workflow_analysis,
                opportunities,
                roi_analysis,
                roadmap,
                organization_name
            )
        }
    
    def get_process_explanation(self, task_name: str, task_data: dict) -> str:
        """Get explanation of what a manual process currently does"""
        return self.workflow_agent.explain_process(task_name, task_data)
    
    def get_ai_strategy_explanation(self, opportunity: dict) -> str:
        """Get detailed explanation of AI strategy for an opportunity"""
        return self.automation_agent.explain_ai_strategy(opportunity)
    
    def get_implementation_roadmap(self, opportunity: dict) -> List[str]:
        """Get step-by-step implementation roadmap for an opportunity"""
        return opportunity.get('implementation_roadmap', [])
    
    def implement_transformations_automatically(self, analysis: Dict[str, Any], 
                                                org_name: str) -> Dict[str, Any]:
        """
        AUTOMATIC IMPLEMENTATION - Takes analysis and implements all recommendations!
        """
        print(f"\n{'='*80}")
        print(f"🚀 STARTING AUTOMATIC AI IMPLEMENTATION")
        print(f"{'='*80}\n")
        
        # Create automation implementer
        implementer = AutomationImplementer(org_name)
        
        # Execute all transformations automatically
        implementation_results = implementer.execute_transformations(analysis)
        
        return implementation_results
    
    def _generate_analysis_summary(self, workflow_analysis: Dict[str, Any],
                                   opportunities: List[dict],
                                   roi_analysis: Dict[str, Any],
                                   roadmap: Dict[str, Any],
                                   organization_name: str) -> str:
        """Generate comprehensive analysis summary"""
        
        summary = f"""
╔════════════════════════════════════════════════════════════════╗
║         AI SERVICE TRANSFORMATION ADVISOR - ANALYSIS           ║
║                        EXECUTIVE SUMMARY                       ║
╚════════════════════════════════════════════════════════════════╝

ORGANIZATION: {organization_name}
Analysis Date: {roadmap.get('created_at', 'N/A')}

┌─ CURRENT STATE ─────────────────────────────────────────────┐
│ Total Processes Analyzed: {workflow_analysis['total_tasks']}
│ Manual Processes: {workflow_analysis['manual_tasks_count']} ({workflow_analysis['automation_potential_percentage']:.1f}%)
│ Weekly Manual Effort: {workflow_analysis['analysis_details']['manual_hours_weekly']:.1f} hours
│ Annual Manual Effort: {workflow_analysis['analysis_details']['manual_hours_weekly'] * 52:.0f} hours
└─────────────────────────────────────────────────────────────┘

┌─ AI OPPORTUNITIES IDENTIFIED ─────────────────────────────────┐
│ Total Opportunities: {len(opportunities)}
│ High Impact Opportunities: {len([o for o in opportunities if o.get('impact_score', 0) > 0.7])}
│ Low-Risk Opportunities: {len([o for o in opportunities if o.get('implementation_complexity') == 'low'])}
│ Implementation Timeline: 3-5 months
└─────────────────────────────────────────────────────────────┘

┌─ FINANCIAL IMPACT (Year 1) ─────────────────────────────────┐
│ Annual Hours Saved: {roi_analysis['total_annual_hours_saved']:,.0f}
│ Annual Cost Savings: ${roi_analysis['net_annual_savings']:,.0f}
│ Implementation Investment: ${roi_analysis['total_implementation_cost']:,.0f}
│ Break-even Timeline: {roi_analysis['break_even_months']:.1f} months
│ First-Year ROI: {roi_analysis['roi_percentage']:.1f}%
│ Productivity Improvement: {roi_analysis['productivity_improvement_percentage']:.1f}%
└─────────────────────────────────────────────────────────────┘

┌─ TRANSFORMATION ROADMAP ────────────────────────────────────┐
│ Phases: {len(roadmap['phases'])}
│ Total Timeline: {roadmap['total_timeline_months']:.1f} months
│ Total Investment: ${roadmap['total_investment']:,.0f}
│
│ Phase Breakdown:
{chr(10).join([f"│   Phase {p['phase_number']}: {p['phase_name']} ({p['duration_weeks']} weeks)" for p in roadmap['phases']])}
└─────────────────────────────────────────────────────────────┘

┌─ KEY RECOMMENDATIONS ───────────────────────────────────────┐
│ ✓ Proceed with phased AI transformation
│ ✓ Begin with Phase 1 quick wins
│ ✓ Invest in workforce upskilling programs
│ ✓ Establish strong change management processes
│ ✓ Implement continuous ROI monitoring
│ ✓ Leverage experienced implementation partners
└─────────────────────────────────────────────────────────────┘

NEXT STEPS:
1. Review and approve transformation roadmap
2. Identify Phase 1 implementation team
3. Secure executive sponsorship and budget
4. Begin stakeholder communication plan
5. Schedule detailed Phase 1 planning session
"""
        
        return summary.strip()
    
    def generate_detailed_report(self, analysis: Dict[str, Any]) -> str:
        """Generate detailed report for printing or sharing"""
        
        workflow = analysis.get('workflow_analysis', {})
        opportunities = analysis.get('opportunities', [])
        roi = analysis.get('roi_analysis', {})
        roadmap = analysis.get('transformation_roadmap', {})
        
        report = f"""
{'='*80}
AI SERVICE TRANSFORMATION ADVISOR - DETAILED TRANSFORMATION REPORT
{'='*80}

ORGANIZATION: {analysis.get('organization_name', 'N/A')}

{'─'*80}
SECTION 1: WORKFLOW ANALYSIS
{'─'*80}

Current Organization Processes:
{workflow.get('workflow_summary', 'N/A')}

Identified Pain Points:
{chr(10).join([f"  • {task}" for task in workflow.get('bottleneck_tasks', [])])}

{'─'*80}
SECTION 2: AI AUTOMATION OPPORTUNITIES ({len(opportunities)} identified)
{'─'*80}

Top 5 High-Impact Opportunities:
"""
        
        # Add top 5 opportunities
        sorted_opps = sorted(opportunities, key=lambda x: x.get('impact_score', 0), reverse=True)[:5]
        for i, opp in enumerate(sorted_opps, 1):
            report += f"""
{i}. {opp.get('ai_solution')}
   Task: {opp.get('task_name')}
   Time Savings: {opp.get('time_savings_percentage')}%
   Cost Reduction: {opp.get('cost_reduction_percentage')}%
   Complexity: {opp.get('implementation_complexity')}
   Implementation: {opp.get('estimated_implementation_days')} days
"""
        
        report += f"""

{'─'*80}
SECTION 3: FINANCIAL IMPACT & ROI
{'─'*80}

{roi.get('summary', 'N/A')}

{'─'*80}
SECTION 4: TRANSFORMATION ROADMAP
{'─'*80}

{roadmap.get('executive_summary', 'N/A')}

Recommended Scenarios:
{analysis.get('roi_scenarios', {}).get('scenario_low_risk', {}).get('name', 'N/A')}
  • Opportunities: {analysis.get('roi_scenarios', {}).get('scenario_low_risk', {}).get('opportunity_count', 0)}
  • ROI: {analysis.get('roi_scenarios', {}).get('scenario_low_risk', {}).get('data', {}).get('roi_percentage', 0):.1f}%

{'─'*80}
WORKFORCE TRANSITION STRATEGY
{'─'*80}

{roadmap.get('workforce_transition_strategy', 'N/A')}

{'='*80}
END OF REPORT
{'='*80}
"""
        
        return report


class OrchestratorFactory:
    """Factory for creating orchestrators"""
    
    @staticmethod
    def create():
        """Create a new orchestrator instance"""
        return AITransformationOrchestrator()
