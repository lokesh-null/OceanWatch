import React, { useState, useEffect } from 'react';
import styles from './HomePage.module.css';

import LeftSidebar from '../components/LeftSidebar';
import RightSidebar from '../components/RightSidebar';
import ReportCard from '../components/ReportCard';
import HighlightsBar from '../components/HighlightsBar';

const HomePage = () => {
  // 1. Create state to hold the reports fetched from the API
  const [reports, setReports] = useState([]);
  // Create a state to know when the data is being loaded
  const [isLoading, setIsLoading] = useState(true);

  // 2. Use useEffect to fetch data when the component mounts
  useEffect(() => {
    const fetchReports = async () => {
      try {
        // Fetch data from our json-server
        const response = await fetch('http://localhost:3001/reports');
        const data = await response.json();
        setReports(data); // Store the fetched data in state
      } catch (error) {
        console.error("Failed to fetch reports:", error);
      } finally {
        setIsLoading(false); // Set loading to false after fetch is complete
      }
    };

    fetchReports();
  }, []); // The empty array [] means this effect runs only once when the component is first rendered

  return (
    <div className={`${styles.homeGrid} page-fade-in`}>
      <nav className={styles.leftSidebar}>
        <LeftSidebar />
      </nav>
      
      <main className={styles.mainFeed}>
        <HighlightsBar />

        {isLoading ? (
          <div className={styles.loadingMessage}>Loading reports...</div>
        ) : (
          // The second argument in .map() is the index
          reports.map((report, index) => (
            <ReportCard 
              key={report.id}
              // Pass the index as a prop
              index={index} 
              username={report.username}
              description={report.description}
              location={report.location}
              imageUrl={report.imageUrl}
            />
          ))
        )}
      </main>

      <aside className={styles.rightSidebar}>
        <RightSidebar />
      </aside>
    </div>
  );
};

export default HomePage;