"""
Nothing Device Manager - Cross-platform ROM flasher and device management system.

A comprehensive tool for flashing custom ROMs to Android devices with support for
device detection, progress monitoring, rollback capabilities, and multi-device management.
"""

__version__ = "0.1.0"
__author__ = "Nothing Fastboot Flasher Contributors"

from nothing_device_manager.device.manager import DeviceManager
from nothing_device_manager.communication.communicator import CommunicationManager
from nothing_device_manager.config.settings import Settings

__all__ = [
    "DeviceManager",
    "CommunicationManager",
    "Settings",
]
