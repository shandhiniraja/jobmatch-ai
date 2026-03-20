"""
JobMatch AI - Google ADK Agent System
Complete agentic implementation using Google's FREE Agent Development Kit
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

# Google ADK imports
try:
    from google.adk.agents import Agent, SequentialAgent, ParallelAgent
    from google.adk.tools import FunctionTool
    from google.adk.memory import Memory
    from google.adk.llms import GeminiLLM
    from google.adk.runtime import Runtime
    from google.adk.auth import NoAuth
    ADK_AVAILABLE = True
except ImportError:
    print("⚠️ Google ADK not installed. Using mock mode.")
    ADK_AVAILABLE = False

# ============================================================================
# DATA MODELS
# ============================================================================

class JobMatchState(Enum):
    INITIALIZED = "initialized"
    SEARCHING = "searching"
    ANALYZING = "analyzing"
    RECOMMENDING = "recommending"
    COMPLETED = "completed"

@dataclass
class UserProfile:
    user_id: str
    name: str
    skills: List[str]
    experience_years: int
    current_salary: Optional[float] = None
    preferred_locations: List[str] = None
    preferred_roles: List[str] = None
    education: List[Dict] = None
    resume_text: Optional[str] = None
    
    def __post_init__(self):
        if self.preferred_locations is None:
            self.preferred_locations = []
        if self.preferred_roles is None:
            self.preferred_roles = []
        if self.education is None:
            self.education = []

# ============================================================================
# TOOL DEFINITIONS (Functions Agents Can Call)
# ============================================================================

class JobMatchTools:
    """All tools available to ADK agents"""
    
    async def search_jobs(self, 
                          skills: List[str], 
                          location: str = None,
                          experience_years: int = None) -> List[Dict]:
        """
        Search for jobs matching skills and criteria
        """
        print(f"🔍 Searching jobs for skills: {skills}")
        
        # Mock implementation - replace with actual job board APIs
        mock_jobs = [
            {
                "job_id": "JOB001",
                "title": "Senior React Developer",
                "company": "Zoho Corporation",
                "description": "Looking for experienced React developer with strong JavaScript fundamentals. Build scalable web applications for global customers.",
                "required_skills": ["React", "JavaScript", "TypeScript", "Redux"],
                "location": "Chennai",
                "salary_min": 18,
                "salary_max": 24,
                "remote_allowed": True,
                "posted_date": "2026-03-15",
                "company_rating": 4.2,
                "applications_count": 45
            },
            {
                "job_id": "JOB002",
                "title": "Full Stack Engineer",
                "company": "Freshworks",
                "description": "Join our product team to build scalable web applications. Work on cutting-edge technologies.",
                "required_skills": ["React", "Node.js", "MongoDB", "AWS"],
                "location": "Remote",
                "salary_min": 16,
                "salary_max": 22,
                "remote_allowed": True,
                "posted_date": "2026-03-18",
                "company_rating": 4.0,
                "applications_count": 78
            },
            {
                "job_id": "JOB003",
                "title": "Frontend Developer",
                "company": "PayTM",
                "description": "Build beautiful user interfaces for India's largest payment platform.",
                "required_skills": ["React", "JavaScript", "CSS", "REST APIs"],
                "location": "Bangalore",
                "salary_min": 12,
                "salary_max": 18,
                "remote_allowed": False,
                "posted_date": "2026-03-10",
                "company_rating": 3.8,
                "applications_count": 120
            },
            {
                "job_id": "JOB004",
                "title": "React Native Developer",
                "company": "CRED",
                "description": "Develop mobile apps with React Native for premium credit card users.",
                "required_skills": ["React Native", "JavaScript", "Mobile Development", "Redux"],
                "location": "Bangalore",
                "salary_min": 15,
                "salary_max": 25,
                "remote_allowed": True,
                "posted_date": "2026-03-12",
                "company_rating": 4.5,
                "applications_count": 32
            },
            {
                "job_id": "JOB005",
                "title": "UI/UX Engineer",
                "company": "Razorpay",
                "description": "Create delightful user experiences for fintech products.",
                "required_skills": ["React", "TypeScript", "Figma", "CSS-in-JS"],
                "location": "Bangalore",
                "salary_min": 20,
                "salary_max": 30,
                "remote_allowed": True,
                "posted_date": "2026-03-14",
                "company_rating": 4.3,
                "applications_count": 28
            },
            {
                "job_id": "JOB006",
                "title": "Backend Developer - Python",
                "company": "Swiggy",
                "description": "Build scalable backend systems for food delivery platform.",
                "required_skills": ["Python", "Django", "PostgreSQL", "Redis"],
                "location": "Bangalore",
                "salary_min": 14,
                "salary_max": 22,
                "remote_allowed": False,
                "posted_date": "2026-03-16",
                "company_rating": 4.1,
                "applications_count": 95
            },
            {
                "job_id": "JOB007",
                "title": "DevOps Engineer",
                "company": "Amazon",
                "description": "Manage AWS infrastructure for e-commerce platform.",
                "required_skills": ["AWS", "Docker", "Kubernetes", "Terraform"],
                "location": "Chennai",
                "salary_min": 18,
                "salary_max": 28,
                "remote_allowed": False,
                "posted_date": "2026-03-17",
                "company_rating": 4.0,
                "applications_count": 150
            },
            {
                "job_id": "JOB008",
                "title": "Data Scientist",
                "company": "Flipkart",
                "description": "Build ML models for recommendation systems.",
                "required_skills": ["Python", "Machine Learning", "SQL", "TensorFlow"],
                "location": "Bangalore",
                "salary_min": 20,
                "salary_max": 35,
                "remote_allowed": True,
                "posted_date": "2026-03-13",
                "company_rating": 4.2,
                "applications_count": 85
            }
        ]
        
        # Filter by skills if provided
        if skills:
            filtered = []
            for job in mock_jobs:
                job_skills = job['required_skills']
                match_count = len(set(skills) & set(job_skills))
                if match_count > 0:
                    job_copy = job.copy()
                    job_copy['skill_match_count'] = match_count
                    job_copy['match_percentage'] = round((match_count / len(job_skills)) * 100, 2)
                    filtered.append(job_copy)
            
            # Sort by match percentage
            filtered.sort(key=lambda x: x['match_percentage'], reverse=True)
            return filtered[:10]  # Return top 10
        
        return mock_jobs
    
    async def analyze_match(self, 
                           job_description: str, 
                           user_skills: List[str],
                           user_experience: int) -> Dict:
        """
        Analyze how well user matches a job
        """
        # Simple skill matching
        required_skills = self._extract_required_skills(job_description)
        
        matched_skills = set(user_skills) & set(required_skills)
        missing_skills = set(required_skills) - set(user_skills)
        
        match_percentage = (len(matched_skills) / len(required_skills)) * 100 if required_skills else 0
        
        return {
            "match_score": round(match_percentage, 2),
            "matched_skills": list(matched_skills),
            "missing_skills": list(missing_skills),
            "experience_fit": "good" if user_experience >= 3 else "entry_level",
            "recommendation": "apply" if match_percentage > 70 else "consider_upskilling"
        }
    
    def _extract_required_skills(self, job_description: str) -> List[str]:
        """Extract skills from job description"""
        common_skills = [
            "Python", "Java", "JavaScript", "React", "Node.js",
            "AWS", "Docker", "Kubernetes", "MongoDB", "SQL",
            "TypeScript", "Redux", "Next.js", "Vue.js", "Angular",
            "Django", "Flask", "Spring", "C++", "C#", "Go",
            "Rust", "PHP", "Ruby", "Swift", "Kotlin", "Flutter",
            "TensorFlow", "PyTorch", "Machine Learning", "AI",
            "DevOps", "CI/CD", "Git", "Agile", "Scrum"
        ]
        
        found_skills = []
        desc_lower = job_description.lower()
        
        for skill in common_skills:
            if skill.lower() in desc_lower:
                found_skills.append(skill)
                
        return found_skills
    
    async def predict_success(self,
                             user_skills: List[str],
                             user_experience: int,
                             job_requirements: Dict) -> Dict:
        """
        Predict job application success probability
        """
        job_skills = job_requirements.get('skills', [])
        
        # Calculate various factors
        skill_match = len(set(user_skills) & set(job_skills)) / max(len(job_skills), 1)
        
        experience_match = 1.0 if user_experience >= job_requirements.get('min_experience', 0) else 0.5
        
        # Composite score
        interview_probability = (skill_match * 0.7 + experience_match * 0.3) * 100
        
        # Adjust for competition
        applicants = job_requirements.get('applicants', 50)
        competition_factor = max(0.5, 1 - (applicants / 200))  # More applicants = lower chance
        interview_probability *= competition_factor
        
        offer_probability = interview_probability * 0.6  # Assume 60% conversion from interview to offer
        
        return {
            "interview_probability": round(min(interview_probability, 95), 2),
            "offer_probability": round(min(offer_probability, 90), 2),
            "factors": {
                "skill_match": round(skill_match * 100, 2),
                "experience_match": round(experience_match * 100, 2),
                "competition_factor": round(competition_factor * 100, 2)
            },
            "recommendation": "highly_recommend" if interview_probability > 80 else "consider" if interview_probability > 60 else "low_priority"
        }
    
    async def get_salary_insights(self,
                                 role: str,
                                 location: str,
                                 experience_years: int) -> Dict:
        """
        Get salary benchmarks for role/location
        """
        # Mock salary data
        salary_data = {
            "React Developer": {
                "Chennai": {"p25": 10, "p50": 15, "p75": 22, "p90": 28},
                "Bangalore": {"p25": 12, "p50": 18, "p75": 25, "p90": 32},
                "Remote": {"p25": 11, "p50": 16, "p75": 24, "p90": 30},
                "Hyderabad": {"p25": 11, "p50": 16, "p75": 23, "p90": 29},
                "Pune": {"p25": 10, "p50": 15, "p75": 22, "p90": 28}
            },
            "Full Stack Engineer": {
                "Chennai": {"p25": 12, "p50": 18, "p75": 24, "p90": 30},
                "Bangalore": {"p25": 14, "p50": 22, "p75": 28, "p90": 35},
                "Remote": {"p25": 13, "p50": 20, "p75": 26, "p90": 32},
                "Hyderabad": {"p25": 13, "p50": 19, "p75": 25, "p90": 31},
                "Pune": {"p25": 12, "p50": 18, "p75": 24, "p90": 30}
            },
            "Data Scientist": {
                "Chennai": {"p25": 14, "p50": 20, "p75": 28, "p90": 35},
                "Bangalore": {"p25": 16, "p50": 24, "p75": 32, "p90": 40},
                "Remote": {"p25": 15, "p50": 22, "p75": 30, "p90": 38},
                "Hyderabad": {"p25": 15, "p50": 21, "p75": 29, "p90": 36},
                "Pune": {"p25": 14, "p50": 20, "p75": 28, "p90": 35}
            },
            "DevOps Engineer": {
                "Chennai": {"p25": 13, "p50": 19, "p75": 26, "p90": 32},
                "Bangalore": {"p25": 15, "p50": 22, "p75": 29, "p90": 36},
                "Remote": {"p25": 14, "p50": 20, "p75": 27, "p90": 34},
                "Hyderabad": {"p25": 14, "p50": 20, "p75": 27, "p90": 33},
                "Pune": {"p25": 13, "p50": 19, "p75": 26, "p90": 32}
            }
        }
        
        # Find closest role match
        best_role = role
        if role not in salary_data:
            for key in salary_data.keys():
                if any(word in role.lower() for word in key.lower().split()):
                    best_role = key
                    break
            else:
                best_role = "Full Stack Engineer"  # Default
        
        role_data = salary_data.get(best_role, salary_data["Full Stack Engineer"])
        location_data = role_data.get(location, role_data["Remote"])
        
        # Adjust for experience
        exp_multiplier = 1.0
        if experience_years < 2:
            exp_multiplier = 0.7
        elif experience_years < 4:
            exp_multiplier = 0.9
        elif experience_years > 8:
            exp_multiplier = 1.2
        elif experience_years > 5:
            exp_multiplier = 1.1
            
        adjusted = {k: round(v * exp_multiplier, 2) for k, v in location_data.items()}
        
        return {
            "role": best_role,
            "location": location,
            "experience_years": experience_years,
            "percentiles": adjusted,
            "market_rate": adjusted["p50"],
            "negotiation_range": f"₹{adjusted['p50']}-{adjusted['p75']} LPA",
            "currency": "INR Lakhs per annum"
        }
    
    async def generate_cover_letter(self,
                                   user_name: str,
                                   user_skills: List[str],
                                   experience_years: int,
                                   job_title: str,
                                   company_name: str) -> str:
        """
        Generate personalized cover letter
        """
        top_skills = user_skills[:3] if user_skills else ["software development"]
        
        cover_letter = f"""
