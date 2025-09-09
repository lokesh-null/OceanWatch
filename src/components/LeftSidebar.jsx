import React from 'react';
import { NavLink } from 'react-router-dom';
import styles from './LeftSidebar.module.css';
import { FaHome, FaHistory, FaBell, FaTasks, FaPlusCircle, FaShieldAlt, FaUser, FaCog, FaSignOutAlt } from 'react-icons/fa';
// NO LONGER IMPORTING THE LOGO

const LeftSidebar = () => {
  return (
    <div className={styles.sidebarWrapper}>
        <div className={styles.logoContainer}>
            {/* Use a direct public path for the logo */}
            <img src="/images/oceanwatch-logo.png" alt="OceanWatch Logo" className={styles.logo} />
        </div>
        {/* ... The rest of the JSX is unchanged ... */}
        <div className={styles.navLinks}>
            <NavLink to="/" className={({ isActive }) => isActive ? `${styles.navLink} ${styles.active}` : styles.navLink}><FaHome /><span>Home</span></NavLink>
            <NavLink to="/responses" className={({ isActive }) => isActive ? `${styles.navLink} ${styles.active}` : styles.navLink}><FaHistory /><span>Responses</span></NavLink>
            <NavLink to="/alerts" className={({ isActive }) => isActive ? `${styles.navLink} ${styles.active}` : styles.navLink}><FaBell /><span>Alerts</span></NavLink>
            <NavLink to="/my-work" className={({ isActive }) => isActive ? `${styles.navLink} ${styles.active}` : styles.navLink}><FaTasks /><span>My Work</span></NavLink>
            <NavLink to="/create-report" className={({ isActive }) => isActive ? `${styles.navLink} ${styles.active}` : styles.navLink}><FaPlusCircle /><span>Create Report</span></NavLink>
            <NavLink to="/precautions" className={({ isActive }) => isActive ? `${styles.navLink} ${styles.active}` : styles.navLink}><FaShieldAlt /><span>Precautions</span></NavLink>
        </div>
        <div className={styles.userActions}>
             <NavLink to="/profile" className={({ isActive }) => isActive ? `${styles.navLink} ${styles.active}` : styles.navLink}><FaUser /><span>Profile</span></NavLink>
             <NavLink to="/settings" className={({ isActive }) => isActive ? `${styles.navLink} ${styles.active}` : styles.navLink}><FaCog /><span>Settings</span></NavLink>
            <a href="/login" className={styles.navLink}><FaSignOutAlt /><span>Logout</span></a>
        </div>
    </div>
  );
};

export default LeftSidebar;