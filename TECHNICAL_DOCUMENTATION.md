# JobTinder - Technical Documentation

## Executive Summary

**JobTinder** is an AI-powered job matching platform that revolutionizes the recruitment process by using machine learning to match candidates with job opportunities based on semantic similarity of skills, experience, and requirements. The platform provides a "Tinder-style" swipe interface for both candidates and recruiters, making the job search and hiring process more intuitive and efficient.

---

## Table of Contents

1. [System Architecture](#system-architecture)
2. [Technology Stack](#technology-stack)
3. [Backend Architecture](#backend-architecture)
4. [Frontend Architecture](#frontend-architecture)
5. [Database Design](#database-design)
6. [Machine Learning Pipeline](#machine-learning-pipeline)
7. [Authentication & Security](#authentication--security)
8. [API Documentation](#api-documentation)
9. [File Processing](#file-processing)
10. [Deployment Architecture](#deployment-architecture)
11. [Performance Considerations](#performance-considerations)
12. [Future Enhancements](#future-enhancements)

---

## System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              CLIENTS                                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                       │
│  │   Browser   │  │  Mobile App │  │   API User  │                       │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘                       │
└─────────┼────────────────┼────────────────┼─────────────────────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           NGINX (Port 5173)                              │
│                    Static File Serving + Reverse Proxy                   │
└─────────────────────────────────┬───────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      FASTAPI BACKEND (Port 8000)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │   Auth      │  │   API       │  │   ML        │  │  Services   │     │
│  │   Module    │  │   Routes    │  │   Engine    │  │   Layer     │     │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘     │
└─────────────────────────────────┬───────────────────────────────────────┘
                                  │
          ┌───────────────────────┼───────────────────────┐
          │                       │                       │
          ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │   File System   │    │   FAISS Index   │
│   (Port 5432)   │    │   (Uploads)     │    │   (Vectors)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Component Communication Flow

```
User Action → React Frontend → Axios HTTP Client → FastAPI Backend
                                                         │
                    ┌────────────────────────────────────┤
                    │                                    │
                    ▼                                    ▼
            JWT Validation                    Business Logic Processing
                    │                                    │
                    │                    ┌───────────────┼───────────────┐
                    │                    │               │               │
                    ▼                    ▼               ▼               ▼
            User Context          Database ORM    ML Processing    File I/O
                                  (SQLAlchemy)    (spaCy/FAISS)   (PDF/CV)
```

---

## Technology Stack

### Backend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.11 | Core programming language |
| **FastAPI** | 0.115+ | High-performance async web framework |
| **SQLAlchemy** | 2.0+ | ORM for database operations |
| **Pydantic** | 2.0+ | Data validation and serialization |
| **PostgreSQL** | 15 | Primary relational database |
| **psycopg** | 3.x | PostgreSQL adapter (async-ready) |
| **Uvicorn** | 0.24+ | ASGI server |
| **python-jose** | 3.3+ | JWT token handling |
| **bcrypt** | 4.0.1 | Password hashing |

### Machine Learning Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| **spaCy** | 3.7+ | NLP text processing and entity extraction |
| **en_core_web_sm** | 3.7+ | English language model for NLP |
| **Sentence-Transformers** | 2.2+ | Semantic text embeddings |
| **all-MiniLM-L6-v2** | - | Pre-trained embedding model (384 dimensions) |
| **FAISS** | 1.7+ | Efficient similarity search |
| **NumPy** | 1.26+ | Numerical computing |

### Frontend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| **React** | 18.2 | UI component library |
| **TypeScript** | 5.3 | Type-safe JavaScript |
| **Vite** | 5.0 | Build tool and dev server |
| **Tailwind CSS** | 3.3 | Utility-first CSS framework |
| **Zustand** | 4.4 | Lightweight state management |
| **React Router** | 6.21 | Client-side routing |
| **Axios** | 1.6 | HTTP client |
| **Lucide React** | 0.294 | Icon library |

### DevOps & Infrastructure

| Technology | Purpose |
|------------|---------|
| **Docker** | Containerization |
| **Docker Compose** | Multi-container orchestration |
| **Nginx** | Reverse proxy and static file serving |
| **GitHub Actions** | CI/CD (planned) |

---

## Backend Architecture

### Directory Structure

```
backend/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── Dockerfile             # Container configuration
│
├── api/                   # API route handlers
│   ├── __init__.py
│   ├── admin.py          # Admin endpoints
│   ├── candidates.py     # Candidate operations
│   ├── jobs.py           # Job CRUD operations
│   └── matching.py       # ML matching endpoints
│
├── auth/                  # Authentication module
│   ├── __init__.py
│   ├── jwt_handler.py    # JWT token operations
│   ├── router.py         # Auth API endpoints
│   ├── service.py        # Auth business logic
│   └── utils.py          # Password hashing utilities
│
├── db/                    # Database module
│   ├── __init__.py
│   ├── database.py       # Connection and session management
│   ├── seed.py           # Database seeding script
│   └── session.py        # Session dependency injection
│
├── ml/                    # Machine Learning module
│   ├── __init__.py
│   ├── embedder.py       # Text embedding generation
│   ├── matcher.py        # FAISS-based matching
│   ├── parser.py         # CV/Resume parsing
│   └── utils.py          # ML utility functions
│
├── models/                # SQLAlchemy ORM models
│   ├── __init__.py
│   ├── base.py           # Base model class
│   ├── candidate.py      # Candidate profile model
│   ├── job.py            # Job posting model
│   ├── match.py          # Match/interaction model
│   └── user.py           # User account model
│
├── schemas/               # Pydantic schemas
│   ├── __init__.py
│   ├── auth.py           # Authentication DTOs
│   ├── candidate.py      # Candidate DTOs
│   ├── job.py            # Job DTOs
│   └── match.py          # Match DTOs
│
├── services/              # Business logic layer
│   ├── __init__.py
│   ├── cv_upload.py      # CV processing service
│   ├── ranking.py        # Candidate ranking algorithms
│   ├── scoring.py        # Match scoring logic
│   └── storage.py        # File storage service
│
├── uploads/               # CV file storage
└── faiss_data/           # FAISS index storage
```

### Application Entry Point (main.py)

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import init_db
from auth.router import router as auth_router
from api.candidates import router as candidates_router
from api.jobs import router as jobs_router
from api.matching import router as matching_router
from api.admin import router as admin_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    # Startup: Initialize database tables
    init_db()
    yield
    # Shutdown: Cleanup resources

app = FastAPI(
    title="JobTinder API",
    description="AI-Powered Job Matching Platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Route Registration
app.include_router(auth_router)
app.include_router(candidates_router, prefix="/api")
app.include_router(jobs_router, prefix="/api")
app.include_router(matching_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
```

### Dependency Injection Pattern

```python
# Database session injection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Current user injection
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_id = int(payload.get("sub"))
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

# Role-based access control
def require_role(required_role: str):
    def role_checker(user: User = Depends(get_current_user)):
        if user.role != required_role and user.role != "admin":
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return role_checker
```

---

## Frontend Architecture

### Directory Structure

```
frontend/
├── index.html              # HTML entry point
├── package.json            # Node.js dependencies
├── vite.config.ts          # Vite build configuration
├── tailwind.config.js      # Tailwind CSS configuration
├── tsconfig.json           # TypeScript configuration
├── Dockerfile              # Container configuration
├── nginx.conf              # Nginx server configuration
│
└── src/
    ├── main.tsx            # React entry point
    ├── App.tsx             # Root component with routing
    ├── index.css           # Global styles + Tailwind imports
    │
    ├── components/         # Reusable UI components
    │   ├── CandidateCard.tsx   # Candidate profile card
    │   ├── FileUploader.tsx    # CV upload component
    │   ├── JobCard.tsx         # Job posting card
    │   ├── NavBar.tsx          # Navigation header
    │   └── ScoreCard.tsx       # Match score display
    │
    ├── pages/              # Route page components
    │   ├── index.ts            # Page exports
    │   ├── Login.tsx           # Authentication page
    │   ├── Register.tsx        # User registration
    │   ├── CandidateDashboard.tsx  # Candidate home
    │   ├── CandidateProfile.tsx    # Profile management
    │   ├── RecruiterDashboard.tsx  # Recruiter home
    │   ├── JobCreate.tsx       # Job posting form
    │   ├── JobMatches.tsx      # View matched candidates
    │   └── AdminPanel.tsx      # Admin dashboard
    │
    ├── store/              # State management
    │   ├── authStore.ts    # Authentication state (Zustand)
    │   └── uiStore.ts      # UI state management
    │
    └── utils/              # Utility functions
        ├── api.ts          # Axios instance + API functions
        ├── constants.ts    # Application constants
        └── protected.tsx   # Route protection HOC
```

### State Management (Zustand)

```typescript
// authStore.ts - Authentication state management
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface AuthState {
  token: string | null
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
  login: (email: string, password: string) => Promise<boolean>
  register: (email: string, password: string, fullName: string, role: string) => Promise<boolean>
  logout: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
      
      login: async (email, password) => {
        set({ isLoading: true, error: null })
        try {
          const response = await authAPI.login({ email, password })
          set({
            token: response.access_token,
            user: response.user,
            isAuthenticated: true,
            isLoading: false,
          })
          return true
        } catch (err) {
          set({ isLoading: false, error: 'Login failed' })
          return false
        }
      },
      
      logout: () => {
        set({ token: null, user: null, isAuthenticated: false })
      },
    }),
    { name: 'auth-storage' }  // Persist to localStorage
  )
)
```

### API Client Configuration

```typescript
// api.ts - Centralized API client
import axios from 'axios'
import { useAuthStore } from '../store/authStore'

const API_URL = import.meta.env.VITE_API_URL || ''

export const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
})

// Request interceptor - Add auth token
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor - Handle 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)
```

### Protected Route Component

```typescript
// protected.tsx - Route protection HOC
import { Navigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'

interface ProtectedRouteProps {
  children: React.ReactNode
  allowedRoles?: string[]
}

export const ProtectedRoute = ({ children, allowedRoles }: ProtectedRouteProps) => {
  const { isAuthenticated, user } = useAuthStore()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  if (allowedRoles && user && !allowedRoles.includes(user.role)) {
    return <Navigate to="/unauthorized" replace />
  }

  return <>{children}</>
}
```

---

## Database Design

### Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                              users                                   │
├─────────────────────────────────────────────────────────────────────┤
│ id              │ SERIAL PRIMARY KEY                                │
│ email           │ VARCHAR(255) UNIQUE NOT NULL                      │
│ hashed_password │ VARCHAR(255) NOT NULL                             │
│ full_name       │ VARCHAR(255) NOT NULL                             │
│ role            │ VARCHAR(50) NOT NULL (candidate/recruiter/admin)  │
│ is_active       │ BOOLEAN DEFAULT TRUE                              │
│ created_at      │ TIMESTAMP DEFAULT NOW()                           │
│ updated_at      │ TIMESTAMP DEFAULT NOW()                           │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
                    ▼                               ▼
┌─────────────────────────────────┐  ┌─────────────────────────────────┐
│        candidate_profiles        │  │             jobs                 │
├─────────────────────────────────┤  ├─────────────────────────────────┤
│ id            │ SERIAL PK        │  │ id            │ SERIAL PK        │
│ user_id       │ FK → users.id    │  │ recruiter_id  │ FK → users.id    │
│ headline      │ VARCHAR(255)     │  │ title         │ VARCHAR(255)     │
│ summary       │ TEXT             │  │ description   │ TEXT             │
│ skills        │ JSONB []         │  │ required_skills│ JSONB []        │
│ experience_yrs│ INTEGER          │  │ preferred_skills│ JSONB []       │
│ education     │ JSONB            │  │ min_exp_years │ INTEGER          │
│ cv_path       │ VARCHAR(500)     │  │ max_exp_years │ INTEGER          │
│ cv_text       │ TEXT             │  │ seniority     │ VARCHAR(50)      │
│ embedding     │ VECTOR(384)      │  │ location      │ VARCHAR(255)     │
│ created_at    │ TIMESTAMP        │  │ salary_min    │ INTEGER          │
│ updated_at    │ TIMESTAMP        │  │ salary_max    │ INTEGER          │
└─────────────────────────────────┘  │ embedding     │ VECTOR(384)      │
                    │                 │ is_active     │ BOOLEAN          │
                    │                 │ created_at    │ TIMESTAMP        │
                    │                 └─────────────────────────────────┘
                    │                               │
                    └───────────────┬───────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │            matches               │
                    ├─────────────────────────────────┤
                    │ id            │ SERIAL PK        │
                    │ candidate_id  │ FK → candidates  │
                    │ job_id        │ FK → jobs        │
                    │ score         │ FLOAT            │
                    │ candidate_action │ VARCHAR(20)   │
                    │ recruiter_action │ VARCHAR(20)   │
                    │ is_mutual     │ BOOLEAN          │
                    │ created_at    │ TIMESTAMP        │
                    │ updated_at    │ TIMESTAMP        │
                    └─────────────────────────────────┘
```

### SQLAlchemy Models

```python
# models/user.py
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # candidate, recruiter, admin
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    candidate_profile = relationship("CandidateProfile", back_populates="user", uselist=False)
    jobs = relationship("Job", back_populates="recruiter")

# models/candidate.py
class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    headline = Column(String(255))
    summary = Column(Text)
    skills = Column(JSONB, default=list)
    experience_years = Column(Integer, default=0)
    education = Column(JSONB)
    cv_path = Column(String(500))
    cv_text = Column(Text)
    embedding = Column(JSONB)  # 384-dimensional vector stored as JSON
    
    user = relationship("User", back_populates="candidate_profile")
    matches = relationship("Match", back_populates="candidate")

# models/job.py
class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSONB, default=list)
    preferred_skills = Column(JSONB, default=list)
    min_experience_years = Column(Integer, default=0)
    max_experience_years = Column(Integer, default=99)
    seniority_level = Column(String(50))
    location = Column(String(255))
    salary_min = Column(Integer)
    salary_max = Column(Integer)
    embedding = Column(JSONB)  # 384-dimensional vector
    is_active = Column(Boolean, default=True)
    
    recruiter = relationship("User", back_populates="jobs")
    matches = relationship("Match", back_populates="job")
```

---

## Machine Learning Pipeline

### Overview

The ML pipeline transforms text data (CVs, job descriptions) into semantic vector representations, enabling intelligent matching based on meaning rather than just keywords.

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ML PIPELINE FLOW                              │
└─────────────────────────────────────────────────────────────────────┘

INPUT                    PROCESSING                         OUTPUT
─────                    ──────────                         ──────

┌─────────┐        ┌─────────────────┐        ┌─────────────────┐
│   CV    │───────▶│   PDF Parser    │───────▶│   Raw Text      │
│  (PDF)  │        │  (pdfplumber)   │        │                 │
└─────────┘        └─────────────────┘        └────────┬────────┘
                                                       │
                                                       ▼
                                              ┌─────────────────┐
                                              │   spaCy NLP     │
                                              │  - Tokenization │
                                              │  - NER          │
                                              │  - Skill Extract│
                                              └────────┬────────┘
                                                       │
                                                       ▼
                                              ┌─────────────────┐
                                              │  Sentence       │
                                              │  Transformers   │
                                              │  (all-MiniLM)   │
                                              └────────┬────────┘
                                                       │
                                                       ▼
                                              ┌─────────────────┐
                                              │  384-dim Vector │
                                              │  Embedding      │
                                              └────────┬────────┘
                                                       │
                    ┌──────────────────────────────────┴─────┐
                    │                                        │
                    ▼                                        ▼
           ┌─────────────────┐                     ┌─────────────────┐
           │  Store in DB    │                     │  Add to FAISS   │
           │  (PostgreSQL)   │                     │  Index          │
           └─────────────────┘                     └─────────────────┘
```

### Text Embedding (embedder.py)

```python
from sentence_transformers import SentenceTransformer
import numpy as np

class TextEmbedder:
    """Generate semantic embeddings from text using Sentence Transformers."""
    
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._model = SentenceTransformer('all-MiniLM-L6-v2')
        return cls._instance
    
    def embed(self, text: str) -> np.ndarray:
        """
        Convert text to 384-dimensional vector.
        
        Args:
            text: Input text string
            
        Returns:
            numpy array of shape (384,)
        """
        if not text or not text.strip():
            return np.zeros(384)
        
        # Truncate to model's max length (256 tokens)
        embedding = self._model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        return embedding
    
    def embed_batch(self, texts: list[str]) -> np.ndarray:
        """
        Batch embedding for multiple texts.
        
        Args:
            texts: List of text strings
            
        Returns:
            numpy array of shape (n, 384)
        """
        return self._model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            batch_size=32,
            show_progress_bar=False
        )
```

### CV/Resume Parser (parser.py)

```python
import spacy
import pdfplumber
from typing import Dict, List, Any

class CVParser:
    """Extract structured information from CV/Resume documents."""
    
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.skill_patterns = self._load_skill_patterns()
    
    def parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text and structured data from PDF CV.
        
        Returns:
            {
                'raw_text': str,
                'skills': List[str],
                'experience': List[Dict],
                'education': List[Dict],
                'contact': Dict
            }
        """
        text = self._extract_text(file_path)
        doc = self.nlp(text)
        
        return {
            'raw_text': text,
            'skills': self._extract_skills(doc),
            'experience': self._extract_experience(doc),
            'education': self._extract_education(doc),
            'contact': self._extract_contact(doc)
        }
    
    def _extract_text(self, file_path: str) -> str:
        """Extract raw text from PDF."""
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        return "\n".join(text_parts)
    
    def _extract_skills(self, doc) -> List[str]:
        """Extract skills using NER and pattern matching."""
        skills = set()
        
        # Named Entity Recognition
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT', 'SKILL']:
                skills.add(ent.text.lower())
        
        # Pattern matching for common tech skills
        text_lower = doc.text.lower()
        for skill in self.skill_patterns:
            if skill.lower() in text_lower:
                skills.add(skill)
        
        return list(skills)
    
    def _load_skill_patterns(self) -> List[str]:
        """Load common skill keywords."""
        return [
            # Programming Languages
            'Python', 'JavaScript', 'TypeScript', 'Java', 'C++', 'C#',
            'Go', 'Rust', 'Ruby', 'PHP', 'Swift', 'Kotlin',
            # Frameworks
            'React', 'Angular', 'Vue', 'Django', 'FastAPI', 'Flask',
            'Node.js', 'Express', 'Spring', 'Laravel',
            # Databases
            'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Elasticsearch',
            # Cloud & DevOps
            'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Terraform',
            # Data Science
            'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch',
            'Pandas', 'NumPy', 'Scikit-learn', 'NLP', 'Computer Vision',
            # Other
            'REST API', 'GraphQL', 'Microservices', 'CI/CD', 'Agile', 'Scrum'
        ]
```

### FAISS Matcher (matcher.py)

```python
import faiss
import numpy as np
from typing import List, Tuple, Optional

class FAISSMatcher:
    """
    Efficient similarity search using Facebook AI Similarity Search (FAISS).
    
    Uses L2 (Euclidean) distance for normalized vectors, which is equivalent
    to cosine similarity for unit vectors.
    """
    
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.id_mapping: List[int] = []  # Maps FAISS index to database ID
    
    def add_vectors(self, vectors: np.ndarray, ids: List[int]):
        """
        Add vectors to the index.
        
        Args:
            vectors: numpy array of shape (n, 384)
            ids: List of database IDs corresponding to vectors
        """
        if vectors.shape[1] != self.dimension:
            raise ValueError(f"Expected dimension {self.dimension}, got {vectors.shape[1]}")
        
        # Normalize vectors for cosine similarity
        faiss.normalize_L2(vectors)
        
        self.index.add(vectors)
        self.id_mapping.extend(ids)
    
    def search(
        self,
        query_vector: np.ndarray,
        k: int = 10,
        threshold: float = 0.0
    ) -> List[Tuple[int, float]]:
        """
        Find k most similar vectors.
        
        Args:
            query_vector: Query vector of shape (384,)
            k: Number of results to return
            threshold: Minimum similarity score (0-1)
            
        Returns:
            List of (database_id, similarity_score) tuples
        """
        query = query_vector.reshape(1, -1).astype('float32')
        faiss.normalize_L2(query)
        
        distances, indices = self.index.search(query, k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < 0:  # FAISS returns -1 for missing results
                continue
            
            # Convert L2 distance to similarity score (0-1)
            # For normalized vectors: similarity = 1 - (distance^2 / 2)
            similarity = 1 - (dist / 2)
            
            if similarity >= threshold:
                db_id = self.id_mapping[idx]
                results.append((db_id, float(similarity)))
        
        return results
    
    def save_index(self, path: str):
        """Save index to disk."""
        faiss.write_index(self.index, f"{path}/faiss.index")
        np.save(f"{path}/id_mapping.npy", np.array(self.id_mapping))
    
    def load_index(self, path: str):
        """Load index from disk."""
        self.index = faiss.read_index(f"{path}/faiss.index")
        self.id_mapping = np.load(f"{path}/id_mapping.npy").tolist()
```

### Scoring Algorithm (scoring.py)

```python
from typing import Dict, Any
import numpy as np

class MatchScorer:
    """
    Calculate match scores between candidates and jobs using multiple factors.
    """
    
    # Weight configuration
    WEIGHTS = {
        'semantic_similarity': 0.40,  # Vector similarity
        'skill_match': 0.30,          # Exact skill overlap
        'experience_match': 0.20,     # Experience level fit
        'preference_match': 0.10      # Location, salary, etc.
    }
    
    def calculate_score(
        self,
        candidate: Dict[str, Any],
        job: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Calculate comprehensive match score.
        
        Returns:
            {
                'total_score': float (0-100),
                'semantic_score': float,
                'skill_score': float,
                'experience_score': float,
                'preference_score': float,
                'breakdown': Dict
            }
        """
        scores = {}
        
        # 1. Semantic Similarity (vector cosine similarity)
        scores['semantic'] = self._semantic_similarity(
            candidate.get('embedding', []),
            job.get('embedding', [])
        )
        
        # 2. Skill Match (Jaccard similarity)
        scores['skills'] = self._skill_match(
            set(candidate.get('skills', [])),
            set(job.get('required_skills', [])),
            set(job.get('preferred_skills', []))
        )
        
        # 3. Experience Match
        scores['experience'] = self._experience_match(
            candidate.get('experience_years', 0),
            job.get('min_experience_years', 0),
            job.get('max_experience_years', 99)
        )
        
        # 4. Preference Match
        scores['preference'] = self._preference_match(candidate, job)
        
        # Weighted total
        total = sum(
            scores[key.replace('_match', '')] * weight
            for key, weight in self.WEIGHTS.items()
            if key.replace('_match', '') in scores
        )
        
        return {
            'total_score': round(total * 100, 1),
            'semantic_score': round(scores['semantic'] * 100, 1),
            'skill_score': round(scores['skills'] * 100, 1),
            'experience_score': round(scores['experience'] * 100, 1),
            'preference_score': round(scores['preference'] * 100, 1),
            'breakdown': scores
        }
    
    def _semantic_similarity(self, vec1: list, vec2: list) -> float:
        """Cosine similarity between embedding vectors."""
        if not vec1 or not vec2:
            return 0.0
        
        a = np.array(vec1)
        b = np.array(vec2)
        
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    
    def _skill_match(
        self,
        candidate_skills: set,
        required_skills: set,
        preferred_skills: set
    ) -> float:
        """
        Calculate skill match score.
        Required skills: 70% weight, Preferred skills: 30% weight
        """
        if not required_skills and not preferred_skills:
            return 0.5  # Neutral if no skills specified
        
        # Normalize for comparison
        candidate_lower = {s.lower() for s in candidate_skills}
        required_lower = {s.lower() for s in required_skills}
        preferred_lower = {s.lower() for s in preferred_skills}
        
        required_match = len(candidate_lower & required_lower) / max(len(required_lower), 1)
        preferred_match = len(candidate_lower & preferred_lower) / max(len(preferred_lower), 1)
        
        return (required_match * 0.7) + (preferred_match * 0.3)
    
    def _experience_match(
        self,
        candidate_years: int,
        min_years: int,
        max_years: int
    ) -> float:
        """Score based on experience level fit."""
        if candidate_years < min_years:
            # Under-qualified: linear penalty
            return max(0, 1 - (min_years - candidate_years) * 0.2)
        elif candidate_years > max_years:
            # Over-qualified: smaller penalty
            return max(0.5, 1 - (candidate_years - max_years) * 0.1)
        else:
            # Perfect fit
            return 1.0
    
    def _preference_match(self, candidate: Dict, job: Dict) -> float:
        """Match on location, salary expectations, etc."""
        score = 0.5  # Base score
        
        # Location matching
        if candidate.get('location') and job.get('location'):
            if candidate['location'].lower() == job['location'].lower():
                score += 0.25
            elif 'remote' in job['location'].lower():
                score += 0.2
        
        # Salary expectation matching
        if candidate.get('expected_salary') and job.get('salary_max'):
            if candidate['expected_salary'] <= job['salary_max']:
                score += 0.25
        
        return min(score, 1.0)
```

---

## Authentication & Security

### JWT Token Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                     AUTHENTICATION FLOW                              │
└─────────────────────────────────────────────────────────────────────┘

1. LOGIN REQUEST
   ┌─────────┐                           ┌─────────────┐
   │ Client  │ ──── POST /auth/login ───▶│   Backend   │
   │         │      {email, password}    │             │
   └─────────┘                           └──────┬──────┘
                                                │
                                                ▼
                                    ┌─────────────────────┐
                                    │  Verify Password    │
                                    │  (bcrypt.checkpw)   │
                                    └──────────┬──────────┘
                                               │
                                               ▼
                                    ┌─────────────────────┐
                                    │  Generate JWT       │
                                    │  {sub, email, role} │
                                    │  exp: 30 minutes    │
                                    └──────────┬──────────┘
                                               │
   ┌─────────┐                                 │
   │ Client  │ ◀─── {access_token, user} ─────┘
   │         │
   └────┬────┘
        │
        │  Store token in localStorage/memory
        │
        ▼
2. AUTHENTICATED REQUEST
   ┌─────────┐                           ┌─────────────┐
   │ Client  │ ──── GET /api/profile ───▶│   Backend   │
   │         │  Authorization: Bearer    │             │
   └─────────┘      <token>              └──────┬──────┘
                                                │
                                                ▼
                                    ┌─────────────────────┐
                                    │  Decode & Verify    │
                                    │  JWT Token          │
                                    │  - Check signature  │
                                    │  - Check expiry     │
                                    └──────────┬──────────┘
                                               │
                                               ▼
                                    ┌─────────────────────┐
                                    │  Load User from DB  │
                                    │  Inject into route  │
                                    └─────────────────────┘
```

### Password Hashing (auth/utils.py)

```python
import bcrypt

def hash_password(password: str) -> str:
    """
    Hash password using bcrypt with automatic salt generation.
    
    bcrypt automatically handles:
    - Salt generation (16 bytes)
    - Key stretching (default 12 rounds = 2^12 iterations)
    - Secure comparison
    """
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password against stored hash.
    Uses constant-time comparison to prevent timing attacks.
    """
    password_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)
```

### JWT Token Handling (auth/jwt_handler.py)

```python
from datetime import datetime, timedelta
from jose import jwt, JWTError
from typing import Optional, Dict, Any

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: Dict[str, Any]) -> str:
    """
    Create JWT access token.
    
    Token payload structure:
    {
        "sub": "user_id",        # Subject (user identifier)
        "email": "user@email",   # User email
        "role": "candidate",     # User role
        "exp": datetime,         # Expiration time
        "iat": datetime          # Issued at time
    }
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow()
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify and decode JWT token.
    
    Returns None if:
    - Token is expired
    - Signature is invalid
    - Token is malformed
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

### Security Best Practices Implemented

1. **Password Security**
   - bcrypt with 12 rounds (4096 iterations)
   - Automatic salt generation
   - Constant-time comparison

2. **Token Security**
   - Short expiration (30 minutes)
   - HMAC-SHA256 signing
   - Stateless authentication

3. **API Security**
   - CORS configuration
   - Role-based access control
   - Input validation (Pydantic)

4. **Data Protection**
   - Passwords never stored in plain text
   - Tokens not logged
   - SQL injection prevention (ORM)

---

## API Documentation

### Authentication Endpoints

```
POST /auth/register
────────────────────
Request:
{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "John Doe",
  "role": "candidate"  // or "recruiter"
}

Response: 201 Created
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "candidate"
  }
}

────────────────────
POST /auth/login
────────────────────
Request:
{
  "email": "user@example.com",
  "password": "securepassword123"
}

Response: 200 OK
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {...}
}

────────────────────
GET /auth/me
────────────────────
Headers: Authorization: Bearer <token>

Response: 200 OK
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "candidate"
}
```

### Candidate Endpoints

```
POST /api/candidates/upload-cv
────────────────────────────────
Headers: Authorization: Bearer <token>
Content-Type: multipart/form-data

Body: file=<pdf_file>

Response: 200 OK
{
  "message": "CV uploaded successfully",
  "extracted_data": {
    "skills": ["Python", "FastAPI", "PostgreSQL"],
    "experience_years": 5,
    "education": [...]
  }
}

────────────────────
GET /api/candidates/profile
────────────────────────────
Headers: Authorization: Bearer <token>

Response: 200 OK
{
  "id": 1,
  "headline": "Senior Python Developer",
  "summary": "...",
  "skills": ["Python", "FastAPI"],
  "experience_years": 5,
  "cv_path": "/uploads/cv_1.pdf"
}

────────────────────
PUT /api/candidates/profile
────────────────────────────
Headers: Authorization: Bearer <token>

Request:
{
  "headline": "Updated Headline",
  "skills": ["Python", "FastAPI", "React"]
}

Response: 200 OK
{...updated profile...}

────────────────────
GET /api/candidates/matched-jobs
────────────────────────────────
Headers: Authorization: Bearer <token>
Query: ?min_score=50&limit=20&offset=0

Response: 200 OK
{
  "matches": [
    {
      "job": {...},
      "score": 85.5,
      "breakdown": {
        "semantic_score": 90,
        "skill_score": 80,
        "experience_score": 85
      }
    }
  ],
  "total": 42,
  "page": 1
}
```

### Job Endpoints

```
POST /api/jobs
────────────────
Headers: Authorization: Bearer <token>
Requires: recruiter role

Request:
{
  "title": "Senior Python Developer",
  "description": "We are looking for...",
  "required_skills": ["Python", "FastAPI", "PostgreSQL"],
  "preferred_skills": ["Docker", "Kubernetes"],
  "min_experience_years": 5,
  "max_experience_years": 10,
  "seniority_level": "senior",
  "location": "Remote",
  "salary_min": 120000,
  "salary_max": 160000
}

Response: 201 Created
{...created job...}

────────────────────
GET /api/jobs
────────────────────
Query: ?active_only=true&limit=20

Response: 200 OK
{
  "jobs": [...],
  "total": 100
}

────────────────────
GET /api/jobs/{job_id}/candidates
─────────────────────────────────
Headers: Authorization: Bearer <token>
Requires: recruiter role (job owner)

Response: 200 OK
{
  "candidates": [
    {
      "candidate": {...},
      "score": 92.3,
      "breakdown": {...}
    }
  ]
}
```

### Matching Endpoints

```
POST /api/matching/swipe
─────────────────────────
Headers: Authorization: Bearer <token>

Request (Candidate swiping on job):
{
  "job_id": 1,
  "action": "like"  // or "pass"
}

Request (Recruiter swiping on candidate):
{
  "candidate_id": 1,
  "job_id": 1,
  "action": "like"
}

Response: 200 OK
{
  "match_id": 1,
  "is_mutual": true,  // Both parties liked
  "message": "It's a match!"
}

────────────────────
GET /api/matching/matches
─────────────────────────
Headers: Authorization: Bearer <token>

Response: 200 OK
{
  "matches": [
    {
      "id": 1,
      "job": {...},
      "candidate": {...},  // Only for recruiters
      "score": 88.5,
      "is_mutual": true,
      "created_at": "2025-01-01T00:00:00Z"
    }
  ]
}
```

---

## File Processing

### CV Upload Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                      CV UPLOAD PROCESSING                            │
└─────────────────────────────────────────────────────────────────────┘

┌───────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Browser  │───▶│   FastAPI   │───▶│   Storage   │───▶│  Database   │
│  Upload   │    │   Endpoint  │    │   Service   │    │   Update    │
└───────────┘    └──────┬──────┘    └─────────────┘    └─────────────┘
                        │
                        ▼
              ┌─────────────────┐
              │  File Validation │
              │  - Size < 10MB   │
              │  - Type = PDF    │
              │  - Virus scan*   │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │  Save to Disk   │
              │  /uploads/cv_   │
              │  {user_id}.pdf  │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │  PDF Parser     │
              │  (pdfplumber)   │
              │  Extract text   │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │  NLP Processing │
              │  - Extract skills│
              │  - Parse exp    │
              │  - Entity recog │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │  Generate       │
              │  Embedding      │
              │  (384-dim vec)  │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │  Update Profile │
              │  - cv_path      │
              │  - cv_text      │
              │  - skills       │
              │  - embedding    │
              └─────────────────┘
```

### File Storage Service

```python
# services/storage.py
import os
import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException

UPLOAD_DIR = Path("uploads")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_TYPES = {"application/pdf"}

class StorageService:
    def __init__(self):
        UPLOAD_DIR.mkdir(exist_ok=True)
    
    async def save_cv(self, file: UploadFile, user_id: int) -> str:
        """
        Save uploaded CV file securely.
        
        Returns:
            Relative path to saved file
        """
        # Validate file type
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(400, "Only PDF files are allowed")
        
        # Read and validate size
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(400, "File too large (max 10MB)")
        
        # Generate secure filename
        filename = f"cv_{user_id}_{uuid.uuid4().hex[:8]}.pdf"
        file_path = UPLOAD_DIR / filename
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(content)
        
        return str(file_path)
    
    def delete_cv(self, file_path: str) -> bool:
        """Delete CV file from storage."""
        path = Path(file_path)
        if path.exists() and path.is_file():
            path.unlink()
            return True
        return False
```

---

## Deployment Architecture

### Docker Compose Configuration

```yaml
# docker-compose.yml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    container_name: jobtinder-db
    environment:
      POSTGRES_USER: jobtinder
      POSTGRES_PASSWORD: jobtinder_secret
      POSTGRES_DB: jobtinder
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U jobtinder"]
      interval: 5s
      timeout: 5s
      retries: 5

  backend:
    build: ./backend
    container_name: jobtinder-backend
    environment:
      DATABASE_URL: postgresql+psycopg://jobtinder:jobtinder_secret@db:5432/jobtinder
      SECRET_KEY: your-secret-key
    ports:
      - "8000:8000"
    volumes:
      - ./backend/uploads:/app/uploads
      - ./backend/faiss_data:/app/faiss_data
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build: ./frontend
    container_name: jobtinder-frontend
    ports:
      - "5173:5173"
    depends_on:
      - backend

volumes:
  postgres_data:
```

### Backend Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

# Copy application
COPY . .

# Create directories
RUN mkdir -p uploads faiss_data

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile

```dockerfile
# Build stage
FROM node:20-alpine AS builder

WORKDIR /app

COPY package.json ./
RUN npm install

COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 5173

CMD ["nginx", "-g", "daemon off;"]
```

---

## Performance Considerations

### Database Optimization

1. **Indexes**
   ```sql
   CREATE INDEX idx_users_email ON users(email);
   CREATE INDEX idx_users_role ON users(role);
   CREATE INDEX idx_jobs_recruiter ON jobs(recruiter_id);
   CREATE INDEX idx_jobs_active ON jobs(is_active);
   CREATE INDEX idx_matches_candidate ON matches(candidate_id);
   CREATE INDEX idx_matches_job ON matches(job_id);
   ```

2. **Connection Pooling**
   ```python
   engine = create_engine(
       DATABASE_URL,
       pool_size=10,
       max_overflow=20,
       pool_pre_ping=True
   )
   ```

### ML Performance

1. **Model Caching**: Singleton pattern for model loading
2. **Batch Processing**: Process multiple embeddings at once
3. **FAISS Index**: O(1) to O(log n) similarity search
4. **Lazy Loading**: Load models only when needed

### Frontend Performance

1. **Code Splitting**: Dynamic imports for routes
2. **State Management**: Zustand for minimal re-renders
3. **API Caching**: React Query for request caching (planned)
4. **Bundle Optimization**: Vite tree-shaking

---

## Future Enhancements

### Planned Features

1. **Real-time Notifications**
   - WebSocket integration
   - Push notifications for matches

2. **Advanced ML Features**
   - Multi-language support
   - Skill gap analysis
   - Career path recommendations

3. **Enhanced Matching**
   - Company culture fit scoring
   - Salary negotiation insights
   - Interview scheduling

4. **Analytics Dashboard**
   - Application statistics
   - Market insights
   - Hiring funnel metrics

5. **Mobile Application**
   - React Native app
   - Native swipe gestures
   - Offline support

### Technical Improvements

1. **Infrastructure**
   - Kubernetes deployment
   - Horizontal scaling
   - CDN integration

2. **Monitoring**
   - Prometheus metrics
   - Grafana dashboards
   - Error tracking (Sentry)

3. **Testing**
   - Unit test coverage > 80%
   - Integration tests
   - E2E tests (Playwright)

---

## Conclusion

JobTinder represents a modern approach to job matching, combining cutting-edge NLP/ML technologies with a user-friendly interface. The architecture is designed for scalability, maintainability, and extensibility, making it a solid foundation for future enhancements.

For questions or contributions, please refer to the GitHub repository or contact the development team.

---

*Last Updated: December 2025*
*Version: 1.0.0*
