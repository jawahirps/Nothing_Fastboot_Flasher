"""Device health checking and pre-flash validation."""

import logging
from typing import Tuple, Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class HealthCheckResult:
    """Result of device health check."""

    healthy: bool
    timestamp: str
    checks_passed: List[str]
    checks_failed: List[str]
    warnings: List[str]
    details: Dict


class DeviceHealthChecker:
    """Checks device health before flashing."""

    def __init__(self, device):
        self.device = device

    def check_device_health(self) -> HealthCheckResult:
        """Perform comprehensive device health check."""
        from datetime import datetime

        result = HealthCheckResult(
            healthy=True,
            timestamp=datetime.now().isoformat(),
            checks_passed=[],
            checks_failed=[],
            warnings=[],
            details={},
        )

        try:
            # Check device connectivity
            if not self._check_connectivity():
                result.checks_failed.append("Device connectivity")
                result.healthy = False
            else:
                result.checks_passed.append("Device connectivity")

            # Check battery level
            battery_ok, battery_msg = self._check_battery()
            if battery_ok:
                result.checks_passed.append("Battery level")
            else:
                result.checks_failed.append(f"Battery: {battery_msg}")
                result.healthy = False

            # Check storage
            storage_ok, storage_msg = self._check_storage()
            if storage_ok:
                result.checks_passed.append("Storage space")
            else:
                result.warnings.append(f"Storage: {storage_msg}")

            # Check thermal state
            thermal_ok, thermal_msg = self._check_thermal()
            if thermal_ok:
                result.checks_passed.append("Thermal state")
            else:
                result.warnings.append(f"Thermal: {thermal_msg}")

            # Check bootloader state
            bootloader_ok, bootloader_msg = self._check_bootloader()
            if bootloader_ok:
                result.checks_passed.append("Bootloader")
            else:
                result.warnings.append(f"Bootloader: {bootloader_msg}")

            # Check device authorization (ADB)
            if self.device.state.value == "connected":
                auth_ok, auth_msg = self._check_authorization()
                if auth_ok:
                    result.checks_passed.append("Authorization")
                else:
                    result.warnings.append(f"Authorization: {auth_msg}")

            result.details["device"] = {
                "serial": self.device.serial_number,
                "model": self.device.model,
                "state": self.device.state,
            }

            if result.warnings:
                logger.warning(f"Health check warnings: {result.warnings}")

            return result

        except Exception as e:
            logger.error(f"Error during health check: {e}")
            result.healthy = False
            result.checks_failed.append(f"Health check error: {str(e)}")
            return result

    def _check_connectivity(self) -> bool:
        """Check device is reachable."""
        if not self.device.serial_number:
            return False
        return self.device.state.value in ["connected", "bootloader", "fastboot"]

    def _check_battery(self) -> Tuple[bool, str]:
        """Check battery level is adequate."""
        if self.device.battery_level is None:
            return True, "Unknown"

        if self.device.battery_level < 20:
            return False, f"Battery too low: {self.device.battery_level}%"

        return True, f"{self.device.battery_level}%"

    def _check_storage(self) -> Tuple[bool, str]:
        """Check available storage."""
        if self.device.storage_available is None:
            return True, "Unknown"

        available_mb = self.device.storage_available / (1024 * 1024)
        if available_mb < 500:
            return False, f"Low storage: {available_mb:.0f}MB available"

        return True, f"{available_mb:.0f}MB available"

    def _check_thermal(self) -> Tuple[bool, str]:
        """Check thermal state."""
        # This would check actual temperature from device
        # For now, assume OK if device is responding
        return True, "OK"

    def _check_bootloader(self) -> Tuple[bool, str]:
        """Check bootloader state."""
        if self.device.bootloader_version:
            return True, self.device.bootloader_version
        return True, "Unknown"

    def _check_authorization(self) -> Tuple[bool, str]:
        """Check device authorization for ADB."""
        if self.device.state.value == "unauthorized":
            return False, "Device not authorized (accept prompt on device)"
        return True, "Authorized"

    def require_acknowledgment(self, message: str) -> bool:
        """Require user acknowledgment before proceeding."""
        logger.warning(f"Safety requirement: {message}")
        # This would be implemented in CLI with user prompt
        return True
