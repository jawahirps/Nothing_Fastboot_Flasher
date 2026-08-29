"""Pydantic schemas for API requests and responses."""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class DeviceStateEnum(str, Enum):
    """Device state enumeration."""
    CONNECTED = "connected"
    BOOTLOADER = "bootloader"
    RECOVERY = "recovery"
    OFFLINE = "offline"
    UNKNOWN = "unknown"


class DeviceResponse(BaseModel):
    """Device information response."""
    serial_number: str
    manufacturer: str
    model: str
    state: DeviceStateEnum
    android_version: Optional[str] = None
    sdk_level: Optional[int] = None
    battery_level: Optional[int] = None
    bootloader_version: Optional[str] = None
    device_name: Optional[str] = None

    class Config:
        from_attributes = True


class DeviceListResponse(BaseModel):
    """List of devices response."""
    devices: List[DeviceResponse]
    total: int


class ROMInfo(BaseModel):
    """ROM file information."""
    filename: str
    size: int
    path: str
    checksum: Optional[str] = None
    created_at: Optional[str] = None


class ROMListResponse(BaseModel):
    """List of ROMs response."""
    roms: List[ROMInfo]
    total: int
    rom_directory: str


class FlashingRequest(BaseModel):
    """ROM flashing request."""
    device_serial: str = Field(..., description="Device serial number")
    rom_path: str = Field(..., description="Path to ROM file")
    skip_backup: bool = Field(False, description="Skip data backup")
    verify_only: bool = Field(False, description="Only verify ROM without flashing")


class FlashingResponse(BaseModel):
    """Flashing operation response."""
    session_id: str
    device_serial: str
    status: str
    message: str


class ProgressUpdate(BaseModel):
    """Progress update message for WebSocket."""
    session_id: str
    stage: str
    current: int
    total: int
    percentage: int
    message: str
    timestamp: str


class DeviceHealthResponse(BaseModel):
    """Device health check response."""
    serial_number: str
    healthy: bool
    battery_level: int
    storage_available: int
    thermal_status: str
    issues: List[str] = []


class ErrorResponse(BaseModel):
    """Error response."""
    detail: str
    error_code: Optional[str] = None
