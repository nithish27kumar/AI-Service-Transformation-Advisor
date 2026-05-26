"""
ROI and Impact Simulation Agent - Calculates business impact and ROI
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta

class ROIImpactAgent:
    """
    Estimates ROI and business impact of AI automation opportunities
    """
    
    def __init__(self):
        self.name = "ROI and Impact Simulation Agent"
        self.role = "Business Impact Analyst"
        self.goal = "Calculate ROI, cost savings, and business impact of AI solutions"
        
        # Cost assumptions
        self.avg_salary_per_hour = 75  # USD per hour
        self.implementation_cost_per_opportunity = 25000  # USD
        self.monthly_license_cost = 5000  # USD for AI tools
    
    def calculate_roi(self, opportunities: List[dict], tasks: List[dict]) -> Dict[str, Any]:
        """
        Calculate comprehensive ROI impact across all opportunities
        
        Args:
            opportunities: List of automation opportunities
            tasks: List of workflow tasks
            
        Returns:
            Comprehensive ROI analysis
        """
        total_hours_saved = 0
        total_cost_savings = 0
        total_implementation_cost = 0
        implementation_days = 0
        
        impact_details = []
        
        for opp in opportunities:
            # Find corresponding task
            task_info = next((t for t in tasks if t.get('task_id') == opp.get('task_id')), None)
            
            if task_info:
                # Calculate annual hours saved
                weekly_hours = task_info.get('frequency', 1) * task_info.get('avg_duration_hours', 1)
                annual_hours_saved = weekly_hours * 52 * (opp.get('time_savings_percentage', 0) / 100)
                
                # Calculate actual cost savings
                cost_savings = annual_hours_saved * self.avg_salary_per_hour
                
                # Implementation costs
                impl_cost = self.implementation_cost_per_opportunity
                
                total_hours_saved += annual_hours_saved
                total_cost_savings += cost_savings
                total_implementation_cost += impl_cost
                implementation_days = max(implementation_days, opp.get('estimated_implementation_days', 0))
                
                impact_details.append({
                    'opportunity_id': opp.get('opportunity_id'),
                    'ai_solution': opp.get('ai_solution'),
                    'annual_hours_saved': round(annual_hours_saved, 1),
                    'annual_cost_savings': round(cost_savings, 0),
                    'implementation_cost': impl_cost,
                    'break_even_months': round(impl_cost / (cost_savings / 12), 1) if cost_savings > 0 else 0
                })
        
        # Annual licensing costs
        annual_license_cost = self.monthly_license_cost * 12
        net_annual_savings = total_cost_savings - annual_license_cost
        
        # Calculate ROI
        break_even_months = (total_implementation_cost / (net_annual_savings / 12)) if net_annual_savings > 0 else 0
        roi_percentage = ((net_annual_savings - total_implementation_cost) / total_implementation_cost * 100) if total_implementation_cost > 0 else 0
        
        # Productivity improvement
        productivity_improvement = (total_hours_saved / (sum([t.get('frequency', 1) * t.get('avg_duration_hours', 1) for t in tasks]) * 52)) * 100
        
        return {
            'scenario_id': f"SCENARIO-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'summary': self._generate_roi_summary(
                total_hours_saved, total_cost_savings, total_implementation_cost, 
                break_even_months, roi_percentage, net_annual_savings
            ),
            'total_annual_hours_saved': round(total_hours_saved, 1),
            'total_annual_cost_savings_before_license': round(total_cost_savings, 0),
            'annual_license_cost': annual_license_cost,
            'net_annual_savings': round(net_annual_savings, 0),
            'total_implementation_cost': total_implementation_cost,
            'break_even_months': round(break_even_months, 1),
            'roi_percentage': round(roi_percentage, 1),
            'productivity_improvement_percentage': round(productivity_improvement, 1),
            'implementation_timeline_days': implementation_days,
            'opportunity_details': impact_details,
            'financial_projection': self._generate_financial_projection(
                total_implementation_cost, net_annual_savings, 36  # 3-year projection
            )
        }
    
    def _generate_roi_summary(self, hours_saved: float, cost_savings: float, impl_cost: float,
                              break_even: float, roi: float, net_savings: float) -> str:
        """Generate human-readable ROI summary"""
        
        return f"""
