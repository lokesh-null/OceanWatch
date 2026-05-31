# Contributing to OceanWatch

Thank you for your interest in contributing to OceanWatch! This document provides guidelines and steps for contributing.

## 🚀 Getting Started

1. **Fork** the repository on GitHub
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/<your-username>/OceanWatch.git
   cd OceanWatch
   ```
3. **Install** dependencies:
   ```bash
   npm install
   ```
4. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 📝 Development Workflow

### Running Locally

```bash
# Terminal 1: Start mock API
npm run server

# Terminal 2: Start dev server
npm run dev
```

### Code Style

- Follow existing code patterns and conventions
- Use CSS Modules for component styling (`.module.css`)
- Keep components focused and reusable
- Use meaningful variable and function names

### Commit Messages

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

| Type | Description |
|------|-------------|
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation changes |
| `style` | Code style changes (formatting, no logic change) |
| `refactor` | Code refactoring |
| `test` | Adding or updating tests |
| `chore` | Maintenance tasks |

**Examples:**
```
feat: add real-time notification system
fix: resolve sidebar navigation active state
docs: update API endpoint documentation
```

## 🔀 Pull Request Process

1. Ensure your code follows the existing style conventions
2. Update documentation if you're changing functionality
3. Test your changes locally with both the dev server and mock API
4. Write a clear PR description explaining what changes were made and why
5. Link any related issues in the PR description

## 🐛 Reporting Bugs

When reporting bugs, please include:

- A clear, descriptive title
- Steps to reproduce the behavior
- Expected behavior vs actual behavior
- Browser and OS information
- Screenshots if applicable

## 💡 Suggesting Features

Feature suggestions are welcome! Please include:

- A clear description of the feature
- The problem it solves or the value it adds
- Any mockups or examples (if applicable)

## 📜 Code of Conduct

- Be respectful and constructive in all interactions
- Welcome newcomers and help them get started
- Focus on the technical merits of contributions

---

Thank you for helping make OceanWatch better! 🌊
