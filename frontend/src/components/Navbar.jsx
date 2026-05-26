import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Menu, X } from 'lucide-react';
import './Navbar.css';

const Navbar = () => {
  const [isOpen, setIsOpen] = React.useState(false);
  const location = useLocation();

  const menuItems = [
    { label: 'Dashboard', path: '/' },
    { label: 'Workflow Analysis', path: '/workflow-analysis' },
    { label: 'Opportunities', path: '/opportunities' },
    { label: 'ROI Analysis', path: '/roi' },
    { label: 'Implementation', path: '/implementation' },
    { label: 'Enhanced Analysis', path: '/enhanced-workflow-analysis' },
    { label: 'Security', path: '/security-dashboard' }
  ];

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/" className="logo">
          <div className="logo-icon">🚀</div>
          <div className="logo-text">
            <div className="logo-main">AI Transformation Advisor</div>
            <div className="logo-sub">Enterprise AI Adoption Platform</div>
          </div>
        </Link>

        <div className={`nav-menu ${isOpen ? 'active' : ''}`}>
          {menuItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`nav-link ${location.pathname === item.path ? 'active' : ''}`}
              onClick={() => setIsOpen(false)}
            >
              {item.label}
            </Link>
          ))}
        </div>

        <button
          className="mobile-toggle"
          onClick={() => setIsOpen(!isOpen)}
        >
          {isOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>
    </nav>
  );
};

export default Navbar;
