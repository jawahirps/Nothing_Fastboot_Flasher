"""Device data models and enumerations."""

from enum import Enum
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class DeviceState(str, Enum):
    """Device connection and operational states."""
    DISCONNECTED = "disconnected"
    CONNECTED = "connected"
    BOOTLOADER = "bootloader"
    RECOVERY = "recovery"
    FASTBOOT = "fastboot"
    OFFLINE = "offline"
    UNAUTHORIZED = "unauthorized"


class ConnectionMode(str, Enum):
    """Device communication modes."""
    USB = "usb"
    NETWORK = "network"
    UNKNOWN = "unknown"


class Device(BaseModel):
    """Represents a connected Android device."""

    serial_number: str = Field(..., description="Device serial number")
    manufacturer: str = Field(default="Unknown", description="Device manufacturer")
    model: str = Field(default="Unknown", description="Device model")
    device_name: str = Field(default="Unknown", description="Device name")
    state: DeviceState = Field(default=DeviceState.DISCONNECTED, description="Current device state")
    connection_mode: ConnectionMode = Field(default=ConnectionMode.USB, description="Connection mode")
    android_version: Optional[str] = Field(default=None, description="Android version")
    sdk_level: Optional[int] = Field(default=None, description="API level")
    build_version: Optional[str] = Field(default=None, description="Build version/fingerprint")
    battery_level: Optional[int] = Field(default=None, description="Battery percentage (0-100)")
    storage_total: Optional[int] = Field(default=None, description="Total storage in bytes")
    storage_available: Optional[int] = Field(default=None, description="Available storage in bytes")
    is_rooted: bool = Field(default=False, description="Whether device has root access")
    bootloader_version: Optional[str] = Field(default=None, description="Bootloader version")
    recovery_version: Optional[str] = Field(default=None, description="Recovery version")
    last_seen: datetime = Field(default_factory=datetime.now, description="Last connection time")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional device metadata")

    class Config:
        use_enum_values = True


class DeviceInfo(BaseModel):
    """Extended device information retrieved via ADB."""

    device: Device
    properties: Dict[str, str] = Field(default_factory=dict, description="Device system properties")
    partitions: Dict[str, Dict[str, Any]] = Field(default_factory=dict, description="Partition info")
    installed_apps: int = Field(default=0, description="Number of installed apps")
    available_space_mb: Optional[float] = Field(default=None, description="Available space in MB")

    class Config:
        use_enum_values = True


class FlashResult(BaseModel):
    """Result of a flashing operation."""

    success: bool
    device_serial: str
    operation: str = "unknown"
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    duration_seconds: float = Field(default=0.0)
    error_message: Optional[str] = None
    warnings: list = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        use_enum_values = True
