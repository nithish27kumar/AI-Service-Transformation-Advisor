import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Play, Loader, Download, ArrowRight, Github } from 'lucide-react';
import { toast } from 'react-toastify';
import axios from 'axios';
import GitHubIntegration from '../components/GitHubIntegration';
import JiraIntegration from '../components/JiraIntegration';
import '../components/GitHubIntegration.css';
import '../components/JiraIntegration.css';
import './Dashboard.css';

const Dashboard = ({ setAnalysisData, loading, setLoading }) => {
  const navigate = useNavigate();
  const [organizationName, setOrganizationName] = useState('Acme IT Services');
  const [workflows, setWorkflows] = useState(null);
  const [useDemo, setUseDemo] = useState(true);
  const [analysisMode, setAnalysisMode] = useState('demo'); // demo, github, or jira

  const loadSampleWorkflows = async () => {
    try {
      const response = await axios.get('http://localhost:5000/api/sample-workflows');
      setWorkflows(response.data.sample_workflows);
      setUseDemo(true);
    } catch (error) {
      toast.error('Failed to load sample workflows');
    }
  };

  React.useEffect(() => {
    loadSampleWorkflows();
  }, []);

  const handleAnalyze = async () => {
    if (!workflows || workflows.length === 0) {
      toast.error('Please load workflow data first');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post('http://localhost:5000/api/quick-analyze', {
        organization_name: organizationName,
        workflows: workflows
      }, {
        timeout: 10000
      });

      setAnalysisData(response.data);
      toast.success('Analysis completed successfully!');
      
      // Navigate to workflow analysis page
      setTimeout(() => {
        navigate('/workflow-analysis');
      }, 1000);
    } catch (error) {
      console.error('Analysis error:', error);
      toast.error('Failed to complete analysis. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Handle enhanced analysis with detailed processes and executive summary
  const handleEnhancedAnalysis = async () => {
    if (!workflows || workflows.length === 0) {
      toast.error('Please load workflow data first');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post('http://localhost:5000/api/analyze-only', {
        organization_name: organizationName,
        workflows: workflows
      }, {
        timeout: 120000  // 2 minutes for enhanced analysis
      });

      setAnalysisData(response.data);
      toast.success('✅ Analysis Complete! Review recommendations before implementing...', { autoClose: 3000 });
      
      // Navigate to enhanced analysis page
      setTimeout(() => {
        navigate('/enhanced-workflow-analysis');
      }, 1000);
    } catch (error) {
      console.error('Enhanced analysis error:', error);
      toast.error('Failed to complete analysis. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // NEW: Handle automatic implementation
  const handleImplement = async () => {
    if (!workflows || workflows.length === 0) {
      toast.error('Please analyze workflows first');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post('http://localhost:5000/api/analyze-and-implement', {
        organization_name: organizationName,
        workflows: workflows
      }, {
        timeout: 120000  // 2 minutes for analysis + implementation
      });

      if (response.data.implementation) {
        const successCount = response.data.implementation.success_count || 0;
        toast.success(`✅ ${successCount} AI automations implemented successfully!`, { autoClose: 5000 });
        setAnalysisData(response.data);
        
        // Navigate to implementation results
        setTimeout(() => {
          navigate('/workflow-analysis');
        }, 1000);
      }
    } catch (error) {
      console.error('Implementation error:', error);
      toast.error('Failed to implement automations. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleGitHubAnalysisComplete = (analysisResult) => {
    console.log('GitHub analysis complete, received data with', analysisResult.opportunity_count, 'opportunities');
    
    // Show project summary if available
    if (analysisResult.project_title) {
      const projectMsg = `📦 Analyzed: ${analysisResult.project_title}`;
      toast.success(projectMsg, { autoClose: 3000 });
    }
    
    const realOpportunities = analysisResult.opportunities_enhanced || analysisResult.opportunities || [];
    const totalOpportunities = analysisResult.opportunity_count || realOpportunities.length || 0;
    const totalEffortHours = analysisResult.summary?.total_effort_hours || 0;
    const savingsPercent = analysisResult.summary?.estimated_savings_percent || analysisResult.automation_potential_percentage || 100;
    const automaticImplementation = analysisResult.automatic_implementation || {};

    const enhancedAnalysisData = {
      ...analysisResult,
      opportunities_enhanced: realOpportunities,
      executive_summary: analysisResult.executive_summary || {
        current_state: {
          total_processes: totalOpportunities,
          manual_processes: totalOpportunities,
          manual_percentage: totalOpportunities > 0 ? 100 : 0,
          weekly_manual_effort_hours: totalEffortHours,
          annual_manual_effort_hours: totalEffortHours * 52,
          annual_operational_cost: totalEffortHours * 1000,
        },
        financial_impact: {
          annual_cost_savings: Math.round(totalEffortHours * (savingsPercent / 100) * 1000),
          implementation_investment: Math.round(totalEffortHours * 500),
          net_first_year_savings: Math.round(totalEffortHours * 500),
          annual_hours_saved: totalEffortHours,
          break_even_months: totalEffortHours > 0 ? 3.6 : 0,
          roi_first_year: totalOpportunities > 0 ? 233 : 0,
        },
      },
      detailed_processes: analysisResult.detailed_processes || {
        process_categories: {
          testing: realOpportunities.filter((opportunity) => /test/i.test(opportunity.title || opportunity.name || '')),
          documentation: realOpportunities.filter((opportunity) => /doc|readme|document/i.test(opportunity.title || opportunity.name || '')),
          code_quality: realOpportunities.filter((opportunity) => /review|quality|refactor|code/i.test(opportunity.title || opportunity.name || '')),
          deployment: realOpportunities.filter((opportunity) => /deploy|release|ci|cd/i.test(opportunity.title || opportunity.name || '')),
          monitoring: realOpportunities.filter((opportunity) => /monitor|alert|observ/i.test(opportunity.title || opportunity.name || '')),
        },
        process_impact_summary: {
          testing: { total_weekly_hours: totalEffortHours },
          documentation: { total_weekly_hours: totalEffortHours },
          code_quality: { total_weekly_hours: totalEffortHours },
          deployment: { total_weekly_hours: totalEffortHours },
          monitoring: { total_weekly_hours: totalEffortHours },
        },
      },
      automatic_implementation: automaticImplementation,
    };

    // Set data in the parent App component state
    setAnalysisData(enhancedAnalysisData);
    
    // Don't manually set loading to false - let the component handle it
    // The GitHubIntegration component already sets setLoading(false) in finally
    
    // Small delay to ensure state is updated before navigation
    setTimeout(() => {
      console.log('Navigating to enhanced-workflow-analysis');
      navigate('/enhanced-workflow-analysis');
    }, 100);
  };

  const handleJiraAnalysisComplete = (analysisResult) => {
    console.log('Jira analysis complete with full transformation payload');
    
    // Show project summary
    const projectMsg = `📦 Analyzed: ${analysisResult.project_title}`;
    toast.success(projectMsg, { autoClose: 3000 });
    
    const normalizedOpportunities = analysisResult.opportunities_enhanced || analysisResult.opportunities || [];
    const currentState = analysisResult.executive_summary?.current_state || {};
    const financialImpact = analysisResult.executive_summary?.financial_impact || {};

    const normalizedResult = {
      ...analysisResult,
      opportunities: normalizedOpportunities,
      opportunities_enhanced: normalizedOpportunities,
      opportunity_count: analysisResult.opportunity_count || normalizedOpportunities.length,
      automation_potential_percentage: analysisResult.automation_potential_percentage || 100,
      summary: {
        ...(analysisResult.summary || {}),
        total_opportunities: analysisResult.opportunity_count || normalizedOpportunities.length,
        estimated_savings_percent: analysisResult.automation_potential_percentage || 100,
        total_effort_hours: Math.round(currentState.weekly_manual_effort_hours || 0),
        high_priority_count: normalizedOpportunities.filter((opp) => (opp.priority || '').toLowerCase() === 'high').length,
        net_annual_savings: Math.round(financialImpact.annual_cost_savings || 0),
      },
      roi_analysis: {
        ...(analysisResult.roi_analysis || {}),
        net_annual_savings: Math.round(financialImpact.annual_cost_savings || 0),
        break_even_months: Number(financialImpact.break_even_months || 0),
        roi_percentage: Math.round(financialImpact.roi_first_year || 0),
        total_implementation_cost: Math.round(financialImpact.implementation_investment || 0),
      }
    };

    setAnalysisData(normalizedResult);
    setTimeout(() => {
      console.log('Navigating to workflow-analysis');
      navigate('/workflow-analysis');
    }, 100);
  };

  const handleAddWorkflow = () => {
    navigate('/workflow-analysis');
  };

  return (
    <div className="dashboard">
      {/* Hero Section */}
      <section className="hero">
        <div className="hero-content">
          <div className="hero-shell">
            <div className="hero-copy">
              <div className="hero-eyebrow">Enterprise AI Transformation Console</div>
              <h1 className="hero-title">
                Turn workflow noise into a defensible AI transformation plan.
              </h1>
              <p className="hero-subtitle">
                This platform does more than generate recommendations. It fingerprints your workflow,
                detects friction, scores ROI, and produces a governed roadmap your teams can actually execute.
              </p>

              <div className="hero-actions">
                <button className="btn btn-highlight" onClick={handleEnhancedAnalysis} disabled={loading || !workflows}>
                  <span style={{ fontSize: '1.1em' }}>✨</span>
                  Launch Enhanced Analysis
                </button>
                <button className="btn btn-outline" onClick={handleAddWorkflow} disabled={loading}>
                  <ArrowRight size={18} />
                  Explore Workflows
                </button>
              </div>

              <div className="hero-signal-row">
                <div className="hero-signal">
                  <span className="hero-signal-label">Unique IP</span>
                  <span className="hero-signal-value">Workflow DNA Memory</span>
                </div>
                <div className="hero-signal">
                  <span className="hero-signal-label">Governance</span>
                  <span className="hero-signal-value">Human-in-the-loop control</span>
                </div>
                <div className="hero-signal">
                  <span className="hero-signal-label">Output</span>
                  <span className="hero-signal-value">Roadmap + ROI + Execution</span>
                </div>
              </div>
            </div>

            <div className="hero-visual">
              <div className="hero-visual-card hero-visual-main">
                <div className="hero-visual-tag">Workflow Intelligence</div>
                <div className="hero-visual-title">Detect manual load, drift, and transformation leverage.</div>
                <div className="hero-visual-metrics">
                  <div className="hero-mini-metric">
                    <span>Workflow DNA</span>
                    <strong>Fingerprint + Drift</strong>
                  </div>
                  <div className="hero-mini-metric">
                    <span>AI Review</span>
                    <strong>Automation opportunities</strong>
                  </div>
                  <div className="hero-mini-metric">
                    <span>Business Case</span>
                    <strong>ROI + payback + impact</strong>
                  </div>
                </div>
              </div>

              <div className="hero-visual-card hero-visual-side">
                <div className="hero-visual-side-row">
                  <span>Command mode</span>
                  <strong>Enterprise-ready</strong>
                </div>
                <div className="hero-visual-side-row">
                  <span>Safety layer</span>
                  <strong>Validation + approvals</strong>
                </div>
                <div className="hero-visual-side-row">
                  <span>System shape</span>
                  <strong>React → Node → Python → CrewAI</strong>
                </div>
              </div>
            </div>
          </div>

          <div className="value-props">
            <div className="value-prop-item">
              <div className="icon">🧬</div>
              <div>
                <h3>Workflow DNA Memory</h3>
                <p>Fingerprint each org and track drift across analyses</p>
              </div>
            </div>
            <div className="value-prop-item">
              <div className="icon">🔒</div>
              <div>
                <h3>Governed Execution</h3>
                <p>Keep human approval and validation in the loop</p>
              </div>
            </div>
            <div className="value-prop-item">
              <div className="icon">📈</div>
              <div>
                <h3>ROI-First Prioritization</h3>
                <p>Rank the highest leverage automation targets first</p>
              </div>
            </div>
            <div className="value-prop-item">
              <div className="icon">🗺️</div>
              <div>
                <h3>Transformation Roadmap</h3>
                <p>Turn findings into phased execution plans</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Analysis Mode Selector */}
      <section className="analysis-section">
        <div className="mode-selector">
          <h2>Choose Analysis Method</h2>
          <div className="mode-tabs">
            <button
              className={`mode-tab ${analysisMode === 'demo' ? 'active' : ''}`}
              onClick={() => setAnalysisMode('demo')}
            >
              <div className="tab-icon">📋</div>
              <div className="tab-label">
                <div className="tab-title">Demo Mode</div>
                <div className="tab-description">Sample workflows</div>
              </div>
            </button>
            <button
              className={`mode-tab ${analysisMode === 'github' ? 'active' : ''}`}
              onClick={() => setAnalysisMode('github')}
            >
              <div className="tab-icon"><Github size={24} /></div>
              <div className="tab-label">
                <div className="tab-title">Code Analysis</div>
                <div className="tab-description">Analyze actual code files</div>
              </div>
            </button>
            <button
              className={`mode-tab ${analysisMode === 'jira' ? 'active' : ''}`}
              onClick={() => setAnalysisMode('jira')}
            >
              <div className="tab-icon">🔗</div>
              <div className="tab-label">
                <div className="tab-title">Jira Analysis</div>
                <div className="tab-description">Analyze Jira projects</div>
              </div>
            </button>
          </div>
        </div>
      </section>

      {/* Demo Mode Form */}
      {analysisMode === 'demo' && (
        <section className="analysis-section">
          <div className="form-card">
            <h2>📋 Demo Mode - Sample Workflows</h2>
            
            <div className="form-group">
              <label>Organization Name</label>
              <input
                type="text"
                value={organizationName}
                onChange={(e) => setOrganizationName(e.target.value)}
                placeholder="Enter your organization name"
                className="input"
              />
            </div>

            <div className="form-group">
              <label>Workflow Data</label>
              <div className="workflow-status">
                {workflows && workflows.length > 0 ? (
                  <div className="status-loaded">
                    <div className="status-icon">✓</div>
                    <div>
                      <div className="status-title">{workflows.length} workflows loaded</div>
                      <div className="status-desc">Ready for analysis</div>
                    </div>
                  </div>
                ) : (
                  <div className="status-empty">
                    <div className="status-icon">⚠️</div>
                    <div>
                      <div className="status-title">No workflows loaded</div>
                      <div className="status-desc">Load sample data or add custom workflows</div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="button-group">
              <button 
                className="btn btn-primary"
                onClick={handleAnalyze}
                disabled={loading || !workflows}
              >
                {loading ? (
                  <>
                    <Loader size={18} className="spinner" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Play size={18} />
                    Start Analysis
                  </>
                )}
              </button>
              <button 
                className="btn btn-highlight"
                onClick={handleEnhancedAnalysis}
                disabled={loading || !workflows}
                title="✨ Enhanced Analysis with detailed processes, executive summary, and 100% automation potential"
              >
                {loading ? (
                  <>
                    <Loader size={18} className="spinner" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <span style={{fontSize: '1.2em'}}>✨</span>
                    Enhanced Analysis v2.0
                  </>
                )}
              </button>
              <button 
                className="btn btn-success"
                onClick={handleImplement}
                disabled={loading || !workflows}
                title="Analyze + Automatically implement AI solutions"
              >
                {loading ? (
                  <>
                    <Loader size={18} className="spinner" />
                    Implementing...
                  </>
                ) : (
                  <>
                    <Play size={18} />
                    🚀 Analyze & Implement
                  </>
                )}
              </button>
              <button 
                className="btn btn-outline"
                onClick={handleAddWorkflow}
                disabled={loading}
              >
                <ArrowRight size={18} />
                Customize Workflows
              </button>
            </div>

            <div className="form-info">
              <p>
                🎯 <strong>Demo Tip:</strong> Use the pre-loaded sample workflows to see how the platform works. 
                You can customize them later or analyze real GitHub projects.
              </p>
            </div>
          </div>
        </section>
      )}

      {/* GitHub Mode */}
      {analysisMode === 'github' && (
        <section className="analysis-section github-mode">
          <GitHubIntegration 
            onAnalysisStart={() => setLoading(true)}
            onAnalysisComplete={handleGitHubAnalysisComplete}
          />
        </section>
      )}

      {/* Jira Mode */}
      {analysisMode === 'jira' && (
        <section className="analysis-section jira-mode">
          <JiraIntegration 
            onAnalysisStart={() => setLoading(true)}
            onAnalysisComplete={handleJiraAnalysisComplete}
          />
        </section>
      )}

      {/* Editorial Value Section */}
      <section className="features-section">
        <div className="section-header">
          <p className="section-kicker">Why this product feels different</p>
          <h2>Built like a decision system, not a prompt wrapper</h2>
          <p className="section-lead">
            The platform fingerprints workflow behavior, tracks drift, and turns analysis into a governed transformation plan.
            That is the application layer your users pay for.
          </p>
        </div>

        <div className="story-layout">
          <article className="story-panel story-panel-large">
            <span className="story-tag">Unique IP</span>
            <h3>Workflow DNA Memory</h3>
            <p>
              Every analysis creates a stable fingerprint of the organization’s workflow state so teams can compare today’s friction against yesterday’s baseline.
            </p>
            <ul>
              <li>Stores analysis snapshots locally</li>
              <li>Highlights workflow drift over time</li>
              <li>Turns repeated analysis into a memory layer</li>
            </ul>
          </article>

          <div className="story-panel-stack">
            <article className="story-panel">
              <span className="story-tag story-tag-blue">Governance</span>
              <h3>Safe by design</h3>
              <p>Human review, validation, and structured backend boundaries keep the system enterprise-ready.</p>
            </article>
            <article className="story-panel">
              <span className="story-tag story-tag-orange">Outcome</span>
              <h3>Actionable, not abstract</h3>
              <p>Outputs are organized around ROI, implementation, and team readiness instead of generic AI text.</p>
            </article>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="how-it-works">
        <div className="section-header section-header-center">
          <p className="section-kicker">Execution flow</p>
          <h2>From workflow signals to a transformation roadmap</h2>
          <p className="section-lead">
            The sequence is intentionally simple: observe, fingerprint, prioritize, and execute.
          </p>
        </div>
        <div className="steps">
          <div className="step">
            <div className="step-number">1</div>
            <div className="step-content">
              <h3>Capture the workflow</h3>
              <p>Connect GitHub, Jira, or demo workflows to bring real operational data into the system.</p>
            </div>
          </div>
          <div className="step-arrow">↓</div>
          <div className="step">
            <div className="step-number">2</div>
            <div className="step-content">
              <h3>Build the fingerprint</h3>
              <p>Workflow DNA Memory stores the baseline and reveals what is repetitive, manual, or drifting.</p>
            </div>
          </div>
          <div className="step-arrow">↓</div>
          <div className="step">
            <div className="step-number">3</div>
            <div className="step-content">
              <h3>Rank transformation leverage</h3>
              <p>The platform scores automation opportunities by impact, risk, ROI, and implementation effort.</p>
            </div>
          </div>
          <div className="step-arrow">↓</div>
          <div className="step">
            <div className="step-number">4</div>
            <div className="step-content">
              <h3>Move to execution</h3>
              <p>Generate implementation guidance, validate output, and track progress over time.</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Dashboard;
