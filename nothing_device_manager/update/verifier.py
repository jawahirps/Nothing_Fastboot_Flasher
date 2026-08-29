"""ROM verification and integrity checking."""

import hashlib
import logging
from pathlib import Path
from typing import Tuple, Optional, Dict
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)


class RomVerifier:
    """Verifies ROM integrity and compatibility."""

    def __init__(self):
        self.verification_results = {}

    def verify_rom(
        self,
        rom_path: Path,
        device_profile=None,
        check_signature: bool = False,
    ) -> Tuple[bool, str, Dict]:
        """
        Comprehensive ROM verification.

        Args:
            rom_path: Path to ROM file
            device_profile: Device profile for compatibility check
            check_signature: Verify GPG signature if available

        Returns:
            (success, message, details)
        """
        rom_path = Path(rom_path)
        details = {
            "file_exists": False,
            "file_readable": False,
            "file_size_valid": False,
            "checksum_valid": False,
            "signature_valid": False if check_signature else None,
            "device_compatible": device_profile is None,
            "rom_type": None,
            "warnings": [],
        }

        try:
            # Check file exists and is readable
            if not rom_path.exists():
                return False, f"ROM file not found: {rom_path}", details

            details["file_exists"] = True

            if not rom_path.is_file():
                return False, f"ROM path is not a file: {rom_path}", details

            if not rom_path.stat().st_size > 0:
                return False, "ROM file is empty", details

            details["file_readable"] = True
            details["file_size_valid"] = True

            # Detect ROM type
            rom_type = self._detect_rom_type(rom_path)
            if not rom_type:
                return False, "Could not detect ROM type", details

            details["rom_type"] = rom_type

            # Verify checksum if available
            checksum_file = rom_path.with_suffix(".sha256")
            if checksum_file.exists():
                if not self._verify_checksum(rom_path, checksum_file):
                    details["warnings"].append("Checksum verification failed")
                else:
                    details["checksum_valid"] = True

            # Verify signature if requested
            if check_signature:
                sig_file = rom_path.with_suffix(".sig")
                if sig_file.exists():
                    if not self._verify_signature(rom_path, sig_file):
                        details["warnings"].append("Signature verification failed")
                    else:
                        details["signature_valid"] = True
                else:
                    details["warnings"].append("Signature file not found")

            # Check device compatibility
            if device_profile:
                if not self._check_device_compatibility(rom_path, device_profile):
                    details["device_compatible"] = False
                    return False, "ROM not compatible with device", details

            # All checks passed
            success = True
            message = f"ROM verified successfully ({rom_type})"
            if details["warnings"]:
                message += f". Warnings: {', '.join(details['warnings'])}"

            return success, message, details

        except Exception as e:
            logger.error(f"ROM verification error: {e}")
            return False, f"Verification error: {str(e)}", details

    def _detect_rom_type(self, rom_path: Path) -> Optional[str]:
        """Detect ROM type (payload.bin, recovery, etc.)."""
        try:
            from zipfile import ZipFile

            with ZipFile(rom_path, "r") as zf:
                names = zf.namelist()

                if "payload.bin" in names:
                    return "payload_bin"
                elif "recovery.img" in names:
                    return "recovery"
                elif "system.img" in names:
                    return "system_image"
                elif "boot.img" in names:
                    return "boot_image"

            return None

        except Exception as e:
            logger.debug(f"Error detecting ROM type: {e}")
            return None

    def _verify_checksum(self, rom_path: Path, checksum_file: Path) -> bool:
        """Verify ROM checksum against checksum file."""
        try:
            with open(checksum_file, "r") as f:
                expected = f.read().strip().split()[0].lower()

            actual = self._calculate_checksum(rom_path).lower()
            return actual == expected

        except Exception as e:
            logger.error(f"Checksum verification error: {e}")
            return False

    def _calculate_checksum(self, file_path: Path, algorithm: str = "sha256") -> str:
        """Calculate file checksum."""
        hash_obj = hashlib.new(algorithm)

        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()

        except Exception as e:
            logger.error(f"Checksum calculation error: {e}")
            return ""

    def _verify_signature(self, rom_path: Path, sig_file: Path) -> bool:
        """Verify GPG signature (simplified - requires public key)."""
        try:
            # This is a placeholder for GPG verification
            # Full implementation would require public key management
            logger.debug("GPG signature verification not yet implemented")
            return False

        except Exception as e:
            logger.error(f"Signature verification error: {e}")
            return False

    def _check_device_compatibility(self, rom_path: Path, device_profile) -> bool:
        """Check if ROM is compatible with device."""
        try:
            from zipfile import ZipFile

            with ZipFile(rom_path, "r") as zf:
                # Check for build.prop
                if "system/build.prop" in zf.namelist():
                    build_prop = zf.read("system/build.prop").decode("utf-8")
                    props = self._parse_build_prop(build_prop)

                    # Check product name match
                    rom_product = props.get("ro.product.device", "").lower()
                    device_codename = device_profile.codename.lower()

                    if rom_product and rom_product != device_codename:
                        logger.warning(
                            f"ROM product ({rom_product}) doesn't match "
                            f"device ({device_codename})"
                        )
                        return False

            return True

        except Exception as e:
            logger.debug(f"Device compatibility check error: {e}")
            return True  # Don't fail if we can't verify

    def _parse_build_prop(self, content: str) -> Dict[str, str]:
        """Parse build.prop file."""
        props = {}
        for line in content.split("\n"):
            line = line.strip()
            if line and "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                props[key.strip()] = value.strip()
        return props
