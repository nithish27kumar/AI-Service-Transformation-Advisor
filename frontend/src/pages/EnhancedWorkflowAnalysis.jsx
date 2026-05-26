import React, { useState, useEffect } from 'react';
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell,
  ScatterChart, Scatter, RadarChart, Radar, PolarGrid, PolarAngleAxis,
  PolarRadiusAxis
} from 'recharts';
import { AlertCircle, TrendingUp, DollarSign, Clock, Users, CheckCircle, AlertTriangle, Zap } from 'lucide-react';
import './EnhancedWorkflowAnalysis.css';

const EnhancedWorkflowAnalysis = ({ analysisData, loading }) => {
  const [activeTab, setActiveTab] = useState('executive-summary');
  const [expandedProcess, setExpandedProcess] = useState(null);
  const [implementationState, setImplementationState] = useState(analysisData?.automatic_implementation || {});
  const [selectedAutomationFile, setSelectedAutomationFile] = useState('');
  const [selectedFileContent, setSelectedFileContent] = useState('');
  const [fileEditorStatus, setFileEditorStatus] = useState('');
  const [fileValidationMap, setFileValidationMap] = useState({});
  const [publishToken, setPublishToken] = useState('');
  const [publishRepository, setPublishRepository] = useState('');
  const [publishBranch, setPublishBranch] = useState('main');
  const [publishStatus, setPublishStatus] = useState('');

  useEffect(() => {
    setImplementationState(analysisData?.automatic_implementation || {});
  }, [analysisData]);

  // Helper function to normalize opportunity data
  const normalizeOpportunity = (opp) => {
    return {
      ...opp,
      ai_solution: opp.ai_solution || opp.title || opp.name || 'AI Automation Opportunity',
      description: opp.description || 'AI-powered automation opportunity',
      time_savings_percentage: 
        opp.time_savings_percentage || 
        opp.time_savings_percent || 
        Math.round((opp.effort_hours || 20) * 2.5) ||
        65,
      cost_reduction_percentage:
        opp.cost_reduction_percentage ||
        opp.cost_reduction_percent ||
        Math.round((opp.effort_hours || 20) * 2.5 * 0.8) ||
        55,
      estimated_implementation_days:
        opp.estimated_implementation_days ||
        opp.implementation_days ||
        Math.ceil((opp.effort_hours || 20) / 8) ||
        3,
      tools_required: opp.tools_required || opp.tools || [],
      success_metrics: opp.success_metrics || opp.expected_benefits ? [opp.expected_benefits] : [],
      priority: opp.priority || 'HIGH',
      impact_score: opp.impact_score || 0.85,
    };
  };

  const executiveSummary = analysisData?.executive_summary || {};
  
  const detailedProcesses = analysisData?.detailed_processes || {};
  const repositoryProfiles = analysisData?.repository_profiles || [];
  const missingRepositoryAssets = analysisData?.missing_repository_assets || [];
  const liveAutomationCandidates = analysisData?.live_automation_candidates || [];
  const criticalMissingAssets = missingRepositoryAssets.filter((item) => (item.severity || '').toLowerCase() === 'critical');
  const highMissingAssets = missingRepositoryAssets.filter((item) => (item.severity || '').toLowerCase() === 'high');
  const rawOpportunities = analysisData?.opportunities_enhanced || analysisData?.opportunities || [];
  const opportunities = rawOpportunities.map(normalizeOpportunity);
  const automationPotential = analysisData?.automation_potential_percentage || 100;
  const implementation = implementationState || analysisData?.automatic_implementation || {};
  const implementationDetails = implementation.implementation_details || [];
  const automationFiles = implementationDetails.flatMap((impl, implIndex) => {
    const files = impl.files_created || [];
    return files.map((filePath, fileIndex) => ({
      path: filePath,
      solution: impl.solution || impl.name || `Implementation ${implIndex + 1}`,
      status: impl.status || 'implemented',
      details: impl.details || '',
      config: impl.config || {},
      key: `${implIndex}-${fileIndex}`,
    }));
  });

  useEffect(() => {
    if (!publishRepository && analysisData?.repositories_analyzed?.length) {
      setPublishRepository(analysisData.repositories_analyzed[0]);
    }
  }, [analysisData?.repositories_analyzed, publishRepository]);

  useEffect(() => {
    if (!selectedAutomationFile && automationFiles.length > 0) {
      setSelectedAutomationFile(automationFiles[0].path);
    }
  }, [automationFiles, selectedAutomationFile]);

  useEffect(() => {
    const validateFiles = async () => {
      if (!automationFiles.length) {
        setFileValidationMap({});
        return;
      }

      try {
        const response = await fetch('http://localhost:5000/api/automation/validate', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ paths: automationFiles.map((file) => file.path) }),
        });
        const data = await response.json();
        if (response.ok && Array.isArray(data.validations)) {
          const nextMap = {};
          data.validations.forEach((validation) => {
            nextMap[validation.path] = validation;
          });
          setFileValidationMap(nextMap);
        }
      } catch {
        // Keep UI usable even if validation endpoint is unavailable.
      }
    };

    validateFiles();
  }, [automationFiles]);

  useEffect(() => {
    if (!selectedAutomationFile) {
      setSelectedFileContent('');
      return;
    }

    const loadFile = async () => {
      try {
        setFileEditorStatus('Loading file...');
        const response = await fetch(`http://localhost:5000/api/automation/file?path=${encodeURIComponent(selectedAutomationFile)}`);
        const data = await response.json();
        if (response.ok) {
          setSelectedFileContent(data.content || '');
          setFileEditorStatus(`Loaded ${selectedAutomationFile}`);
        } else {
          setSelectedFileContent('');
          setFileEditorStatus(data.message || 'Failed to load file');
        }
      } catch (error) {
        setSelectedFileContent('');
        setFileEditorStatus('Failed to load file');
      }
    };

    loadFile();
  }, [selectedAutomationFile]);

  if (loading && !analysisData) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>🚀 Running Enhanced AI Transformation Analysis...</p>
      </div>
    );
  }

  if (!analysisData) {
    return (
      <div className="empty-state">
        <AlertCircle size={48} />
        <h2>No Analysis Data</h2>
        <p>Please run an enhanced analysis first</p>
      </div>
    );
  }

  const handleSaveAutomationFile = async () => {
    if (!selectedAutomationFile) {
      return;
    }

    try {
      setFileEditorStatus('Saving file...');
      const response = await fetch(`http://localhost:5000/api/automation/file?path=${encodeURIComponent(selectedAutomationFile)}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ content: selectedFileContent }),
      });
      const data = await response.json();
      if (response.ok) {
        setFileEditorStatus(`Saved ${data.path}`);
      } else {
        setFileEditorStatus(data.message || 'Failed to save file');
      }
    } catch (error) {
      setFileEditorStatus('Failed to save file');
    }
  };

  const handleDownloadAutomationBundle = () => {
    window.open('http://localhost:5000/api/automation/download', '_blank', 'noopener,noreferrer');
  };

  const handlePublishToGithub = async () => {
    if (!publishToken || !publishRepository) {
      setPublishStatus('Enter a GitHub token and repository first');
      return;
    }

    try {
      setPublishStatus('Publishing files to GitHub...');
      const response = await fetch('http://localhost:5000/api/automation/publish-github', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          token: publishToken,
          repository: publishRepository,
          branch: publishBranch,
        }),
      });
      const data = await response.json();
      if (response.ok) {
        setPublishStatus(`Published ${data.published_files.length} files to GitHub`);
      } else {
        setPublishStatus(data.message || 'Failed to publish files');
      }
    } catch (error) {
      setPublishStatus('Failed to publish files');
    }
  };

  const handleImplementRecommendations = async () => {
    try {
      setFileEditorStatus('Implementing recommendations...');
      const response = await fetch('http://localhost:5000/api/implement-recommendations', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          organization_name: analysisData?.organization_name || 'Organization',
          opportunities_enhanced: analysisData?.opportunities_enhanced || [],
          workflow_analysis: analysisData?.workflow_analysis || {},
        }),
      });
      
      const data = await response.json();
      if (response.ok) {
        const nextImplementation = data.automatic_implementation || data.implementation || {};
        setImplementationState(nextImplementation);
        setActiveTab('implementation');
        setFileEditorStatus(`✅ Implementation complete! ${data.opportunities_implemented} recommendations implemented.`);
      } else {
        setFileEditorStatus(data.message || 'Failed to implement recommendations');
      }
    } catch (error) {
      setFileEditorStatus('Failed to implement recommendations: ' + error.message);
    }
  };

  // Prepare data for visualizations
  const processCategories = Object.entries(detailedProcesses.process_categories || {}).map(([cat, processes]) => ({
    name: cat.charAt(0).toUpperCase() + cat.slice(1),
    value: processes.length,
    hours: (detailedProcesses.process_impact_summary?.[cat]?.total_weekly_hours || 0)
  }));

  const financialData = [
    {
      name: 'Annual Cost\n(Current)',
      value: (executiveSummary.current_state?.annual_operational_cost || 0) / 1000,
      fill: '#ef4444'
    },
    {
      name: 'Implementation\nCost',
      value: (executiveSummary.financial_impact?.implementation_investment || 0) / 1000,
      fill: '#f59e0b'
    },
    {
      name: 'Annual\nSavings',
      value: (executiveSummary.financial_impact?.annual_cost_savings || 0) / 1000,
      fill: '#10b981'
    },
    {
      name: 'Net Year 1\nSavings',
      value: (executiveSummary.financial_impact?.net_first_year_savings || 0) / 1000,
      fill: '#0066ff'
    }
  ];

  const COLORS = ['#0066ff', '#ff6b35', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

  return (
    <div className="enhanced-workflow-analysis">
      {/* Header */}
      <div className="page-header-enhanced">
        <div className="header-content">
          <h1>🎯 AI TRANSFORMATION ADVISOR v2.0</h1>
          <p className="subtitle">Enterprise-Grade Analysis with Automatic Implementation</p>
          <div className="header-badges">
            <span className="badge badge-success">✅ Enhanced Analysis</span>
            <span className="badge badge-primary">🤖 AI-Powered</span>
            <span className="badge badge-highlight">⚡ Auto-Implemented</span>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="tabs-navigation">
        <button
          className={`tab ${activeTab === 'executive-summary' ? 'active' : ''}`}
          onClick={() => setActiveTab('executive-summary')}
        >
          📊 Executive Summary
        </button>
        <button
          className={`tab ${activeTab === 'processes' ? 'active' : ''}`}
          onClick={() => setActiveTab('processes')}
        >
          📋 Detailed Processes
        </button>
        <button
          className={`tab ${activeTab === 'opportunities' ? 'active' : ''}`}
          onClick={() => setActiveTab('opportunities')}
        >
          🎯 AI Opportunities
        </button>
        <button
          className={`tab ${activeTab === 'financial' ? 'active' : ''}`}
          onClick={() => setActiveTab('financial')}
        >
          💰 Financial Impact
        </button>
        {analysisData.source !== 'Jira' && (
          <button
            className={`tab ${activeTab === 'repository-intelligence' ? 'active' : ''}`}
            onClick={() => setActiveTab('repository-intelligence')}
          >
            🧠 Repository Intelligence
          </button>
        )}
        <button
          className={`tab ${activeTab === 'implementation' ? 'active' : ''}`}
          onClick={() => setActiveTab('implementation')}
        >
          🔧 Implementation Status
        </button>
      </div>

      {/* TAB: EXECUTIVE SUMMARY */}
      {activeTab === 'executive-summary' && (
        <div className="tab-content">
          {/* Key Metrics */}
          <div className="metrics-grid">
            <div className="metric-card metric-critical">
              <div className="metric-icon">
                <TrendingUp size={24} />
              </div>
              <div className="metric-content">
                <div className="metric-value">100%</div>
                <div className="metric-label">Automation Potential</div>
                <div className="metric-sublabel">All processes automatable</div>
              </div>
            </div>

            <div className="metric-card metric-success">
              <div className="metric-icon">
                <DollarSign size={24} />
              </div>
              <div className="metric-content">
                <div className="metric-value">
                  ${((executiveSummary.financial_impact?.annual_cost_savings || 0) / 1000).toFixed(0)}k
                </div>
                <div className="metric-label">Annual Cost Savings</div>
                <div className="metric-sublabel">Year 1 impact</div>
              </div>
            </div>

            <div className="metric-card metric-info">
              <div className="metric-icon">
                <Clock size={24} />
              </div>
              <div className="metric-content">
                <div className="metric-value">
                  {(executiveSummary.financial_impact?.annual_hours_saved || 0).toLocaleString()}
                </div>
                <div className="metric-label">Annual Hours Saved</div>
                <div className="metric-sublabel">Freed-up capacity</div>
              </div>
            </div>

            <div className="metric-card metric-warning">
              <div className="metric-icon">
                <Clock size={24} />
              </div>
              <div className="metric-content">
                <div className="metric-value">
                  {executiveSummary.financial_impact?.break_even_months?.toFixed(1)} mo
                </div>
                <div className="metric-label">Break-Even Timeline</div>
                <div className="metric-sublabel">ROI positive point</div>
              </div>
            </div>

            <div className="metric-card metric-success">
              <div className="metric-icon">
                <CheckCircle size={24} />
              </div>
              <div className="metric-content">
                <div className="metric-value">
                  {executiveSummary.financial_impact?.roi_first_year?.toFixed(0)}%
                </div>
                <div className="metric-label">First Year ROI</div>
                <div className="metric-sublabel">Return on investment</div>
              </div>
            </div>

            <div className="metric-card metric-highlight">
              <div className="metric-icon">
                <Users size={24} />
              </div>
              <div className="metric-content">
                <div className="metric-value">
                  {(executiveSummary.productivity_improvement?.team_capacity_freed || '0 FTE').split(' ')[0]}
                </div>
                <div className="metric-label">FTE Equivalents Freed</div>
                <div className="metric-sublabel">Resource capacity</div>
              </div>
            </div>
          </div>

          

          {/* Current State */}
          <section className="section">
            <h2>📍 Current State Analysis</h2>
            <div className="state-grid">
              <div className="state-item">
                <div className="state-label">Total Processes</div>
                <div className="state-value">{executiveSummary.current_state?.total_processes || 0}</div>
              </div>
              <div className="state-item">
                <div className="state-label">Manual Processes</div>
                <div className="state-value highlight">{executiveSummary.current_state?.manual_processes || 0}</div>
              </div>
              <div className="state-item">
                <div className="state-label">Manual Effort %</div>
                <div className="state-value">
                  {(executiveSummary.current_state?.manual_percentage || 0).toFixed(0)}%
                </div>
              </div>
              <div className="state-item">
                <div className="state-label">Weekly Hours</div>
                <div className="state-value">
                  {(executiveSummary.current_state?.weekly_manual_effort_hours || 0).toFixed(0)}h
                </div>
              </div>
              <div className="state-item">
                <div className="state-label">Annual Hours</div>
                <div className="state-value">
                  {(executiveSummary.current_state?.annual_manual_effort_hours || 0).toLocaleString()}h
                </div>
              </div>
              <div className="state-item">
                <div className="state-label">Annual Cost</div>
                <div className="state-value">
                  ${((executiveSummary.current_state?.annual_operational_cost || 0) / 1000).toFixed(0)}k
                </div>
              </div>
            </div>
          </section>

          {/* Key Recommendations */}
          <section className="section">
            <h2>🎯 Key Recommendations</h2>
            <div className="recommendations">
              {(executiveSummary.key_recommendations || []).map((rec, idx) => (
                <div key={idx} className="recommendation-card">
                  <div className="rec-number">{idx + 1}</div>
                  <div className="rec-content">
                    <h3>{rec.recommendation}</h3>
                    <p>{rec.rationale}</p>
                    <div className="rec-meta">
                      <span className="rec-timeline">⏱️ {rec.timeline}</span>
                      <span className="rec-impact">📈 {rec.expected_impact}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>

          {/* Transformation Timeline */}
          <section className="section">
            <h2>📅 Transformation Timeline</h2>
            <div className="timeline">
              <div className="timeline-item">
                <div className="timeline-marker">Phase 1</div>
                <div className="timeline-content">
                  <h4>Quick Wins & Testing Automation</h4>
                  <p>Duration: {executiveSummary.transformation_timeline?.phase_1_duration}</p>
                </div>
              </div>
              <div className="timeline-item">
                <div className="timeline-marker">Phase 2</div>
                <div className="timeline-content">
                  <h4>Documentation & Code Review Automation</h4>
                  <p>Duration: {executiveSummary.transformation_timeline?.phase_2_duration}</p>
                </div>
              </div>
              <div className="timeline-item">
                <div className="timeline-marker">Phase 3</div>
                <div className="timeline-content">
                  <h4>Deployment & Monitoring Automation</h4>
                  <p>Duration: {executiveSummary.transformation_timeline?.phase_3_duration}</p>
                </div>
              </div>
            </div>
            <div className="total-duration">
              <strong>Total Duration: {executiveSummary.transformation_timeline?.total_transformation_duration}</strong>
            </div>
          </section>
        </div>
      )}

      {/* TAB: DETAILED PROCESSES */}
      {activeTab === 'processes' && (
        <div className="tab-content">
          <section className="section">
            <h2>📋 Manual Process Breakdown</h2>
            <p className="section-subtitle">
              Detailed analysis of {detailedProcesses.total_processes} processes
            </p>

            <div className="processes-list">
              {(detailedProcesses.processes || []).map((process, idx) => (
                <div
                  key={idx}
                  className={`process-card ${expandedProcess === idx ? 'expanded' : ''}`}
                  onClick={() => setExpandedProcess(expandedProcess === idx ? null : idx)}
                >
                  <div className="process-header">
                    <div className="process-main">
                      <h3>{process.name}</h3>
                      <div className="process-meta">
                        <span className="category-badge">{process.category}</span>
                        <span className="frequency-badge">
                          {process.frequency_weekly}x/week
                        </span>
                        <span className="hours-badge">
                          {process.avg_duration_hours}h/exec
                        </span>
                      </div>
                    </div>
                    <div className="bottleneck-indicator" style={{
                      background: process.bottleneck_risk?.level === 'CRITICAL' ? '#ef4444' :
                                 process.bottleneck_risk?.level === 'HIGH' ? '#f59e0b' :
                                 process.bottleneck_risk?.level === 'MEDIUM' ? '#eab308' : '#10b981'
                    }}>
                      {process.bottleneck_risk?.level}
                    </div>
                  </div>

                  {expandedProcess === idx && (
                    <div className="process-details">
                      <div className="detail-section">
                        <h4>Current State</h4>
                        <p>{process.current_state}</p>
                      </div>

                      <div className="detail-section">
                        <h4>🚨 Key Challenges</h4>
                        <ul className="challenges-list">
                          {(process.challenges || []).map((challenge, i) => (
                            <li key={i}>{challenge}</li>
                          ))}
                        </ul>
                      </div>

                      <div className="detail-section">
                        <h4>🤖 Automation Approach</h4>
                        <div className="automation-approach">
                          <p><strong>Approach:</strong> {process.automation_approach?.approach}</p>
                          <p><strong>Tools:</strong> {(process.automation_approach?.tools || []).join(', ')}</p>
                          <p><strong>Timeline:</strong> {process.automation_approach?.timeline}</p>
                          <div className="benefits-list">
                            <strong>Benefits:</strong>
                            <ul>
                              {(process.automation_approach?.benefits || []).map((benefit, i) => (
                                <li key={i}>✓ {benefit}</li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      </div>

                      <div className="detail-section">
                        <h4>💰 Business Impact</h4>
                        <div className="impact-grid">
                          <div className="impact-item">
                            <span>Annual Hours:</span>
                            <strong>{process.business_impact?.annual_hours_spent?.toLocaleString()}h</strong>
                          </div>
                          <div className="impact-item">
                            <span>Annual Cost:</span>
                            <strong>${(process.business_impact?.annual_cost || 0).toLocaleString()}</strong>
                          </div>
                          <div className="impact-item">
                            <span>Annual Savings:</span>
                            <strong>${(process.business_impact?.annual_cost_savings || 0).toLocaleString()}</strong>
                          </div>
                          <div className="impact-item">
                            <span>ROI:</span>
                            <strong>{process.business_impact?.roi_multiple}</strong>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* Process Categories Summary */}
            <div className="chart-section">
              <h3>Process Categories Breakdown</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={processCategories}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, value }) => `${name}: ${value}`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {processCategories.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </section>
        </div>
      )}

      {/* TAB: AI OPPORTUNITIES */}
      {activeTab === 'opportunities' && (
        <div className="tab-content">
          <section className="section">
            <h2>🎯 AI Automation Opportunities</h2>
            <p className="section-subtitle">
              100% Automation Potential - All processes can be automated
            </p>

            <div className="opportunities-grid">
              {opportunities.map((opp, idx) => (
                <div key={idx} className="opportunity-card">
                  <div className="opp-header">
                    <h3>{opp.ai_solution || opp.name}</h3>
                    <div className="automation-badge">100% Automatable</div>
                  </div>

                  <div className="opp-content">
                    <p className="opp-description">{opp.description || 'AI-powered automation opportunity'}</p>

                    <div className="opp-metrics">
                      <div className="metric">
                        <span className="label">Time Savings</span>
                        <span className="value">
                          {opp.time_savings_percentage || opp.impact_score * 100}%
                        </span>
                      </div>
                      <div className="metric">
                        <span className="label">Cost Reduction</span>
                        <span className="value">
                          {opp.cost_reduction_percentage || opp.impact_score * 80}%
                        </span>
                      </div>
                      <div className="metric">
                        <span className="label">Implementation</span>
                        <span className="value">
                          {opp.estimated_implementation_days || opp.detailed_implementation?.estimated_days} days
                        </span>
                      </div>
                    </div>

                    {opp.tools_required && (
                      <div className="opp-section">
                        <h4>Tools Required</h4>
                        <div className="tags">
                          {(opp.tools_required || []).map((tool, i) => (
                            <span key={i} className="tag">{tool}</span>
                          ))}
                        </div>
                      </div>
                    )}

                    {opp.success_metrics && (
                      <div className="opp-section">
                        <h4>Success Metrics</h4>
                        <ul className="metrics-list">
                          {(opp.success_metrics || []).map((metric, i) => (
                            <li key={i}>✓ {metric}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    <div className="opp-footer">
                      <span className="priority-badge priority-critical">CRITICAL</span>
                      <span className="risk-badge risk-low">Low Risk</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}

      {/* TAB: FINANCIAL IMPACT */}
      {activeTab === 'financial' && (
        <div className="tab-content">
          <section className="section">
            <h2>💰 Financial Impact Analysis</h2>

            {/* Financial Metrics Cards */}
            <div className="financial-metrics-grid">
              <div className="fin-card fin-card-positive">
                <div className="fin-icon">💰</div>
                <div className="fin-data">
                  <div className="fin-value">
                    ${((executiveSummary.financial_impact?.annual_cost_savings || 0) / 1000).toFixed(0)}k
                  </div>
                  <div className="fin-label">Annual Cost Savings</div>
                </div>
              </div>

              <div className="fin-card fin-card-cost">
                <div className="fin-icon">💸</div>
                <div className="fin-data">
                  <div className="fin-value">
                    ${((executiveSummary.financial_impact?.implementation_investment || 0) / 1000).toFixed(0)}k
                  </div>
                  <div className="fin-label">Implementation Cost</div>
                </div>
              </div>

              <div className="fin-card fin-card-positive">
                <div className="fin-icon">📈</div>
                <div className="fin-data">
                  <div className="fin-value">
                    ${((executiveSummary.financial_impact?.net_first_year_savings || 0) / 1000).toFixed(0)}k
                  </div>
                  <div className="fin-label">Net Year 1 Savings</div>
                </div>
              </div>

              <div className="fin-card fin-card-roi">
                <div className="fin-icon">🚀</div>
                <div className="fin-data">
                  <div className="fin-value">{(executiveSummary.financial_impact?.roi_first_year || 0).toFixed(0)}%</div>
                  <div className="fin-label">First Year ROI</div>
                </div>
              </div>

              <div className="fin-card fin-card-3year">
                <div className="fin-icon">⭐</div>
                <div className="fin-data">
                  <div className="fin-value">
                    ${((executiveSummary.financial_impact?.three_year_savings || 0) / 1000).toFixed(0)}k
                  </div>
                  <div className="fin-label">3-Year Total Savings</div>
                </div>
              </div>

              <div className="fin-card fin-card-breakeven">
                <div className="fin-icon">⏱️</div>
                <div className="fin-data">
                  <div className="fin-value">
                    {(executiveSummary.financial_impact?.break_even_months || 0).toFixed(1)} mo
                  </div>
                  <div className="fin-label">Break-Even Period</div>
                </div>
              </div>
            </div>

            {/* Financial Comparison Chart */}
            <div className="chart-section">
              <h3>Financial Comparison</h3>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={financialData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis label={{ value: 'Amount ($k)', angle: -90, position: 'insideLeft' }} />
                  <Tooltip formatter={(value) => `$${value}k`} />
                  <Bar dataKey="value" fill="#8884d8" radius={[8, 8, 0, 0]}>
                    {financialData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.fill} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* 3-Year ROI Projection */}
            <div className="chart-section">
              <h3>3-Year ROI Projection</h3>
              <div className="projection-data">
                <div className="projection-item">
                  <span>Year 1 ROI:</span>
                  <strong>{(executiveSummary.financial_impact?.roi_first_year || 0).toFixed(0)}%</strong>
                </div>
                <div className="projection-item">
                  <span>Year 2 ROI:</span>
                  <strong>{((executiveSummary.financial_impact?.roi_first_year || 0) * 1.5).toFixed(0)}%</strong>
                </div>
                <div className="projection-item">
                  <span>Year 3 ROI:</span>
                  <strong>{((executiveSummary.financial_impact?.roi_first_year || 0) * 2).toFixed(0)}%</strong>
                </div>
                <div className="projection-item">
                  <span>3-Year Cumulative Savings:</span>
                  <strong>${((executiveSummary.financial_impact?.three_year_savings || 0) / 1000).toFixed(0)}k</strong>
                </div>
              </div>
            </div>
          </section>
        </div>
      )}

      {/* TAB: REPOSITORY INTELLIGENCE */}
      {analysisData.source !== 'Jira' && activeTab === 'repository-intelligence' && (
        <div className="tab-content">
          <section className="section">
            <h2>🧠 Repository Intelligence</h2>
            <p className="section-subtitle">
              Deep codebase summary generated from the repository files, including project purpose, type, missing assets, and scan coverage.
            </p>

            <div className="state-grid">
              <div className="state-item">
                <div className="state-label">Repositories Profiled</div>
                <div className="state-value">{repositoryProfiles.length}</div>
              </div>
              <div className="state-item">
                <div className="state-label">Missing Assets</div>
                <div className="state-value highlight">{missingRepositoryAssets.length}</div>
              </div>
              <div className="state-item">
                <div className="state-label">Critical Missing</div>
                <div className="state-value highlight">{criticalMissingAssets.length}</div>
              </div>
              <div className="state-item">
                <div className="state-label">Live Automation Blueprints</div>
                <div className="state-value">{liveAutomationCandidates.length}</div>
              </div>
            </div>

            {repositoryProfiles.length > 0 && (
              <div className="repo-profile-grid">
                {repositoryProfiles.map((profile, idx) => (
                  <div className="repo-profile-card" key={`${profile.repository}-${idx}`}>
                    <h3>{profile.project_title || profile.repository}</h3>
                    <p className="repo-profile-repo">{profile.repository}</p>
                    <div className="repo-profile-meta">Type: {profile.project_type || 'Unknown'}</div>
                    <div className="repo-profile-meta">Scanned Files: {profile.scanned_files || 0}</div>
                    <p className="repo-profile-purpose">{profile.project_purpose || 'No project summary available.'}</p>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      )}

      {/* TAB: IMPLEMENTATION STATUS */}
      {activeTab === 'implementation' && (
        <div className="tab-content">
          <section className="section">
            <h2>🔧 Automatic Implementation Status</h2>

            {implementation.status === 'completed' ? (
              <>
                <div className="implementation-summary success">
                  <CheckCircle size={32} />
                  <div>
                    <h3>✅ Automatic Implementation Complete</h3>
                  {analysisData.source !== 'Jira' && (
                    <section className="section">
                      <h2>🧠 Repository Intelligence</h2>
                      <p className="section-subtitle">
                        Deep scan of selected GitHub repositories with project type detection, missing files analysis, and live scaffold generation.
                      </p>

                      <div className="state-grid">
                        <div className="state-item">
                          <div className="state-label">Repositories Profiled</div>
                          <div className="state-value">{repositoryProfiles.length}</div>
                        </div>
                        <div className="state-item">
                          <div className="state-label">Missing Assets</div>
                          <div className="state-value highlight">{missingRepositoryAssets.length}</div>
                        </div>
                        <div className="state-item">
                          <div className="state-label">Critical Missing</div>
                          <div className="state-value highlight">{criticalMissingAssets.length}</div>
                        </div>
                        <div className="state-item">
                          <div className="state-label">High Severity Missing</div>
                          <div className="state-value">{highMissingAssets.length}</div>
                        </div>
                        <div className="state-item">
                          <div className="state-label">Live Automation Blueprints</div>
                          <div className="state-value">{liveAutomationCandidates.length}</div>
                        </div>
                      </div>

                      {repositoryProfiles.length > 0 && (
                        <div className="repo-profile-grid">
                          {repositoryProfiles.map((profile, idx) => (
                            <div className="repo-profile-card" key={`${profile.repository}-${idx}`}>
                              <h3>{profile.project_title || profile.repository}</h3>
                              <p className="repo-profile-repo">{profile.repository}</p>
                              <div className="repo-profile-meta">Type: {profile.project_type || 'Unknown'}</div>
                              <div className="repo-profile-meta">Scanned Files: {profile.scanned_files || 0}</div>
                              <p className="repo-profile-purpose">{profile.project_purpose || 'No project summary available.'}</p>
                            </div>
                          ))}
                        </div>
                      )}

                      {missingRepositoryAssets.length > 0 && (
                        <div className="repo-intel-list">
                          <h3>Missing Repository Files & Assets</h3>
                          <div className="recommendations">
                            {missingRepositoryAssets.slice(0, 20).map((item, idx) => (
                              <div key={`${item.repository}-${item.path}-${idx}`} className="recommendation-card">
                                <div className="rec-number">{idx + 1}</div>
                                <div className="rec-content">
                                  <h3>{item.path}</h3>
                                  <p>{item.reason}</p>
                                  <div className="rec-meta">
                                    <span className="rec-impact">📁 {item.repository}</span>
                                    <span className="rec-timeline">⚠️ {item.severity?.toUpperCase() || 'UNKNOWN'}</span>
                                  </div>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {liveAutomationCandidates.length > 0 && (
                        <div className="repo-intel-list">
                          <h3>Live Automation Blueprints</h3>
                          <div className="recommendations">
                            {liveAutomationCandidates.slice(0, 20).map((candidate, idx) => (
                              <div key={`${candidate.repository}-${candidate.target_path}-${idx}`} className="recommendation-card">
                                <div className="rec-number">{idx + 1}</div>
                                <div className="rec-content">
                                  <h3>{candidate.title}</h3>
                                  <p>{candidate.description}</p>
                                  <div className="rec-meta">
                                    <span className="rec-impact">🧩 {candidate.target_path}</span>
                                    <span className="rec-timeline">⏱️ {candidate.effort_hours || 0}h</span>
                                    <span className="rec-impact">📁 {candidate.repository}</span>
                                  </div>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </section>
                  )}

                    <p>All recommendations have been automatically implemented</p>
                  </div>
                </div>

                <div className="implementation-stats">
                  <div className="stat-item">
                    <span className="stat-value">{implementation.implementations_count}</span>
                    <span className="stat-label">Total Implementations</span>
                  </div>
                  <div className="stat-item success">
                    <span className="stat-value">{implementation.successful_implementations}</span>
                    <span className="stat-label">Successful</span>
                  </div>
                  <div className="stat-item error">
                    <span className="stat-value">{implementation.failed_implementations}</span>
                    <span className="stat-label">Failed</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-value">
                      {((implementation.successful_implementations / implementation.implementations_count) * 100).toFixed(0)}%
                    </span>
                    <span className="stat-label">Success Rate</span>
                  </div>
                </div>

                <div className="implementation-actions" style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginBottom: '24px' }}>
                  <button className="tab" onClick={handleDownloadAutomationBundle}>
                    ⬇️ Download Automation Bundle
                  </button>
                  <button className="tab" onClick={handleSaveAutomationFile} disabled={!selectedAutomationFile}>
                    💾 Save Current File
                  </button>
                </div>

                <div className="implementation-details" style={{ marginBottom: '24px' }}>
                  <h3>Generated Automation Files</h3>
                  {automationFiles.length > 0 ? (
                    <div style={{ display: 'grid', gap: '12px' }}>
                      {automationFiles.map((file) => (
                        <div
                          key={file.key}
                          className="implementation-item"
                          style={{ cursor: 'pointer', border: selectedAutomationFile === file.path ? '2px solid #0066ff' : undefined }}
                          onClick={() => setSelectedAutomationFile(file.path)}
                        >
                          <CheckCircle size={20} className="impl-icon" />
                          <div style={{ flex: 1 }}>
                            <h4>{file.solution}</h4>
                            <p className="impl-status">{file.path}</p>
                            <p className="impl-status">{file.status}</p>
                            {fileValidationMap[file.path] && (
                              <p
                                className="impl-status"
                                style={{
                                  color: fileValidationMap[file.path].valid ? '#10b981' : '#ef4444',
                                  fontWeight: 600,
                                }}
                              >
                                {fileValidationMap[file.path].valid ? '✅ Valid code' : '❌ Invalid code'}
                                {fileValidationMap[file.path].message ? ` - ${fileValidationMap[file.path].message}` : ''}
                              </p>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p>No generated files were returned from the automation engine.</p>
                  )}
                </div>

                <div className="implementation-details" style={{ marginBottom: '24px' }}>
                  <h3>File Editor</h3>
                  <p>{selectedAutomationFile || 'Select a generated file to edit it here.'}</p>
                  <textarea
                    value={selectedFileContent}
                    onChange={(event) => setSelectedFileContent(event.target.value)}
                    rows={18}
                    style={{ width: '100%', fontFamily: 'monospace', borderRadius: '8px', padding: '12px' }}
                  />
                  <p className="text-muted" style={{ marginTop: '8px' }}>{fileEditorStatus}</p>
                </div>

                <div className="implementation-details" style={{ marginBottom: '24px' }}>
                  <h3>Publish to GitHub</h3>
                  <p>Push the generated automation files into a repository branch.</p>
                  <div style={{ display: 'grid', gap: '12px' }}>
                    <input
                      type="password"
                      placeholder="GitHub Personal Access Token"
                      value={publishToken}
                      onChange={(event) => setPublishToken(event.target.value)}
                      style={{ width: '100%', padding: '12px', borderRadius: '8px' }}
                    />
                    <input
                      type="text"
                      placeholder="owner/repository"
                      value={publishRepository}
                      onChange={(event) => setPublishRepository(event.target.value)}
                      style={{ width: '100%', padding: '12px', borderRadius: '8px' }}
                    />
                    <input
                      type="text"
                      placeholder="branch"
                      value={publishBranch}
                      onChange={(event) => setPublishBranch(event.target.value)}
                      style={{ width: '100%', padding: '12px', borderRadius: '8px' }}
                    />
                    <button className="tab" onClick={handlePublishToGithub}>
                      🚀 Publish Generated Files
                    </button>
                  </div>
                  <p className="text-muted" style={{ marginTop: '8px' }}>{publishStatus}</p>
                </div>

                <div className="implementation-details">
                  <h3>Implemented Solutions</h3>
                  {(implementation.implementation_details || []).map((impl, idx) => (
                    <div key={idx} className="implementation-item">
                      <CheckCircle size={20} className="impl-icon" />
                      <div>
                        <h4>{impl.solution || impl.name || `Solution ${idx + 1}`}</h4>
                        <p className="impl-status">{impl.status}</p>
                        {impl.details && <p>{impl.details}</p>}
                        {impl.files_created && impl.files_created.length > 0 && (
                          <p className="impl-status">Files: {impl.files_created.join(', ')}</p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>

                <div className="next-steps-box">
                  <h3>📋 Next Steps</h3>
                  <ol>
                    <li>Review automatically implemented solutions</li>
                    <li>Validate automation in test environment</li>
                    <li>Deploy to production with monitoring</li>
                    <li>Monitor performance and ROI metrics</li>
                    <li>Gather team feedback and optimize</li>
                  </ol>
                </div>
              </>
            ) : (
              <div className="implementation-summary warning">
                <AlertTriangle size={32} />
                <div>
                  <h3>⏳ Ready to Implement Recommendations</h3>
                  <p>Review the analysis above. Click below to generate automation files for all recommendations.</p>
                  <button 
                    type="button"
                    className="tab"
                    onClick={handleImplementRecommendations}
                    style={{ marginTop: '16px', padding: '12px 24px', fontSize: '16px', fontWeight: 'bold' }}
                  >
                    🔧 Implement All Recommendations
                  </button>
                  {fileEditorStatus && fileEditorStatus.includes('Implementing') && (
                    <p style={{ marginTop: '12px', color: '#0066ff' }}>{fileEditorStatus}</p>
                  )}
                </div>
              </div>
            )}
          </section>
        </div>
      )}

      {/* Footer */}
      <div className="analysis-footer">
        <p>🚀 <strong>Enhanced Analysis v2.0</strong> - Comprehensive AI Transformation Advisory System</p>
        <p className="footer-timestamp">Generated: {new Date(analysisData.timestamp).toLocaleString()}</p>
      </div>
    </div>
  );
};

export default EnhancedWorkflowAnalysis;
