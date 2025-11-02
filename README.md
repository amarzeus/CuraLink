# CuraLink - Connecting Patients and Researchers

![MIT License](https://img.shields.io/badge/License-MIT-green.svg)
![Frontend](https://img.shields.io/badge/frontend-Next.js_14-blue)
![Backend](https://img.shields.io/badge/backend-FastAPI-009485)

AI-powered platform designed to connect patients and researchers by simplifying the discovery of clinical trials, medical publications, and health experts.

## 📚 Table of Contents

1. [Project Structure](#-project-structure)
2. [Getting Started](#-getting-started)
3. [Key Features](#-key-features)
4. [Technology Stack](#-technology-stack)
5. [Environment Configuration](#-environment-configuration)
6. [Development Notes](#-development-notes)
7. [Deployment](#-deployment)
8. [Hackathon Submission](#-hackathon-submission)
9. [Contributing](#-contributing)
10. [Security](#-security)
11. [License](#-license)

## 🏗️ Project Structure

```
CuraLink/
├── curalink-frontend/          # Next.js frontend application
│   ├── src/
│   │   ├── app/               # Next.js app router pages
│   │   ├── components/        # Reusable React components
│   │   ├── lib/               # Utility libraries
│   │   ├── types/             # TypeScript type definitions
│   │   ├── hooks/             # Custom React hooks
│   │   └── utils/             # Helper functions
│   ├── package.json
│   ├── tailwind.config.js
│   └── next.config.js
├── curalink-backend/           # FastAPI backend application
│   ├── app/
│   │   ├── api/routes/        # API endpoint routes
│   │   ├── core/              # Core configuration and auth
│   │   ├── models/            # SQLAlchemy database models
│   │   ├── schemas/           # Pydantic data schemas
│   │   ├── services/          # Business logic services
│   │   └── utils/             # Utility functions
│   ├── main.py                # FastAPI application entry point
│   ├── requirements.txt       # Python dependencies
│   └── .env.example          # Environment variables template
└── README.md
```

## 🚀 Getting Started

### Quick Start (Recommended)

**For Windows users:**
```bash
# Simple setup with automatic environment creation
start-dev-simple.bat

# OR for minimal setup without AI features
start-minimal.bat
```

**For Linux/Mac users:**
```bash
chmod +x start-dev.sh
./start-dev.sh
```

These scripts will automatically:
- Check for required dependencies (Python 3.9+, Node.js 18+)
- Install all necessary packages
- Set up the Python virtual environment
- Start both frontend and backend servers

Once running, visit:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### Manual Setup

#### Prerequisites

- Node.js 18+ and npm
- Python 3.9+
- PostgreSQL database
- Redis (optional, for caching)

#### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd curalink-frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

#### Backend Setup

1. Navigate to the backend directory:
```bash
cd curalink-backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
# For full features including AI
pip install -r requirements.txt

# OR for basic features without AI
pip install -r requirements-basic.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Start the FastAPI server:
```bash
uvicorn main:app --reload
```

The backend API will be available at `http://localhost:8000`

### Available Startup Scripts

| Script | Platform | Features | Use Case |
|--------|----------|----------|----------|
| `start-dev.bat` | Windows | Full features | Quick development setup |
| `start-dev-simple.bat` | Windows | Full features + environment checks | Recommended for Windows |
| `start-minimal.bat` | Windows | Basic features (no AI) | Testing without AI dependencies |
| `start-dev.sh` | Linux/Mac | Full features | Unix-based systems |

### API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🎯 Key Features

### For Patients
- **Personalized Dashboard**: AI-curated content based on medical conditions
- **Clinical Trials Search**: Find relevant trials with smart filtering
- **Health Experts Discovery**: Connect with specialists in your condition area
- **Publication Access**: Simplified summaries of complex medical research
- **Forum Participation**: Ask questions and learn from experts

### For Researchers
- **Collaborator Discovery**: Find research partners with complementary expertise
- **Trial Management**: Add and manage clinical trial information
- **Publication Integration**: Auto-import from ORCID and ResearchGate
- **Forum Leadership**: Create communities and answer patient questions
- **Meeting Coordination**: Schedule consultations with patients

### AI-Powered Features
- **Content Summarization**: Google Gemini AI simplifies complex medical content
- **Smart Recommendations**: Personalized content matching
- **Natural Language Processing**: Extract medical conditions from user input
- **Semantic Search**: Advanced search capabilities

## 🛠️ Technology Stack

### Frontend
- **Next.js 14** - React framework with app router
- **TypeScript** - Type-safe JavaScript
- **TailwindCSS** - Utility-first CSS framework
- **Lucide React** - Modern icon library

### Backend
- **FastAPI** - Modern, fast Python web framework
- **PostgreSQL** - Reliable relational database
- **SQLAlchemy** - Python SQL toolkit and ORM
- **Pydantic** - Data validation using Python type annotations

### AI & External APIs
- **Google Gemini AI** - Content summarization and insights
- **PubMed/E-utilities** - Research publications
- **ClinicalTrials.gov** - Clinical trial data
- **ORCID API** - Researcher credentials

## 🔧 Environment Configuration

### Backend Environment Variables

```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/curalink

# JWT Authentication
JWT_SECRET=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=10080

# Google Gemini AI
GEMINI_API_KEY=your-gemini-api-key-here

# External APIs (Optional)
PUBMED_API_KEY=your-pubmed-api-key
CLINICAL_TRIALS_API_KEY=your-clinical-trials-api-key
ORCID_API_KEY=your-orcid-api-key

# Redis
REDIS_URL=redis://localhost:6379

# Environment
ENVIRONMENT=development
```

## 📝 Development Notes

### Code Style
- Frontend follows Next.js and TypeScript best practices
- Backend uses Python type hints and follows FastAPI conventions
- All components are documented with appropriate comments

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

### Testing
```bash
# Frontend tests
npm test

# Backend tests
pytest
```

## 🚀 Deployment

### Frontend (Vercel)
1. Connect GitHub repository to Vercel
2. Configure environment variables
3. Deploy automatically on push to main branch

### Backend (Railway/Render)
1. Connect GitHub repository
2. Set up PostgreSQL database
3. Configure environment variables
4. Deploy with automatic builds

## 🏆 Hackathon Submission

### Required Deliverables
1. **Demo Video** (3-5 minutes)
   - Show both patient and researcher flows
   - Demonstrate AI-powered features
   - Highlight clean UI/UX design

2. **Deployment Link**
   - Working frontend deployment
   - Functional backend API
   - Database with sample data

3. **Code Quality**
   - Clean, well-structured codebase
   - Proper error handling
   - Responsive design

### Success Metrics
- **User Experience**: Seamless onboarding for both user types
- **AI Integration**: Smart content summarization and recommendations
- **Technical Excellence**: Robust architecture and clean code
- **Innovation**: Creative use of AI for medical content accessibility

## 🤝 Contributing

We welcome contributions of all sizes. Please review the [CONTRIBUTING.md](CONTRIBUTING.md) guide for development setup, coding standards, and the pull request checklist.

If you are new to the project, consider looking for issues labeled `good first issue` (once the GitHub repository is live).

## 🔐 Security

If you discover a security vulnerability, please review and follow the [SECURITY.md](SECURITY.md) guidelines for responsible disclosure. Do **not** open a public issue before contacting the maintainers.

## 📄 License

This project is distributed under the [MIT License](LICENSE).

---

**Built with ❤️ for the CuraLink Hackathon 2024**
