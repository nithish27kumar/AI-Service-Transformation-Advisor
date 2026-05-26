import React, { useState } from 'react';
import axios from 'axios';
import { Check, AlertCircle, Loader } from 'lucide-react';
import { motion } from 'framer-motion';

const GitHubIntegration = ({ onAnalysisStart, onAnalysisComplete }) => {
  const [step, setStep] = useState('token'); // token, repositories, analyzing, complete
  const [token, setToken] = useState('');
  const [userInfo, setUserInfo] = useState(null);
  const [repositories, setRepositories] = useState([]);
  const [selectedRepos, setSelectedRepos] = useState([]);
  const [organizationName, setOrganizationName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [searchTerm, setSearchTerm] = useState('');

  // Step 1: Verify GitHub Token
  const handleVerifyToken = async () => {
    if (!token.trim()) {
      setError('Please enter your GitHub token');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await axios.post('http://localhost:5000/api/github/verify-token', {
        token: token
      });

      setUserInfo(response.data.user);
      setError('');
      setStep('repositories');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to verify token');
    } finally {
      setLoading(false);
    }
  };

  // Get repositories
  const handleFetchRepositories = async () => {
    setLoading(true);
    setError('');

    try {
      const response = await axios.post('http://localhost:5000/api/github/repositories', {
        token: token
      });

      setRepositories(response.data.repositories || []);
      setError('');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to fetch repositories');
    } finally {
      setLoading(false);
    }
  };

  // Select/deselect repository
  const toggleRepository = (repoFullName) => {
    setSelectedRepos(prev => 
      prev.includes(repoFullName)
        ? prev.filter(r => r !== repoFullName)
        : [...prev, repoFullName]
    );
  };

  // Start analysis
  const handleStartAnalysis = async () => {
    if (selectedRepos.length === 0) {
      setError('Please select at least one repository');
      return;
    }

    if (!organizationName.trim()) {
      setError('Please enter your organization name');
      return;
    }

    setLoading(true);
    setError('');
    setStep('analyzing');

    if (onAnalysisStart) {
      onAnalysisStart();
    }

    try {
      console.log('Starting real code analysis...');
      console.log('Repositories:', selectedRepos);
      
      // Call the new real repository analyzer endpoint with extended timeout
      const response = await axios.post('http://localhost:5000/api/analyze-real-repository', {
        token: token,
        repositories: selectedRepos,
        organization_name: organizationName
      }, {
        timeout: 180000 // 3 minutes timeout for code cloning and analysis
      });

      console.log('Analysis response:', response.data);

      if (response.data.status === 'error') {
        throw new Error(response.data.message || 'Analysis failed');
      }

      if (onAnalysisComplete) {
        onAnalysisComplete(response.data);
      }

      setStep('complete');
    } catch (err) {
      console.error('Analysis error:', err);
      
      // Provide detailed error feedback
      let errorMessage = 'Analysis failed. Please try again.';
      
      if (err.code === 'ECONNABORTED') {
        errorMessage = 'Analysis took too long (timeout). The repository might be very large. Please try with a smaller repository.';
      } else if (err.response?.data?.message) {
        errorMessage = err.response.data.message;
      } else if (err.message) {
        errorMessage = err.message;
      }
      
      setError(errorMessage);
      setStep('repositories');
    } finally {
      setLoading(false);
    }
  };

  // Filter repositories based on search term
  const filteredRepos = repositories.filter(repo =>
    repo.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    repo.full_name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="github-integration">
      {/* Step 1: Token Input */}
      {step === 'token' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="github-step"
        >
          <h2>🔑 Connect Your GitHub Account</h2>
          <p>Enter your GitHub Personal Access Token to analyze your repositories.</p>

          <div className="token-input-group">
            <label>
              GitHub Personal Access Token
              <a href="https://github.com/settings/tokens" target="_blank" rel="noopener noreferrer" className="help-link">
                (Create one here)
              </a>
            </label>
            <input
              type="password"
              value={token}
              onChange={(e) => setToken(e.target.value)}
              placeholder="ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx"
              className="token-input"
              onKeyPress={(e) => e.key === 'Enter' && handleVerifyToken()}
            />
            <small>⚠️ Never share your token publicly. It will only be used for this analysis.</small>
          </div>

          {error && (
            <div className="error-message">
              <AlertCircle size={16} />
              {error}
            </div>
          )}

          <button
            onClick={handleVerifyToken}
            disabled={loading}
            className="btn-primary"
          >
            {loading ? (
              <>
                <Loader size={16} className="spinner" />
                Verifying...
              </>
            ) : (
              'Verify Token'
            )}
          </button>
        </motion.div>
      )}

      {/* Step 2: Repository Selection */}
      {step === 'repositories' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="github-step"
        >
          <h2>✓ Token Verified - Now Select Repositories</h2>

          {userInfo && (
            <div className="user-info">
              <img src={userInfo.avatar_url} alt={userInfo.login} className="avatar" />
              <div>
                <p><strong>{userInfo.name || userInfo.login}</strong></p>
                <p className="subtitle">{userInfo.company}</p>
              </div>
            </div>
          )}

          <div className="org-name-group">
            <label>Organization/Company Name</label>
            <input
              type="text"
              value={organizationName}
              onChange={(e) => setOrganizationName(e.target.value)}
              placeholder="e.g., Acme IT Services"
              className="org-input"
            />
          </div>

          <div className="repo-selection">
            <div className="repo-header">
              <h3>Select Repositories to Analyze</h3>
              {repositories.length === 0 && (
                <button
                  onClick={handleFetchRepositories}
                  disabled={loading}
                  className="btn-secondary"
                >
                  {loading ? (
                    <>
                      <Loader size={14} className="spinner" />
                      Loading...
                    </>
                  ) : (
                    '📂 Load Repositories'
                  )}
                </button>
              )}
            </div>

            {repositories.length > 0 && (
              <div className="repo-search">
                <input
                  type="text"
                  placeholder="Search repositories..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="search-input"
                />
              </div>
            )}

            <div className="repo-list">
              {filteredRepos.length === 0 && repositories.length === 0 ? (
                <p className="empty-state">Click "Load Repositories" to get started</p>
              ) : filteredRepos.length === 0 ? (
                <p className="empty-state">No repositories match your search</p>
              ) : (
                filteredRepos.map(repo => (
                  <div
                    key={repo.full_name}
                    className={`repo-item ${selectedRepos.includes(repo.full_name) ? 'selected' : ''}`}
                    onClick={() => toggleRepository(repo.full_name)}
                  >
                    <div className="repo-checkbox">
                      {selectedRepos.includes(repo.full_name) && <Check size={18} />}
                    </div>
                    <div className="repo-details">
                      <h4>{repo.name}</h4>
                      <p>{repo.description || 'No description'}</p>
                      <div className="repo-meta">
                        {repo.language && <span className="language">{repo.language}</span>}
                        {repo.stars > 0 && <span className="stars">⭐ {repo.stars}</span>}
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {error && (
            <div className="error-message">
              <AlertCircle size={16} />
              {error}
            </div>
          )}

          <div className="step-actions">
            <button
              onClick={() => setStep('token')}
              className="btn-secondary"
            >
              ← Back
            </button>
            <button
              onClick={handleStartAnalysis}
              disabled={selectedRepos.length === 0 || !organizationName.trim() || loading}
              className="btn-primary"
            >
              {loading ? (
                <>
                  <Loader size={16} className="spinner" />
                  Analyzing...
                </>
              ) : (
                `Analyze ${selectedRepos.length} Repository${selectedRepos.length !== 1 ? 'ies' : ''}`
              )}
            </button>
          </div>
        </motion.div>
      )}

      {/* Step 3: Analyzing */}
      {step === 'analyzing' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="github-step analyzing"
        >
          <div className="analyzing-content">
            <Loader size={48} className="spinner-large" />
            <h2>Analyzing Your Code</h2>
            <p style={{fontSize: '16px', marginBottom: '20px'}}>
              Examining code in: <strong>{selectedRepos.join(', ')}</strong>
            </p>
            
            <div className="analysis-steps" style={{maxWidth: '500px', margin: '20px auto', textAlign: 'left'}}>
              <div style={{marginBottom: '15px', padding: '10px', backgroundColor: '#f0f4ff', borderRadius: '8px'}}>
                <strong>📊 What We're Analyzing:</strong>
                <ul style={{margin: '10px 0 0 20px', fontSize: '14px'}}>
                  <li>Repository structure and file organization</li>
                  <li>Code patterns, quality, and complexity</li>
                  <li>Test coverage and automation status</li>
                  <li>Documentation and code comments</li>
                  <li>Identifying AI automation opportunities</li>
                </ul>
              </div>
              
              <div style={{marginBottom: '15px', padding: '10px', backgroundColor: '#fef5e7', borderRadius: '8px'}}>
                <strong>⏱️ Expected Duration:</strong>
                <ul style={{margin: '10px 0 0 20px', fontSize: '14px'}}>
                  <li>Cloning repository: 30-60 seconds</li>
                  <li>Analyzing code structure: 5-10 seconds</li>
                  <li>Scanning patterns & quality: 10-30 seconds</li>
                  <li>Generating recommendations: 10 seconds</li>
                  <li><strong>Total: 60-120 seconds</strong></li>
                </ul>
              </div>

              <div style={{marginBottom: '15px', padding: '10px', backgroundColor: '#e8f8f5', borderRadius: '8px'}}>
                <strong>🎯 What You'll Get:</strong>
                <ul style={{margin: '10px 0 0 20px', fontSize: '14px'}}>
                  <li>✨ AI automation opportunities with effort estimates</li>
                  <li>💰 ROI projections and cost savings</li>
                  <li>📋 3-phase implementation roadmap</li>
                  <li>🔍 Detailed code analysis findings</li>
                </ul>
              </div>
            </div>
            
            <div className="progress-bar">
              <div className="progress-fill"></div>
            </div>
            <p style={{fontSize: '13px', color: '#666', marginTop: '15px'}}>
              ⏳ This typically takes 60-120 seconds. Please wait...
            </p>
          </div>
        </motion.div>
      )}

      {/* Step 4: Complete */}
      {step === 'complete' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="github-step complete"
        >
          <div className="complete-content">
            <div className="success-icon">✓</div>
            <h2>Analysis Complete! 🎉</h2>
            <p style={{fontSize: '15px', marginBottom: '15px'}}>
              Your code has been successfully analyzed.
            </p>
            <div style={{backgroundColor: '#e8f8f5', padding: '15px', borderRadius: '8px', marginBottom: '15px'}}>
              <strong>📊 Next Steps:</strong>
              <ol style={{margin: '10px 0 0 20px'}}>
                <li>Review AI Opportunities on the Opportunities page</li>
                <li>Check the Implementation Roadmap for a 3-phase strategy</li>
                <li>See ROI & Financial Impact projections</li>
                <li>Begin planning your transformation journey</li>
              </ol>
            </div>
            <p style={{fontSize: '13px', color: '#666'}}>
              📜 Scroll down to see detailed findings and recommendations.
            </p>
          </div>
        </motion.div>
      )}
    </div>
  );
};

export default GitHubIntegration;
