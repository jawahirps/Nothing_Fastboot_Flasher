# Nothing Device Manager Web UI

Modern React web interface for Nothing Device Manager backend.

## Features

- **Device Dashboard**: Real-time device monitoring and management
- **ROM Management**: Upload, list, and manage ROM files
- **ROM Flashing**: Flash ROMs with progress monitoring
- **Real-time Updates**: WebSocket-based live progress tracking
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Material Design**: Clean, modern UI with Material-UI
- **TypeScript**: Full type safety with TypeScript

## Technology Stack

- **React 18**: Modern UI framework
- **TypeScript**: Type-safe development
- **Material-UI (MUI)**: Component library
- **React Router**: Navigation
- **Axios**: HTTP client
- **Zustand**: State management (optional)

## Installation

### Development

```bash
# Install dependencies
npm install

# Start development server
npm start

# Starts on http://localhost:3000
```

### Production Build

```bash
# Create optimized build
npm run build

# Serve the build
npm install -g serve
serve -s build -l 3000
```

## Project Structure

```
frontend/
├── public/
│   └── index.html          # HTML template
├── src/
│   ├── pages/              # Page components
│   │   ├── Dashboard.tsx   # Device dashboard
│   │   ├── ROMs.tsx        # ROM management
│   │   └── Flash.tsx       # Flashing wizard
│   ├── components/         # Reusable components
│   ├── services/
│   │   └── api.ts         # API client
│   ├── hooks/             # Custom React hooks
│   ├── types/             # TypeScript types
│   ├── styles/            # Global styles
│   ├── App.tsx            # Main app component
│   └── index.tsx          # Entry point
├── package.json           # Dependencies
└── Dockerfile             # Docker configuration
```

## Environment Variables

Create a `.env` file:

```bash
# API base URL
REACT_APP_API_BASE_URL=http://localhost:8000

# Other options
REACT_APP_DEBUG=false
```

## Docker

### Build Image

```bash
docker build -t nothing-device-manager-web:latest .
```

### Run Container

```bash
docker run -d \
  --name nothing-web \
  -p 3000:3000 \
  -e REACT_APP_API_BASE_URL=http://backend:8000 \
  nothing-device-manager-web:latest
```

## Pages

### Dashboard

Overview of connected devices with:
- Device list with current state
- Battery level indicator
- Storage information
- Quick actions (reboot, health check)

### ROMs

ROM file management:
- Upload ROM files (.zip)
- List available ROMs
- View ROM details
- Delete ROM files

### Flash ROM

ROM flashing wizard with:
- Device selection
- ROM selection
- Pre-flash health checks
- Progress monitoring with real-time updates
- Flash history

## API Integration

The frontend communicates with the FastAPI backend:

```typescript
// Devices
GET /api/devices/list
GET /api/devices/{serial}
GET /api/devices/{serial}/health
POST /api/devices/{serial}/reboot

// ROMs
GET /api/roms/list
POST /api/roms/upload
DELETE /api/roms/{filename}

// Flashing
POST /api/flashing/start
GET /api/flashing/status/{session_id}
POST /api/flashing/{session_id}/cancel

// WebSocket
WS /ws/progress/{session_id}
```

## Development Tips

### Adding a New Page

1. Create `src/pages/NewPage.tsx`
2. Add route to `App.tsx`
3. Add navigation item to `navItems` in `App.tsx`

### Adding a New Component

1. Create `src/components/ComponentName.tsx`
2. Import and use in pages

### API Calls

```typescript
import { apiClient } from '../services/api';

// Call API
const devices = await apiClient.listDevices();

// Handle WebSocket
const ws = apiClient.connectProgressWebSocket(
  sessionId,
  (data) => console.log('Progress:', data),
  (error) => console.error('Error:', error)
);
```

## Styling

Uses Material-UI theme customization. Modify theme in `App.tsx`:

```typescript
const theme = createTheme({
  palette: {
    primary: { main: '#2196f3' },
    secondary: { main: '#f50057' },
  },
});
```

## Performance

- Lazy loading of pages with React Router
- Memoization of expensive components
- Efficient re-renders with React hooks
- Image optimization
- CSS compression

## Testing

```bash
# Run tests
npm test

# Coverage report
npm test -- --coverage
```

## Troubleshooting

### API Connection Failed

1. Check backend is running on correct port
2. Verify `REACT_APP_API_BASE_URL` environment variable
3. Check CORS configuration in backend

### WebSocket Issues

1. Verify backend WebSocket endpoint is accessible
2. Check network/firewall settings
3. Check browser console for errors

## Building for Production

```bash
# Create optimized build
npm run build

# Analyze bundle size
npm install -g source-map-explorer
source-map-explorer 'build/static/js/*.js'
```

## License

MIT License - See LICENSE file
