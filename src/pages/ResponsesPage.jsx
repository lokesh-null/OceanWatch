// src/pages/ResponsesPage.jsx
import React, { useState, useEffect } from 'react';
import styles from './ResponsesPage.module.css';
import PageHeader from '../components/PageHeader';
import { FaHistory, FaCheckCircle, FaSpinner, FaTruck } from 'react-icons/fa';

const statusConfig = {
  dispatched: { icon: <FaTruck />, style: styles.dispatched },
  'on-site': { icon: <FaSpinner className={styles.spinning} />, style: styles.onSite },
  resolved: { icon: <FaCheckCircle />, style: styles.resolved },
};

const ResponsesPage = () => {
  const [responses, setResponses] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Fetch logic
    const fetchResponses = async () => {
      try {
        const response = await fetch('http://localhost:3001/responses');
        const data = await response.json();
        setResponses(data);
      } catch (error) {
        console.error("Failed to fetch responses:", error);
      } finally {
        setIsLoading(false);
      }
    };
    fetchResponses();
  }, []);

  return (
    <div className={styles.pageContainer}>
      <PageHeader title="Response History" icon={<FaHistory />} />
      <div className={styles.timeline}>
        {isLoading ? (
          <p>Loading history...</p>
        ) : (
          responses.map(response => {
            const config = statusConfig[response.status] || {};
            return (
              <div key={response.id} className={styles.timelineItem}>
                <div className={`${styles.timelineIcon} ${config.style}`}>
                  {config.icon}
                </div>
                <div className={styles.timelineContent}>
                  <h3>{response.reportTitle}</h3>
                  <p>Forwarded to: <strong>{response.forwardedTo}</strong></p>
                  <div className={styles.meta}>
                    <span className={`${styles.statusBadge} ${config.style}`}>{response.status}</span>
                    <span className={styles.timestamp}>{new Date(response.timestamp).toLocaleString()}</span>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};

export default ResponsesPage;