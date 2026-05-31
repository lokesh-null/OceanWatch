// src/pages/PrecautionsPage.jsx
import React, { useState, useEffect } from 'react';
import styles from './PrecautionsPage.module.css';
import PageHeader from '../components/PageHeader';
import { FaShieldAlt, FaChevronDown } from 'react-icons/fa';

const AccordionItem = ({ item, isOpen, onClick }) => {
  return (
    <div className={styles.accordionItem}>
      <button className={styles.accordionHeader} onClick={onClick}>
        <span>{item.hazardType}</span>
        <FaChevronDown className={`${styles.chevron} ${isOpen ? styles.open : ''}`} />
      </button>
      {isOpen && (
        <div className={styles.accordionContent}>
          <ul>
            {item.guidelines.map((line, index) => (
              <li key={index}>{line}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

const PrecautionsPage = () => {
  const [precautions, setPrecautions] = useState([]);
  const [openItem, setOpenItem] = useState(null); // State to track the open accordion item

  useEffect(() => {
    // Fetch logic
    const fetchPrecautions = async () => {
      try {
        const response = await fetch('http://localhost:3001/precautions');
        const data = await response.json();
        setPrecautions(data);
      } catch (error) { console.error("Failed to fetch precautions:", error); }
    };
    fetchPrecautions();
  }, []);

  const handleAccordionClick = (id) => {
    setOpenItem(openItem === id ? null : id); // Toggle open/closed
  };

  return (
    <div className={styles.pageContainer}>
      <PageHeader title="Safety Precautions" icon={<FaShieldAlt />} />
      <div className={styles.accordion}>
        {precautions.map(item => (
          <AccordionItem 
            key={item.id}
            item={item}
            isOpen={openItem === item.id}
            onClick={() => handleAccordionClick(item.id)}
          />
        ))}
      </div>
    </div>
  );
};

export default PrecautionsPage;