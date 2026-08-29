"""Device detection and management service."""

import subprocess
import re
import logging
from typing import List, Dict, Optional, Callable
from datetime import datetime
from nothing_device_manager.device.models import Device, DeviceState, ConnectionMode, DeviceInfo
from nothing_device_manager.device.profile import get_device_profile

logger = logging.getLogger(__name__)


class DeviceManager:
    """Manages device detection, listing, and connection monitoring."""

    def __init__(self):
        self.devices: Dict[str, Device] = {}
        self.listeners: List[Callable] = []

    def refresh_devices(self) -> List[Device]:
        """Detect and refresh connected devices."""
        devices = []

        # Get ADB devices
        adb_devices = self._get_adb_devices()
        devices.extend(adb_devices)

        # Get Fastboot devices
        fastboot_devices = self._get_fastboot_devices()
        devices.extend(fastboot_devices)

        # Update internal registry
        for device in devices:
            self.devices[device.serial_number] = device

        return devices

    def get_devices(self) -> List[Device]:
        """Get all currently connected devices."""
        return list(self.devices.values())

    def get_device(self, serial: str) -> Optional[Device]:
        """Get device by serial number."""
        return self.devices.get(serial)

    def watch_devices(self, callback: Callable[[List[Device]], None]) -> None:
        """Register callback for device changes."""
        self.listeners.append(callback)

    def _get_adb_devices(self) -> List[Device]:
        """Detect devices via ADB."""
        devices = []
        try:
            result = subprocess.run(
                ["adb", "devices", "-l"],
                capture_output=True,
                text=True,
                timeout=5,
            )

            if result.returncode != 0:
                logger.warning("ADB devices command failed")
                return devices

            for line in result.stdout.split("\n"):
                line = line.strip()
                if not line or line.startswith("List"):
                    continue

                parts = line.split()
                if len(parts) < 2:
                    continue

                serial = parts[0]
                state_str = parts[1]

                # Parse state
                if state_str == "device":
                    state = DeviceState.CONNECTED
                elif state_str == "offline":
                    state = DeviceState.OFFLINE
                elif state_str == "unauthorized":
                    state = DeviceState.UNAUTHORIZED
                else:
                    continue

                device = Device(
                    serial_number=serial,
                    state=state,
                    connection_mode=ConnectionMode.USB,
                    last_seen=datetime.now(),
                )

                # Get additional info if device is connected
                if state == DeviceState.CONNECTED:
                    self._populate_adb_device_info(device)

                devices.append(device)

        except FileNotFoundError:
            logger.warning("ADB not found in PATH")
        except subprocess.TimeoutExpired:
            logger.warning("ADB devices command timed out")
        except Exception as e:
            logger.error(f"Error detecting ADB devices: {e}")

        return devices

    def _get_fastboot_devices(self) -> List[Device]:
        """Detect devices via Fastboot."""
        devices = []
        try:
            result = subprocess.run(
                ["fastboot", "devices", "-l"],
                capture_output=True,
                text=True,
                timeout=5,
            )

            if result.returncode != 0:
                logger.warning("Fastboot devices command failed")
                return devices

            for line in result.stdout.split("\n"):
                line = line.strip()
                if not line:
                    continue

                parts = line.split()
                if len(parts) < 2:
                    continue

                serial = parts[0]

                # Check if device already detected via ADB
                if serial in self.devices:
                    device = self.devices[serial]
                    device.state = DeviceState.FASTBOOT
                else:
                    device = Device(
                        serial_number=serial,
                        state=DeviceState.FASTBOOT,
                        connection_mode=ConnectionMode.USB,
                        last_seen=datetime.now(),
                    )
                    self._populate_fastboot_device_info(device)
                    devices.append(device)

        except FileNotFoundError:
            logger.warning("Fastboot not found in PATH")
        except subprocess.TimeoutExpired:
            logger.warning("Fastboot devices command timed out")
        except Exception as e:
            logger.error(f"Error detecting Fastboot devices: {e}")

        return devices

    def _populate_adb_device_info(self, device: Device) -> None:
        """Populate device info via ADB."""
        try:
            # Get device properties
            props = self._get_adb_properties(device.serial_number)

            if props:
                device.manufacturer = props.get("ro.product.manufacturer", "Unknown")
                device.model = props.get("ro.product.model", "Unknown")
                device.device_name = props.get("ro.product.device", "Unknown")
                device.android_version = props.get("ro.build.version.release", None)
                device.sdk_level = int(props.get("ro.build.version.sdk", 0) or 0)
                device.build_version = props.get("ro.build.fingerprint", None)
                device.metadata["ro.serialno"] = props.get("ro.serialno", "")

                # Get battery info
                battery_level = props.get("ro.battery.percentage", None)
                if battery_level:
                    device.battery_level = int(battery_level)

        except Exception as e:
            logger.debug(f"Error populating ADB device info: {e}")

    def _populate_fastboot_device_info(self, device: Device) -> None:
        """Populate device info via Fastboot."""
        try:
            result = subprocess.run(
                ["fastboot", "-s", device.serial_number, "getvar", "all"],
                capture_output=True,
                text=True,
                timeout=5,
            )

            if result.returncode == 0:
                for line in result.stderr.split("\n"):  # fastboot outputs to stderr
                    if ":" in line:
                        key, value = line.split(":", 1)
                        key = key.strip()
                        value = value.strip()

                        if key == "product":
                            device.device_name = value
                        elif key == "serialno":
                            pass  # Already have serial
                        elif key == "version-baseband":
                            device.bootloader_version = value

                        device.metadata[key] = value

        except Exception as e:
            logger.debug(f"Error populating Fastboot device info: {e}")

    def _get_adb_properties(self, serial: str) -> Dict[str, str]:
        """Get device properties via ADB getprop."""
        props = {}
        try:
            result = subprocess.run(
                ["adb", "-s", serial, "shell", "getprop"],
                capture_output=True,
                text=True,
                timeout=5,
            )

            if result.returncode == 0:
                for line in result.stdout.split("\n"):
                    match = re.match(r"\[(.*?)\]:\s*\[(.*?)\]", line)
                    if match:
                        props[match.group(1)] = match.group(2)

        except Exception as e:
            logger.debug(f"Error getting ADB properties: {e}")

        return props

    def get_device_info(self, serial: str) -> Optional[DeviceInfo]:
        """Get detailed device information."""
        device = self.get_device(serial)
        if not device:
            return None

        info = DeviceInfo(
            device=device,
            properties=self._get_adb_properties(serial) if device.state == DeviceState.CONNECTED else {},
        )

        return info

    def reboot_device(self, serial: str, mode: str = "system") -> bool:
        """Reboot device to specified mode (system, recovery, bootloader)."""
        try:
            if mode == "bootloader":
                subprocess.run(
                    ["adb", "-s", serial, "reboot", "bootloader"],
                    timeout=10,
                )
            elif mode == "recovery":
                subprocess.run(
                    ["adb", "-s", serial, "reboot", "recovery"],
                    timeout=10,
                )
            else:
                subprocess.run(
                    ["adb", "-s", serial, "reboot"],
                    timeout=10,
                )
            return True
        except Exception as e:
            logger.error(f"Failed to reboot device {serial}: {e}")
            return False

    def wait_for_device(self, serial: str, timeout: int = 30) -> bool:
        """Wait for device to come online."""
        try:
            subprocess.run(
                ["adb", "-s", serial, "wait-for-device"],
                timeout=timeout,
            )
            return True
        except subprocess.TimeoutExpired:
            logger.warning(f"Timeout waiting for device {serial}")
            return False
        except Exception as e:
            logger.error(f"Error waiting for device {serial}: {e}")
            return False
