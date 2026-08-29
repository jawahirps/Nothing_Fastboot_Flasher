"""Device profile definitions and management."""

from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel, Field


class PartitionType(str, Enum):
    """Types of partitions on Android devices."""
    BOOT = "boot"
    RECOVERY = "recovery"
    SYSTEM = "system"
    VENDOR = "vendor"
    ODM = "odm"
    FIRMWARE = "firmware"
    BOOTLOADER = "bootloader"
    USERDATA = "userdata"
    CACHE = "cache"
    LOGICAL = "logical"
    SUPER = "super"
    MISC = "misc"


class PartitionInfo(BaseModel):
    """Information about a device partition."""

    name: str
    type: PartitionType
    size_mb: Optional[int] = None
    is_slotted: bool = False
    is_logical: bool = False
    flash_method: str = Field(default="fastboot", description="Method to flash (fastboot, dd, adb, etc.)")
    critical: bool = Field(default=False, description="Whether partition is critical for boot")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class UpdateMechanism(str, Enum):
    """Supported update mechanisms."""
    FASTBOOT_FLASH = "fastboot_flash"
    ADB_SIDELOAD = "adb_sideload"
    RECOVERY_SIDELOAD = "recovery_sideload"
    OTA_PACKAGE = "ota_package"
    EDL = "edl"


class DeviceProfile(BaseModel):
    """Device profile defining support and capabilities."""

    manufacturer: str
    model: str
    codename: str = Field(description="Device codename (e.g., 'spacewar' for Nothing Phone 1)")
    partitions: Dict[str, PartitionInfo] = Field(default_factory=dict, description="Partition definitions")
    android_version_min: int = Field(default=11, description="Minimum supported Android version")
    android_version_max: Optional[int] = None
    supported_updates: List[UpdateMechanism] = Field(default_factory=list)
    cpu_arch: str = Field(default="arm64-v8a")
    bootloader_vars: Dict[str, str] = Field(default_factory=dict, description="Required bootloader variables")
    has_ab_slots: bool = True
    has_dynamic_partitions: bool = True
    supports_rollback: bool = True
    version: str = "1.0"
    description: str = ""
    metadata: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        use_enum_values = False


# Nothing Phone 1 (Spacewar) profile
NOTHING_PHONE_1_PROFILE = DeviceProfile(
    manufacturer="Nothing",
    model="Phone (1)",
    codename="spacewar",
    description="Nothing Phone (1) - Qualcomm Snapdragon 778G+",
    android_version_min=12,
    android_version_max=14,
    supported_updates=[
        UpdateMechanism.FASTBOOT_FLASH,
        UpdateMechanism.ADB_SIDELOAD,
        UpdateMechanism.OTA_PACKAGE,
    ],
    cpu_arch="arm64-v8a",
    has_ab_slots=True,
    has_dynamic_partitions=True,
    supports_rollback=True,
    partitions={
        "bootloader_a": PartitionInfo(name="bootloader_a", type=PartitionType.BOOTLOADER, is_slotted=True, critical=True),
        "bootloader_b": PartitionInfo(name="bootloader_b", type=PartitionType.BOOTLOADER, is_slotted=True),
        "boot_a": PartitionInfo(name="boot_a", type=PartitionType.BOOT, is_slotted=True, critical=True),
        "boot_b": PartitionInfo(name="boot_b", type=PartitionType.BOOT, is_slotted=True),
        "recovery": PartitionInfo(name="recovery", type=PartitionType.RECOVERY, critical=True),
        "super_a": PartitionInfo(name="super_a", type=PartitionType.SUPER, is_slotted=True, is_logical=True),
        "super_b": PartitionInfo(name="super_b", type=PartitionType.SUPER, is_slotted=True, is_logical=True),
        "userdata": PartitionInfo(name="userdata", type=PartitionType.USERDATA),
        "metadata": PartitionInfo(name="metadata", type=PartitionType.MISC),
        "misc": PartitionInfo(name="misc", type=PartitionType.MISC),
    },
    bootloader_vars={
        "secure": "yes",
        "serialno": "",
        "product": "spacewar",
    },
)

# Device profile registry
DEVICE_PROFILES: Dict[str, DeviceProfile] = {
    "nothing_phone_1": NOTHING_PHONE_1_PROFILE,
}


def get_device_profile(codename: str) -> Optional[DeviceProfile]:
    """Get device profile by codename."""
    for key, profile in DEVICE_PROFILES.items():
        if profile.codename.lower() == codename.lower():
            return profile
    return None


def register_device_profile(codename: str, profile: DeviceProfile) -> None:
    """Register a new device profile."""
    DEVICE_PROFILES[codename.lower()] = profile


def list_supported_devices() -> List[str]:
    """List all supported device codenames."""
    return [profile.codename for profile in DEVICE_PROFILES.values()]
