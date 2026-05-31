import React from 'react';
import styles from './RightSidebar.module.css';
import { GoVerified } from 'react-icons/go';

const RightSidebar = () => {
    return (
        <div className={styles.sidebarWrapper}>
            <div className={styles.profileCard}>
                <div className={styles.profileAvatar}></div>
                <div className={styles.profileInfo}>
                    <span className={styles.profileName}>
                        Coastal Authority <GoVerified className={styles.verifiedBadge} />
                    </span>
                    <span className={styles.profileHandle}>@chennai_coastal_auth</span>
                </div>
            </div>
            <div className={styles.statsCard}>
                <div className={styles.statItem}>
                    <span className={styles.statValue}>12</span>
                    <span className={styles.statLabel}>Active Hazards</span>
                </div>
                <div className={styles.statItem}>
                    <span className={styles.statValue}>45</span>
                    <span className={styles.statLabel}>Pending Reports</span>
                </div>
                 <div className={styles.statItem}>
                    <span className={styles.statValue}>218</span>
                    <span className={styles.statLabel}>Tasks Completed</span>
                </div>
            </div>
            <div className={styles.globalFeedCard}>
                <h3 className={styles.cardTitle}>Global Hazard Feed</h3>
                <ul className={styles.hazardList}>
                    <li className={styles.hazardItem}>
                        <span className={`${styles.dangerIndicator} ${styles.high}`}></span>
                        <span>Algae Bloom - High Alert</span>
                    </li>
                    <li className={styles.hazardItem}>
                        <span className={`${styles.dangerIndicator} ${styles.medium}`}></span>
                        <span>Debris Field - Medium</span>
                    </li>
                    <li className={styles.hazardItem}>
                        <span className={`${styles.dangerIndicator} ${styles.low}`}></span>
                        <span>Minor Slick - Low</span>
                    </li>
                </ul>
            </div>
        </div>
    );
};

export default RightSidebar;