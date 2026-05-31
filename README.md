<p align="center">
  <img src="public/images/oceanwatch-logo.png" alt="OceanWatch Logo" width="120" />
</p>

<h1 align="center">🌊 OceanWatch</h1>

<p align="center">
  <strong>AI-Powered Crowdsourcing Platform for Ocean Hazard Reporting & Rapid Response</strong>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#tech-stack">Tech Stack</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#getting-started">Getting Started</a> •
  <a href="#project-structure">Project Structure</a> •
  <a href="#contributing">Contributing</a> •
  <a href="#license">License</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/React-18.3-61DAFB?style=for-the-badge&logo=react&logoColor=white" alt="React" />
  <img src="https://img.shields.io/badge/Vite-5.3-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/Framer_Motion-12.x-FF0055?style=for-the-badge&logo=framer&logoColor=white" alt="Framer Motion" />
  <img src="https://img.shields.io/badge/CSS_Modules-Scoped-1572B6?style=for-the-badge&logo=css3&logoColor=white" alt="CSS Modules" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License" />
</p>

---

## 📋 Overview

**OceanWatch** is a full-featured, production-ready web application that empowers citizens and coastal authorities to collaboratively detect, report, and respond to ocean-related hazards in real time.

The platform bridges the gap between everyday citizens who spot dangers like oil spills, algae blooms, or marine debris, and the official response teams who need to act fast. Reports are submitted with geolocation data, analyzed with severity classification, and routed to the appropriate authority teams — transforming passive observation into active safeguarding of our oceans.

> 🎯 **Built as a showcase project** demonstrating modern frontend architecture, component-driven design, theming systems, and RESTful API integration.

---

## ✨ Features

### 🏠 Dashboard & Feed
- **Real-time hazard feed** displaying citizen-reported incidents with location data
- **Global hazard overview** sidebar with live stats (active hazards, pending reports, completed tasks)
- **Highlights bar** for trending/urgent reports

### 📝 Hazard Reporting
- **Report creation form** with location coordinates, hazard description, danger level classification, and media upload
- **POST integration** with JSON Server for persistent data storage
- Automatic routing back to the feed after successful submission

### 🔔 Alerts System
- **Severity-classified alerts** — Critical (🔴), High (🟠), Moderate (🟡)
- Distinct visual indicators with dedicated icons (Biohazard, Warning, Info)
- Real-time alert feed with timestamps and geolocation data

### 📜 Response Tracking
- **Timeline-style response history** showing dispatched, on-site, and resolved statuses
- Visual status progression with animated spinners for active responses
- Response routing information (forwarded-to details)

### 📋 Task Management (My Work)
- **Filterable task board** — All / New / Pending / Finished
- Task assignment tracking (System-assigned vs HQ-assigned)
- Status-coded visual indicators for each task state

### 🛡️ Safety Precautions
- **Interactive accordion** component for hazard-specific safety guidelines
- Covers Oil Spills, Harmful Algae Blooms (Red Tides), and Marine Debris
- Expandable/collapsible sections with smooth animations

### 👤 User Profile
- **Profile dashboard** with identity card, avatar, role, and department info
- **Stats overview** — Reports Filed, Reports Validated, Active Tasks
- **Recent activity log** with timestamped entries

### 🎨 Theming & UX
- **Dark/Light mode toggle** with `localStorage` persistence
- CSS Custom Properties design system for seamless theme switching
- Smooth page transitions with `pageFadeIn` animations
- Fully responsive layout with sidebar navigation

### 🔐 Authentication
- **Login page** with email/password and Google OAuth UI
- Sleek gradient design with branded logo
- Sign-up and forgot password flows (UI-ready)

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Framework** | React 18 | Component-based UI library |
| **Build Tool** | Vite 5 | Lightning-fast HMR & bundling |
| **Routing** | React Router v6 | Client-side navigation with nested routes |
| **Animations** | Framer Motion | Page transitions & micro-interactions |
| **Icons** | React Icons (FA, Go) | Comprehensive icon library |
| **Styling** | CSS Modules | Scoped, collision-free component styles |
| **Theming** | CSS Custom Properties | Dark/Light mode design tokens |
| **Mock API** | JSON Server | RESTful API simulation with full CRUD |
| **Linting** | ESLint | Code quality & consistency |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Browser (Client)                  │
│                                                     │
│  ┌──────────┐   ┌──────────────┐   ┌─────────────┐ │
│  │  React   │◄──│ React Router │──►│  CSS Modules │ │
│  │  18 SPA  │   │   v6 Nested  │   │  + Themes    │ │
│  └────┬─────┘   └──────────────┘   └─────────────┘ │
│       │                                             │
│       │  fetch() API calls                          │
│       ▼                                             │
│  ┌──────────────────────┐                           │
│  │   Framer Motion      │  Page transitions &       │
│  │   Animation Layer    │  micro-interactions       │
│  └──────────────────────┘                           │
└─────────────────┬───────────────────────────────────┘
                  │ HTTP (GET / POST)
                  ▼
