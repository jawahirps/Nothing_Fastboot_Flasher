"""App management and sideloading endpoints."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from typing import List, Optional
import logging
import os
import subprocess
from pathlib import Path
from datetime import datetime

from app.schemas import (
    AppInfo, AppListResponse, SideloadRequest, SideloadResponse,
    InstalledAppResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()


def get_apps_directory() -> Path:
    """Get apps directory from environment or use default."""
    apps_dir = os.getenv("APPS_DIRECTORY", "./data/apps")
    return Path(apps_dir)


def get_mods_directory() -> Path:
    """Get mods directory from environment or use default."""
    mods_dir = os.getenv("MODS_DIRECTORY", "./data/mods")
    return Path(mods_dir)


@router.get("/list", response_model=AppListResponse)
async def list_apps(apps_dir: Path = Depends(get_apps_directory)):
    """List all available APK files for sideloading."""
    try:
        apps_dir.mkdir(parents=True, exist_ok=True)
        apps = []

        for file in apps_dir.glob("*.apk"):
            stat = file.stat()
            apps.append(
                AppInfo(
                    filename=file.name,
                    size=stat.st_size,
                    path=str(file),
                    created_at=datetime.fromtimestamp(file.stat().st_ctime),
                    type="apk",
                )
            )

        apps.sort(key=lambda x: x.created_at, reverse=True)
        return AppListResponse(
            apps=apps,
            total=len(apps),
            apps_directory=str(apps_dir),
        )
    except Exception as e:
        logger.error(f"Error listing apps: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload")
async def upload_app(file: UploadFile = File(...), apps_dir: Path = Depends(get_apps_directory)):
    """Upload an APK file for sideloading."""
    try:
        if not file.filename.endswith(".apk"):
            raise HTTPException(status_code=400, detail="Only APK files are allowed")

        apps_dir.mkdir(parents=True, exist_ok=True)
        file_path = apps_dir / file.filename

        # Save uploaded file
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        logger.info(f"Uploaded app: {file.filename} ({len(content)} bytes)")
        return {
            "filename": file.filename,
            "size": len(content),
            "path": str(file_path),
            "status": "uploaded",
        }
    except Exception as e:
        logger.error(f"Error uploading app: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{app_name}")
async def delete_app(app_name: str, apps_dir: Path = Depends(get_apps_directory)):
    """Delete an APK file."""
    try:
        file_path = apps_dir / app_name

        if not file_path.exists():
            raise HTTPException(status_code=404, detail="App not found")

        if not str(file_path).startswith(str(apps_dir)):
            raise HTTPException(status_code=403, detail="Invalid path")

        file_path.unlink()
        logger.info(f"Deleted app: {app_name}")
        return {"status": "deleted", "app": app_name}
    except Exception as e:
        logger.error(f"Error deleting app: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sideload/{device_serial}")
async def sideload_app(
    device_serial: str,
    request: SideloadRequest,
    background_tasks: BackgroundTasks,
    apps_dir: Path = Depends(get_apps_directory),
):
    """Sideload an APK to a connected device."""
    try:
        app_path = apps_dir / request.app_name

        if not app_path.exists():
            raise HTTPException(status_code=404, detail="App file not found")

        # Verify device is connected
        result = subprocess.run(
            ["adb", "devices"],
            capture_output=True,
            text=True,
            timeout=5,
        )

        if device_serial not in result.stdout:
            raise HTTPException(status_code=404, detail="Device not found")

        session_id = f"{device_serial}_{request.app_name}_{int(__import__('time').time())}"

        # Run sideload in background
        background_tasks.add_task(
            _sideload_app_task,
            device_serial,
            str(app_path),
            session_id,
        )

        logger.info(f"Starting sideload: {request.app_name} to {device_serial}")
        return SideloadResponse(
            session_id=session_id,
            device_serial=device_serial,
            app_name=request.app_name,
            status="starting",
            message="Sideload process initiated",
        )
    except Exception as e:
        logger.error(f"Error sideloading app: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _sideload_app_task(device_serial: str, app_path: str, session_id: str):
    """Background task to sideload app to device."""
    try:
        logger.info(f"[{session_id}] Installing {app_path} to {device_serial}")

        result = subprocess.run(
            ["adb", "-s", device_serial, "install", app_path],
            capture_output=True,
            text=True,
            timeout=120,
        )

        if result.returncode == 0:
            logger.info(f"[{session_id}] Successfully installed app")
        else:
            logger.error(f"[{session_id}] Installation failed: {result.stderr}")
    except Exception as e:
        logger.error(f"[{session_id}] Sideload task error: {e}")


@router.get("/installed/{device_serial}", response_model=InstalledAppResponse)
async def get_installed_apps(device_serial: str):
    """Get list of installed apps on device."""
    try:
        result = subprocess.run(
            ["adb", "-s", device_serial, "shell", "pm", "list", "packages"],
            capture_output=True,
            text=True,
            timeout=10,
        )

        if result.returncode != 0:
            raise HTTPException(status_code=404, detail="Device not found or error accessing packages")

        packages = [line.replace("package:", "") for line in result.stdout.strip().split("\n") if line]

        return InstalledAppResponse(
            device_serial=device_serial,
            packages=packages,
            total=len(packages),
        )
    except Exception as e:
        logger.error(f"Error getting installed apps: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/uninstall/{device_serial}/{package_name}")
async def uninstall_app(device_serial: str, package_name: str):
    """Uninstall an app from device."""
    try:
        result = subprocess.run(
            ["adb", "-s", device_serial, "uninstall", package_name],
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode == 0:
            logger.info(f"Uninstalled {package_name} from {device_serial}")
            return {"status": "uninstalled", "package": package_name}
        else:
            raise HTTPException(status_code=400, detail=f"Uninstall failed: {result.stderr}")
    except Exception as e:
        logger.error(f"Error uninstalling app: {e}")
        raise HTTPException(status_code=500, detail=str(e))
