import React, { useState, useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import { FaMoon, FaSun } from 'react-icons/fa';

const App = () => {
  const [theme, setTheme] = useState(() => {
    const savedTheme = localStorage.getItem('theme');
    // Default to dark theme if nothing is saved
    return savedTheme || 'dark'; 
  });

  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
    localStorage.setItem('theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prevTheme) => (prevTheme === 'light' ? 'dark' : 'light'));
  };

  return (
    <>
      <button 
        onClick={toggleTheme} 
        style={{ 
          position: 'fixed', 
          top: '18px', 
          right: '10px', 
          zIndex: 1000,
          background: 'var(--color-card-bg)',
          color: 'var(--color-text-primary)',
          border: `1px solid var(--color-border)`,
          padding: '10px',
          borderRadius: '50%',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          width: '40px',
          height: '40px',
          fontSize: '18px',
          transition: 'all 0.3s ease'
        }}
        title="Toggle Theme"
      >
        {theme === 'light' ? <FaMoon /> : <FaSun />}
      </button>
      <Outlet />
    </>
  );
};

export default App;