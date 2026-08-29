"""
Nothing Device Manager - Cross-platform ROM flasher and device management system.

A comprehensive tool for flashing custom ROMs to Android devices with support for
device detection, progress monitoring, rollback capabilities, and multi-device management.
"""

__version__ = "0.2.0"
__author__ = "Nothing Fastboot Flasher Contributors"

from nothing_device_manager.device.manager import DeviceManager
from nothing_device_manager.communication.communicator import CommunicationManager
from nothing_device_manager.config.settings import Settings
from nothing_device_manager.update.flashing import FlashingEngine
from nothing_device_manager.update.batch_flasher import BatchFlasher
from nothing_device_manager.safety.health_check import DeviceHealthChecker
from nothing_device_manager.safety.recovery import ErrorRecovery

__all__ = [
    "DeviceManager",
    "CommunicationManager",
    "Settings",
    "FlashingEngine",
    "BatchFlasher",
    "DeviceHealthChecker",
    "ErrorRecovery",
]
