import React, { useState } from 'react';
import axios from 'axios';
import { Check, AlertCircle, Loader } from 'lucide-react';
import { motion } from 'framer-motion';
import './JiraIntegration.css';

const JiraIntegration = ({ onAnalysisStart, onAnalysisComplete }) => {
  const [step, setStep] = useState('config'); // config, analyzing, complete
  const [domain, setDomain] = useState('');
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [project, setProject] = useState('');
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [analysisResult, setAnalysisResult] = useState(null);

  const buildWorkflowsFromJiraMetrics = (metrics, projectKey) => {
    const totalIssues = Math.max(metrics?.total_issues_analyzed || 1, 1);
    const statusDistribution = metrics?.status_distribution || {};
    const typeDistribution = metrics?.type_distribution || {};

    const doneCount = statusDistribution.Done || 0;
    const inProgressCount = statusDistribution['In Progress'] || 0;
    const todoCount = statusDistribution['To Do'] || 0;

    return [
      {
        task_id: `JIRA-${projectKey}-001`,
        name: 'Issue Triage and Routing',
        category: 'issue_management',
        frequency: Math.max(Math.ceil(totalIssues / 3), 1),
        avg_duration_hours: Math.max(Math.ceil(todoCount / 2), 2),
        manual: true,
        team_size: 3,
        description: `Manual triage and assignment for Jira project ${projectKey}.`
      },
      {
        task_id: `JIRA-${projectKey}-002`,
        name: 'Status Tracking and Reporting',
        category: 'reporting',
        frequency: Math.max(Math.ceil(totalIssues / 4), 1),
        avg_duration_hours: Math.max(Math.ceil((inProgressCount + doneCount) / 3), 2),
        manual: true,
        team_size: 2,
        description: 'Manual follow-ups, status updates, and progress reporting across Jira tickets.'
      },
      {
        task_id: `JIRA-${projectKey}-003`,
        name: 'Backlog Grooming and Prioritization',
        category: 'planning',
        frequency: 1,
        avg_duration_hours: Math.max(Math.ceil(totalIssues / 5), 2),
        manual: true,
        team_size: 4,
        description: `Backlog refinement based on ticket types: ${Object.keys(typeDistribution).join(', ') || 'Task'}.`
      }
    ];
  };

  // Verify Jira Token
  const handleVerifyToken = async () => {
    if (!domain.trim() || !email.trim() || !token.trim()) {
      setError('Please enter all Jira configuration details');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await axios.post('http://localhost:5000/api/jira/verify-token', {
        domain: domain.trim(),
        email: email.trim(),
        token: token.trim(),
        project: project.trim()
      });

      setProjects(response.data.projects || []);
      if (!project && response.data.projects?.length > 0) {
        setProject(response.data.projects[0].key);
      }
      setError('');
      setStep('analyzing');
      handleAnalyze(domain, email, token, project || response.data.projects[0]?.key);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to verify Jira configuration');
    } finally {
      setLoading(false);
    }
  };

  // Analyze Jira Project
  const handleAnalyze = async (jiraDomain, jiraEmail, jiraToken, jiraProject) => {
    if (onAnalysisStart) {
      onAnalysisStart();
    }

    setLoading(true);
    setError('');

    try {
      const response = await axios.post('http://localhost:5000/api/jira/analyze', {
        domain: jiraDomain,
        email: jiraEmail,
        token: jiraToken,
        project: jiraProject
      });

      const jiraMetrics = response.data.metrics || {};
      const workflows = buildWorkflowsFromJiraMetrics(jiraMetrics, jiraProject);
      const statusDistribution = jiraMetrics.status_distribution || {};
      const todoCount = statusDistribution['To Do'] || 0;
      const inProgressCount = statusDistribution['In Progress'] || 0;
      const doneCount = statusDistribution.Done || 0;
      const pendingCount = todoCount + inProgressCount;
      const availableCount = Math.max((jiraMetrics.total_issues_analyzed || 0) - pendingCount, doneCount);

      const fullAnalysis = await axios.post('http://localhost:5000/api/analyze-only', {
        organization_name: `Jira Project ${jiraProject}`,
        workflows
      }, {
        timeout: 120000
      });

      setAnalysisResult(jiraMetrics);
      setStep('complete');

      const analysisData = {
        ...fullAnalysis.data,
        source: 'Jira',
        project_title: `Jira Project: ${jiraProject}`,
        organization_name: `Jira Project ${jiraProject}`,
        jira_project: jiraProject,
        jira_metrics: jiraMetrics,
        repositories_analyzed: [`Jira Project ${jiraProject}`],
        summary: {
          ...(fullAnalysis.data.summary || {}),
          project_name: `Jira Project ${jiraProject}`,
          total_processes: jiraMetrics.total_issues_analyzed || workflows.length,
          total_opportunities: workflows.length,
          pending_processes: pendingCount,
          available_processes: availableCount,
          manual_processes: pendingCount,
          estimated_savings_percent: Math.max(fullAnalysis.data.summary?.estimated_savings_percent || 0, 0),
          high_priority_count: workflows.length,
        },
        executive_summary: {
          ...(fullAnalysis.data.executive_summary || {}),
          current_state: {
            ...(fullAnalysis.data.executive_summary?.current_state || {}),
            project_name: `Jira Project ${jiraProject}`,
            total_processes: jiraMetrics.total_issues_analyzed || workflows.length,
            manual_processes: pendingCount,
            pending_processes: pendingCount,
            available_processes: availableCount,
            weekly_manual_effort_hours: Math.max(pendingCount * 2, 0),
          },
          financial_impact: {
            ...(fullAnalysis.data.executive_summary?.financial_impact || {}),
          },
        },
      };

      if (onAnalysisComplete) {
        onAnalysisComplete(analysisData);
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to analyze Jira project');
      setStep('config');
    } finally {
      setLoading(false);
    }
  };

  const handleStartOver = () => {
    setStep('config');
    setDomain('');
    setEmail('');
    setToken('');
    setProject('');
    setProjects([]);
    setError('');
    setAnalysisResult(null);
  };

  return (
    <div className="jira-integration">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        {/* Configuration Step */}
        {step === 'config' && (
          <div
            className="jira-step"
            style={{
              animation: 'slideIn 0.5s ease-out'
            }}
          >
            <h2>🔗 Connect Your Jira Instance</h2>
            <p>Enter your Jira domain, email, and API token to analyze your projects.</p>

            {error && (
              <div className="error-message">
                <AlertCircle size={20} />
                <span>{error}</span>
              </div>
            )}

            <div className="form-group">
              <label htmlFor="domain">Jira Domain</label>
              <input
                id="domain"
                type="text"
                placeholder="e.g., your-domain.atlassian.net"
                value={domain}
                onChange={(e) => setDomain(e.target.value)}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="email">Email Address</label>
              <input
                id="email"
                type="email"
                placeholder="your-email@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="token">
                API Token
                <a
                  href="https://id.atlassian.com/manage-profile/security/api-tokens"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="help-link"
                  style={{ fontSize: '12px', marginLeft: '10px' }}
                >
                  Get token →
                </a>
              </label>
              <input
                id="token"
                type="password"
                placeholder="Your Jira API token"
                value={token}
                onChange={(e) => setToken(e.target.value)}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="project">Project Key (Optional)</label>
              <input
                id="project"
                type="text"
                placeholder="e.g., SCRUM"
                value={project}
                onChange={(e) => setProject(e.target.value)}
                disabled={loading}
              />
            </div>

            <button
              className="analyze-button"
              onClick={handleVerifyToken}
              disabled={loading}
            >
              {loading ? (
                <>
                  <Loader size={20} className="spin" />
                  Verifying...
                </>
              ) : (
                <>
                  <span>🚀 Connect & Analyze</span>
                </>
              )}
            </button>
          </div>
        )}

        {/* Analyzing Step */}
        {step === 'analyzing' && (
          <div className="jira-step analyzing">
            <div className="analyzing-content">
              <Loader size={48} className="spin" />
              <h2>Analyzing Jira Project...</h2>
              <p>Fetching issues and metrics. This may take a moment.</p>
            </div>
          </div>
        )}

        {/* Complete Step */}
        {step === 'complete' && analysisResult && (
          <div className="jira-step complete">
            <div className="success-content">
              <Check size={48} className="success-icon" />
              <h2>✅ Analysis Complete!</h2>
              <p>Your Jira project has been analyzed successfully.</p>

              <div className="results-summary">
                <div className="result-item">
                  <span className="label">Total Issues:</span>
                  <span className="value">{analysisResult.total_issues_analyzed}</span>
                </div>

                {analysisResult.status_distribution && (
                  <div className="result-item">
                    <span className="label">Status Distribution:</span>
                    <div className="status-breakdown">
                      {Object.entries(analysisResult.status_distribution).map(([status, count]) => (
                        <div key={status} className="status-item">
                          <span>{status}</span>
                          <span className="count">{count}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {analysisResult.type_distribution && (
                  <div className="result-item">
                    <span className="label">Type Distribution:</span>
                    <div className="type-breakdown">
                      {Object.entries(analysisResult.type_distribution).map(([type, count]) => (
                        <div key={type} className="type-item">
                          <span>{type}</span>
                          <span className="count">{count}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <button className="analyze-button" onClick={handleStartOver}>
                Analyze Another Project
              </button>
            </div>
          </div>
        )}
      </motion.div>
    </div>
  );
};

export default JiraIntegration;
