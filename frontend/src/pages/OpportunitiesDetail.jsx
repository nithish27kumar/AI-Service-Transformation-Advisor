import React, { useState } from 'react';
import { AlertCircle, ChevronDown, ChevronRight, CheckCircle, AlertTriangle, Zap } from 'lucide-react';
import './Pages.css';
import './OpportunitiesDetail.css';

const OpportunitiesDetail = ({ analysisData, loading }) => {
  const [expandedSection, setExpandedSection] = useState('project_overview');
  
  if (!analysisData) {
    return (
      <div className="empty-state">
        <AlertCircle size={48} />
        <h2>No Analysis Data</h2>
        <p>Please run an analysis first</p>
      </div>
    );
  }

  // Extract opportunities array from response
  let advisoryData = [];
  
  if (Array.isArray(analysisData)) {
    // Data is already an array (new advisory format)
    advisoryData = analysisData;
    console.log('[OpportunitiesDetail] Data is direct array format, items:', advisoryData.length);
  } else if (analysisData.opportunities && Array.isArray(analysisData.opportunities)) {
    // Data is response object with opportunities key
    advisoryData = analysisData.opportunities;
    console.log('[OpportunitiesDetail] Data is response object, opportunities items:', advisoryData.length);
    if (advisoryData.length > 0) {
      console.log('[OpportunitiesDetail] First item type:', advisoryData[0].type);
    }
  } else {
    console.log('[OpportunitiesDetail] Unknown data format:', typeof analysisData, analysisData);
  }

  // Check if this is the new advisory format
  const isAdvisoryFormat = advisoryData.length > 0 && advisoryData.some(item => item.type === 'project_overview');
  console.log('[OpportunitiesDetail] isAdvisoryFormat:', isAdvisoryFormat);

  if (!isAdvisoryFormat || advisoryData.length === 0) {
    // Fallback to old format display
    return <LegacyOpportunitiesDisplay analysisData={analysisData} />;
  }

  // New Advisory Format Display
  const projectOverview = advisoryData.find(item => item.type === 'project_overview');
  const manualProcesses = advisoryData.find(item => item.type === 'manual_processes');
  const recommendations = advisoryData.filter(item => item.type === 'testing_automation' || item.type === 'documentation' || item.type === 'code_quality' || item.type === 'refactoring');
  const strategy = advisoryData.find(item => item.type === 'transformation_strategy');

  const toggleSection = (sectionId) => {
    setExpandedSection(expandedSection === sectionId ? null : sectionId);
  };

  return (
    <div className="advisory-container">
      <div className="advisory-header">
        <h1>🎯 AI Transformation Advisory Report</h1>
        <p>Comprehensive analysis and strategic recommendations for your project</p>
      </div>

      {/* PROJECT OVERVIEW SECTION */}
      <section className="advisory-section">
        <div className="section-header" onClick={() => toggleSection('overview')}>
          <div className="section-title">
            <Zap size={24} className="section-icon overview-icon" />
            <div>
              <h2>📊 Project Overview & Analysis</h2>
              <p>Understanding your project structure, technologies, and current state</p>
            </div>
          </div>
          <div className="expand-icon">
            {expandedSection === 'overview' ? <ChevronDown /> : <ChevronRight />}
          </div>
        </div>

        {expandedSection === 'overview' && projectOverview && (
          <div className="section-content">
            <div className="overview-grid">
              <div className="overview-item">
                <h4>📁 Project Structure</h4>
                <ul>
                  <li><strong>Total Files:</strong> {projectOverview.content.project_structure.total_files}</li>
                  <li><strong>Has Tests:</strong> {projectOverview.content.project_structure.has_tests ? '✅ Yes' : '❌ No'}</li>
                  <li><strong>Has Documentation:</strong> {projectOverview.content.project_structure.has_documentation ? '✅ Yes' : '❌ No'}</li>
                  <li><strong>Has Configuration:</strong> {projectOverview.content.project_structure.has_configuration ? '✅ Yes' : '❌ No'}</li>
                </ul>
              </div>

              <div className="overview-item">
                <h4>🛠️ Technology Stack</h4>
                {projectOverview.content.technology_stack.languages.length > 0 && (
                  <div>
                    <strong>Languages:</strong> {projectOverview.content.technology_stack.languages.join(', ')}
                  </div>
                )}
                {projectOverview.content.technology_stack.frameworks.length > 0 && (
                  <div>
                    <strong>Frameworks:</strong> {projectOverview.content.technology_stack.frameworks.join(', ')}
                  </div>
                )}
                {projectOverview.content.technology_stack.tools.length > 0 && (
                  <div>
                    <strong>Tools:</strong> {projectOverview.content.technology_stack.tools.join(', ')}
                  </div>
                )}
                {projectOverview.content.technology_stack.databases.length > 0 && (
                  <div>
                    <strong>Databases:</strong> {projectOverview.content.technology_stack.databases.join(', ')}
                  </div>
                )}
              </div>

              <div className="overview-item">
                <h4>📚 Documentation Status</h4>
                <p><strong>README:</strong> {projectOverview.content.documentation_status.readme ? '✅ Present' : '❌ Missing'}</p>
                <p><strong>Doc Files:</strong> {projectOverview.content.documentation_status.doc_files_count}</p>
                <p><strong>Quality:</strong> {projectOverview.content.documentation_status.quality}</p>
              </div>
            </div>

            <div className="insights-box">
              <h4>🔍 Key Insights</h4>
              <ul>
                {projectOverview.content.key_insights.map((insight, idx) => (
                  <li key={idx}>{insight}</li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </section>

      {/* MANUAL PROCESSES SECTION */}
      <section className="advisory-section">
        <div className="section-header" onClick={() => toggleSection('processes')}>
          <div className="section-title">
            <AlertTriangle size={24} className="section-icon processes-icon" />
            <div>
              <h2>🔍 Identified Manual Processes & Inefficiencies</h2>
              <p>Time-consuming tasks that can be automated with AI</p>
            </div>
          </div>
          <div className="expand-icon">
            {expandedSection === 'processes' ? <ChevronDown /> : <ChevronRight />}
          </div>
        </div>

        {expandedSection === 'processes' && manualProcesses && (
          <div className="section-content">
            {Object.entries(manualProcesses.content).map(([category, processes]) => (
              <div key={category} className="process-category">
                <h4>{category.replace(/_/g, ' ').toUpperCase()}</h4>
                {Array.isArray(processes) && processes.map((process, idx) => (
                  <div key={idx} className="process-item">
                    <div className="process-name">
                      <strong>{typeof process.process === 'object' ? JSON.stringify(process.process) : process.process}</strong>
                      <span className={`impact-badge impact-${(typeof process.impact === 'object' ? JSON.stringify(process.impact) : process.impact).toLowerCase()}`}>
                        {typeof process.impact === 'object' ? JSON.stringify(process.impact) : process.impact} Impact
                      </span>
                    </div>
                    <p><strong>Current State:</strong> {typeof process.current_state === 'object' ? JSON.stringify(process.current_state) : process.current_state}</p>
                    <p><strong>Time Spent Weekly:</strong> {typeof process.time_spent_weekly === 'object' ? JSON.stringify(process.time_spent_weekly) : process.time_spent_weekly}</p>
                    <div className="pain-points">
                      <strong>Pain Points:</strong>
                      <ul>
                        {process.pain_points && Array.isArray(process.pain_points) && process.pain_points.map((point, i) => (
                          <li key={i}>{typeof point === 'object' ? JSON.stringify(point) : point}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                ))}
              </div>
            ))}
          </div>
        )}
      </section>

      {/* AI RECOMMENDATIONS SECTION */}
      {recommendations.length > 0 && (
        <section className="advisory-section">
          <div className="section-header recommendation-header">
            <div className="section-title">
              <Zap size={24} className="section-icon recommendation-icon" />
              <div>
                <h2>🤖 AI Transformation Recommendations</h2>
                <p>Specific AI solutions to solve identified manual processes</p>
              </div>
            </div>
          </div>

          <div className="recommendations-list">
            {recommendations.map((rec, idx) => (
              <RecommendationCard key={idx} recommendation={rec} index={idx} />
            ))}
          </div>
        </section>
      )}

      {/* TRANSFORMATION STRATEGY SECTION */}
      {strategy && (
        <section className="advisory-section strategy-section">
          <div className="section-header" onClick={() => toggleSection('strategy')}>
            <div className="section-title">
              <CheckCircle size={24} className="section-icon strategy-icon" />
              <div>
                <h2>🚀 Recommended AI Transformation Roadmap</h2>
                <p>Strategic 3-phase plan for digital transformation</p>
              </div>
            </div>
            <div className="expand-icon">
              {expandedSection === 'strategy' ? <ChevronDown /> : <ChevronRight />}
            </div>
          </div>

          {expandedSection === 'strategy' && (
            <div className="section-content">
              <p className="strategy-overview">{strategy.overview}</p>

              <div className="phases-grid">
                {['phase_1', 'phase_2', 'phase_3'].map((phaseKey) => {
                  const phase = strategy[phaseKey];
                  return (
                    <div key={phaseKey} className="phase-card">
                      <h4>{phase.name}</h4>
                      <p className="phase-focus"><strong>Focus:</strong> {phase.focus}</p>
                      <p><strong>Expected Savings:</strong> {phase.expected_time_savings}</p>
                      <p><strong>Effort:</strong> {phase.effort_required}</p>
                      <div className="recommendations-count">
                        {phase.recommendations.length} recommendations
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="roi-metrics">
                <h4>💰 ROI Metrics</h4>
                <div className="metrics-grid">
                  <div className="metric-box">
                    <div className="metric-value">{strategy.total_investment.setup_time}</div>
                    <div className="metric-label">Setup Time</div>
                  </div>
                  <div className="metric-box">
                    <div className="metric-value">{strategy.total_investment.first_year_savings}</div>
                    <div className="metric-label">Year 1 Savings</div>
                  </div>
                  <div className="metric-box">
                    <div className="metric-value">{strategy.total_investment.annual_savings}</div>
                    <div className="metric-label">Annual After</div>
                  </div>
                  <div className="metric-box highlight">
                    <div className="metric-value">{strategy.total_investment.roi_multiple}</div>
                    <div className="metric-label">ROI Multiple</div>
                  </div>
                </div>
              </div>

              <div className="next-steps">
                <h4>📋 Next Steps</h4>
                <ol>
                  {strategy.next_steps.map((step, idx) => (
                    <li key={idx}>{step}</li>
                  ))}
                </ol>
              </div>

              <div className="success-factors">
                <h4>✅ Key Success Factors</h4>
                <ul>
                  {strategy.key_success_factors.map((factor, idx) => (
                    <li key={idx}>{factor}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
};

// Recommendation Card Component
const RecommendationCard = ({ recommendation, index }) => {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="recommendation-card">
      <div className="card-header" onClick={() => setExpanded(!expanded)}>
        <div className="rec-title">
          <span className="rec-number">{index + 1}</span>
          <div>
            <h3>{recommendation.title}</h3>
            <p className="rec-process">Solves: {recommendation.manual_process}</p>
          </div>
        </div>
        <div className="card-header-right">
          <div className="priority-badge" style={{backgroundColor: recommendation.priority === 'CRITICAL' ? '#ef4444' : '#f59e0b'}}>
            {recommendation.priority}
          </div>
          <div className="expand-chevron">
            {expanded ? <ChevronDown size={20} /> : <ChevronRight size={20} />}
          </div>
        </div>
      </div>

      {!expanded && (
        <div className="card-preview">
          <span className="view-details-hint">Click to view details →</span>
        </div>
      )}

      {expanded && (
        <div className="card-details">
          <div className="detail-row">
            <strong>AI Solution:</strong>
            <span>{recommendation.ai_solution}</span>
          </div>

          <div className="detail-row">
            <strong>How AI Helps:</strong>
            <ul className="ai-helps-list">
              {recommendation.where_ai_helps.map((help, i) => (
                <li key={i}>{help}</li>
              ))}
            </ul>
          </div>

          <div className="implementation-steps">
            <strong>Implementation Steps:</strong>
            <div className="steps-list">
              {recommendation.implementation_steps.map((step) => (
                <div key={step.step} className="step-item">
                  <div className="step-number">Step {step.step}</div>
                  <div className="step-details">
                    <strong>{step.title}</strong>
                    <p>{step.details}</p>
                    <span className="step-time">⏱️ {step.time}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="expected-impact">
            <strong>Expected Impact:</strong>
            <div className="impact-items">
              {Object.entries(recommendation.expected_impact).map(([key, value]) => (
                <div key={key} className="impact-item">
                  <span className="impact-label">{key.replace(/_/g, ' ')}:</span>
                  <span className="impact-value">{typeof value === 'object' ? JSON.stringify(value) : value}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="tools-needed">
            <strong>Tools Needed:</strong>
            <div className="tools-list">
              {recommendation.tools_needed.map((tool, i) => (
                <span key={i} className="tool-tag">{tool}</span>
              ))}
            </div>
          </div>

          <div className="roi-info">
            <strong>ROI:</strong> {recommendation.roi}
          </div>

          <div className="effort-info">
            <strong>Estimated Effort:</strong> {recommendation.estimated_effort}
          </div>
        </div>
      )}
    </div>
  );
};

// Legacy display for old format
const LegacyOpportunitiesDisplay = ({ analysisData }) => {
  const [expandedIdx, setExpandedIdx] = useState(null);
  const opportunities = analysisData.opportunities || [];
  const isRealAnalysis = analysisData.source === 'Real Code Analysis';

  const toggleExpanded = (idx) => {
    setExpandedIdx(expandedIdx === idx ? null : idx);
  };

  return (
    <div className="page-container">
      <h1>AI Automation Opportunities</h1>
      <p className="page-desc">Identified {opportunities.length} automation opportunities for your organization</p>
      
      {isRealAnalysis && analysisData.repositories_analyzed && (
        <div className="analysis-source" style={{marginBottom: '20px', padding: '10px', backgroundColor: '#f0f4ff', borderRadius: '8px', fontSize: '14px'}}>
          <strong>📊 Real Code Analysis</strong> from: {analysisData.repositories_analyzed.join(', ')}
        </div>
      )}
      
      <div className="opportunities-grid">
        {opportunities.map((opp, idx) => {
          const title = opp.title || opp.ai_solution || 'Opportunity';
          const description = opp.description || '';
          const isExpanded = expandedIdx === idx;
          
          // Safety check: ensure title and description are strings
          const safeTitle = typeof title === 'object' ? JSON.stringify(title) : (title || '');
          const safeDescription = typeof description === 'object' ? JSON.stringify(description) : (description || '');
          
          return (
            <div key={idx} className={`opportunity-card ${isExpanded ? 'expanded' : ''}`} style={{cursor: 'pointer'}}>
              <div onClick={() => toggleExpanded(idx)}>
                <h3>{safeTitle}</h3>
                <p>{safeDescription}</p>
                <button className="btn btn-primary" onClick={(e) => { e.stopPropagation(); toggleExpanded(idx); }}>
                  {isExpanded ? 'Hide Details' : 'View Details'} →
                </button>
              </div>
              
              {isExpanded && (
                <div className="opportunity-details" style={{marginTop: '15px', paddingTop: '15px', borderTop: '1px solid #e0e0e0'}}>
                  {opp.ai_solution && (
                    <div style={{marginBottom: '10px'}}>
                      <strong>AI Solution:</strong> {typeof opp.ai_solution === 'object' ? JSON.stringify(opp.ai_solution) : opp.ai_solution}
                    </div>
                  )}
                  {opp.where_ai_helps && Array.isArray(opp.where_ai_helps) && (
                    <div style={{marginBottom: '10px'}}>
                      <strong>Where AI Helps:</strong>
                      <ul style={{marginTop: '5px', marginBottom: '0', paddingLeft: '20px'}}>
                        {opp.where_ai_helps.map((help, i) => (
                          <li key={i}>{typeof help === 'object' ? JSON.stringify(help) : help}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  {opp.implementation_steps && Array.isArray(opp.implementation_steps) && (
                    <div style={{marginBottom: '10px'}}>
                      <strong>Implementation Steps:</strong>
                      <ol style={{marginTop: '5px', marginBottom: '0', paddingLeft: '20px'}}>
                        {opp.implementation_steps.map((step, i) => (
                          <li key={i}>
                            <strong>{typeof step.title === 'object' ? JSON.stringify(step.title) : step.title}</strong>: {typeof step.details === 'object' ? JSON.stringify(step.details) : step.details} ({typeof step.time === 'object' ? JSON.stringify(step.time) : step.time})
                          </li>
                        ))}
                      </ol>
                    </div>
                  )}
                  {opp.expected_impact && (
                    <div style={{marginBottom: '10px'}}>
                      <strong>Expected Impact:</strong>
                      <div style={{marginTop: '5px', paddingLeft: '10px', borderLeft: '3px solid #3b82f6'}}>
                        {typeof opp.expected_impact === 'object' && Object.entries(opp.expected_impact).map(([key, val]) => (
                          <div key={key}>{key.replace(/_/g, ' ')}: <strong>{typeof val === 'object' ? JSON.stringify(val) : val}</strong></div>
                        ))}
                      </div>
                    </div>
                  )}
                  {opp.roi && (
                    <div style={{marginBottom: '10px'}}>
                      <strong>ROI:</strong> {typeof opp.roi === 'object' ? JSON.stringify(opp.roi) : opp.roi}
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default OpportunitiesDetail;
