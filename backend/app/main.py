"""FastAPI backend for Nothing Device Manager web application."""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from contextlib import asynccontextmanager
import sys
from pathlib import Path

# Add parent directory to path to import nothing_device_manager
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nothing_device_manager import DeviceManager
from app.api import devices, roms, flashing, ws, apps

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    logger.info("Starting Nothing Device Manager API")
    app.state.device_manager = DeviceManager()
    yield
    logger.info("Shutting down Nothing Device Manager API")


app = FastAPI(
    title="Nothing Device Manager API",
    description="REST API for Android device flashing and management",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production: specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Nothing Device Manager API",
        "version": "1.0.0"
    }


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Nothing Device Manager API",
        "version": "1.0.0",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }


# Include routers
app.include_router(devices.router, prefix="/api/devices", tags=["devices"])
app.include_router(roms.router, prefix="/api/roms", tags=["roms"])
app.include_router(flashing.router, prefix="/api/flashing", tags=["flashing"])
app.include_router(apps.router, prefix="/api/apps", tags=["apps"])


@app.websocket("/ws/progress/{session_id}")
async def websocket_progress(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time flashing progress."""
    await ws.handle_progress_connection(websocket, session_id)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
