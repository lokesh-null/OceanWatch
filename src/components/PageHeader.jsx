// src/components/PageHeader.jsx
import React from 'react';
import { Link } from 'react-router-dom';
import styles from './PageHeader.module.css';
import { FaArrowLeft } from 'react-icons/fa';

const PageHeader = ({ title, subtitle, icon }) => {
  return (
    <div className={styles.headerContainer}>
      <Link to="/" className={styles.backButton}>
        <FaArrowLeft />
        <span>Back to Home</span>
      </Link>
      <div className={styles.titleGroup}>
        <div className={styles.icon}>{icon}</div>
        <h1>{title}</h1>
      </div>
      {subtitle && <p className={styles.subtitle}>{subtitle}</p>}
    </div>
  );
};

export default PageHeader;