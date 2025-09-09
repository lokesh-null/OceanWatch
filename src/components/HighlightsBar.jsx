import React from 'react';
import styles from './HighlightsBar.module.css';
import { mockHighlights } from '../utils/mockData';

const HighlightsBar = () => {
  const handleHighlightClick = (reportId) => {
    console.log(`Highlight clicked! Should open report with ID: ${reportId}`);
  };

  return (
    <div className={styles.highlightsContainer}>
      {mockHighlights.map((highlight) => (
        <div key={highlight.id} className={styles.highlightItem}>
          <button 
            className={styles.highlightButton} 
            onClick={() => handleHighlightClick(highlight.reportId)}
          >
            <div className={styles.highlightRing}>
              <img 
                src={highlight.thumbnail} 
                alt={`Report from ${highlight.source}`} 
                className={styles.highlightImage} 
              />
            </div>
          </button>
          <span className={styles.sourceText}>{highlight.source}</span>
        </div>
      ))}
    </div>
  );
};

export default HighlightsBar;