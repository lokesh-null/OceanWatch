// src/pages/CreateReportPage.jsx

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './CreateReportPage.module.css';
import { FaFileUpload, FaMapMarkerAlt, FaPencilAlt, FaPlusCircle } from 'react-icons/fa';
import PageHeader from '../components/PageHeader';

const CreateReportPage = () => {
  // State management for each form field
  const [location, setLocation] = useState('');
  const [description, setDescription] = useState('');
  const [dangerLevel, setDangerLevel] = useState('low');
  const [mediaFile, setMediaFile] = useState(null);

  // Hook for programmatic navigation
  const navigate = useNavigate();

  // Function to handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();

    // Create the new report object to send to the API
    const newReport = {
      username: 'Coastal Authority', // This would be dynamic in a real auth system
      imageUrl: '/images/placeholder-hazard.jpg', // Using a placeholder for now
      description: description,
      location: location,
      // Note: We are not handling the actual file upload, just the data
    };

    try {
      // Send the data to the json-server using a POST request
      const response = await fetch('http://localhost:3001/reports', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(newReport),
      });

      if (response.ok) {
        alert('Report submitted successfully!');
        // If the submission is successful, navigate the user back to the home page
        navigate('/'); 
      } else {
        alert('Failed to submit report. Please try again.');
      }
    } catch (error) {
      console.error('Error submitting report:', error);
      alert('An error occurred while submitting the report.');
    }
  };

  return (
    <div className={styles.pageContainer}>
      <div className={styles.formCard}>
        {/* The reusable PageHeader component */}
        <PageHeader 
          title="Create New Report" 
          subtitle="Fill in the details below to submit a new report as an authority."
          icon={<FaPlusCircle />}
        />

        <form onSubmit={handleSubmit} className={styles.form}>
          
          <div className={styles.inputGroup}>
            <label htmlFor="location"><FaMapMarkerAlt /> Location</label>
            <input
              id="location"
              type="text"
              placeholder="e.g., 13.0827° N, 80.2707° E - Chennai Port"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              required
            />
          </div>

          <div className={styles.inputGroup}>
            <label htmlFor="description"><FaPencilAlt /> Description</label>
            <textarea
              id="description"
              placeholder="Provide a detailed description of the hazard..."
              rows="6"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              required
            ></textarea>
          </div>

          <div className={styles.inputGroup}>
            <label htmlFor="dangerLevel">Initial Danger Level</label>
            <select
              id="dangerLevel"
              value={dangerLevel}
              onChange={(e) => setDangerLevel(e.target.value)}
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>

          <div className={styles.inputGroup}>
            <label htmlFor="mediaFile"><FaFileUpload /> Upload Media (Photo/Video)</label>
            <div className={styles.fileInputContainer}>
              <input
                id="mediaFile"
                type="file"
                // Note: This only captures the file info, doesn't upload it
                onChange={(e) => setMediaFile(e.target.files[0])}
                className={styles.fileInput}
              />
              <span className={styles.fileInputLabel}>
                {mediaFile ? mediaFile.name : 'Choose a file...'}
              </span>
            </div>
          </div>
          
          <button type="submit" className={styles.submitButton}>Submit Report</button>

        </form>
      </div>
    </div>
  );
};

export default CreateReportPage;