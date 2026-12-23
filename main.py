"""
Intelligent Resume Optimization Platform - Main FastAPI Application
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import os
import json
import asyncio
from dotenv import load_dotenv

# Import custom modules
from database import Database
from resume_parser import ResumeParser
from ats_engine import ATSEngine
from auth import AuthHandler

load_dotenv()

app = FastAPI(
    title="Intelligent Resume Optimization Platform",
    description="AI-powered resume analyzer and career assistant",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
db = Database()
resume_parser = ResumeParser()
ats_engine = ATSEngine()
auth_handler = AuthHandler()

# ============== MODELS ==============

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class JobDescriptionInput(BaseModel):
    job_description: str
    resume_text: Optional[str] = None

class AnalysisRequest(BaseModel):
    resume_text: str
    job_description: str
    user_id: Optional[str] = None

class MockInterviewRequest(BaseModel):
    resume_text: str
    job_description: str
    interview_type: str = "technical"  # technical, hr, behavioral

# ============== AUTH ENDPOINTS ==============

@app.post("/api/auth/register")
async def register(user: UserCreate):
    """Register a new user"""
    existing_user = await db.get_user_by_email(user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = auth_handler.get_password_hash(user.password)
    user_data = {
        "email": user.email,
        "password": hashed_password,
        "name": user.name,
        "created_at": datetime.utcnow(),
        "subscription": "free",
        "analyses_count": 0
    }
    
    user_id = await db.create_user(user_data)
    token = auth_handler.create_access_token({"sub": user.email, "user_id": str(user_id)})
    
    return {
        "success": True,
        "access_token": token,
        "token_type": "bearer",
        "user": {"email": user.email, "name": user.name, "user_id": str(user_id)}
    }

@app.post("/api/auth/login")
async def login(user: UserLogin):
    """Login user"""
    db_user = await db.get_user_by_email(user.email)
    if not db_user or not auth_handler.verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = auth_handler.create_access_token({"sub": user.email, "user_id": str(db_user["_id"])})
    
    return {
        "success": True,
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "email": db_user["email"],
            "name": db_user["name"],
            "user_id": str(db_user["_id"])
        }
    }

# ============== RESUME PARSING ==============

@app.post("/api/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    """Parse uploaded resume file and extract text"""
    try:
        content = await file.read()
        filename = file.filename.lower()
        
        if filename.endswith('.pdf'):
            text = await resume_parser.parse_pdf(content)
        elif filename.endswith('.docx'):
            text = await resume_parser.parse_docx(content)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PDF or DOCX.")
        
        # Extract structured data from resume
        structured_data = await resume_parser.extract_structured_data(text)
        
        return {
            "success": True,
            "text": text,
            "structured_data": structured_data,
            "filename": file.filename
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {str(e)}")

# ============== ATS ANALYSIS ==============

@app.post("/api/analyze")
async def analyze_resume(request: AnalysisRequest):
    """
    Perform comprehensive ATS analysis on resume against job description
    Uses strict scoring logic with high differentiation
    """
    try:
        # Perform ATS analysis
        analysis_result = await ats_engine.analyze(
            resume_text=request.resume_text,
            job_description=request.job_description
        )
        
        # Save analysis to database if user is provided
        if request.user_id:
            analysis_record = {
                "user_id": request.user_id,
                "resume_text": request.resume_text[:1000],  # Store preview
                "job_description": request.job_description[:500],
                "ats_score": analysis_result["ats_score"],
                "verdict": analysis_result["verdict"],
                "created_at": datetime.utcnow(),
                "full_analysis": analysis_result
            }
            await db.save_analysis(analysis_record)
            await db.increment_analysis_count(request.user_id)
        
        return {
            "success": True,
            "analysis": analysis_result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

# ============== RECRUITER BRAIN SIMULATION ==============

@app.post("/api/recruiter-simulation")
async def recruiter_simulation(request: AnalysisRequest):
    """
    Simulate what a recruiter sees in the first 6 seconds
    """
    result = await ats_engine.recruiter_simulation(
        resume_text=request.resume_text,
        job_description=request.job_description
    )
    return {"success": True, "simulation": result}

# ============== JOB MATCH PROBABILITY ==============

@app.post("/api/job-match-probability")
async def calculate_job_match(request: AnalysisRequest):
    """
    Calculate probability of getting shortlisted
    """
    result = await ats_engine.calculate_job_match_probability(
        resume_text=request.resume_text,
        job_description=request.job_description
    )
    return {"success": True, "probability": result}

# ============== AI MOCK INTERVIEW ==============

@app.post("/api/generate-interview-questions")
async def generate_interview_questions(request: MockInterviewRequest):
    """
    Generate AI-powered interview questions based on resume and job
    """
    questions = await ats_engine.generate_interview_questions(
        resume_text=request.resume_text,
        job_description=request.job_description,
        interview_type=request.interview_type
    )
    return {"success": True, "questions": questions}

# ============== RESUME DNA ANALYSIS ==============

@app.post("/api/resume-dna")
async def analyze_resume_dna(request: AnalysisRequest):
    """
    Perform Resume DNA analysis - skills, experience, impact breakdown
    """
    dna_result = await ats_engine.analyze_resume_dna(
        resume_text=request.resume_text,
        job_description=request.job_description
    )
    return {"success": True, "dna": dna_result}

# ============== RESUME HEATMAP ==============

@app.post("/api/resume-heatmap")
async def generate_heatmap(request: AnalysisRequest):
    """
    Generate section-by-section heatmap of resume
    """
    heatmap = await ats_engine.generate_heatmap(
        resume_text=request.resume_text,
        job_description=request.job_description
    )
    return {"success": True, "heatmap": heatmap}

# ============== HIDDEN KEYWORD ENGINE ==============

@app.post("/api/suggest-keywords")
async def suggest_keywords(request: AnalysisRequest):
    """
    Suggest ATS-friendly keywords missing from resume
    """
    keywords = await ats_engine.suggest_keywords(
        resume_text=request.resume_text,
        job_description=request.job_description
    )
    return {"success": True, "keywords": keywords}

# ============== SMART RESUME PERSONALIZATION ==============

@app.post("/api/personalize-resume")
async def personalize_resume(request: AnalysisRequest, target: str = "mnc"):
    """
    Generate personalized resume version (MNC or Startup)
    """
    personalized = await ats_engine.personalize_resume(
        resume_text=request.resume_text,
        job_description=request.job_description,
        target=target
    )
    return {"success": True, "personalized_resume": personalized}

# ============== USER HISTORY ==============

@app.get("/api/history/{user_id}")
async def get_user_history(user_id: str):
    """Get user's analysis history"""
    history = await db.get_user_analyses(user_id)
    return {"success": True, "history": history}

# ============== GAMIFICATION ==============

@app.get("/api/user-progress/{user_id}")
async def get_user_progress(user_id: str):
    """Get user's gamification progress"""
    progress = await db.get_user_progress(user_id)
    return {"success": True, "progress": progress}

# ============== HEALTH CHECK ==============

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)