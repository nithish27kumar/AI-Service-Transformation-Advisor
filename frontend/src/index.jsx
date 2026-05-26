import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

// Ignore noisy browser ResizeObserver warnings that can trigger CRA's overlay.
const isResizeObserverWarning = (message = '') =>
  message.includes('ResizeObserver loop completed with undelivered notifications') ||
  message.includes('ResizeObserver loop limit exceeded');

window.addEventListener('error', (event) => {
  if (isResizeObserverWarning(event.message || '')) {
    event.stopImmediatePropagation();
  }
});

window.addEventListener('unhandledrejection', (event) => {
  const reasonMessage = event?.reason?.message || String(event?.reason || '');
  if (isResizeObserverWarning(reasonMessage)) {
    event.preventDefault();
  }
});

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
