import React from 'react';

/**
 * @component Header
 * @description Main dashboard branding and project selection.
 */
const Header = ({ currentProject, setProject }) => {
  return (
    <header className="header">
      <div className="brand">
        <div className="brand-dot"></div>
        Zorza Engineering Updates System - ZEUS
      </div>

      <div className="project-display">
        <span className="project-name">{currentProject?.name}</span>
        <span className="project-tag">{currentProject?.tag}</span>
      </div>

      <div className="project-selector">
        <button className={`proj-btn ${currentProject?.name.startsWith('AURORA') ? 'active' : ''}`} onClick={() => setProject('AURORA')}>AURORA</button>
        <button className={`proj-btn ${currentProject?.name.startsWith('ORZEŁ') ? 'active' : ''}`} onClick={() => setProject('ORZEŁ 7')}>ORZEŁ 7</button>
        <button className={`proj-btn ${currentProject?.name.startsWith('ZEUS') ? 'active' : ''}`} onClick={() => setProject('ZEUS PRIME')}>ZEUS PRIME</button>
      </div>

      <div className="mission-clock">
        SYS_TIME: {new Date().toISOString().substring(11, 19)} UTC
      </div>
    </header>
  );
};

export default Header;
