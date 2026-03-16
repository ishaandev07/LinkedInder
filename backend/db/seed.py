"""
Database seeding script for initial data.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .database import SessionLocal, init_db
from ..models.user import User
from ..models.job import Job
from ..auth.utils import hash_password


def seed_users(db):
    """Create sample users."""
    users = [
        {
            "email": "admin@jobtinder.com",
            "hashed_password": hash_password("admin123"),
            "full_name": "Admin User",
            "role": "admin",
            "is_active": True
        },
        {
            "email": "recruiter@techcorp.com",
            "hashed_password": hash_password("recruiter123"),
            "full_name": "Sarah Johnson",
            "role": "recruiter",
            "is_active": True
        },
        {
            "email": "candidate@email.com",
            "hashed_password": hash_password("candidate123"),
            "full_name": "John Doe",
            "role": "candidate",
            "is_active": True
        }
    ]
    
    for user_data in users:
        existing = db.query(User).filter(User.email == user_data["email"]).first()
        if not existing:
            user = User(**user_data)
            db.add(user)
            print(f"Created user: {user_data['email']}")
    
    db.commit()


def seed_jobs(db):
    """Create sample job postings."""
    recruiter = db.query(User).filter(User.email == "recruiter@techcorp.com").first()
    if not recruiter:
        print("Recruiter not found, skipping job seeding")
        return
    
    jobs = [
        {
            "title": "Senior Python Developer",
            "description": "We are looking for an experienced Python developer to join our backend team. You will work on building scalable APIs and microservices.",
            "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "REST APIs"],
            "preferred_skills": ["Kubernetes", "Redis", "AWS", "CI/CD"],
            "min_experience_years": 5,
            "max_experience_years": 10,
            "seniority_level": "senior",
            "location": "Remote",
            "salary_min": 120000,
            "salary_max": 160000,
            "recruiter_id": recruiter.id,
            "is_active": True
        },
        {
            "title": "Full Stack Engineer",
            "description": "Join our product team to build innovative web applications. You'll work with React and Node.js in a fast-paced environment.",
            "required_skills": ["React", "TypeScript", "Node.js", "PostgreSQL"],
            "preferred_skills": ["GraphQL", "AWS", "Docker", "Tailwind CSS"],
            "min_experience_years": 3,
            "max_experience_years": 7,
            "seniority_level": "mid",
            "location": "New York, NY",
            "salary_min": 100000,
            "salary_max": 140000,
            "recruiter_id": recruiter.id,
            "is_active": True
        },
        {
            "title": "Machine Learning Engineer",
            "description": "We need an ML engineer to help build and deploy machine learning models for our recommendation system.",
            "required_skills": ["Python", "TensorFlow", "PyTorch", "Machine Learning", "SQL"],
            "preferred_skills": ["MLOps", "Kubernetes", "Spark", "AWS SageMaker"],
            "min_experience_years": 4,
            "max_experience_years": 8,
            "seniority_level": "senior",
            "location": "San Francisco, CA",
            "salary_min": 150000,
            "salary_max": 200000,
            "recruiter_id": recruiter.id,
            "is_active": True
        }
    ]
    
    for job_data in jobs:
        existing = db.query(Job).filter(
            Job.title == job_data["title"],
            Job.recruiter_id == recruiter.id
        ).first()
        if not existing:
            job = Job(**job_data)
            db.add(job)
            print(f"Created job: {job_data['title']}")
    
    db.commit()


def main():
    """Run database seeding."""
    print("Initializing database...")
    init_db()
    
    print("Seeding database...")
    db = SessionLocal()
    
    try:
        seed_users(db)
        seed_jobs(db)
        print("Database seeding completed successfully!")
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()
