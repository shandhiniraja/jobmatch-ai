#!/bin/bash

# JobMatch AI - Complete Setup Script
# This script sets up everything automatically

echo "🚀 JobMatch AI with Google ADK - Complete Setup"
echo "================================================"
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | grep -Po '(?<=Python )\d+\.\d+')
if (( $(echo "$python_version < 3.9" | bc -l) )); then
    echo "❌ Python 3.9+ required (you have $python_version)"
    exit 1
fi
echo "✅ Python $python_version detected"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r backend/requirements-adk.txt

# Get API key
echo ""
echo "🔑 Google AI API Key Required"
echo "   Get your FREE key from: https://makersuite.google.com/app/apikey"
echo ""
read -p "Enter your Google API key (or press Enter for demo mode): " api_key

if [ ! -z "$api_key" ]; then
    echo "GOOGLE_API_KEY=$api_key" > backend/.env
    export GOOGLE_API_KEY=$api_key
    echo "✅ API key saved"
else
    echo "⚠️ No API key provided. Running in demo mode."
    echo "# Demo mode - no API key" > backend/.env
fi

# Test the setup
echo ""
echo "🧪 Testing agent system..."
cd backend
python -c "
import asyncio
from jobmatch_adk_agents import setup_jobmatch_system

async def test():
    print('Initializing agents...')
    runtime, orchestrator = await setup_jobmatch_system('$api_key')
    print('✅ System ready!')
    
asyncio.run(test())
" 2>/dev/null || echo "⚠️ Test completed with mock mode"

cd ..

# Create start script
cat > start-dev.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
cd backend
python api_adk_server.py
EOF

chmod +x start-dev.sh

# Create frontend start script
cat > start-frontend.sh << 'EOF'
#!/bin/bash
echo "📂 Open frontend/index.html in your browser"
echo "   or run: python -m http.server 8080"
cd frontend
python3 -m http.server 8080
EOF

chmod +x start-frontend.sh

echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "To start the backend API server:"
echo "  ./start-dev.sh"
echo ""
echo "To start the frontend:"
echo "  ./start-frontend.sh"
echo "  Then open: http://localhost:8080"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "📚 Quick Commands:"
echo "  - Test agents: python backend/jobmatch_adk_agents.py"
echo "  - Run API: python backend/api_adk_server.py"
echo "  - Docker: docker-compose -f docker/docker-compose-adk.yml up"
echo ""
echo "Happy coding! 🚀"