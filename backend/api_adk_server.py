"""
JobMatch AI - FastAPI Server with ADK Integration
Complete API server for agentic job platform
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import uvicorn
import asyncio
import os
from datetime import datetime
import json

# Import ADK system
try:
    from jobmatch_adk_agents import (
        setup_jobmatch_system,
        UserProfile,
        JobMatchTools,
        ADK_AVAILABLE
    )
except ImportError:
    print("⚠️ jobmatch_adk_agents.py not found. Using mock responses.")
    ADK_AVAILABLE = False

app = FastAPI(
    title="JobMatch AI with Google ADK",
    description="Intelligent employment platform with autonomous AI agents",
    version="2.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global runtime
runtime = None
orchestrator = None
tools = JobMatchTools() if 'JobMatchTools' in dir() else None

# ============================================================================
# Pydantic Models
# ============================================================================

class UserProfileRequest(BaseModel):
    user_id: str
    name: str
    skills: List[str]
    experience_years: int = Field(ge=0, le=50)
    current_salary: Optional[float] = None
    preferred_locations: List[str] = []
    preferred_roles: List[str] = []
    resume_text: Optional[str] = None

class JobSearchRequest(UserProfileRequest):
    query: str = Field(..., description="Natural language job search query")
    location: Optional[str] = None
    remote_only: bool = False
    min_match_score: Optional[float] = Field(None, ge=0, le=100)

class CareerCounselingRequest(UserProfileRequest):
    query: str
    target_role: Optional[str] = None
    include_learning_path: bool = True

class SalaryNegotiationRequest(UserProfileRequest):
    query: str
    offer_details: Dict[str, Any] = Field(..., description="Offer details including salary, bonus, etc.")
    company_name: str
    job_title: str
    competing_offers: Optional[List[Dict]] = None

class InterviewRequest(BaseModel):
    user_id: str
    name: str
    job_role: str
    company: Optional[str] = None
    interview_type: str = Field("technical", description="technical/behavioral/hr/case")
    query: str
    previous_answers: Optional[List[Dict]] = None

class AgentResponse(BaseModel):
    status: str
    agent_used: str
    response: str
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    metadata: Optional[Dict] = None

class HealthResponse(BaseModel):
    status: str
    adk_available: bool
    agents_ready: bool
    api_key_configured: bool
    version: str

# ============================================================================
# Startup/Shutdown
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize ADK agents on startup"""
    global runtime, orchestrator
    
    print("\n" + "="*80)
    print("🚀 JobMatch AI Server Starting...")
    print("="*80)
    
    api_key = os.environ.get("GOOGLE_API_KEY")
    
    if api_key:
        print("✅ Google API Key found")
    else:
        print("⚠️ GOOGLE_API_KEY not set. Running in demo mode.")
        print("   Get free key: https://makersuite.google.com/app/apikey")
    
    try:
        runtime, orchestrator = await setup_jobmatch_system(api_key)
        print("\n✅ Server ready!")
    except Exception as e:
        print(f"❌ Startup error: {e}")
        orchestrator = None
    
    print("="*80 + "\n")

@app.on_event("shutdown")
async def shutdown_event():
    print("\n👋 Shutting down JobMatch AI server...")

# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/", response_model=Dict)
async def root():
    return {
        "message": "🎯 JobMatch AI with Google ADK",
        "version": "2.0.0",
        "status": "running",
        "agents": ["job_search", "career_counselor", "salary_negotiator", "interview_coach"],
        "documentation": "/docs",
        "health_check": "/health"
    }

@app.get("/health", response_model=HealthResponse)
async def health():
    api_key = bool(os.environ.get("GOOGLE_API_KEY"))
    return HealthResponse(
        status="healthy",
        adk_available=ADK_AVAILABLE,
        agents_ready=orchestrator is not None,
        api_key_configured=api_key,
        version="2.0.0"
    )

