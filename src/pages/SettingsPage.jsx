// src/pages/SettingsPage.jsx
import React, { useState } from 'react';
import styles from './SettingsPage.module.css';
import PageHeader from '../components/PageHeader';
import { FaCog, FaUser, FaShieldAlt, FaBell } from 'react-icons/fa';

const SettingsPage = () => {
  const [activeTab, setActiveTab] = useState('general');

  return (
    <div className={styles.pageContainer}>
      <PageHeader title="Settings" icon={<FaCog />} />

      <div className={styles.settingsLayout}>
        {/* Settings Navigation */}
        <div className={styles.settingsNav}>
          <button 
            onClick={() => setActiveTab('general')} 
            className={activeTab === 'general' ? styles.activeTab : ''}
          >
            <FaUser /> General
          </button>
          <button 
            onClick={() => setActiveTab('security')} 
            className={activeTab === 'security' ? styles.activeTab : ''}
          >
            <FaShieldAlt /> Security
          </button>
          <button 
            onClick={() => setActiveTab('notifications')} 
            className={activeTab === 'notifications' ? styles.activeTab : ''}
          >
            <FaBell /> Notifications
          </button>
        </div>

        {/* Settings Content */}
        <div className={styles.settingsContent}>
          {activeTab === 'general' && (
            <div>
              <h3>General Settings</h3>
              <p>Update your language and interface preferences.</p>
              {/* Add your general settings components here */}
            </div>
          )}
          {activeTab === 'security' && (
            <div>
              <h3>Security Settings</h3>
              <p>Manage your password and two-factor authentication.</p>
              {/* Add your security settings components here */}
            </div>
          )}
          {activeTab === 'notifications' && (
            <div>
              <h3>Notification Settings</h3>
              <p>Choose how you want to be notified.</p>
              {/* Add your notification settings components here */}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;