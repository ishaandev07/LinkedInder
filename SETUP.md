# JobTinder Setup Guide

## Prerequisites

Before running JobTinder, ensure you have the following installed:

- **Docker Desktop** (v4.0+) - [Download](https://www.docker.com/products/docker-desktop)
- **Docker Compose** (v2.0+) - Usually included with Docker Desktop
- **Git** - [Download](https://git-scm.com/downloads)
- **Node.js** (v18+) - Only needed for local frontend development
- **Python** (v3.11+) - Only needed for local backend development

---

## Quick Start (Docker - Recommended)

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/jobtinder.git
cd jobtinder
```

### 2. Environment Configuration

Create a `.env` file in the root directory:

```env
# Database
POSTGRES_USER=jobtinder
POSTGRES_PASSWORD=jobtinder_secret
POSTGRES_DB=jobtinder

# Backend
DATABASE_URL=postgresql+psycopg://jobtinder:jobtinder_secret@db:5432/jobtinder
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Frontend
VITE_API_URL=http://localhost:8000
```

### 3. Build and Run with Docker

```bash
# Build and start all services
docker-compose up -d --build

# Watch logs (optional)
docker-compose logs -f
```

### 4. Seed the Database

```bash
# Create demo users and sample jobs
docker exec jobtinder-backend python -c "from db.seed import main; main()"
```

### 5. Access the Application

| Service   | URL                     |
|-----------|-------------------------|
| Frontend  | http://localhost:5173   |
| Backend API | http://localhost:8000 |
| API Docs  | http://localhost:8000/docs |

### 6. Demo Credentials

| Role      | Email                    | Password      |
|-----------|--------------------------|---------------|
| Candidate | candidate@email.com      | candidate123  |
| Recruiter | recruiter@techcorp.com   | recruiter123  |
| Admin     | admin@jobtinder.com      | admin123      |

---

## Local Development Setup

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Set environment variables
export DATABASE_URL=postgresql+psycopg://jobtinder:jobtinder_secret@localhost:5432/jobtinder
export SECRET_KEY=your-secret-key

# Run the backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set environment variable
export VITE_API_URL=http://localhost:8000

# Run development server
npm run dev
```

### Database Setup (Local PostgreSQL)

```bash
# Using Docker for PostgreSQL only
docker run -d \
  --name jobtinder-postgres \
  -e POSTGRES_USER=jobtinder \
  -e POSTGRES_PASSWORD=jobtinder_secret \
  -e POSTGRES_DB=jobtinder \
  -p 5432:5432 \
  postgres:15-alpine
```

---

## Docker Commands Reference

### Starting Services

```bash
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d backend

# Rebuild and start
docker-compose up -d --build
```

### Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clears database)
docker-compose down -v
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
```

### Executing Commands

```bash
# Run command in backend container
docker exec jobtinder-backend python -c "your_command"

# Open shell in container
docker exec -it jobtinder-backend /bin/bash

# Run database migrations
docker exec jobtinder-backend alembic upgrade head
```

### Container Management

```bash
# Check container status
docker ps

# Restart a service
docker-compose restart backend

# Rebuild single service
docker-compose up -d --build --no-deps backend
```

---

## Troubleshooting

### Common Issues

#### 1. Port Already in Use

```bash
# Find process using port
# Windows:
netstat -ano | findstr :8000
# Linux/Mac:
lsof -i :8000

# Kill process or change port in docker-compose.yml
```

#### 2. Database Connection Failed

```bash
# Check if database is running
docker ps | grep jobtinder-db

# Check database logs
docker logs jobtinder-db

# Restart database
docker-compose restart db
```

#### 3. Backend Won't Start

```bash
# Check backend logs
docker logs jobtinder-backend --tail 100

# Common fixes:
# - Wait for database to be healthy
# - Check DATABASE_URL format
# - Ensure all dependencies installed
```

#### 4. Frontend Shows Blank Page

```bash
# Check if nginx is running
docker logs jobtinder-frontend

# Verify VITE_API_URL is set correctly
# Check browser console for errors
```

#### 5. Login Fails

```bash
# Re-seed the database
docker exec jobtinder-backend python -c "
from db.database import SessionLocal
from models.user import User
from models.job import Job
db = SessionLocal()
db.query(Job).delete()
db.query(User).delete()
db.commit()
db.close()
"

# Then seed again
docker exec jobtinder-backend python -c "from db.seed import main; main()"
```

#### 6. ML Models Not Loading

```bash
# Download spaCy model manually
docker exec jobtinder-backend python -m spacy download en_core_web_sm

# Check if sentence-transformers model is cached
docker exec jobtinder-backend python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

---

## Environment Variables Reference

### Backend

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `SECRET_KEY` | JWT signing key | Required |
| `ALGORITHM` | JWT algorithm | HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry time | 30 |
| `UPLOAD_DIR` | CV upload directory | ./uploads |
| `FAISS_INDEX_PATH` | FAISS index storage | ./faiss_data |

### Frontend

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_URL` | Backend API URL | http://localhost:8000 |

### Database

| Variable | Description | Default |
|----------|-------------|---------|
| `POSTGRES_USER` | Database username | jobtinder |
| `POSTGRES_PASSWORD` | Database password | Required |
| `POSTGRES_DB` | Database name | jobtinder |

---

## Production Deployment

### Security Checklist

- [ ] Change all default passwords
- [ ] Use strong `SECRET_KEY` (32+ characters)
- [ ] Enable HTTPS
- [ ] Set proper CORS origins
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting
- [ ] Set up database backups
- [ ] Configure logging and monitoring

### Docker Production Build

```bash
# Build with production settings
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

### Nginx Reverse Proxy (Production)

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:5173;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Support

For issues and questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review container logs
3. Open an issue on GitHub

