"""Fastboot protocol driver for device communication."""

import subprocess
import logging
import re
from typing import Dict, Optional, Tuple, Callable

logger = logging.getLogger(__name__)


class FastbootDriver:
    """Handles fastboot communication protocol."""

    def __init__(self, device_serial: str):
        self.device_serial = device_serial
        self.timeout = 30

    def wait_for_device(self, timeout: int = 30) -> bool:
        """Wait for device to appear in fastboot mode."""
        try:
            subprocess.run(
                ["fastboot", "-s", self.device_serial, "wait-for-device"],
                timeout=timeout,
            )
            return True
        except subprocess.TimeoutExpired:
            logger.error(f"Timeout waiting for {self.device_serial} in fastboot")
            return False
        except Exception as e:
            logger.error(f"Error waiting for fastboot device: {e}")
            return False

    def get_variables(self) -> Dict[str, str]:
        """Get all fastboot variables."""
        variables = {}
        try:
            result = subprocess.run(
                ["fastboot", "-s", self.device_serial, "getvar", "all"],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            # fastboot outputs to stderr
            for line in result.stderr.split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    variables[key.strip()] = value.strip()

        except Exception as e:
            logger.error(f"Error getting fastboot variables: {e}")

        return variables

    def get_variable(self, name: str) -> Optional[str]:
        """Get a specific fastboot variable."""
        try:
            result = subprocess.run(
                ["fastboot", "-s", self.device_serial, "getvar", name],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            # Parse output: "name: value"
            for line in result.stderr.split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    if key.strip() == name:
                        return value.strip()

        except Exception as e:
            logger.error(f"Error getting fastboot variable {name}: {e}")

        return None

    def flash_partition(
        self,
        partition: str,
        image_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> Tuple[bool, str]:
        """
        Flash an image to a partition.

        Args:
            partition: Partition name (e.g., 'boot', 'system_a')
            image_path: Path to the image file
            progress_callback: Optional callback for progress (current, total)

        Returns:
            (success, message)
        """
        try:
            cmd = ["fastboot", "-s", self.device_serial, "flash", partition, image_path]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout * 2,
            )

            if result.returncode == 0:
                logger.info(f"Successfully flashed {partition} on {self.device_serial}")
                return True, f"Flashed {partition}"
            else:
                error = result.stderr or result.stdout
                logger.error(f"Failed to flash {partition}: {error}")
                return False, f"Failed to flash {partition}: {error}"

        except subprocess.TimeoutExpired:
            logger.error(f"Timeout flashing {partition}")
            return False, f"Timeout flashing {partition}"
        except Exception as e:
            logger.error(f"Error flashing {partition}: {e}")
            return False, f"Error flashing {partition}: {str(e)}"

    def erase_partition(self, partition: str) -> Tuple[bool, str]:
        """Erase a partition."""
        try:
            result = subprocess.run(
                ["fastboot", "-s", self.device_serial, "erase", partition],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                logger.info(f"Successfully erased {partition}")
                return True, f"Erased {partition}"
            else:
                error = result.stderr or result.stdout
                logger.error(f"Failed to erase {partition}: {error}")
                return False, f"Failed to erase {partition}: {error}"

        except Exception as e:
            logger.error(f"Error erasing {partition}: {e}")
            return False, f"Error erasing {partition}: {str(e)}"

    def format_partition(self, partition: str, fs_type: str = "ext4") -> Tuple[bool, str]:
        """Format a partition."""
        try:
            result = subprocess.run(
                ["fastboot", "-s", self.device_serial, "format", partition, fs_type],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                logger.info(f"Successfully formatted {partition}")
                return True, f"Formatted {partition}"
            else:
                error = result.stderr or result.stdout
                return False, f"Failed to format {partition}: {error}"

        except Exception as e:
            logger.error(f"Error formatting {partition}: {e}")
            return False, f"Error formatting {partition}: {str(e)}"

    def reboot(self, target: str = "system") -> bool:
        """Reboot device."""
        try:
            result = subprocess.run(
                ["fastboot", "-s", self.device_serial, "reboot", target],
                timeout=10,
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Error rebooting device: {e}")
            return False

    def reboot_bootloader(self) -> bool:
        """Reboot to bootloader."""
        return self.reboot("bootloader")

    def set_variable(self, name: str, value: str) -> Tuple[bool, str]:
        """Set a fastboot variable."""
        try:
            result = subprocess.run(
                ["fastboot", "-s", self.device_serial, "set_active", name],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                return True, f"Set {name} = {value}"
            else:
                return False, result.stderr or result.stdout

        except Exception as e:
            return False, f"Error setting variable: {str(e)}"

    def set_active_slot(self, slot: str) -> Tuple[bool, str]:
        """Set active boot slot (a or b)."""
        try:
            result = subprocess.run(
                ["fastboot", "-s", self.device_serial, "set_active", slot],
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            if result.returncode == 0:
                return True, f"Set active slot to {slot}"
            else:
                return False, result.stderr or result.stdout

        except Exception as e:
            return False, f"Error setting active slot: {str(e)}"

    def getvar_product(self) -> Optional[str]:
        """Get product name."""
        return self.get_variable("product")

    def getvar_serialno(self) -> Optional[str]:
        """Get device serial number."""
        return self.get_variable("serialno")

    def is_device_ready(self) -> bool:
        """Check if device is ready for operations."""
        try:
            variables = self.get_variables()
            return "product" in variables and len(variables) > 0
        except Exception:
            return False
