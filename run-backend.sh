#!/bin/bash
# Start backend on custom port

set -a
[ -f .env.local ] && source .env.local
set +a

BACKEND_PORT=${BACKEND_PORT:-5000}
BACKEND_HOST=${BACKEND_HOST:-0.0.0.0}

echo "🚀 Starting Nothing Device Manager Backend"
echo "   Host: $BACKEND_HOST"
echo "   Port: $BACKEND_PORT"
echo "   API Docs: http://localhost:$BACKEND_PORT/docs"
echo ""

cd backend

# Check if venv exists, create if not
if [ ! -d "venv" ]; then
  echo "📦 Creating Python virtual environment..."
  python -m venv venv
fi

# Activate venv
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

# Run server
echo "✅ Backend running on http://$BACKEND_HOST:$BACKEND_PORT"
python -m uvicorn app.main:app --host $BACKEND_HOST --port $BACKEND_PORT --reload
