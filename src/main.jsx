import React from 'react';
import ReactDOM from 'react-dom/client';
import { createBrowserRouter, RouterProvider } from 'react-router-dom';

import './index.css';
import App from './App';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import CreateReportPage from './pages/CreateReportPage';
import MyWorkPage from './pages/MyWorkPage';
import ProfilePage from './pages/ProfilePage'; 
import SettingsPage from './pages/SettingsPage';
import AlertsPage from './pages/AlertsPage';
import ResponsesPage from './pages/ResponsesPage';
import PrecautionsPage from './pages/PrecautionsPage';

const router = createBrowserRouter([
  {
    path: "/",
    element: <App />,
    children: [
      {
        index: true,
        element: <HomePage />,
      },
      {
        path: "/login",
        element: <LoginPage />,
      },
      {
        path: "/create-report",
        element: <CreateReportPage />,
      },
      {
        path: "/my-work",
        element: <MyWorkPage />,
      },
      {
        path: "/profile", // 2. Add route
        element: <ProfilePage />,
      },
      {
        path: "/settings", // 2. Add route
        element: <SettingsPage />,
      },
      {
        path: "/alerts", // 2. Add route
        element: <AlertsPage />,
      },
      {
        path: "/responses", // 2. Add route
        element: <ResponsesPage />,
      },
      {
        path: "/precautions", // 2. Add route
        element: <PrecautionsPage />,
      },
    ],
  },
]);

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>
);