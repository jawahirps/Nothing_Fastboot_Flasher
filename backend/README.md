# Nothing Device Manager API - FastAPI Backend

RESTful API backend for Nothing Device Manager web application built with FastAPI.

## Features

- **Device Management**: List, monitor, and manage connected Android devices
- **ROM Management**: Upload, list, and manage ROM files
- **Flashing Operations**: Start, monitor, and manage ROM flashing sessions
- **Real-time Updates**: WebSocket support for live progress tracking
- **Device Health**: Pre-flash device health checking
- **Error Recovery**: Automatic error recovery and rollback support
- **OpenAPI Documentation**: Interactive API docs at `/docs`

## Architecture

```
FastAPI Application
├── API Routes
│   ├── /api/devices/       - Device management endpoints
│   ├── /api/roms/          - ROM file management
│   ├── /api/flashing/      - Flashing operations
│   └── /ws/progress/       - WebSocket progress updates
└── Core Integration
    └── Nothing Device Manager (29 modules)
```

## Installation

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Server will start at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Docker

```bash
# Build image
docker build -t nothing-device-manager-api:latest .

# Run container
docker run -d \
  --name nothing-api \
  -p 8000:8000 \
  -v /dev/bus/usb:/dev/bus/usb \
  --privileged \
  nothing-device-manager-api:latest
```

### Docker Compose (Full Stack)

From project root:

```bash
docker-compose up -d
```

This starts:
- Backend API on `http://localhost:8000`
- Frontend on `http://localhost:80`
- Nginx reverse proxy on `https://localhost:443`

## API Endpoints

### Devices

#### List Devices
```
GET /api/devices/list
Response: {
  "devices": [{
    "serial_number": "...",
    "manufacturer": "...",
    "model": "...",
    "state": "connected",
    ...
  }],
  "total": 1
}
```

#### Get Device Info
```
GET /api/devices/{serial_number}
```

#### Check Device Health
```
GET /api/devices/{serial_number}/health
Response: {
  "serial_number": "...",
  "healthy": true,
  "battery_level": 85,
  "storage_available": 5120,
  "thermal_status": "normal",
  "issues": []
}
```

#### Reboot Device
```
POST /api/devices/{serial_number}/reboot?mode=bootloader
Modes: system, bootloader, recovery
```

### ROMs

#### List ROMs
```
GET /api/roms/list
Response: {
  "roms": [{
    "filename": "rom.zip",
    "size": 2147483648,
    "path": "/app/data/roms/rom.zip",
    "created_at": "2024-01-01T12:00:00"
  }],
  "total": 1,
  "rom_directory": "/app/data/roms"
}
```

#### Upload ROM
```
POST /api/roms/upload
Content-Type: multipart/form-data
Body: file=<binary>
```

#### Delete ROM
```
DELETE /api/roms/{rom_filename}
```

### Flashing

#### Start Flashing
```
POST /api/flashing/start
{
  "device_serial": "...",
  "rom_path": "/app/data/roms/rom.zip",
  "skip_backup": false,
  "verify_only": false
}
Response: {
  "session_id": "uuid",
  "device_serial": "...",
  "status": "started",
  "message": "..."
}
```

#### Get Flashing Status
```
GET /api/flashing/status/{session_id}
Response: {
  "device_serial": "...",
  "rom_path": "...",
  "status": "in_progress",
  "progress": 50,
  "stage": "Flashing",
  "message": "..."
}
```

#### Cancel Flashing
```
POST /api/flashing/{session_id}/cancel
```

### WebSocket

#### Progress Updates
```
ws://localhost:8000/ws/progress/{session_id}

Updates every second with:
{
  "session_id": "uuid",
  "status": "in_progress",
  "stage": "Flashing",
  "progress": 50,
  "message": "...",
  "timestamp": "2024-01-01T12:00:00"
}
```

## Environment Variables

```bash
# ROM directory (default: ./data/roms)
ROM_DIRECTORY=/path/to/roms

# Backup directory (default: ./data/backups)
BACKUP_DIRECTORY=/path/to/backups

# Logging level (default: INFO)
LOG_LEVEL=DEBUG

# API host/port
API_HOST=0.0.0.0
API_PORT=8000
```

## Configuration

Settings are loaded from environment variables or `.env` file:

```bash
# .env
ROM_DIRECTORY=/data/roms
BACKUP_DIRECTORY=/data/backups
LOG_LEVEL=INFO
```

## Development

### Running Tests

```bash
pytest tests/ -v

# With coverage
pytest --cov=app tests/
```

### Code Style

```bash
# Format code
black app/

# Lint
flake8 app/

# Type check
mypy app/
```

## Production Deployment

### Using Gunicorn

```bash
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Using Docker Compose

```bash
docker-compose -f docker-compose.yml up -d
```

Access at `https://localhost`

### Security Notes

For production:
- Enable authentication in `app/main.py`
- Use real SSL certificates (not self-signed)
- Set specific CORS origins (not `*`)
- Use environment variables for secrets
- Enable rate limiting
- Add request logging and monitoring

## Troubleshooting

### USB Device Not Found

```bash
# Check device connection
adb devices

# On Docker, ensure USB passthrough
docker run --privileged -v /dev/bus/usb:/dev/bus/usb ...
```

### WebSocket Connection Issues

- Check browser console for errors
- Verify WebSocket support in proxy (nginx configured)
- Check firewall/network settings

### High Memory Usage

- Reduce worker count in production
- Enable request/response compression
- Configure garbage collection settings

## API Documentation

Interactive OpenAPI documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Contributing

When adding new endpoints:

1. Create route file in `app/api/`
2. Define Pydantic models in `app/schemas/`
3. Add tests in `tests/`
4. Update API documentation

## License

MIT License - See LICENSE file
