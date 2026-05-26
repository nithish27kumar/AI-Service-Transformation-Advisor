import React, { useState } from 'react';
import { AlertCircle, ChevronRight } from 'lucide-react';
import './Pages.css';

const ImplementationGuide = ({ analysisData, loading }) => {
  const [selectedOpp, setSelectedOpp] = useState(null);

  if (!analysisData) {
    return (
      <div className="empty-state">
        <AlertCircle size={48} />
        <h2>No Analysis Data</h2>
        <p>Please run an analysis first</p>
      </div>
    );
  }

  // Extract recommendations from opportunities array
  let opportunities = [];
  if (Array.isArray(analysisData.opportunities)) {
    opportunities = analysisData.opportunities.filter(o => {
      const jiraTypes = ['issue_management', 'planning', 'reporting'];
      const implementationTypes = ['testing_automation', 'documentation', 'code_quality', 'refactoring'];
      return implementationTypes.includes(o.type) || jiraTypes.includes(o.type) || analysisData.source === 'Jira';
    });
  } else {
    opportunities = analysisData.opportunities || [];
  }

  const projectLabel = analysisData.project_title || analysisData.organization_name || analysisData.repositories_analyzed?.[0] || 'Analysis';
  const jiraStatusDistribution = analysisData.jira_metrics?.status_distribution || {};
  const fallbackPendingIssues = (jiraStatusDistribution['To Do'] || 0) + (jiraStatusDistribution['In Progress'] || 0);
  const pendingIssues = analysisData.summary?.pending_processes ?? fallbackPendingIssues;
  const availableIssues = analysisData.summary?.available_processes ?? Math.max((analysisData.jira_metrics?.total_issues_analyzed || opportunities.length || 0) - pendingIssues, 0);

  return (
    <div className="page-container">
      <h1>Implementation Guides</h1>
      <p className="page-desc">Step-by-step deployment instructions for each AI automation opportunity</p>

      {analysisData.source === 'Jira' && (
        <div className="analysis-source" style={{marginBottom: '20px', padding: '14px 16px', backgroundColor: '#0f172a', color: '#e2e8f0', borderRadius: '10px', border: '1px solid rgba(96,165,250,0.35)', fontSize: '14px'}}>
          <strong>📊 Jira Project:</strong> {projectLabel} &nbsp;|&nbsp; <strong>Pending:</strong> {pendingIssues} &nbsp;|&nbsp; <strong>Available:</strong> {availableIssues}
        </div>
      )}

      <div className="implementation-grid">
        {opportunities.map((opp, idx) => (
          <div
            key={idx}
            className={`implementation-card ${selectedOpp === idx ? 'selected' : ''}`}
            onClick={() => setSelectedOpp(selectedOpp === idx ? null : idx)}
          >
            <div className="impl-header">
              <h3>{opp.title || opp.ai_solution || 'AI Recommendation'}</h3>
              <ChevronRight size={20} />
            </div>
            
            {selectedOpp === idx && (
              <div className="impl-details">
                {analysisData.source === 'Jira' && opp.description && (
                  <div className="impl-section">
                    <h4>Jira Context</h4>
                    <p>{opp.description}</p>
                  </div>
                )}

                {opp.ai_solution && (
                  <div className="impl-section">
                    <h4>AI Solution</h4>
                    <p>{opp.ai_solution}</p>
                  </div>
                )}

                {opp.implementation_steps && Array.isArray(opp.implementation_steps) && (
                  <div className="impl-section">
                    <h4>Implementation Steps</h4>
                    <ol className="steps-list">
                      {opp.implementation_steps.map((step, i) => (
                        <li key={i}>
                          <strong>{step.title}</strong> - {step.details}
                          <br/><small style={{color: '#999'}}>⏱️ {step.time}</small>
                        </li>
                      ))}
                    </ol>
                  </div>
                )}

                {opp.tools_needed && Array.isArray(opp.tools_needed) && (
                  <div className="impl-section">
                    <h4>Required Tools</h4>
                    <div className="tools-list">
                      {opp.tools_needed.map((tool, i) => (
                        <span key={i} className="tool-tag">{tool}</span>
                      ))}
                    </div>
                  </div>
                )}

                {opp.where_ai_helps && Array.isArray(opp.where_ai_helps) && (
                  <div className="impl-section">
                    <h4>How AI Helps</h4>
                    <ul>
                      {opp.where_ai_helps.map((help, i) => (
                        <li key={i}>{help}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <div className="impl-metrics">
                  {opp.estimated_effort && (
                    <div className="metric-box">
                      <span>⏱️ Effort: {opp.estimated_effort}</span>
                    </div>
                  )}
                  {opp.priority && (
                    <div className="metric-box">
                      <span>🎯 Priority: {opp.priority}</span>
                    </div>
                  )}
                  {opp.roi && (
                    <div className="metric-box">
                      <span>💰 ROI: {opp.roi}</span>
                    </div>
                  )}
                </div>

                {opp.expected_impact && typeof opp.expected_impact === 'object' && (
                  <div className="impl-section">
                    <h4>Expected Impact</h4>
                    <div style={{fontSize: '13px'}}>
                      {Object.entries(opp.expected_impact).map(([key, val]) => (
                        <div key={key} style={{marginBottom: '8px'}}>
                          <strong>{key.replace(/_/g, ' ')}:</strong> {typeof val === 'object' ? JSON.stringify(val) : val}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default ImplementationGuide;
