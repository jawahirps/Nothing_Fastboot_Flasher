#!/bin/bash
# Start both backend and frontend in separate terminals

set -a
[ -f .env.local ] && source .env.local
set +a

BACKEND_PORT=${BACKEND_PORT:-5000}
BACKEND_HOST=${BACKEND_HOST:-0.0.0.0}
FRONTEND_PORT=${FRONTEND_PORT:-3001}
REACT_APP_API_BASE_URL=${REACT_APP_API_BASE_URL:-http://localhost:5000}

echo "╔════════════════════════════════════════════════════════╗"
echo "║  Nothing Device Manager - Full Stack Local Setup       ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Configuration:"
echo "   Backend Port:  $BACKEND_PORT"
echo "   Frontend Port: $FRONTEND_PORT"
echo "   API URL:       $REACT_APP_API_BASE_URL"
echo ""
echo "🌐 Access URLs:"
echo "   Backend API:   http://localhost:$BACKEND_PORT"
echo "   API Docs:      http://localhost:$BACKEND_PORT/docs"
echo "   Frontend:      http://localhost:$FRONTEND_PORT"
echo ""

# Make scripts executable
chmod +x run-backend.sh run-frontend.sh

# Check if tmux is available
if command -v tmux &> /dev/null; then
  echo "✅ Using tmux for terminal management"
  echo ""

  # Create new session
  tmux new-session -d -s ndm -x 200 -y 50

  # Backend window
  tmux new-window -t ndm -n backend
  tmux send-keys -t ndm:backend "./run-backend.sh" Enter

  # Frontend window
  tmux new-window -t ndm -n frontend
  tmux send-keys -t ndm:frontend "./run-frontend.sh" Enter

  # Main window
  tmux send-keys -t ndm:0 "echo 'Press Ctrl+C to stop both services'; sleep 100000" Enter

  echo "📲 Starting services in tmux..."
  echo ""
  echo "Commands:"
  echo "  tmux attach-session -t ndm       # Attach to tmux session"
  echo "  tmux select-window -t ndm:0      # View main window"
  echo "  tmux select-window -t ndm:1      # View backend"
  echo "  tmux select-window -t ndm:2      # View frontend"
  echo "  Ctrl+B then C                    # Switch between windows"
  echo "  Ctrl+B then &                    # Kill session"
  echo ""
  echo "✅ Services started! Open http://localhost:$FRONTEND_PORT in your browser"

else
  # Fallback: Use background processes
  echo "⚠️  tmux not found, running in background..."
  echo ""

  ./run-backend.sh &
  BACKEND_PID=$!
  echo "✅ Backend started (PID: $BACKEND_PID)"

  sleep 3

  ./run-frontend.sh &
  FRONTEND_PID=$!
  echo "✅ Frontend started (PID: $FRONTEND_PID)"

  echo ""
  echo "🌐 Open http://localhost:$FRONTEND_PORT in your browser"
  echo ""
  echo "To stop services:"
  echo "  kill $BACKEND_PID $FRONTEND_PID"
  echo ""

  # Wait for interrupt
  trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
  wait
fi
