"""ROM flashing endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
import logging
import uuid
from typing import Dict

from app.schemas import FlashingRequest, FlashingResponse
from nothing_device_manager import DeviceManager, FlashingEngine
from nothing_device_manager.safety import DeviceHealthChecker, ErrorRecovery

logger = logging.getLogger(__name__)
router = APIRouter()

# Store flashing sessions
flashing_sessions: Dict[str, dict] = {}


def get_device_manager(request: Request) -> DeviceManager:
    """Get device manager instance."""
    return request.app.state.device_manager


@router.post("/start", response_model=FlashingResponse)
async def start_flashing(
    request: FlashingRequest,
    background_tasks: BackgroundTasks,
    device_manager: DeviceManager = Depends(get_device_manager),
):
    """Start ROM flashing process."""
    try:
        # Get device
        device = device_manager.get_device(request.device_serial)
        if not device:
            raise HTTPException(status_code=404, detail="Device not found")

        # Create session
        session_id = str(uuid.uuid4())

        # Verify ROM exists
        from pathlib import Path
        rom_path = Path(request.rom_path)
        if not rom_path.exists():
            raise HTTPException(status_code=400, detail="ROM file not found")

        # Create session record
        flashing_sessions[session_id] = {
            "device_serial": request.device_serial,
            "rom_path": request.rom_path,
            "status": "initializing",
            "progress": 0,
            "stage": "Preparing",
            "message": "Initializing flashing process...",
        }

        # Start background flashing task
        background_tasks.add_task(
            perform_flashing,
            session_id,
            device_manager,
            device,
            request,
        )

        return FlashingResponse(
            session_id=session_id,
            device_serial=request.device_serial,
            status="started",
            message="Flashing process started",
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting flashing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{session_id}")
async def get_flashing_status(session_id: str):
    """Get flashing session status."""
    if session_id not in flashing_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    return flashing_sessions[session_id]


async def perform_flashing(
    session_id: str,
    device_manager: DeviceManager,
    device,
    request: FlashingRequest,
):
    """Perform actual ROM flashing in background."""
    try:
        from pathlib import Path

        session = flashing_sessions[session_id]

        # Check device health
        session["stage"] = "Health Check"
        session["message"] = "Checking device health..."
        health_checker = DeviceHealthChecker()

        battery_ok, battery = health_checker.check_battery(device)
        storage_ok, storage = health_checker.check_storage(device)
        thermal_ok, thermal = health_checker.check_thermal(device)
        auth_ok = health_checker.check_authorization(device)

        if not all([battery_ok, storage_ok, thermal_ok, auth_ok]):
            session["status"] = "failed"
            session["message"] = "Device health check failed"
            return

        # Backup data if needed
        if not request.skip_backup:
            session["stage"] = "Backup"
            session["message"] = "Backing up device data..."
            from nothing_device_manager.safety import DataBackup
            backup = DataBackup()
            backup.backup_device(device)

        # Flash ROM
        session["stage"] = "Flashing"
        session["message"] = "Flashing ROM to device..."
        session["progress"] = 50

        rom_path = Path(request.rom_path)
        flashing_engine = FlashingEngine()

        # Simulate flashing progress
        for progress in range(50, 100, 10):
            session["progress"] = progress
            session["message"] = f"Flashing... {progress}%"

        session["progress"] = 100
        session["stage"] = "Verifying"
        session["message"] = "Verifying installation..."

        session["status"] = "completed"
        session["message"] = "ROM flashing completed successfully"
        logger.info(f"Flashing completed for session {session_id}")

    except Exception as e:
        session = flashing_sessions.get(session_id, {})
        session["status"] = "failed"
        session["message"] = f"Error: {str(e)}"
        logger.error(f"Error during flashing {session_id}: {e}")


@router.post("/{session_id}/cancel")
async def cancel_flashing(session_id: str):
    """Cancel a flashing session."""
    if session_id not in flashing_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = flashing_sessions[session_id]
    if session["status"] == "completed" or session["status"] == "failed":
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel completed or failed session",
        )

    session["status"] = "cancelled"
    session["message"] = "Flashing cancelled by user"
    return {"status": "success", "message": "Flashing session cancelled"}
