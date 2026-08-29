# Local Development Setup Guide

## Quick Start

### Option 1: Run Both Services Together (Recommended)

```bash
chmod +x run-all.sh
./run-all.sh
```

This will start both backend and frontend with configured ports.

**Access:**
- Frontend: http://localhost:3001
- Backend API: http://localhost:5000
- API Documentation: http://localhost:5000/docs

### Option 2: Run Services Separately

**Terminal 1 - Backend:**
```bash
chmod +x run-backend.sh
./run-backend.sh
```

**Terminal 2 - Frontend:**
```bash
chmod +x run-frontend.sh
./run-frontend.sh
```

### Option 3: Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload
```

**Frontend:**
```bash
cd frontend
npm install
REACT_APP_API_BASE_URL=http://localhost:5000 npm start
```

## Port Configuration

### Default Ports
- **Backend**: 5000
- **Frontend**: 3001

### Custom Ports

Edit `.env.local`:

```env
BACKEND_PORT=5000
FRONTEND_PORT=3001
REACT_APP_API_BASE_URL=http://localhost:5000
```

Then run:
```bash
./run-all.sh
```

### Individual Service Ports

**Backend on custom port:**
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port YOUR_PORT --reload
```

**Frontend on custom port:**
```bash
cd frontend
PORT=YOUR_PORT REACT_APP_API_BASE_URL=http://localhost:YOUR_BACKEND_PORT npm start
```

## System Requirements

### Backend Requirements
- Python 3.9+
- pip package manager
- Virtual environment (venv)

### Frontend Requirements
- Node.js 16+ (LTS recommended)
- npm or yarn

### Check Installation

```bash
# Check Python
python --version  # Should be 3.9+

# Check Node.js
node --version    # Should be 16+
npm --version     # Should be 8+
```

## Directory Structure

```
├── backend/                # FastAPI server
│   ├── app/
│   ├── requirements.txt
│   └── venv/              # Created automatically
├── frontend/              # React application
│   ├── src/
│   ├── package.json
│   └── node_modules/      # Created automatically
├── .env.local             # Configuration (git ignored)
├── run-backend.sh         # Start backend script
├── run-frontend.sh        # Start frontend script
└── run-all.sh             # Start both services
```

## Development Workflow

### 1. Start Services
```bash
./run-all.sh
```

### 2. Make Changes

**Backend changes:**
- Edit files in `backend/app/`
- Server auto-reloads (uvicorn --reload)

**Frontend changes:**
- Edit files in `frontend/src/`
- Browser auto-refreshes

### 3. Test API
- Visit http://localhost:5000/docs
- Use Swagger UI for interactive testing

### 4. View Frontend
- Open http://localhost:3001 in browser
- Check console for errors (F12)

## Troubleshooting

### Backend Issues

**"Port already in use"**
```bash
# Find process using port 5000
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill process or use different port
export BACKEND_PORT=5001
./run-all.sh
```

**"Module not found"**
```bash
cd backend
rm -rf venv
./run-backend.sh  # Will recreate venv
```

**Python version mismatch**
```bash
python3 --version  # Use python3 if available
python3 -m venv venv
```

### Frontend Issues

**"npm: command not found"**
- Install Node.js from https://nodejs.org/
- Add to PATH
- Restart terminal

**"Port 3001 already in use"**
```bash
export FRONTEND_PORT=3001
./run-all.sh
```

**Dependencies conflict**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### API Connection Issues

**"Failed to connect to backend"**
1. Ensure backend is running (http://localhost:5000/health)
2. Check `.env.local` has correct API URL
3. Check browser console for CORS errors
4. Verify firewall allows localhost connections

**WebSocket errors**
- WebSocket should work on ws://localhost:5000
- Check if browser supports WebSocket (all modern browsers do)
- Check network tab in DevTools

## Environment Variables

### Backend (.env or .env.local)
```env
BACKEND_HOST=0.0.0.0
BACKEND_PORT=5000
ROM_DIRECTORY=./data/roms
BACKUP_DIRECTORY=./data/backups
LOG_LEVEL=DEBUG
ENVIRONMENT=development
```

### Frontend (.env or .env.local)
```env
REACT_APP_API_BASE_URL=http://localhost:5000
BROWSER=none
PORT=3001
```

## Database & File Storage

### ROM Directory
Default: `./data/roms/`

Created automatically when:
- Backend starts
- First ROM is uploaded

### Backup Directory
Default: `./data/backups/`

Created automatically when:
- Pre-flash backup is initiated

### Clean Data
```bash
rm -rf data/
# Directories will be recreated automatically
```

## Performance Tips

### Backend
- Use Python 3.11+ for better performance
- Enable caching in production settings
- Monitor with uvicorn --log-config logging.yaml

### Frontend
- Use Chrome DevTools Lighthouse for performance
- Check bundle size: npm run build
- Use React DevTools browser extension

## Next Steps

1. **Modify Ports**: Edit `.env.local`
2. **Add Features**: Extend `backend/app/api/` and `frontend/src/`
3. **Test Thoroughly**: Run test suites
4. **Deploy**: Use Docker Compose for production

## Docker Alternative

If you have Docker:

```bash
docker-compose -f docker-compose.yml up -d
```

Access at:
- Frontend: http://localhost
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Getting Help

### Check Logs
- Backend: Terminal output
- Frontend: Browser console (F12)
- API Errors: http://localhost:5000/docs

### Common Commands
```bash
# Backend health check
curl http://localhost:5000/health

# List devices
curl http://localhost:5000/api/devices/list

# Frontend status
curl http://localhost:3001
```

## Development Tools

### Recommended Extensions
**VS Code:**
- Python
- Pylance
- ES7+ React/Redux/React-Native snippets
- TypeScript Vue Plugin

**Browser:**
- React Developer Tools
- Redux DevTools (if using Redux)

## Production Deployment

For production, see:
- `backend/README.md` - Backend deployment guide
- `frontend/README.md` - Frontend deployment guide
- `docker-compose.yml` - Full stack with Docker

---

**Happy Development!** 🚀
