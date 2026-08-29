"""Unified communication manager for device protocols."""

import logging
from typing import Optional, Tuple
from nothing_device_manager.communication.adb_driver import AdbDriver
from nothing_device_manager.communication.fastboot_driver import FastbootDriver
from nothing_device_manager.device.models import DeviceState

logger = logging.getLogger(__name__)


class CommunicationManager:
    """Manages communication with devices via multiple protocols."""

    def __init__(self, device_serial: str):
        self.device_serial = device_serial
        self.adb = AdbDriver(device_serial)
        self.fastboot = FastbootDriver(device_serial)

    def flash_rom_partition(
        self,
        partition: str,
        image_path: str,
        device_state: DeviceState = DeviceState.FASTBOOT,
    ) -> Tuple[bool, str]:
        """
        Flash a partition with fallback support.

        Primary method: fastboot flash
        Fallback: adb dd (if device is in system)
        """
        if device_state == DeviceState.FASTBOOT:
            return self.fastboot.flash_partition(partition, image_path)

        elif device_state == DeviceState.CONNECTED:
            # Try ADB sideload method
            return self._adb_flash_partition(partition, image_path)

        else:
            return False, f"Device state {device_state} not suitable for flashing"

    def _adb_flash_partition(self, partition: str, image_path: str) -> Tuple[bool, str]:
        """Flash partition via ADB (requires root)."""
        try:
            # This is a simplified approach; production would need more robustness
            success, msg = self.adb.push_file(image_path, f"/tmp/{partition}.img")
            if not success:
                return False, f"Failed to push image: {msg}"

            # Flash using dd (requires root)
            cmd = f"dd if=/tmp/{partition}.img of=/dev/block/by-name/{partition}"
            success, msg = self.adb.shell_command(cmd)

            if success:
                # Clean up
                self.adb.shell_command(f"rm /tmp/{partition}.img")
                return True, f"Flashed {partition} via ADB"
            else:
                return False, f"Failed to flash via ADB: {msg}"

        except Exception as e:
            logger.error(f"Error flashing via ADB: {e}")
            return False, str(e)

    def verify_device_ready(self, device_state: DeviceState) -> Tuple[bool, str]:
        """Verify device is ready for operations."""
        if device_state == DeviceState.FASTBOOT:
            if self.fastboot.is_device_ready():
                return True, "Device ready for fastboot operations"
            else:
                return False, "Device not ready for fastboot"

        elif device_state == DeviceState.CONNECTED:
            if self.adb.is_device_authorized():
                return True, "Device ready for ADB operations"
            else:
                return False, "Device not authorized for ADB"

        else:
            return False, f"Unsupported device state: {device_state}"

    def get_device_info_fastboot(self) -> dict:
        """Get device info via fastboot."""
        return self.fastboot.get_variables()

    def get_device_info_adb(self) -> dict:
        """Get device info via ADB."""
        properties = self.adb.get_properties()
        return {
            "properties": properties,
            "battery": self.adb.get_battery_level(),
            "storage": self.adb.get_storage_info(),
            "packages": len(self.adb.list_packages()),
        }

    def reboot_to_bootloader(self) -> bool:
        """Reboot device to bootloader."""
        return self.adb.reboot("bootloader")

    def reboot_to_system(self) -> bool:
        """Reboot device to system."""
        return self.adb.reboot("system")

    def reboot_from_fastboot(self) -> bool:
        """Reboot from fastboot to system."""
        return self.fastboot.reboot("system")
