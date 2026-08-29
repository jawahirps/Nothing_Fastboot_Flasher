#!/bin/bash
# Start frontend on custom port

set -a
[ -f .env.local ] && source .env.local
set +a

FRONTEND_PORT=${FRONTEND_PORT:-3001}
REACT_APP_API_BASE_URL=${REACT_APP_API_BASE_URL:-http://localhost:5000}

echo "🚀 Starting Nothing Device Manager Frontend"
echo "   Port: $FRONTEND_PORT"
echo "   API Base URL: $REACT_APP_API_BASE_URL"
echo "   Web UI: http://localhost:$FRONTEND_PORT"
echo ""

cd frontend

# Check if node_modules exists, install if not
if [ ! -d "node_modules" ]; then
  echo "📦 Installing dependencies..."
  npm install
fi

# Start development server
echo "✅ Frontend running on http://localhost:$FRONTEND_PORT"
BROWSER=none PORT=$FRONTEND_PORT REACT_APP_API_BASE_URL=$REACT_APP_API_BASE_URL npm start
