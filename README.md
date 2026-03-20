# jobmatch-ai-complete

Project scaffold for JobMatch AI (backend + frontend + docker).

## Structure

jobmatch-ai-complete/
├── backend/
│   ├── jobmatch_adk_agents.py
│   ├── api_adk_server.py
│   ├── requirements-adk.txt
│   └── .env.example
├── frontend/
│   ├── index.html
│   └── styles/
│       └── style.css
├── docker/
│   ├── Dockerfile.adk
│   └── docker-compose-adk.yml
├── scripts/
│   ├── setup-adk.sh
│   └── start-dev.sh

## Quick start

1. In PowerShell:

   cd d:\\teamproject1\\jobmatch-ai
   bash scripts/setup-adk.sh
   bash scripts/start-dev.sh

2. Use the API:
   - POST /postings
   - POST /match

3. Open `frontend/index.html` in browser for demo UI.
# JobMatch AI - Intelligent Employment Platform 🤖🎯

[![Google ADK](https://img.shields.io/badge/Google-ADK-blue)](https://github.com/google/adk)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![Gemini AI](https://img.shields.io/badge/Gemini-AI-yellow)](https://deepmind.google/technologies/gemini/)

## 🚀 Overview

JobMatch AI is a next-generation intelligent employment platform that revolutionizes the traditional job search and recruitment process using **Advanced AI Agents** powered by Google's Agent Development Kit (ADK).

### ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🔍 **AI Job Search Agent** | Autonomous job search with semantic matching |
| 💡 **Career Counselor** | Personalized career guidance and transition planning |
| 💰 **Salary Negotiator** | AI-powered negotiation strategies |
| 🎤 **Interview Coach** | Mock interviews with real-time feedback |
| 📊 **Market Intelligence** | Real-time salary insights and trends |

## 🛠️ Technology Stack

- **Google ADK** - Agent Development Kit for multi-agent orchestration
- **Gemini AI** - Free LLM for intelligent responses
- **FastAPI** - High-performance backend API
- **Vanilla JS + Tailwind** - Beautiful, responsive frontend
- **Docker** - Containerized deployment

## 📦 Quick Start (5 minutes)

### Prerequisites
- Python 3.9+
- Google AI API key (FREE from [makersuite.google.com](https://makersuite.google.com/app/apikey))

### One-Command Setup

```bash
# Clone or extract the zip
cd jobmatch-ai-complete

# Run setup script
chmod +x scripts/setup-adk.sh
./scripts/setup-adk.sh
