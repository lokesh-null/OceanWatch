import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import LeftSidebar from '@/components/LeftSidebar';
import styles from './MainLayout.module.css';

const MainLayout = () => {
  const [isSidebarCollapsed, setSidebarCollapsed] = useState(false);

  const toggleSidebar = () => {
    setSidebarCollapsed(!isSidebarCollapsed);
  };

  return (
    <div className={`${styles.mainLayout} ${isSidebarCollapsed ? styles.collapsed : ''}`}>
      <div className={styles.sidebarContainer}>
        <LeftSidebar 
          isCollapsed={isSidebarCollapsed} 
          toggleSidebar={toggleSidebar} 
        />
      </div>
      <div className={styles.contentContainer}>
        <Outlet />
      </div>
    </div>
  );
};

export default MainLayout;