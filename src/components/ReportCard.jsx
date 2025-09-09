import React, { useState } from 'react';
import styles from './ReportCard.module.css';
import { 
  FaRegPaperPlane, FaRetweet, FaCheckCircle, FaComment, 
  FaExclamationTriangle, FaShare, FaBan 
} from 'react-icons/fa';

const ReportCard = ({ username, description, location, imageUrl, index }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const handleValidateClick = () => {
    setIsExpanded(!isExpanded);
  };

  return (
    <article 
      className={styles.card} 
      style={{ animationDelay: `${index * 100}ms` }}
    >
      <header className={styles.header}>
        <div className={styles.userInfo}>
            <div className={styles.avatar}></div>
            <span className={styles.username}>{username}</span>
        </div>
      </header>
      <div className={styles.media}>
        <img src={imageUrl} alt={`Hazard report by ${username}`} />
      </div>
      <div className={styles.content}>
        <p className={styles.description}>{description}</p>
        <p className={styles.location}>Location: {location}</p>
      </div>
      <footer className={styles.actions}>
        <button className={styles.actionButton} title="Repost"><FaRetweet /></button>
        <button className={styles.actionButton} title="Comment"><FaComment /></button>
        <button className={styles.actionButton} title="Forward to Response Team"><FaRegPaperPlane /></button>
        <button 
          className={`${styles.actionButton} ${styles.validateButton}`} 
          title="Validate"
          onClick={handleValidateClick}
        >
            <FaCheckCircle /> <span>Validate</span>
        </button>
      </footer>
      {isExpanded && (
        <div className={styles.expandedView}>
          <div className={styles.expandedDetails}>
            <h4>Full Report Details</h4>
            <p>{description}</p>
            <div className={styles.mapPlaceholder}>
              Map View for {location}
            </div>
          </div>
          <div className={styles.validationActions}>
            <div className={styles.dangerLevel}>
              <label htmlFor={`danger-level-${username}`}>Set Danger Level:</label>
              <select id={`danger-level-${username}`} className={styles.dangerSelect}>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>
            <div className={styles.actionButtonsContainer}>
              <button className={styles.expandedActionButton}>
                <FaShare /> Forward
              </button>
              <button className={`${styles.expandedActionButton} ${styles.blockButton}`}>
                <FaBan /> Block as Fake
              </button>
              <button className={`${styles.expandedActionButton} ${styles.confirmButton}`}>
                <FaExclamationTriangle /> Confirm & Alert
              </button>
            </div>
          </div>
        </div>
      )}
    </article>
  );
};

export default ReportCard;