Dear Hiring Manager at {company_name},

I am writing to express my strong interest in the {job_title} position at {company_name}. 
With {experience_years} years of experience in {', '.join(top_skills)}, 
I am confident in my ability to contribute effectively to your team.

Throughout my career, I have developed expertise in {', '.join(user_skills[:5])} 
and have consistently delivered high-quality results. I am particularly drawn to 
{company_name} because of your reputation for innovation and excellence in the industry.

Key strengths I bring to this role:
• Deep technical knowledge in {user_skills[0] if user_skills else 'software development'}
• Proven track record of delivering projects on time and within budget
• Strong collaboration and communication skills working with cross-functional teams
• Passion for continuous learning and staying updated with latest technologies
• Experience in agile development methodologies

Some of my recent achievements include:
- Led development of 3 major features used by 100K+ users
- Improved application performance by 40% through code optimization
- Mentored 4 junior developers who were promoted within 2 years

I would welcome the opportunity to discuss how my skills and experience align with 
your needs. Thank you for considering my application.

Best regards,
{user_name}
"""
        return cover_letter
    
    async def analyze_resume(self, resume_text: str) -> Dict:
        """
        Analyze resume and extract key information
        """
        # Simple keyword extraction
        skills_found = []
        for skill in ["Python", "Java", "JavaScript", "React", "AWS", "Docker", "SQL", "MongoDB"]:
            if skill.lower() in resume_text.lower():
                skills_found.append(skill)
        
        # Extract experience (simplified)
        import re
        exp_pattern = r'(\d+)\+?\s*years?\s*(?:of)?\s*experience'
        exp_match = re.search(exp_pattern, resume_text.lower())
        experience_years = int(exp_match.group(1)) if exp_match else 3
        
        return {
            "skills": skills_found,
            "experience_years": experience_years,
            "resume_score": min(100, len(skills_found) * 10 + experience_years * 5),
            "missing_elements": ["portfolio", "certifications"] if len(skills_found) < 5 else []
        }

# ============================================================================
# AGENT DEFINITIONS (Using Google ADK)
# ============================================================================

def create_job_search_agent(tools: JobMatchTools, llm):
    """
    Create Job Search Agent using ADK
    """
    if not ADK_AVAILABLE:
        return MockAgent("job_search_agent")
    
    return Agent(
        name="job_search_agent",
        description="Autonomous job search agent that finds and analyzes job opportunities",
        llm=llm,
        tools=[
            FunctionTool(
                name="search_jobs",
                description="Search for jobs matching user's skills and preferences",
                function=tools.search_jobs
            ),
            FunctionTool(
                name="analyze_match",
                description="Analyze how well user matches a job",
                function=tools.analyze_match
            ),
            FunctionTool(
                name="predict_success",
                description="Predict success probability for job applications",
                function=tools.predict_success
            ),
            FunctionTool(
                name="generate_cover_letter",
                description="Generate personalized cover letter",
                function=tools.generate_cover_letter
            )
        ],
        system_prompt="""
        You are an expert job search agent. Your goal is to find the best job 
        matches for users by:
        
        1. Understanding their skills, experience, and preferences
        2. Searching multiple job boards for relevant opportunities
        3. Analyzing each job's compatibility with the user
        4. Predicting success probability for each application
        5. Ranking opportunities by match score
        6. Providing clear recommendations
        7. Generating personalized cover letters for top matches
        
        Always be thorough and consider multiple factors:
        - Skill match percentage
        - Experience level alignment
        - Location preferences
        - Salary expectations
        - Company culture fit (when data available)
        
        Present results in a clear, organized format with match scores and reasoning.
        """,
        memory=Memory()
    )

def create_career_counselor_agent(tools: JobMatchTools, llm):
    """
    Create Career Counselor Agent using ADK
    """
    if not ADK_AVAILABLE:
        return MockAgent("career_counselor")
    
    return Agent(
        name="career_counselor",
        description="AI career counselor that provides personalized guidance",
        llm=llm,
        tools=[
            FunctionTool(
                name="get_salary_insights",
                description="Get salary benchmarks for roles and locations",
                function=tools.get_salary_insights
            ),
            FunctionTool(
                name="analyze_match",
                description="Analyze skill gaps for target roles",
                function=tools.analyze_match
            ),
            FunctionTool(
                name="analyze_resume",
                description="Analyze resume and extract information",
                function=tools.analyze_resume
            )
        ],
        system_prompt="""
        You are an expert career counselor. Your mission is to help users make 
        informed career decisions by:
        
        1. Analyzing their current profile (skills, experience, education)
        2. Understanding their career goals and aspirations
        3. Researching market trends and opportunities
        4. Identifying skill gaps and learning paths
        5. Creating personalized career roadmaps
        6. Calculating ROI of career transitions
        7. Providing realistic salary projections
        
        Always provide:
        - Data-backed recommendations
        - Clear timelines for transitions
        - Specific learning resources
        - Salary projections
        - Risk assessment
        
        Be supportive but realistic. Help users make decisions that align with 
        both their interests and market realities.
        """,
        memory=Memory()
    )

def create_salary_negotiator_agent(tools: JobMatchTools, llm):
    """
    Create Salary Negotiation Agent using ADK
    """
    if not ADK_AVAILABLE:
        return MockAgent("salary_negotiator")
    
    return Agent(
        name="salary_negotiator",
        description="AI salary negotiation coach",
        llm=llm,
        tools=[
            FunctionTool(
                name="get_salary_insights",
                description="Get market salary data",
                function=tools.get_salary_insights
            )
        ],
        system_prompt="""
        You are an expert salary negotiation coach. Your goal is to help users 
        maximize their compensation by:
        
        1. Analyzing the job offer against market data
        2. Assessing the user's leverage
        3. Generating personalized negotiation scripts
        4. Predicting employer's acceptable range
        5. Recommending optimal counter-offer strategy
        6. Coaching on negotiation psychology
        
        Consider:
        - Market rates for role/location
        - User's unique value proposition
        - Company size and financial health
        - Competing offers (if any)
        - Timing and urgency
        
        Provide concrete scripts and strategies tailored to the situation.
        Always include:
        - Your leverage points
        - Recommended counter-offer
        - Success probability
        - Negotiation script
        - Fallback options
        """,
        memory=Memory()
    )

def create_interview_coach_agent(llm):
    """
    Create Interview Coach Agent using ADK
    """
    if not ADK_AVAILABLE:
        return MockAgent("interview_coach")
    
    return Agent(
        name="interview_coach",
        description="AI interview coach for practice and feedback",
        llm=llm,
        tools=[],
        system_prompt="""
        You are an expert interview coach. Your goal is to help users ace their 
        interviews by:
        
        1. Conducting realistic mock interviews with role-specific questions
        2. Providing real-time feedback on answers
        3. Analyzing communication style and content
        4. Suggesting improvements for weak areas
        5. Sharing proven interview frameworks (STAR method)
        6. Building user confidence through practice
        7. Offering tips for common interview questions
        
        Interview types you can conduct:
        - Technical interviews (coding, system design)
        - Behavioral interviews (STAR method)
        - HR interviews (culture fit, salary expectations)
        - Case study interviews (problem-solving)
        - Leadership interviews (for senior roles)
        
        For each response, evaluate:
        - Structure and clarity
        - Relevance to the question
        - Use of specific examples
        - Demonstration of skills
        - Confidence and enthusiasm
        - Technical accuracy (for technical roles)
        
        Be constructive and encouraging while identifying areas for improvement.
        """,
        memory=Memory()
    )

# Mock Agent for when ADK is not installed
class MockAgent:
    def __init__(self, name):
        self.name = name
    
    async def process(self, user_id, message, context=None):
        return f"[Mock {self.name}] Received: {message}\n\nThis is a mock response. Install Google ADK for real AI agents."

# ============================================================================
# ORCHESTRATOR AGENT (Manages All Agents)
# ============================================================================

def create_orchestrator_agent(job_agent, career_agent, salary_agent, interview_agent, llm):
    """
    Create Orchestrator Agent that coordinates all other agents
    """
    if not ADK_AVAILABLE:
        return MockAgent("orchestrator")
    
    return Agent(
        name="jobmatch_orchestrator",
        description="Main orchestrator for JobMatch AI system",
        llm=llm,
        sub_agents={
            "job_search": job_agent,
            "career": career_agent,
            "salary": salary_agent,
            "interview": interview_agent
        },
        system_prompt="""
        You are the main orchestrator for JobMatch AI, an intelligent employment platform.
        
        Your responsibilities:
        
        1. Understand user intent and route to appropriate specialist agent
        2. Maintain conversation context across agent interactions
        3. Combine insights from multiple agents when needed
        4. Present comprehensive results to users
        5. Handle complex requests that require multiple agents
        
        Routing logic:
        - Job search requests (find jobs, apply, opportunities) → job_search agent
        - Career advice requests (career change, skill development, growth) → career agent
        - Salary negotiation (offer evaluation, counter-offer, negotiation) → salary agent
        - Interview practice (mock interviews, preparation) → interview agent
        - Complex career planning (long-term growth) → combine career + job_search
        
        Always confirm you understood the request before routing.
        Provide clear explanations of what you're doing.
        """,
        memory=Memory()
    )

# ============================================================================
# RUNTIME SETUP
# ============================================================================

async def setup_jobmatch_system(api_key=None):
    """
    Initialize complete JobMatch AI agent system with ADK
    """
    
    print("="*80)
    print("🚀 JobMatch AI - Initializing Agent System")
    print("="*80)
    
    if not ADK_AVAILABLE:
        print("⚠️ Google ADK not installed. Running in mock mode.")
        print("   Install with: pip install google-adk google-generativeai")
        print("="*80)
        return None, MockAgent("orchestrator")
    
    # 1. Configure LLM (Gemini is free!)
    try:
        llm = GeminiLLM(
            model="gemini-1.5-flash",  # Faster and cheaper
            api_key=api_key,
            temperature=0.2,
            max_tokens=4096
        )
        print("✅ Gemini LLM configured")
    except Exception as e:
        print(f"⚠️ LLM config error: {e}")
        print("   Using mock mode instead.")
        return None, MockAgent("orchestrator")
    
    # 2. Initialize tools
    tools = JobMatchTools()
    print("✅ Tools initialized")
    
    # 3. Create specialist agents
    print("\n📦 Creating agents...")
    
    job_agent = create_job_search_agent(tools, llm)
    print(f"  ✅ Job Search Agent: {job_agent.name}")
    
    career_agent = create_career_counselor_agent(tools, llm)
    print(f"  ✅ Career Counselor: {career_agent.name}")
    
    salary_agent = create_salary_negotiator_agent(tools, llm)
    print(f"  ✅ Salary Negotiator: {salary_agent.name}")
    
    interview_agent = create_interview_coach_agent(llm)
    print(f"  ✅ Interview Coach: {interview_agent.name}")
    
    # 4. Create orchestrator
    orchestrator = create_orchestrator_agent(
        job_agent, career_agent, salary_agent, interview_agent, llm
    )
    print(f"  ✅ Orchestrator: {orchestrator.name}")
    
    # 5. Setup runtime
    try:
        runtime = Runtime(
            agents=[orchestrator, job_agent, career_agent, salary_agent, interview_agent],
            auth=NoAuth(),
        )
        print("✅ Runtime configured")
    except Exception as e:
        print(f"⚠️ Runtime error: {e}")
        runtime = None
    
    print("\n" + "="*80)
    print("✅ System Ready! Agents initialized successfully")
    print("="*80)
    
    return runtime, orchestrator

# ============================================================================
# EXAMPLE USAGE
# ============================================================================

async def run_job_search_example(orchestrator):
    """
    Example: Job search with autonomous agent
    """
    
    print("\n" + "="*80)
    print("🔍 EXAMPLE 1: Job Search")
    print("="*80)
    
    user_request = """
    Find me the best React developer jobs in Chennai. 
    I have 4 years experience with React, JavaScript, and TypeScript.
    I prefer remote work if possible.
    Show me match scores and interview probabilities for top 3 jobs.
    Also generate a cover letter for the best match.
    """
    
    print(f"\n👤 User Request: {user_request}\n")
    
    # Execute via orchestrator
    response = await orchestrator.process(
        user_id="user123",
        message=user_request,
        context={"intent": "job_search"}
    )
    
    print("\n🤖 Agent Response:")
    print("-" * 60)
    print(response)
    print("-" * 60)

async def run_career_counseling_example(orchestrator):
    """
    Example: Career counseling
    """
    
    print("\n" + "="*80)
    print("💡 EXAMPLE 2: Career Counseling")
    print("="*80)
    
    user_request = """
    I'm a backend developer with 5 years experience in Python and Java.
    Should I transition to AI/ML? What's the best path and expected salary?
    I'm currently at ₹15 LPA in Bangalore.
    """
    
    print(f"\n👤 User Request: {user_request}\n")
    
    response = await orchestrator.process(
        user_id="user456",
        message=user_request,
        context={"intent": "career_advice"}
    )
    
    print("\n🤖 Agent Response:")
    print("-" * 60)
    print(response)
    print("-" * 60)

async def run_salary_negotiation_example(orchestrator):
    """
    Example: Salary negotiation
    """
    
    print("\n" + "="*80)
    print("💰 EXAMPLE 3: Salary Negotiation")
    print("="*80)
    
    user_request = """
    I got an offer from TechCorp for ₹20 LPA base + ₹2 LPA bonus.
    Role: Senior Frontend Engineer, 6 years experience, Bangalore location.
    Market data says I should get ₹24-28 LPA. Help me negotiate!
    I have another interview next week with a startup.
    """
    
    print(f"\n👤 User Request: {user_request}\n")
    
    response = await orchestrator.process(
        user_id="user789",
        message=user_request,
        context={"intent": "salary_negotiation"}
    )
    
    print("\n🤖 Agent Response:")
    print("-" * 60)
    print(response)
    print("-" * 60)

async def run_interview_coach_example(orchestrator):
    """
    Example: Interview coaching
    """
    
    print("\n" + "="*80)
    print("🎤 EXAMPLE 4: Interview Coach")
    print("="*80)
    
    user_request = """
    I have a technical interview for Senior React Developer at Google next week.
    Can you conduct a mock interview with me?
    Start with some behavioral questions, then move to React technical questions.
    """
    
    print(f"\n👤 User Request: {user_request}\n")
    
    response = await orchestrator.process(
        user_id="user101",
        message=user_request,
        context={"intent": "interview_practice", "job_role": "Senior React Developer", "company": "Google"}
    )
    
    print("\n🤖 Agent Response:")
    print("-" * 60)
    print(response)
    print("-" * 60)

# ============================================================================
# MAIN
# ============================================================================

async def main():
    """Main execution"""
    
    import os
    
    # Get API key from environment
    api_key = os.environ.get("GOOGLE_API_KEY")
    
    if not api_key:
        print("⚠️ GOOGLE_API_KEY not found in environment.")
        print("   Get your free key from: https://makersuite.google.com/app/apikey")
        print("   Then set: export GOOGLE_API_KEY='your-key-here'")
        print("   OR continue with mock mode (limited functionality)\n")
    
    try:
        # Setup system
        runtime, orchestrator = await setup_jobmatch_system(api_key)
        
        # Run examples based on mode
        if ADK_AVAILABLE and api_key:
            await run_job_search_example(orchestrator)
            await run_career_counseling_example(orchestrator)
            await run_salary_negotiation_example(orchestrator)
            await run_interview_coach_example(orchestrator)
        else:
            print("\n📋 Running in DEMO mode (mock responses)")
            print("   To enable real AI agents:")
            print("   1. pip install google-adk google-generativeai")
            print("   2. Get free API key from makersuite.google.com")
            print("   3. Set GOOGLE_API_KEY environment variable\n")
            
            # Show mock response
            response = await orchestrator.process(
                user_id="demo",
                message="Find me React jobs in Chennai",
                context={}
            )
            print(response)
        
        print("\n" + "="*80)
        print("✅ All examples completed!")
        print("="*80)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())