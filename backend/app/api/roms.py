"""ROM management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from typing import List
import logging
import os
from pathlib import Path

from app.schemas import ROMInfo, ROMListResponse
from nothing_device_manager.config import Settings

logger = logging.getLogger(__name__)
router = APIRouter()


def get_rom_directory() -> Path:
    """Get ROM directory from settings."""
    settings = Settings()
    return Path(settings.rom_directory)


@router.get("/list", response_model=ROMListResponse)
async def list_roms(rom_dir: Path = Depends(get_rom_directory)):
    """List all available ROMs."""
    try:
        rom_dir.mkdir(parents=True, exist_ok=True)
        roms = []

        for file in rom_dir.glob("*.zip"):
            stat = file.stat()
            roms.append(
                ROMInfo(
                    filename=file.name,
                    size=stat.st_size,
                    path=str(file),
                    created_at=file.stat().st_ctime,
                )
            )

        roms.sort(key=lambda x: x.created_at if x.created_at else 0, reverse=True)
        return ROMListResponse(
            roms=roms,
            total=len(roms),
            rom_directory=str(rom_dir),
        )
    except Exception as e:
        logger.error(f"Error listing ROMs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload")
async def upload_rom(
    file: UploadFile = File(...),
    rom_dir: Path = Depends(get_rom_directory),
):
    """Upload a ROM file."""
    try:
        if not file.filename.endswith(".zip"):
            raise HTTPException(status_code=400, detail="Only .zip files are accepted")

        rom_dir.mkdir(parents=True, exist_ok=True)
        file_path = rom_dir / file.filename

        # Save uploaded file
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)

        # Get file info
        stat = file_path.stat()
        rom_info = ROMInfo(
            filename=file.filename,
            size=stat.st_size,
            path=str(file_path),
            created_at=str(stat.st_ctime),
        )

        logger.info(f"ROM uploaded: {file.filename} ({stat.st_size} bytes)")
        return {"status": "success", "rom": rom_info}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading ROM: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{rom_filename}")
async def delete_rom(
    rom_filename: str,
    rom_dir: Path = Depends(get_rom_directory),
):
    """Delete a ROM file."""
    try:
        file_path = rom_dir / rom_filename

        if not file_path.exists():
            raise HTTPException(status_code=404, detail="ROM file not found")

        if not file_path.parent == rom_dir:
            raise HTTPException(status_code=400, detail="Invalid file path")

        file_path.unlink()
        logger.info(f"ROM deleted: {rom_filename}")
        return {"status": "success", "message": f"ROM {rom_filename} deleted"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting ROM {rom_filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{rom_filename}")
async def get_rom_info(
    rom_filename: str,
    rom_dir: Path = Depends(get_rom_directory),
):
    """Get information about a specific ROM."""
    try:
        file_path = rom_dir / rom_filename

        if not file_path.exists():
            raise HTTPException(status_code=404, detail="ROM file not found")

        stat = file_path.stat()
        rom_info = ROMInfo(
            filename=rom_filename,
            size=stat.st_size,
            path=str(file_path),
            created_at=str(stat.st_ctime),
        )

        return rom_info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting ROM info {rom_filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