┌─────────────────────────────────────────────────────┐
│               JSON Server (Mock API)                 │
│                                                     │
│  Port 3001     ┌──────────┐                         │
│                │  db.json  │  ◄── Flat-file database │
│                └──────────┘                         │
│  Endpoints:                                         │
│    GET  /reports          GET  /alerts               │
│    POST /reports          GET  /responses            │
│    GET  /my_work_reports  GET  /precautions          │
│    GET  /profile                                     │
└─────────────────────────────────────────────────────┘
```

---

## 🚀 Getting Started

### Prerequisites

- **Node.js** ≥ 18.x
- **npm** ≥ 9.x

### Installation

```bash
# Clone the repository
git clone https://github.com/lokesh-null/OceanWatch.git
cd OceanWatch

# Install dependencies
npm install
```

### Running the Application

You need **two terminal windows** to run the full application:

**Terminal 1 — Start the Mock API Server:**
```bash
npm run server
# JSON Server starts on http://localhost:3001
```

**Terminal 2 — Start the Development Server:**
```bash
npm run dev
# Vite dev server starts on http://localhost:5173
```

Open [http://localhost:5173](http://localhost:5173) in your browser to view the application.

### Available Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Start Vite development server with HMR |
| `npm run build` | Create production-optimized build |
| `npm run preview` | Preview the production build locally |
| `npm run server` | Start JSON Server mock API on port 3001 |

---

## 📁 Project Structure

```
OceanWatch/
├── public/
│   └── images/                    # Static assets (logo, favicons, thumbnails)
│       ├── oceanwatch-logo.png
│       ├── favicon.ico
│       ├── placeholder-hazard.jpg
│       ├── thumbnail-algae.jpg
│       └── thumbnail-oil-spill.jpg
├── src/
│   ├── components/                # Reusable UI components
│   │   ├── HighlightsBar.jsx      # Trending/urgent reports bar
│   │   ├── LeftSidebar.jsx        # Navigation sidebar with routing
│   │   ├── RightSidebar.jsx       # Stats & global hazard feed
│   │   ├── ReportCard.jsx         # Individual hazard report card
│   │   └── PageHeader.jsx         # Reusable page title component
│   ├── layouts/
│   │   └── MainLayout.jsx         # App shell layout wrapper
│   ├── pages/                     # Route-level page components
│   │   ├── HomePage.jsx           # Main dashboard with report feed
│   │   ├── LoginPage.jsx          # Authentication screen
│   │   ├── CreateReportPage.jsx   # Hazard report submission form
│   │   ├── AlertsPage.jsx         # Severity-classified alert feed
│   │   ├── ResponsesPage.jsx      # Response history timeline
│   │   ├── MyWorkPage.jsx         # Filterable task management
│   │   ├── PrecautionsPage.jsx    # Safety guidelines accordion
│   │   ├── ProfilePage.jsx        # User profile dashboard
│   │   └── SettingsPage.jsx       # Application settings
│   ├── utils/
│   │   └── mockData.js            # Fallback mock data utilities
│   ├── App.jsx                    # Root component with theme toggle
│   ├── main.jsx                   # Entry point with router config
│   └── index.css                  # Global styles & CSS custom properties
├── db.json                        # JSON Server database
├── index.html                     # HTML entry point
├── vite.config.ts                 # Vite configuration
├── package.json                   # Dependencies & scripts
└── eslint.config.js               # ESLint configuration
```

---

## 🎨 Design Decisions

| Decision | Rationale |
|----------|-----------|
| **CSS Modules** over Tailwind | Provides true style encapsulation with zero class-name collisions while maintaining full CSS flexibility |
| **CSS Custom Properties** for theming | Native browser feature — no runtime JS needed for theme switching, seamless dark/light mode |
| **JSON Server** as mock backend | Simulates a real REST API with full CRUD, making it trivial to swap in a real backend later |
| **React Router v6 nested routes** | Clean separation between layout (App shell) and page content with `<Outlet />` pattern |
| **Component co-location** | Each component's `.jsx` and `.module.css` live side-by-side for better maintainability |

---

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [React](https://react.dev/) — UI library
- [Vite](https://vite.dev/) — Build tool
- [React Router](https://reactrouter.com/) — Routing
- [Framer Motion](https://www.framer.com/motion/) — Animations
- [React Icons](https://react-icons.github.io/react-icons/) — Icon library
- [JSON Server](https://github.com/typicode/json-server) — Mock REST API

---

<p align="center">
  Made with 💙 for the oceans
</p>
