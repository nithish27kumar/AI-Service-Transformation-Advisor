import React, { useState } from 'react';
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  CartesianGrid, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer,
  ScatterChart, Scatter
} from 'recharts';
import {
  Shield, AlertTriangle, TrendingUp, TrendingDown,
  CheckCircle, XCircle, Code, Lock, Zap, GitBranch,
  Download, RefreshCw, ExternalLink, ChevronRight
} from 'lucide-react';
import axios from 'axios';
import './SecurityDashboard.css';

const API_BASE_URL = 'http://localhost:5000/api';

const SecurityDashboard = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [loading, setLoading] = useState(false);
  const [scanData, setScanData] = useState(null);
  const [analysisData, setAnalysisData] = useState(null);
  const [readinessScore, setReadinessScore] = useState(null);
  const [repositoryUrl, setRepositoryUrl] = useState('');
  const [orgName, setOrgName] = useState('');
  const [showScanForm, setShowScanForm] = useState(true);

  const loadSampleScan = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/security/sample-scan`);
      setScanData(response.data.sample_scan);
      setShowScanForm(false);
    } catch (error) {
      console.error('Failed to load sample scan:', error);
    }
  };

  const handleScanRepository = async (e) => {
    e.preventDefault();
    if (!repositoryUrl || !orgName) {
      alert('Please enter repository URL and organization name');
      return;
    }

    setLoading(true);
    try {
      const normalizedRepository = normalizeRepositoryInput(repositoryUrl);
      const response = await axios.post(`${API_BASE_URL}/security/scan-repository`, {
        repository: normalizedRepository,
        organization_name: orgName
      });
      const scanData = response.data.data || response.data;
      setScanData(scanData);
      setShowScanForm(false);

      // Trigger AI analysis
      console.log('[DEBUG] Calling analyze-vulnerabilities with scan_data keys:', Object.keys(scanData).slice(0, 5));
      const analysisResponse = await axios.post(`${API_BASE_URL}/security/analyze-vulnerabilities`, {
        scan_data: scanData,
        organization_name: orgName
      });
      console.log('[DEBUG] Analysis response status:', analysisResponse.status);
      console.log('[DEBUG] Analysis response keys:', Object.keys(analysisResponse.data));
      console.log('[DEBUG] Analysis data.data exists:', !!analysisResponse.data.data);
      const analysisData = analysisResponse.data.data || analysisResponse.data;
      console.log('[DEBUG] Setting analysisData with keys:', Object.keys(analysisData).slice(0, 5));
      console.log('[DEBUG] vulnerability_assessment:', analysisData.vulnerability_assessment);
      console.log('[DEBUG] risk_assessment:', analysisData.risk_assessment);
      setAnalysisData(analysisData);

      // Calculate readiness score
      const readinessResponse = await axios.post(`${API_BASE_URL}/security/readiness-score`, {
        scan_results: [scanData]
      });
      setReadinessScore(readinessResponse.data.readiness_assessment);
    } catch (error) {
      console.error('Error scanning repository:', error);
      alert('Failed to scan repository. ' + (error.response?.data?.message || error.message));
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity) => {
    const colors = {
      CRITICAL: '#dc2626',
      HIGH: '#ea580c',
      MEDIUM: '#f59e0b',
      LOW: '#6366f1',
      INFO: '#3b82f6'
    };
    return colors[severity] || '#6b7280';
  };

  const getRiskLevelLabel = (score) => {
    if (score >= 80) return { label: 'CRITICAL', color: '#dc2626' };
    if (score >= 60) return { label: 'HIGH', color: '#ea580c' };
    if (score >= 40) return { label: 'MEDIUM', color: '#f59e0b' };
    if (score >= 20) return { label: 'LOW', color: '#6366f1' };
    return { label: 'MINIMAL', color: '#10b981' };
  };

  const renderValue = (value) => {
    if (value === null || value === undefined) return '';
    if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') {
      return value;
    }
    return JSON.stringify(value);
  };

  const normalizeRepositoryInput = (value) => {
    const trimmed = String(value || '').trim();
    if (!trimmed) return '';

    const githubMatch = trimmed.match(/github\.com\/(.+?)\/?$/i);
    if (githubMatch?.[1]) {
      return githubMatch[1].replace(/\.git$/i, '').replace(/^\/+|\/+$/g, '');
    }

    return trimmed.replace(/\.git$/i, '').replace(/^\/+|\/+$/g, '');
  };

  const getDisplayCount = (value) => {
    if (Array.isArray(value)) {
      return value.length;
    }

    if (value && typeof value === 'object') {
      const candidate = value.count ?? value.total ?? value.vulnerability_count ?? value.items?.length;
      if (typeof candidate === 'number' || typeof candidate === 'string') {
        return candidate;
      }

      return Object.keys(value).length;
    }

    if (typeof value === 'number') {
      return value;
    }

    if (typeof value === 'string' && value.trim() !== '' && !Number.isNaN(Number(value))) {
      return Number(value);
    }

    return 0;
  };

  const getVulnerabilityTitle = (vuln) => {
    const rawTitle = vuln.title || vuln.name || vuln.type || 'Security issue';
    return renderValue(rawTitle);
  };

  const getVulnerabilityDetails = (vuln) => ({
    severity: String(renderValue(vuln.severity) || 'MEDIUM').toUpperCase(),
    description: renderValue(vuln.description),
    location: renderValue(vuln.location),
    remediation: renderValue(vuln.remediation),
  });

  const vulnerabilityAssessment = analysisData?.vulnerability_assessment || {};
  const riskAssessment = analysisData?.risk_assessment || {};
  const remediationStrategy = analysisData?.remediation_strategy || {};
  const devsecopsRecommendations = analysisData?.devsecops_recommendations || {};

  const criticalFindings = Array.isArray(vulnerabilityAssessment.critical_issues)
    ? vulnerabilityAssessment.critical_issues
    : [];
  const highPriorityFindings = Array.isArray(vulnerabilityAssessment.high_priority_issues)
    ? vulnerabilityAssessment.high_priority_issues
    : [];
  const immediateActions = Array.isArray(remediationStrategy.immediate_actions)
    ? remediationStrategy.immediate_actions
    : [];
  const shortTermFixes = Array.isArray(remediationStrategy.short_term_fixes)
    ? remediationStrategy.short_term_fixes
    : [];
  const roadmap = Array.isArray(remediationStrategy.implementation_roadmap)
    ? remediationStrategy.implementation_roadmap
    : [];
  const securityAutomation = Array.isArray(devsecopsRecommendations.security_automation)
    ? devsecopsRecommendations.security_automation
    : [];
  const ciCdSecurity = Array.isArray(devsecopsRecommendations.ci_cd_security)
    ? devsecopsRecommendations.ci_cd_security
    : [];
  const transformationInitiatives = devsecopsRecommendations.security_transformation?.key_initiatives || [];

  // Use only AI-provided recommendations. If AI returns nothing, show empty lists so the UI indicates no AI output.
  const immediateActionsToShow = immediateActions;
  const securityAutomationToShow = securityAutomation;
  const ciCdSecurityToShow = ciCdSecurity;

  if (!scanData) {
    return (
      <div className="security-dashboard">
        <div className="security-empty-state">
          <Shield size={48} className="empty-icon" />
          <h2>Security Dashboard</h2>
          <p>No live scan data yet. Run a real repository scan to generate Groq-backed analysis.</p>
          <button onClick={() => setShowScanForm(true)} className="btn-primary">
            Start Real Security Scan
          </button>
        </div>
        {showScanForm && (
          <div className="scan-form-container">
            <div className="scan-form">
              <h2>Scan GitHub Repository</h2>
              <form onSubmit={handleScanRepository}>
                <div className="form-group">
                  <label>Repository URL (owner/repo)</label>
                  <input
                    type="text"
                    placeholder="e.g., microsoft/vscode"
                    value={repositoryUrl}
                    onChange={(e) => setRepositoryUrl(e.target.value)}
                    disabled={loading}
                  />
                </div>
                <div className="form-group">
                  <label>Organization Name</label>
                  <input
                    type="text"
                    placeholder="e.g., Acme Corporation"
                    value={orgName}
                    onChange={(e) => setOrgName(e.target.value)}
                    disabled={loading}
                  />
                </div>
                <div className="form-actions">
                  <button type="submit" className="btn-primary" disabled={loading}>
                    {loading ? 'Scanning...' : 'Start Security Scan'}
                  </button>
                  <button 
                    type="button" 
                    className="btn-tertiary"
                    onClick={() => setShowScanForm(false)}
                  >
                    Close
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    );
  }

  const riskLevel = getRiskLevelLabel(scanData.overall_risk_score);
  const severityData = [
    { name: 'Critical', value: scanData.severity_breakdown.critical, fill: '#dc2626' },
    { name: 'High', value: scanData.severity_breakdown.high, fill: '#ea580c' },
    { name: 'Medium', value: scanData.severity_breakdown.medium, fill: '#f59e0b' },
    { name: 'Low', value: scanData.severity_breakdown.low, fill: '#6366f1' },
    { name: 'Info', value: scanData.severity_breakdown.info, fill: '#3b82f6' }
  ];

  return (
    <div className="security-dashboard">
      <div className="security-header">
        <div className="header-title">
          <Shield className="header-icon" size={32} />
          <div>
            <h1>Security & Vulnerability Scanning</h1>
            <p>Enterprise-grade DevSecOps and vulnerability assessment</p>
          </div>
        </div>
        <div className="header-actions">
          <button 
            onClick={() => setShowScanForm(true)} 
            className="btn-secondary"
            disabled={loading}
          >
            <RefreshCw size={18} /> Scan Repository
          </button>
          <button className="btn-secondary">
            <Download size={18} /> Export Report
          </button>
        </div>
      </div>

      {/* Scan Form Modal */}
      {showScanForm && (
        <div className="scan-form-container">
          <div className="scan-form">
            <h2>Scan GitHub Repository</h2>
            <form onSubmit={handleScanRepository}>
              <div className="form-group">
                <label>Repository URL (owner/repo)</label>
                <input
                  type="text"
                  placeholder="e.g., microsoft/vscode"
                  value={repositoryUrl}
                  onChange={(e) => setRepositoryUrl(e.target.value)}
                  disabled={loading}
                />
              </div>
              <div className="form-group">
                <label>Organization Name</label>
                <input
                  type="text"
                  placeholder="e.g., Acme Corporation"
                  value={orgName}
                  onChange={(e) => setOrgName(e.target.value)}
                  disabled={loading}
                />
              </div>
              <div className="form-actions">
                <button type="submit" className="btn-primary" disabled={loading}>
                  {loading ? 'Scanning...' : 'Start Security Scan'}
                </button>
                <button 
                  type="button" 
                  className="btn-tertiary"
                  onClick={() => setShowScanForm(false)}
                >
                  Close
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Navigation Tabs */}
      <div className="security-tabs">
        <button
          className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          <Shield size={18} /> Overview
        </button>
        <button
          className={`tab ${activeTab === 'vulnerabilities' ? 'active' : ''}`}
          onClick={() => setActiveTab('vulnerabilities')}
        >
          <AlertTriangle size={18} /> Vulnerabilities
        </button>
        <button
          className={`tab ${activeTab === 'devsecops' ? 'active' : ''}`}
          onClick={() => setActiveTab('devsecops')}
        >
          <Zap size={18} /> DevSecOps
        </button>
        <button
          className={`tab ${activeTab === 'analysis' ? 'active' : ''}`}
          onClick={() => setActiveTab('analysis')}
        >
          <Code size={18} /> AI Analysis
        </button>
      </div>

      {/* OVERVIEW TAB */}
      {activeTab === 'overview' && (
        <div className="tab-content">
          {/* Risk Score Card */}
          <div className="risk-score-card">
            <div className="score-circle">
              <div 
                className="score-value"
                style={{ borderColor: riskLevel.color }}
              >
                {scanData.overall_risk_score}
              </div>
              <div className="score-label" style={{ color: riskLevel.color }}>
                {riskLevel.label}
              </div>
            </div>
            <div className="score-details">
              <h3>Security Risk Assessment</h3>
              <p>Repository: <strong>{scanData.repository}</strong></p>
              <p>Organization: <strong>{scanData.organization}</strong></p>
              <p className="score-description">
                {scanData.overall_risk_score >= 80 
                  ? 'Critical security issues require immediate attention'
                  : scanData.overall_risk_score >= 60
                  ? 'Significant security vulnerabilities need remediation'
                  : 'Moderate security posture with improvement opportunities'
                }
              </p>
              <div className="score-metrics">
                <div className="metric">
                  <span className="label">Total Issues</span>
                  <span className="value">{scanData.security_metrics.total_issues}</span>
                </div>
                <div className="metric">
                  <span className="label">Critical</span>
                  <span className="value critical">{scanData.severity_breakdown.critical}</span>
                </div>
                <div className="metric">
                  <span className="label">High</span>
                  <span className="value high">{scanData.severity_breakdown.high}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Severity Distribution */}
          <div className="chart-card">
            <h3>Vulnerability Severity Distribution</h3>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={severityData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {severityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.fill} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>

          {/* Severity Breakdown Cards */}
          <div className="severity-grid">
            <div className="severity-card critical">
              <AlertTriangle size={24} />
              <div>
                <span className="severity-label">Critical</span>
                <span className="severity-count">{scanData.severity_breakdown.critical}</span>
              </div>
            </div>
            <div className="severity-card high">
              <AlertTriangle size={24} />
              <div>
                <span className="severity-label">High</span>
                <span className="severity-count">{scanData.severity_breakdown.high}</span>
              </div>
            </div>
            <div className="severity-card medium">
              <AlertTriangle size={24} />
              <div>
                <span className="severity-label">Medium</span>
                <span className="severity-count">{scanData.severity_breakdown.medium}</span>
              </div>
            </div>
            <div className="severity-card low">
              <AlertTriangle size={24} />
              <div>
                <span className="severity-label">Low</span>
                <span className="severity-count">{scanData.severity_breakdown.low}</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* VULNERABILITIES TAB */}
      {activeTab === 'vulnerabilities' && (
        <div className="tab-content">
          <div className="vulnerabilities-section">
            <h2>Detected Vulnerabilities</h2>
            
            <div className="vulnerability-categories">
              <div className="vuln-category">
                <Lock size={20} className="category-icon" />
                <h3>Exposed Secrets</h3>
                <p className="count">{getDisplayCount(scanData.exposed_secrets)}</p>
                <p className="description">Hardcoded keys and credentials</p>
              </div>
              <div className="vuln-category">
                <Code size={20} className="category-icon" />
                <h3>Insecure Patterns</h3>
                <p className="count">{getDisplayCount(scanData.insecure_patterns)}</p>
                <p className="description">Code vulnerabilities detected</p>
              </div>
              <div className="vuln-category">
                <Package size={20} className="category-icon" />
                <h3>Outdated Packages</h3>
                <p className="count">{getDisplayCount(scanData.outdated_packages)}</p>
                <p className="description">Vulnerable dependencies</p>
              </div>
              <div className="vuln-category">
                <GitBranch size={20} className="category-icon" />
                <h3>CI/CD Issues</h3>
                <p className="count">{getDisplayCount(scanData.cicd_issues)}</p>
                <p className="description">Pipeline security gaps</p>
              </div>
            </div>

            {/* Sample Vulnerabilities */}
            {scanData.vulnerabilities && scanData.vulnerabilities.length > 0 && (
              <div className="vulnerabilities-list">
                <h3>Top Vulnerabilities</h3>
                {scanData.vulnerabilities.map((vuln, idx) => (
                  <div key={idx} className={`vulnerability-item severity-${String(vuln.severity || 'medium').toLowerCase()}`}>
                    {(() => {
                      const details = getVulnerabilityDetails(vuln);
                      return (
                        <>
                          <div className="vuln-header">
                            <span className={`severity-badge ${details.severity.toLowerCase()}`}>
                              {details.severity}
                            </span>
                            <h4>{getVulnerabilityTitle(vuln)}</h4>
                          </div>
                          <p className="vuln-description">{details.description}</p>
                          <div className="vuln-details">
                            <span>Location: <code>{details.location}</code></span>
                            <span>Remediation: {details.remediation}</span>
                          </div>
                        </>
                      );
                    })()}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* DEVSECOPS TAB */}
      {activeTab === 'devsecops' && (
        <div className="tab-content">
          <div className="devsecops-section">
            <h2>DevSecOps Recommendations</h2>
            <p className="section-intro">
              Live recommendations generated from the scanned repository and Groq analysis
            </p>

            {analysisData ? (
              <>
                <div className="roadmap-phases">
                  {roadmap.map((phase, idx) => (
                    <div key={`${phase.phase || idx}`} className="phase">
                      <div className="phase-header">
                        <span className="phase-number">Phase {phase.phase || idx + 1}</span>
                        <h3>{phase.name || phase.title || 'Security Phase'}</h3>
                      </div>
                      <ul className="phase-objectives">
                        <li><strong>Duration:</strong> {renderValue(phase.duration || phase.timeline || 'TBD')}</li>
                        <li><strong>Priority:</strong> {renderValue(phase.priority || 'MEDIUM')}</li>
                      </ul>
                    </div>
                  ))}
                </div>

                <div className="quick-wins">
                  <h3>Immediate Actions</h3>
                    <div className="wins-grid">
                      {immediateActionsToShow.map((action, idx) => (
                        <div key={`${action.action || idx}`} className="win-card">
                          <CheckCircle size={20} className="win-icon" />
                          <h4>{renderValue(action.action || action.recommendation || 'Action')}</h4>
                          <p>{renderValue(action.timeline || 'Timeline not provided')} • {renderValue(action.effort || action.tool || 'Effort not provided')}</p>
                        </div>
                      ))}
                    </div>
                </div>

                <div className="quick-wins" style={{ marginTop: '24px' }}>
                  <h3>Security Automation</h3>
                  <div className="wins-grid">
                    {securityAutomationToShow.map((item, idx) => (
                      <div key={`${item.tool || idx}`} className="win-card">
                        <CheckCircle size={20} className="win-icon" />
                        <h4>{renderValue(item.tool || item.recommendation || 'Automation Tool')}</h4>
                        <p>{renderValue(item.purpose || item.expected_benefit || item.integration || 'Recommended by analysis')}</p>
                      </div>
                    ))}
                  </div>
                </div>

                {!!ciCdSecurity.length && (
                  <div className="quick-wins" style={{ marginTop: '24px' }}>
                    <h3>CI/CD Security Controls</h3>
                    <div className="wins-grid">
                      {ciCdSecurity.map((item, idx) => (
                        <div key={`${item.tool || item.recommendation || idx}`} className="win-card">
                          <CheckCircle size={20} className="win-icon" />
                          <h4>{renderValue(item.recommendation || item.tool || 'CI/CD control')}</h4>
                          <p>{renderValue(item.timeline || item.integration || 'Recommended')}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {!!transformationInitiatives.length && (
                  <div className="quick-wins" style={{ marginTop: '24px' }}>
                    <h3>Transformation Initiatives</h3>
                    <div className="wins-grid">
                      {transformationInitiatives.map((item, idx) => (
                        <div key={`${item}-${idx}`} className="win-card">
                          <CheckCircle size={20} className="win-icon" />
                          <h4>Initiative {idx + 1}</h4>
                          <p>{renderValue(item)}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </>
            ) : (
              <div className="analysis-placeholder">
                <p>Run a real repository scan to generate DevSecOps recommendations.</p>
                <button onClick={() => setShowScanForm(true)} className="btn-primary">
                  Scan Repository to Analyze
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      {/* AI ANALYSIS TAB */}
      {activeTab === 'analysis' && (
        <div className="tab-content">
          <div className="analysis-section">
            <h2>🤖 AI-Powered Vulnerability Analysis</h2>
            {analysisData ? (
              <div className="analysis-results">
                <p className="analysis-intro">
                  Groq generated this analysis from the live scan data and returned structured security guidance.
                </p>
                <div className="analysis-cards">
                  <div className="analysis-card">
                    <h3>Critical Findings</h3>
                    {criticalFindings.length > 0 ? (
                      <ul className="actions-list">
                        {criticalFindings.map((finding, idx) => (
                          <li key={`${renderValue(finding.id || idx)}`}>
                            <strong>{renderValue(finding.vulnerability || finding.title || finding.type || 'Finding')}:</strong> {renderValue(finding.business_impact || finding.root_cause || finding.description || 'Security issue')}
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="finding-text">No critical findings were returned by the analysis.</p>
                    )}
                  </div>
                  <div className="analysis-card">
                    <h3>Risk Assessment</h3>
                    <p className="finding-text">
                      Overall risk level: <strong>{renderValue(riskAssessment.overall_risk_level || 'UNKNOWN')}</strong>
                    </p>
                    <ul className="actions-list">
                      <li>Confidentiality: {renderValue(riskAssessment.risk_scores?.confidentiality_risk || 'N/A')}</li>
                      <li>Integrity: {renderValue(riskAssessment.risk_scores?.integrity_risk || 'N/A')}</li>
                      <li>Availability: {renderValue(riskAssessment.risk_scores?.availability_risk || 'N/A')}</li>
                    </ul>
                  </div>
                  <div className="analysis-card">
                    <h3>Remediation Strategy</h3>
                    {shortTermFixes.length > 0 ? (
                      <ul className="actions-list">
                        {shortTermFixes.map((item, idx) => (
                          <li key={`${renderValue(item.action || idx)}`}>
                            <strong>{renderValue(item.action || 'Fix')}:</strong> {renderValue(item.timeline || 'Timeline TBD')}
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="finding-text">No short-term fixes were returned by the analysis.</p>
                    )}
                  </div>
                  <div className="analysis-card">
                    <h3>Recommended Actions</h3>
                    {immediateActions.length > 0 ? (
                      <ul className="actions-list">
                        {immediateActions.map((action, idx) => (
                          <li key={`${renderValue(action.action || action.recommendation || idx)}`}>
                            {renderValue(action.action || action.recommendation || 'Action')} ({renderValue(action.timeline || 'Timeline TBD')})
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="finding-text">No immediate actions were returned by the analysis.</p>
                    )}
                  </div>
                </div>
              </div>
            ) : (
              <div className="analysis-placeholder">
                <p>Run a real repository scan to generate Groq-backed vulnerability analysis.</p>
                <button onClick={() => setShowScanForm(true)} className="btn-primary">
                  Scan Repository to Analyze
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default SecurityDashboard;

// Placeholder component (needed for imports)
function Package({ size, className }) {
  return <svg width={size} height={size} className={className} />;
}
