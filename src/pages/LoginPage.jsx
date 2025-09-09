import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import styles from './LoginPage.module.css';
import { FcGoogle } from 'react-icons/fc';
import { FaUserAlt, FaLock } from 'react-icons/fa';
// NO LONGER IMPORTING THE LOGO

const LoginPage = () => {
  // ... state and handlers are the same ...
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const handleLogin = (e) => {
    e.preventDefault();
    console.log({ email, password });
  };
  
  return (
    <div className={styles.pageWrapper}>
      <div className={styles.contentWrapper}>
        <main className={styles.loginCard}>
          <div className={styles.logoContainer}>
            {/* Use a direct public path for the logo */}
            <img src="/images/oceanwatch-logo.png" alt="OceanWatch Logo" className={styles.logo} />
          </div>
          {/* ... The rest of the JSX is unchanged ... */}
          <form onSubmit={handleLogin} className={styles.form}>
            <div className={styles.inputGroup}>
              <FaUserAlt className={styles.inputIcon} />
              <input type="text" placeholder="Email or Phone" className={styles.inputField} value={email} onChange={(e) => setEmail(e.target.value)} required />
            </div>
            <div className={styles.inputGroup}>
              <FaLock className={styles.inputIcon} />
              <input type="password" placeholder="Password" className={styles.inputField} value={password} onChange={(e) => setPassword(e.target.value)} required />
            </div>
            <button type="submit" className={styles.loginButton}>Log In</button>
          </form>
          <div className={styles.divider}><div className={styles.dividerLine}></div><span className={styles.dividerText}>OR</span><div className={styles.dividerLine}></div></div>
          <button type="button" className={styles.googleButton}><FcGoogle className={styles.googleIcon} /><span>Log in with Google</span></button>
          <a href="#" className={styles.forgotPassword}>Forgot password?</a>
        </main>
        <footer className={styles.signupCard}><p>Don't have an account? <Link to="/signup" className={styles.signupLink}>Sign up</Link></p></footer>
        <div className={styles.footerLinks}>
          <Link to="/about" className={styles.footerLink}>About</Link>
          <Link to="/data-sources" className={styles.footerLink}>Data Sources</Link>
          <Link to="/terms" className={styles.footerLink}>Terms & Privacy</Link>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;