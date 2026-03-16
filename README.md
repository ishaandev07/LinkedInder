# JobTinder - AI-Powered Job Matching Platform

A Tinder-style AI job-matching system that connects professionals with recruiters using advanced NLP and machine learning.

## 🚀 Features

- **CV Parsing**: Upload PDF resumes and automatically extract skills, experience, and qualifications using spaCy NLP
- **AI Matching**: Semantic matching using SentenceTransformers embeddings and FAISS vector search
- **Scoring Engine**: Multi-factor scoring (hard skills, soft skills, experience, company prestige, seniority)
- **Candidate Dashboard**: View job fit scores and matched opportunities
- **Recruiter Dashboard**: Create jobs and view ranked candidate lists
- **JWT Authentication**: Secure role-based access control

## 🏗️ Tech Stack

### Backend
- Python 3.11 + FastAPI
- spaCy (NLP for resume parsing)
- SentenceTransformers (MiniLM embeddings)
- FAISS (vector similarity search)
- SQLAlchemy + PostgreSQL
- JWT Authentication

### Frontend
- React 18 + TypeScript
- Vite (build tool)
- Tailwind CSS + shadcn/ui
- Zustand (state management)
- React Router DOM
- Axios

### DevOps
- Docker + Docker Compose
- GitHub Actions CI/CD
- Pre-commit hooks

## 📁 Project Structure

```
jobtinder/
├── backend/
│   ├── main.py              # FastAPI app entry
│   ├── auth/                # JWT authentication
│   ├── api/                 # API routes
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic
│   ├── ml/                  # ML modules (parser, embedder, matcher)
│   ├── db/                  # Database config
│   └── tests/               # Unit tests
├── frontend/
│   ├── src/
│   │   ├── pages/           # React pages
│   │   ├── components/      # Reusable components
│   │   ├── store/           # Zustand stores
│   │   └── utils/           # Utilities
│   └── ...
├── docker-compose.yml
└── README.md
```

## 🛠️ Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Docker & Docker Compose (optional)

### Local Development

#### 1. Clone the repository
```bash
git clone https://github.com/yourusername/jobtinder.git
cd jobtinder
```

#### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Set environment variables
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Seed the database (optional)
python -m db.seed

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Set environment variables
cp .env.example .env.local
# Edit .env.local with your configuration

# Start development server
npm run dev
```

### Docker Deployment

```bash
# Build and start all services
docker-compose up --build

# Run in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🔧 Environment Variables

### Backend (.env)
```env
DATABASE_URL=postgresql://jobtinder:jobtinder_secret@localhost:5432/jobtinder
JWT_SECRET=your-super-secret-jwt-key-change-in-production
JWT_ALGORITHM=HS256
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Frontend (.env.local)
```env
VITE_API_URL=http://localhost:8000
```

## 📊 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Sample API Calls

#### Register User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "candidate@example.com",
    "password": "securepassword123",
    "full_name": "John Doe",
    "role": "candidate"
  }'
```

#### Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "candidate@example.com",
    "password": "securepassword123"
  }'
```

#### Upload CV (Candidate)
```bash
curl -X POST http://localhost:8000/api/candidates/upload-cv \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@resume.pdf"
```

#### Create Job (Recruiter)
```bash
curl -X POST http://localhost:8000/api/jobs \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Software Engineer",
    "description": "We are looking for an experienced engineer...",
    "required_skills": ["Python", "FastAPI", "PostgreSQL"],
    "preferred_skills": ["Docker", "Kubernetes"],
    "min_experience_years": 5,
    "seniority_level": "senior",
    "location": "Remote"
  }'
```

#### Get Ranked Candidates for Job
```bash
curl -X GET http://localhost:8000/api/jobs/1/ranked-candidates \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v --cov=.
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📈 Scoring Formula

The matching engine calculates scores based on:

| Factor | Weight | Description |
|--------|--------|-------------|
| Hard Skills Match | 40% | Overlap between required skills and candidate skills |
| Soft Skills | 15% | Communication, leadership, teamwork indicators |
| Experience Relevance | 20% | Years and relevance of work experience |
| Company Prestige | 10% | Tier rating of previous employers |
| Seniority Alignment | 10% | Match between required and actual seniority |
| Bonus Parameters | 5% | Education, certifications, location match |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [spaCy](https://spacy.io/) for NLP capabilities
- [SentenceTransformers](https://www.sbert.net/) for semantic embeddings
- [FAISS](https://github.com/facebookresearch/faiss) for vector similarity search
- [shadcn/ui](https://ui.shadcn.com/) for beautiful UI components
