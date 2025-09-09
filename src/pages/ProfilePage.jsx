// src/pages/ProfilePage.jsx
import React, { useState, useEffect } from 'react';
import styles from './ProfilePage.module.css';
import PageHeader from '../components/PageHeader';
import { 
  FaUserCircle, FaEnvelope, FaPhone, FaBuilding, FaChartBar, 
  FaEdit, FaShieldAlt, FaFileAlt, FaCheck, FaExclamationCircle, FaTasks 
} from 'react-icons/fa';

const ProfilePage = () => {
  const [profile, setProfile] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null); // 1. New state to hold any errors

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const response = await fetch('http://localhost:3001/profile');
        // Check for server-side errors (e.g., 404 Not Found)
        if (!response.ok) {
          throw new Error(`HTTP error! Status: ${response.status}`);
        }
        const data = await response.json();
        setProfile(data);
      } catch (e) {
        // Catch any network errors or thrown errors
        console.error("Failed to fetch profile:", e);
        setError(e.message); // Store the error message in state
      } finally {
        // This runs whether the fetch succeeded or failed
        setIsLoading(false);
      }
    };
    fetchProfile();
  }, []); // Empty array ensures this runs only once on mount

  // 2. Render a loading message while waiting for the API
  if (isLoading) {
    return <div className={styles.message}>Loading Profile...</div>;
  }

  // 3. Render an error message if the fetch failed
  if (error) {
    return <div className={styles.message}>Error: {error}. Could not load profile data. Please ensure the API server is running.</div>;
  }
  
  // 4. Render a message if the fetch succeeded but returned no data
  if (!profile) {
    return <div className={styles.message}>No profile data found.</div>;
  }

  // 5. SUCCESS: If we get here, we have data and can safely render it
  const recentActivity = [
    { id: 1, icon: <FaCheck />, text: "Validated Report #203 - Algae Bloom", time: "2 hours ago" },
    { id: 2, icon: <FaFileAlt />, text: "Filed New Report: Unidentified Substance", time: "8 hours ago" },
    { id: 3, icon: <FaExclamationCircle />, text: "Flagged Report #199 as fake", time: "1 day ago" },
  ];

  return (
    <div className={styles.pageContainer}>
      <PageHeader title="My Profile" icon={<FaUserCircle />} />
      <div className={styles.profileGrid}>
        <div className={styles.profileIdentityCard}>
          <div className={styles.avatarGlow}>
            <img src={profile.avatarUrl} alt={profile.name} className={styles.avatar} />
          </div>
          <h2 className={styles.name}>{profile.name}</h2>
          <p className={styles.role}>{profile.role}</p>
          <div className={styles.status}><span className={styles.statusIndicator}></span>Online</div>
          <div className={styles.profileActions}>
            <button className={styles.actionButton}><FaEdit /> Edit Profile</button>
            <button className={styles.actionButton}><FaShieldAlt /> Security Settings</button>
          </div>
        </div>
        <div className={styles.detailsContainer}>
          <div className={styles.statsGrid}>
            <div className={styles.statCard}>
              <FaFileAlt className={styles.statIcon} />
              <span className={styles.statValue}>{profile.stats.reportsFiled}</span>
              <span className={styles.statLabel}>Reports Filed</span>
            </div>
            <div className={styles.statCard}>
              <FaCheck className={styles.statIcon} />
              <span className={styles.statValue}>{profile.stats.reportsValidated}</span>
              <span className={styles.statLabel}>Validated</span>
            </div>
            <div className={styles.statCard}>
              <FaTasks className={styles.statIcon} />
              <span className={styles.statValue}>{profile.stats.activeTasks}</span>
              <span className={styles.statLabel}>Active Tasks</span>
            </div>
          </div>
          <div className={styles.activityCard}>
            <h3>Recent Activity</h3>
            <ul className={styles.activityList}>
              {recentActivity.map(activity => (
                <li key={activity.id} className={styles.activityItem}>
                  <div className={styles.activityIcon}>{activity.icon}</div>
                  <div className={styles.activityText}><p>{activity.text}</p><span>{activity.time}</span></div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProfilePage;