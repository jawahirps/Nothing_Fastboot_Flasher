"""Device management and detection module."""

from nothing_device_manager.device.manager import DeviceManager
from nothing_device_manager.device.models import Device, DeviceState
from nothing_device_manager.device.profile import DeviceProfile, PartitionInfo
from nothing_device_manager.device.device_database import (
    list_supported_manufacturers,
    list_devices_by_manufacturer,
    search_device,
)

__all__ = [
    "DeviceManager",
    "Device",
    "DeviceState",
    "DeviceProfile",
    "PartitionInfo",
    "list_supported_manufacturers",
    "list_devices_by_manufacturer",
    "search_device",
]
