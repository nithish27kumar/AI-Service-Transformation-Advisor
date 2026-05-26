import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import './App.css';

import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import WorkflowAnalysis from './pages/WorkflowAnalysis';
import EnhancedWorkflowAnalysis from './pages/EnhancedWorkflowAnalysis';
import OpportunitiesDetail from './pages/OpportunitiesDetail';
import ROIAnalysis from './pages/ROIAnalysis';
import ImplementationGuide from './pages/ImplementationGuide';
import SecurityDashboard from './pages/SecurityDashboard';
import './high-contrast-overrides.css';

function App() {
  const [analysisData, setAnalysisData] = useState(() => {
    try {
      const stored = localStorage.getItem('ai_transformation_analysis_data');
      return stored ? JSON.parse(stored) : null;
    } catch (error) {
      return null;
    }
  });
  const [loading, setLoading] = useState(false);

  // Auto-clear loading state when analysisData is set
  useEffect(() => {
    if (analysisData) {
      console.log('Analysis data received in App, clearing loading state');
      setLoading(false);
      localStorage.setItem('ai_transformation_analysis_data', JSON.stringify(analysisData));
    } else {
      localStorage.removeItem('ai_transformation_analysis_data');
    }
  }, [analysisData]);

  // Runtime safeguard: force high-contrast inline styles for known faint elements
  useEffect(() => {
    const forceHighContrast = () => {
      const walker = Array.from(document.querySelectorAll('*'));
      walker.forEach((el) => {
        try {
          const txt = (el.innerText || '').trim();
          if (!txt) return;
          if (/AI RECOMMENDATION|RECOMMENDED FOR AI AUTOMATION|RECOMMENDATION #/i.test(txt)) {
            el.style.color = '#0f172a';
            el.style.backgroundColor = el.style.backgroundColor || '#ffffff';
            el.style.fontWeight = '700';
            el.style.opacity = '1';
            el.style.textAlign = 'left';
          }
        } catch (e) {
          // ignore cross-origin or read-only nodes
        }
      });
    };

    // Run once on mount and after small delay to catch late-rendered content
    forceHighContrast();
    const t = setTimeout(forceHighContrast, 800);
    return () => clearTimeout(t);
  }, []);

  return (
    <Router>
      <div className="app">
        <Navbar />
        <div className="main-content">
          <ToastContainer
            position="top-right"
            autoClose={5000}
            hideProgressBar={false}
            newestOnTop={false}
            closeOnClick
            rtl={false}
            pauseOnFocusLoss
            draggable
            pauseOnHover
          />
          
          <Routes>
            <Route 
              path="/" 
              element={
                <Dashboard 
                  analysisData={analysisData}
                  setAnalysisData={setAnalysisData}
                  loading={loading}
                  setLoading={setLoading}
                />
              } 
            />
            <Route 
              path="/workflow-analysis" 
              element={
                <WorkflowAnalysis 
                  analysisData={analysisData}
                  loading={loading}
                />
              } 
            />
            <Route 
              path="/enhanced-workflow-analysis" 
              element={
                <EnhancedWorkflowAnalysis 
                  analysisData={analysisData}
                  loading={loading}
                />
              } 
            />
            <Route 
              path="/opportunities" 
              element={
                <OpportunitiesDetail 
                  analysisData={analysisData}
                  loading={loading}
                />
              } 
            />
            <Route 
              path="/roi" 
              element={
                <ROIAnalysis 
                  analysisData={analysisData}
                  loading={loading}
                />
              } 
            />
            <Route 
              path="/implementation" 
              element={
                <ImplementationGuide 
                  analysisData={analysisData}
                  loading={loading}
                />
              } 
            />
            <Route 
              path="/security-dashboard"
              element={
                <SecurityDashboard />
              }
            />
          </Routes>
        </div>
      </div>
    </Router>
  );
}

export default App;
