import React, { useState, useEffect } from 'react';
import styles from './MyWorkPage.module.css';
import { FaTasks } from 'react-icons/fa';
import PageHeader from '../components/PageHeader';
const MyWorkPage = () => {
  const [tasks, setTasks] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [activeFilter, setActiveFilter] = useState('all');

  useEffect(() => {
    const fetchTasks = async () => {
      try {
        const response = await fetch('http://localhost:3001/my_work_reports');
        const data = await response.json();
        setTasks(data);
      } catch (error) {
        console.error("Failed to fetch tasks:", error);
      } finally {
        setIsLoading(false);
      }
    };
    fetchTasks();
  }, []);

  const filteredTasks = tasks.filter(task => {
    if (activeFilter === 'all') return true;
    return task.status === activeFilter;
  });

  const getStatusClass = (status) => {
    if (status === 'new') return styles.statusNew;
    if (status === 'pending') return styles.statusPending;
    if (status === 'finished') return styles.statusFinished;
    return '';
  };

  return (
    <div className={styles.pageContainer}>
      <PageHeader title="My Work" icon={<FaTasks />} />
      <div className={styles.filterGroup}>
        <button 
          onClick={() => setActiveFilter('all')}
          className={activeFilter === 'all' ? styles.activeFilter : ''}
        >All</button>
        <button 
          onClick={() => setActiveFilter('new')}
          className={activeFilter === 'new' ? styles.activeFilter : ''}
        >New</button>
        <button 
          onClick={() => setActiveFilter('pending')}
          className={activeFilter === 'pending' ? styles.activeFilter : ''}
        >Pending</button>
        <button 
          onClick={() => setActiveFilter('finished')}
          className={activeFilter === 'finished' ? styles.activeFilter : ''}
        >Finished</button>
      </div>
      <div className={styles.taskList}>
        {isLoading ? (
          <p>Loading tasks...</p>
        ) : (
          filteredTasks.map(task => (
            <div key={task.id} className={`${styles.taskItem} ${getStatusClass(task.status)}`}>
              <div className={styles.taskInfo}>
                <h3>{task.title}</h3>
                <p>Assigned by: {task.assignedBy} on {task.dateAssigned}</p>
              </div>
              <div className={`${styles.taskStatus} ${getStatusClass(task.status)}`}>
                {task.status}
              </div>
            </div>
          ))
        )}
        {!isLoading && filteredTasks.length === 0 && (
            <p className={styles.noTasks}>No tasks match the current filter.</p>
        )}
      </div>
    </div>
  );
};

export default MyWorkPage;