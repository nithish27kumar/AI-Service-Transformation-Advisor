import React from 'react';
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { AlertCircle } from 'lucide-react';
import './WorkflowAnalysis.css';

const WorkflowAnalysis = ({ analysisData, loading }) => {
  console.log('WorkflowAnalysis component - loading:', loading, 'data:', analysisData?.opportunity_count);
  console.log('Full analysisData:', analysisData);
  console.log('Project Title:', analysisData?.project_title);
  console.log('Project Purpose:', analysisData?.project_purpose);
  console.log('Project Description:', analysisData?.summary?.project_description);
  
  if (loading && !analysisData) {
    return <div className="loading-container"><div className="spinner"></div><p>Analyzing your repository...</p></div>;
  }

  if (!analysisData || (!analysisData.opportunities && !analysisData.workflow_analysis)) {
    return (
      <div className="empty-state">
        <AlertCircle size={48} />
        <h2>No Analysis Data</h2>
        <p>Please run an analysis first from the dashboard</p>
      </div>
    );
  }

  const normalizedOpportunities = analysisData.opportunities_enhanced || analysisData.opportunities || [];
  const currentState = analysisData.executive_summary?.current_state || {};
  const normalizedSummary = analysisData.summary || {};
  const jiraMetrics = analysisData.jira_metrics || {};
  const statusDistribution = jiraMetrics.status_distribution || {};
  const pendingIssues = normalizedSummary.pending_processes ?? (statusDistribution['To Do'] || 0) + (statusDistribution['In Progress'] || 0);
  const availableIssues = normalizedSummary.available_processes ?? Math.max((jiraMetrics.total_issues_analyzed || normalizedSummary.total_processes || 0) - pendingIssues, statusDistribution.Done || 0);
  const projectLabel = analysisData.project_title || analysisData.organization_name || analysisData.repositories_analyzed?.[0] || 'Analysis';

  // Extract project overview and manual processes from real analysis
  let projectOverview = null;
  let manualProcesses = null;
  let recommendations = [];
  let strategy = null;

  if (Array.isArray(normalizedOpportunities)) {
    projectOverview = normalizedOpportunities.find(o => o.type === 'project_overview');
    manualProcesses = normalizedOpportunities.find(o => o.type === 'manual_processes');
    strategy = normalizedOpportunities.find(o => o.type === 'transformation_strategy');
    recommendations = normalizedOpportunities.filter(o => 
      ['testing_automation', 'documentation', 'code_quality', 'refactoring'].includes(o.type)
    );

    // If no typed recommendations exist (e.g., Jira generated opportunities), fallback to all.
    if (recommendations.length === 0) {
      recommendations = normalizedOpportunities;
    }
  }

  // Build workflow data from real analysis
  const workflow = {
    total_tasks: currentState.total_processes || analysisData.workflow_analysis?.total_tasks || recommendations.length,
    manual_tasks_count: currentState.manual_processes || analysisData.workflow_analysis?.manual_tasks_count || 0,
    automation_potential_percentage:
      analysisData.automation_potential_percentage ||
      analysisData.workflow_analysis?.automation_potential_percentage ||
      normalizedSummary.estimated_savings_percent ||
      0,
    analysis_details: {
      manual_hours_weekly:
        currentState.weekly_manual_effort_hours ||
        analysisData.workflow_analysis?.analysis_details?.manual_hours_weekly ||
        0,
    },
    workflow_summary: analysisData.executive_summary?.title || normalizedSummary.workflow_summary || 'Analysis generated from Jira workflows.',
    manual_tasks: analysisData.detailed_processes?.processes?.map((p) => p.name) || [],
    bottleneck_tasks: analysisData.detailed_processes?.processes?.slice(0, 3).map((p) => p.name) || [],
    high_impact_tasks: recommendations.slice(0, 3).map((r) => r.title || r.name || 'AI Automation Opportunity'),
  };
  
  // Categorize by type for pie chart
  const tasksByCategory = recommendations.reduce((acc, o) => {
    const typeMap = {
      'testing_automation': 'Testing',
      'documentation': 'Documentation',
      'code_quality': 'Code Quality',
      'refactoring': 'Refactoring',
      'issue_management': 'Issue Management',
      'planning': 'Planning',
      'reporting': 'Reporting'
    };
    const cat = typeMap[o.type] || o.category || 'Other';
    const existing = acc.find(a => a.name === cat);
    if (existing) existing.value += 1;
    else acc.push({ name: cat, value: 1 });
    return acc;
  }, []);

  const COLORS = ['#0066ff', '#ff6b35', '#10b981', '#f59e0b', '#ef4444'];

  return (
    <div className="workflow-analysis">
      <div className="page-header">
        <h1>Workflow Analysis Report</h1>
        <p className="text-muted">Project: {projectLabel}</p>
      </div>

      {analysisData.source === 'Jira' && (
        <div className="summary-cards" style={{ marginBottom: '32px' }}>
          <div className="summary-card">
            <div className="card-icon">📌</div>
            <div className="card-content">
              <div className="card-label">Jira Project</div>
              <div className="card-value" style={{ fontSize: '16px' }}>{analysisData.jira_project || projectLabel}</div>
            </div>
          </div>
          <div className="summary-card">
            <div className="card-icon">🕒</div>
            <div className="card-content">
              <div className="card-label">Pending</div>
              <div className="card-value">{pendingIssues}</div>
            </div>
          </div>
          <div className="summary-card">
            <div className="card-icon">✅</div>
            <div className="card-content">
              <div className="card-label">Available</div>
              <div className="card-value">{availableIssues}</div>
            </div>
          </div>
          <div className="summary-card">
            <div className="card-icon">🎫</div>
            <div className="card-content">
              <div className="card-label">Total Issues</div>
              <div className="card-value">{jiraMetrics.total_issues_analyzed || normalizedSummary.total_processes || 0}</div>
            </div>
          </div>
        </div>
      )}

      {/* Key Metrics Strip */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
        gap: '16px',
        marginBottom: '40px'
      }}>
        <div style={{
          background: '#f0fdf4',
          border: '1px solid #86efac',
          borderRadius: '8px',
          padding: '16px',
          textAlign: 'center'
        }}>
          <p style={{margin: '0 0 8px 0', fontSize: '28px', fontWeight: '700', color: '#166534'}}>
            {analysisData.opportunity_count || normalizedSummary.total_opportunities || recommendations.length || 0}
          </p>
          <p style={{margin: '0', fontSize: '12px', color: '#16a34a', fontWeight: '600'}}>
            Opportunities
          </p>
        </div>

        <div style={{
          background: '#fef3c7',
          border: '1px solid #fcd34d',
          borderRadius: '8px',
          padding: '16px',
          textAlign: 'center'
        }}>
          <p style={{margin: '0 0 8px 0', fontSize: '28px', fontWeight: '700', color: '#92400e'}}>
            {normalizedSummary.estimated_savings_percent || workflow.automation_potential_percentage || 0}%
          </p>
          <p style={{margin: '0', fontSize: '12px', color: '#d97706', fontWeight: '600'}}>
            Time Savings
          </p>
        </div>

        <div style={{
          background: '#dbeafe',
          border: '1px solid #93c5fd',
          borderRadius: '8px',
          padding: '16px',
          textAlign: 'center'
        }}>
          <p style={{margin: '0 0 8px 0', fontSize: '28px', fontWeight: '700', color: '#0c4a6e'}}>
            {(normalizedSummary.total_effort_hours || workflow.analysis_details?.manual_hours_weekly || 0)}h
          </p>
          <p style={{margin: '0', fontSize: '12px', color: '#0284c7', fontWeight: '600'}}>
            Effort Required
          </p>
        </div>

        <div style={{
          background: '#f3e8ff',
          border: '1px solid #ddd6fe',
          borderRadius: '8px',
          padding: '16px',
          textAlign: 'center'
        }}>
          <p style={{margin: '0 0 8px 0', fontSize: '28px', fontWeight: '700', color: '#6b21a8'}}>
            {normalizedSummary.high_priority_count || recommendations.filter((r) => (r.priority || '').toLowerCase() === 'high').length || 0}
          </p>
          <p style={{margin: '0', fontSize: '12px', color: '#a855f7', fontWeight: '600'}}>
            High Priority
          </p>
        </div>
      </div>

      {/* Project Overview */}
      {projectOverview && projectOverview.content && (
        <div className="project-overview-section" style={{
          background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
          padding: '20px',
          borderRadius: '8px',
          marginBottom: '30px',
          borderLeft: '4px solid #0066ff'
        }}>
          <h2 style={{color: '#0066ff', marginTop: 0}}>📊 Project Overview</h2>
          
          {projectOverview.content.project_structure && (
            <div style={{marginBottom: '15px'}}>
              <strong>Project Structure:</strong>
              <ul style={{margin: '8px 0', paddingLeft: '20px'}}>
                <li>Total Files: <strong>{projectOverview.content.project_structure.total_files}</strong></li>
                <li>Has Tests: {projectOverview.content.project_structure.has_tests ? '✅ Yes' : '❌ No'}</li>
                <li>Has Documentation: {projectOverview.content.project_structure.has_documentation ? '✅ Yes' : '❌ No'}</li>
              </ul>
            </div>
          )}
          
          {projectOverview.content.technology_stack && (
            <div style={{marginBottom: '15px'}}>
              <strong>Technology Stack:</strong>
              <ul style={{margin: '8px 0', paddingLeft: '20px'}}>
                {projectOverview.content.technology_stack.languages?.length > 0 && (
                  <li>Languages: <strong>{projectOverview.content.technology_stack.languages.join(', ')}</strong></li>
                )}
                {projectOverview.content.technology_stack.frameworks?.length > 0 && (
                  <li>Frameworks: <strong>{projectOverview.content.technology_stack.frameworks.join(', ')}</strong></li>
                )}
                {projectOverview.content.technology_stack.tools?.length > 0 && (
                  <li>Tools: <strong>{projectOverview.content.technology_stack.tools.join(', ')}</strong></li>
                )}
              </ul>
            </div>
          )}
          
          {projectOverview.content.key_insights && projectOverview.content.key_insights.length > 0 && (
            <div>
              <strong>Key Insights:</strong>
              <ul style={{margin: '8px 0', paddingLeft: '20px'}}>
                {projectOverview.content.key_insights.map((insight, i) => (
                  <li key={i}>{insight}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Summary Cards */}
      <div className="summary-cards">
        <div className="summary-card">
          <div className="card-icon">📊</div>
          <div className="card-content">
            <div className="card-label">Total Processes</div>
            <div className="card-value">{workflow.total_tasks || 0}</div>
          </div>
        </div>
        <div className="summary-card">
          <div className="card-icon">⚙️</div>
          <div className="card-content">
            <div className="card-label">Manual Processes</div>
            <div className="card-value">{workflow.manual_tasks_count || 0}</div>
          </div>
        </div>
        <div className="summary-card">
          <div className="card-icon">🎯</div>
          <div className="card-content">
            <div className="card-label">Automation Potential</div>
            <div className="card-value">{workflow.automation_potential_percentage?.toFixed(1)}%</div>
          </div>
        </div>
        <div className="summary-card">
          <div className="card-icon">⏱️</div>
          <div className="card-content">
            <div className="card-label">Weekly Manual Hours</div>
            <div className="card-value">{workflow.analysis_details?.manual_hours_weekly?.toFixed(1)}</div>
          </div>
        </div>
      </div>

      {/* Workflow Summary */}
      <div className="workflow-summary-section">
        <h2>Executive Summary</h2>
        <div className="summary-text">
          {workflow.workflow_summary && (
            <pre className="workflow-text">{workflow.workflow_summary}</pre>
          )}
        </div>
      </div>

      {/* Chart Section */}
      <div className="charts-section">
        <div className="chart-card">
          <h3>Tasks by Category</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={tasksByCategory}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {tasksByCategory.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Identified Tasks */}
      <div className="tasks-section">
        <h2>Identified Manual Tasks</h2>
        <div className="tasks-list">
          {Array.isArray(workflow.manual_tasks) && workflow.manual_tasks.map((task, i) => (
            <div key={i} className="task-item">
              <span className="task-number">#{i + 1}</span>
              <span className="task-name">{typeof task === 'object' ? JSON.stringify(task) : task}</span>
              <badge className="badge badge-warning">Manual</badge>
            </div>
          ))}
        </div>
      </div>

      {/* Bottleneck Tasks */}
      <div className="bottleneck-section">
        <h2>🚨 Bottleneck Processes</h2>
        <p className="section-desc">High-frequency, long-duration tasks that significantly impact resources</p>
        <div className="bottleneck-list">
          {Array.isArray(workflow.bottleneck_tasks) && workflow.bottleneck_tasks.map((task, i) => (
            <div key={i} className="bottleneck-item">
              <div className="bottleneck-icon">⚠️</div>
              <div className="bottleneck-info">
                <div className="bottleneck-title">{typeof task === 'object' ? JSON.stringify(task) : task}</div>
                <div className="bottleneck-desc">High frequency and long duration task</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* High Impact Tasks */}
      <div className="impact-section">
        <h2>💡 High-Impact Opportunities</h2>
        <p className="section-desc">Tasks with the highest potential for automation and cost savings</p>
        <div className="impact-list">
          {Array.isArray(workflow.high_impact_tasks) && workflow.high_impact_tasks.map((task, i) => (
            <div key={i} className="impact-item">
              <div className="impact-icon">🎯</div>
              <div className="impact-info">
                <div className="impact-title">{typeof task === 'object' ? JSON.stringify(task) : task}</div>
                <div className="impact-desc">Recommended for AI automation</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default WorkflowAnalysis;
