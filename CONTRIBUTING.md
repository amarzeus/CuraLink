# Contributing to CuraLink

Thank you for your interest in contributing! This project connects patients and researchers through a modern web application with a Next.js frontend and a FastAPI backend. Contributions that improve stability, performance, accessibility, and developer experience are all welcome.

## Getting Started

1. **Fork** the repository and create your feature branch from `main`:
   ```bash
   git checkout -b feat/short-description
   ```
2. **Install dependencies** for both the frontend and backend following the [`README.md`](README.md#-getting-started).
3. **Configure environment variables** using the provided `.env.example` files.

## Development Workflow

- Keep pull requests focused. Smaller PRs are easier to review and merge.
- Write clear commit messages following the conventional format when possible (e.g., `feat: add patient onboarding wizard`).
- Document new features or configuration changes in the README or appropriate docs.
- Update or create tests to cover new behavior (`npm test` for the frontend, `pytest` for the backend).

## Code Style and Linting

- Frontend code should pass `npm run lint`.
- Backend code should pass `ruff` (if configured) and `pytest`. Consistent type annotations are encouraged.
- Format Python code with `black` and TypeScript/JavaScript with `prettier` or `eslint --fix` if available.

## Pull Request Checklist

Before submitting, ensure that:

- [ ] Tests have been added or updated as needed.
- [ ] Linting and formatting checks pass.
- [ ] Documentation has been updated (README, docstrings, comments).
- [ ] Any new environment variables are documented and optional defaults are provided when possible.

## Reporting Issues

If you discover a bug or have a feature request, please [open an issue](https://github.com/your-org-or-user/CuraLink/issues/new/choose) and include as much detail as possible:

- Summary of the issue
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, browser, runtime versions)

## Community Expectations

This project follows our [Code of Conduct](CODE_OF_CONDUCT.md). Please read it so that everyone can enjoy a welcoming environment.