ROI ANALYSIS & FINANCIAL IMPACT
=============================

FINANCIAL METRICS:
- Total Annual Cost Savings: ${cost_savings:,.0f}
- Net Annual Savings (after licensing): ${net_savings:,.0f}
- Total Implementation Investment: ${impl_cost:,.0f}
- Break-even Timeline: {break_even:.1f} months
- ROI (Year 1): {roi:.1f}%

PRODUCTIVITY METRICS:
- Total Annual Hours Saved: {hours_saved:,.0f} hours
- Equivalent to: {hours_saved / 2080:.1f} FTE (Full-time Equivalents)
- Weekly Time Freed: {hours_saved / 52:.0f} hours

IMPACT INTERPRETATION:
✓ The organization will save {hours_saved:,.0f} hours annually
✓ This equals {hours_saved / 2080:.1f} full-time employees' worth of effort
✓ Cost savings of ${net_savings:,.0f} per year (after AI tool licensing)
✓ Initial investment breaks even in {break_even:.1f} months
✓ First-year ROI of {roi:.1f}% - Highly attractive investment

STRATEGIC VALUE:
- Freed capacity can be redirected to innovation and growth
- Reduced operational costs improve profit margins
- Faster time-to-market with automated processes
- Improved service quality and consistency
"""
    
    def _generate_financial_projection(self, initial_investment: float, 
                                       annual_savings: float, years: int) -> List[Dict[str, Any]]:
        """Generate multi-year financial projection"""
        projection = []
        cumulative_savings = 0
        
        for year in range(1, years + 1):
            if year == 1:
                net_savings = annual_savings - initial_investment
            else:
                net_savings = annual_savings
            
            cumulative_savings += net_savings
            
            # Calculate ROI, handling edge cases
            roi_value = 0.0
            if initial_investment > 0:
                roi_value = round((cumulative_savings / initial_investment * 100), 1)
            
            projection.append({
                'year': year,
                'annual_savings': round(annual_savings, 0),
                'net_year_result': round(net_savings, 0),
                'cumulative_savings': round(cumulative_savings, 0),
                'roi_cumulative': roi_value
            })
        
        return projection
    
    def simulate_scenarios(self, opportunities: List[dict], tasks: List[dict]) -> Dict[str, Any]:
        """
        Simulate different implementation scenarios
        
        Args:
            opportunities: List of automation opportunities
            tasks: List of workflow tasks
            
        Returns:
            Analysis of different scenarios
        """
        # Scenario 1: All opportunities at once
        all_opportunities_roi = self.calculate_roi(opportunities, tasks)
        
        # Scenario 2: Low-risk opportunities only (complexity=low, risk=low)
        low_risk = [o for o in opportunities 
                   if o.get('implementation_complexity') == 'low' and o.get('risk_level') == 'low']
        low_risk_roi = self.calculate_roi(low_risk, tasks)
        
        # Scenario 3: Quick wins (low implementation days)
        quick_wins = [o for o in opportunities if o.get('estimated_implementation_days', 0) <= 5]
        quick_wins_roi = self.calculate_roi(quick_wins, tasks)
        
        return {
            'scenario_comprehensive': {
                'name': 'Comprehensive Transformation',
                'description': f'Implement all {len(opportunities)} automation opportunities',
                'opportunity_count': len(opportunities),
                'data': all_opportunities_roi
            },
            'scenario_low_risk': {
                'name': 'Conservative Approach',
                'description': f'Implement only {len(low_risk)} low-risk opportunities',
                'opportunity_count': len(low_risk),
                'data': low_risk_roi
            },
            'scenario_quick_wins': {
                'name': 'Quick Wins Approach',
                'description': f'Implement {len(quick_wins)} fast-to-implement opportunities first',
                'opportunity_count': len(quick_wins),
                'data': quick_wins_roi
            }
        }


class ROIImpactAgentFactory:
    """Factory for creating ROI impact agents"""
    
    @staticmethod
    def create():
        """Create a new ROI impact agent"""
        return ROIImpactAgent()