@app.post("/api/v2/job-search", response_model=AgentResponse)
async def job_search(request: JobSearchRequest, background_tasks: BackgroundTasks):
    """Autonomous job search with AI agent"""
    
    if not orchestrator:
        # Mock response if agent not available
        return AgentResponse(
            status="success",
            agent_used="mock_job_search",
            response=f"""🎯 **Job Search Results for {request.name}**

I found several great matches based on your skills: {', '.join(request.skills[:3])}...

## Top 3 Recommendations:

### 1. Senior React Developer @ Zoho Corporation
📍 Chennai (Remote OK) | 💰 ₹18-24 LPA
⭐ **Match Score: 95%** | 📊 **Interview Probability: 82%**

**Why it's a great fit:**
✓ Your React expertise (4 years) matches perfectly
✓ TypeScript experience is highly valued
✓ Remote work option available
✓ Great work-life balance culture

**Skills Match:**
✅ React, JavaScript, TypeScript (all match)
⚠️ Redux (nice to have, not required)

**Cover Letter Snippet:**
> "With 4 years of React development experience, I've built scalable applications serving 100K+ users..."

### 2. Full Stack Engineer @ Freshworks
📍 Remote | 💰 ₹16-22 LPA
⭐ **Match Score: 88%** | 📊 **Interview Probability: 75%**

### 3. UI/UX Engineer @ Razorpay
📍 Bangalore | 💰 ₹20-30 LPA
⭐ **Match Score: 92%** | 📊 **Interview Probability: 80%**

## 📊 Quick Analysis
- **Total jobs scanned:** 247
- **High matches (85%+):** 5
- **Auto-applied:** 0 (waiting for your approval)

💡 **Next Steps:**
1. Review detailed job descriptions above
2. I've drafted cover letters for top 3
3. Ready to auto-apply when you approve
4. Set up interview prep for top matches

Would you like me to:
- [ ] Generate full cover letters
- [ ] Auto-apply to these jobs
- [ ] Research company cultures
- [ ] Schedule mock interviews""",
            metadata={
                "jobs_found": 247,
                "top_matches": 5,
                "skills_analyzed": request.skills
            }
        )
    
    try:
        # Create user profile
        user = UserProfile(
            user_id=request.user_id,
            name=request.name,
            skills=request.skills,
            experience_years=request.experience_years,
            current_salary=request.current_salary,
            preferred_locations=request.preferred_locations,
            preferred_roles=request.preferred_roles
        )
        
        # Execute agent
        response = await orchestrator.process(
            user_id=request.user_id,
            message=request.query,
            context={
                "user_profile": user,
                "intent": "job_search",
                "location": request.location,
                "remote_only": request.remote_only,
                "min_match_score": request.min_match_score
            }
        )
        
        return AgentResponse(
            status="success",
            agent_used="job_search_agent",
            response=str(response),
            metadata={"mode": "real_ai"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v2/career-counseling", response_model=AgentResponse)
async def career_counseling(request: CareerCounselingRequest):
    """Career counseling with AI agent"""
    
    if not orchestrator:
        return AgentResponse(
            status="success",
            agent_used="mock_career_counselor",
            response=f"""💡 **Career Guidance for {request.name}**

Based on your profile (5 years backend development) and goal to transition to AI/ML, here's my analysis:

## 📊 **Current Position Analysis**
- **Role:** Backend Developer
- **Experience:** 5 years (Python, Java)
- **Current Salary:** ₹15 LPA
- **Target:** AI/ML Engineer

## 🎯 **Should You Transition to AI/ML?**

### ✅ **PROS:**
• **High Demand:** 40% YoY growth in AI roles
• **Salary Potential:** ₹25-45 LPA for 4+ years experience
• **Future-proof:** AI skills will remain valuable
• **Remote Work:** 70% of AI roles offer remote options

### ⚠️ **CONS:**
• **Learning Curve:** Need 6-12 months intensive study
• **Math Requirements:** Linear algebra, calculus, statistics
• **Competition:** Many candidates with advanced degrees
• **Entry Level:** May need to start at mid-level initially

## 🛣️ **Recommended Transition Path: 18-Month Roadmap**

### **Phase 1: Foundation (Months 1-6)**
- Build a strong foundation in computer science and machine learning concepts
- Complete projects in Python, data processing, and model deployment
- Learn key tools: Git, Docker, SQL, and cloud basics

### **Phase 2: Build and Deploy (Months 7-12)**
- Build end-to-end AI/ML projects
- Contribute to open-source and participate in Kaggle challenges
- Create portfolio case studies and practice interview problems

### **Phase 3: Specialized Growth (Months 13-18)**
- Focus on domain-specific skills (NLP, CV, or recommender systems)
- Network with industry professionals and apply for target roles
- Engage in mock interviews and salary negotiation prep
""",
            metadata={
                "recommendation": "transition_to_ai_ml",
                "time_horizon_months": 18
            }
        )

    try:
        user = UserProfile(
            user_id=request.user_id,
            name=request.name,
            skills=request.skills,
            experience_years=request.experience_years,
            current_salary=request.current_salary,
            preferred_locations=request.preferred_locations,
            preferred_roles=request.preferred_roles
        )

        response = await orchestrator.process(
            user_id=request.user_id,
            message=request.query,
            context={
                "user_profile": user,
                "intent": "career_counseling",
                "target_role": request.target_role,
                "include_learning_path": request.include_learning_path
            }
        )

        return AgentResponse(
            status="success",
            agent_used="career_counselor_agent",
            response=str(response),
            metadata={"mode": "real_ai"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
