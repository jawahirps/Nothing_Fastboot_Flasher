"""ADB protocol driver for device communication."""

import subprocess
import logging
import re
from typing import Dict, Optional, Tuple, List

logger = logging.getLogger(__name__)


class AdbDriver:
    """Handles ADB communication protocol."""

    def __init__(self, device_serial: str):
        self.device_serial = device_serial
        self.timeout = 30

    def wait_for_device(self, timeout: int = 30) -> bool:
        """Wait for device to come online via ADB."""
        try:
            subprocess.run(
                ["adb", "-s", self.device_serial, "wait-for-device"],
                timeout=timeout,
            )
            return True
        except subprocess.TimeoutExpired:
            logger.error(f"Timeout waiting for {self.device_serial} via ADB")
            return False
        except Exception as e:
            logger.error(f"Error waiting for ADB device: {e}")
            return False

    def get_properties(self) -> Dict[str, str]:
        """Get all device properties via getprop."""
        properties = {}
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "shell", "getprop"],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                for line in result.stdout.split("\n"):
                    match = re.match(r"\[(.*?)\]:\s*\[(.*?)\]", line)
                    if match:
                        properties[match.group(1)] = match.group(2)

        except Exception as e:
            logger.error(f"Error getting device properties: {e}")

        return properties

    def get_property(self, name: str) -> Optional[str]:
        """Get a specific device property."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "shell", "getprop", name],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                return result.stdout.strip()

        except Exception as e:
            logger.error(f"Error getting property {name}: {e}")

        return None

    def shell_command(self, cmd: str) -> Tuple[bool, str]:
        """Execute a shell command on the device."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "shell", cmd],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                return True, result.stdout.strip()
            else:
                return False, result.stderr or result.stdout

        except subprocess.TimeoutExpired:
            return False, "Command timeout"
        except Exception as e:
            return False, str(e)

    def push_file(self, local_path: str, remote_path: str) -> Tuple[bool, str]:
        """Push file to device."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "push", local_path, remote_path],
                capture_output=True,
                text=True,
                timeout=self.timeout * 2,
            )

            if result.returncode == 0:
                logger.info(f"Pushed {local_path} to {remote_path}")
                return True, "File pushed successfully"
            else:
                return False, result.stderr or result.stdout

        except Exception as e:
            logger.error(f"Error pushing file: {e}")
            return False, str(e)

    def pull_file(self, remote_path: str, local_path: str) -> Tuple[bool, str]:
        """Pull file from device."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "pull", remote_path, local_path],
                capture_output=True,
                text=True,
                timeout=self.timeout * 2,
            )

            if result.returncode == 0:
                logger.info(f"Pulled {remote_path} from device")
                return True, "File pulled successfully"
            else:
                return False, result.stderr or result.stdout

        except Exception as e:
            logger.error(f"Error pulling file: {e}")
            return False, str(e)

    def list_packages(self) -> List[str]:
        """List installed packages."""
        packages = []
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "shell", "pm", "list", "packages"],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                for line in result.stdout.split("\n"):
                    line = line.strip()
                    if line.startswith("package:"):
                        packages.append(line.replace("package:", ""))

        except Exception as e:
            logger.error(f"Error listing packages: {e}")

        return packages

    def reboot(self, target: str = "system") -> bool:
        """Reboot device."""
        try:
            if target == "bootloader":
                subprocess.run(
                    ["adb", "-s", self.device_serial, "reboot", "bootloader"],
                    timeout=10,
                )
            elif target == "recovery":
                subprocess.run(
                    ["adb", "-s", self.device_serial, "reboot", "recovery"],
                    timeout=10,
                )
            else:
                subprocess.run(
                    ["adb", "-s", self.device_serial, "reboot"],
                    timeout=10,
                )
            return True
        except Exception as e:
            logger.error(f"Error rebooting device: {e}")
            return False

    def is_device_authorized(self) -> bool:
        """Check if device is authorized for ADB."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "shell", "echo", "test"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            return result.returncode == 0
        except Exception:
            return False

    def get_storage_info(self) -> Dict[str, int]:
        """Get storage information (in bytes)."""
        info = {"total": 0, "available": 0}
        try:
            # Get available storage
            success, output = self.shell_command("df /data | tail -1")
            if success:
                parts = output.split()
                if len(parts) >= 4:
                    info["total"] = int(parts[1]) * 1024  # Convert to bytes
                    info["available"] = int(parts[3]) * 1024

        except Exception as e:
            logger.error(f"Error getting storage info: {e}")

        return info

    def get_battery_level(self) -> Optional[int]:
        """Get current battery level (0-100)."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "shell", "dumpsys", "batterymanager"],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            for line in result.stdout.split("\n"):
                if "level" in line.lower():
                    match = re.search(r":\s*(\d+)", line)
                    if match:
                        return int(match.group(1))

        except Exception as e:
            logger.error(f"Error getting battery level: {e}")

        return None

    def install_apk(self, apk_path: str) -> Tuple[bool, str]:
        """Install APK on device."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "install", apk_path],
                capture_output=True,
                text=True,
                timeout=self.timeout * 2,
            )

            if result.returncode == 0:
                return True, "APK installed successfully"
            else:
                return False, result.stderr or result.stdout

        except Exception as e:
            logger.error(f"Error installing APK: {e}")
            return False, str(e)

    def uninstall_package(self, package_name: str) -> Tuple[bool, str]:
        """Uninstall a package."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "uninstall", package_name],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                return True, "Package uninstalled successfully"
            else:
                return False, result.stderr or result.stdout

        except Exception as e:
            return False, str(e)

    def sideload_ota(self, ota_path: str) -> Tuple[bool, str]:
        """Sideload OTA update package."""
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_serial, "sideload", ota_path],
                capture_output=True,
                text=True,
                timeout=self.timeout * 5,
            )

            if result.returncode == 0:
                return True, "OTA sideloaded successfully"
            else:
                return False, result.stderr or result.stdout

        except Exception as e:
            logger.error(f"Error sideloading OTA: {e}")
            return False, str(e)
