"""ROM file management and verification."""

import hashlib
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Tuple
from zipfile import ZipFile

logger = logging.getLogger(__name__)


class RomManager:
    """Manages ROM file operations and verification."""

    def __init__(self, rom_dir: Path):
        self.rom_dir = Path(rom_dir)
        self.rom_dir.mkdir(parents=True, exist_ok=True)

    def list_roms(self) -> list:
        """List all ROM files in the ROM directory."""
        roms = []
        for rom_file in self.rom_dir.glob("*.zip"):
            rom_info = self.get_rom_info(rom_file)
            if rom_info:
                roms.append(rom_info)
        return roms

    def get_rom_info(self, rom_path: Path) -> Optional[Dict]:
        """Extract ROM information."""
        rom_path = Path(rom_path)

        if not rom_path.exists():
            return None

        try:
            info = {
                "path": str(rom_path),
                "filename": rom_path.name,
                "size_mb": rom_path.stat().st_size / (1024 * 1024),
            }

            # Try to read metadata from ROM
            if rom_path.suffix.lower() == ".zip":
                with ZipFile(rom_path, "r") as zf:
                    # Check for build.prop
                    if "system/build.prop" in zf.namelist():
                        build_prop = zf.read("system/build.prop").decode("utf-8")
                        info["build_prop"] = self._parse_build_prop(build_prop)

                    # Check for payload.bin (Android 10+)
                    if "payload.bin" in zf.namelist():
                        info["has_payload"] = True

                    # Check for recovery.img
                    if "recovery.img" in zf.namelist():
                        info["has_recovery"] = True

            info["checksum_sha256"] = self.calculate_checksum(rom_path)
            return info

        except Exception as e:
            logger.error(f"Error reading ROM info: {e}")
            return None

    def extract_images(self, rom_path: Path, extract_to: Path) -> Tuple[bool, Dict[str, Path]]:
        """Extract .img files from ROM."""
        rom_path = Path(rom_path)
        extract_to = Path(extract_to)
        extract_to.mkdir(parents=True, exist_ok=True)

        extracted = {}

        try:
            with ZipFile(rom_path, "r") as zf:
                for name in zf.namelist():
                    if name.endswith(".img"):
                        extract_path = extract_to / name.split("/")[-1]
                        with open(extract_path, "wb") as out:
                            out.write(zf.read(name))
                        extracted[name] = extract_path
                        logger.info(f"Extracted {name}")

            return True, extracted

        except Exception as e:
            logger.error(f"Error extracting images: {e}")
            return False, {}

    def extract_payload(self, rom_path: Path, extract_to: Path) -> Tuple[bool, str]:
        """Extract payload.bin from ROM."""
        rom_path = Path(rom_path)
        extract_to = Path(extract_to)
        extract_to.mkdir(parents=True, exist_ok=True)

        try:
            with ZipFile(rom_path, "r") as zf:
                if "payload.bin" not in zf.namelist():
                    return False, "No payload.bin found"

                payload_path = extract_to / "payload.bin"
                with open(payload_path, "wb") as out:
                    out.write(zf.read("payload.bin"))

                logger.info(f"Extracted payload.bin")
                return True, str(payload_path)

        except Exception as e:
            logger.error(f"Error extracting payload.bin: {e}")
            return False, str(e)

    def calculate_checksum(self, file_path: Path, algorithm: str = "sha256") -> str:
        """Calculate file checksum."""
        hash_obj = hashlib.new(algorithm)

        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()

        except Exception as e:
            logger.error(f"Error calculating checksum: {e}")
            return ""

    def verify_checksum(self, file_path: Path, expected_checksum: str) -> bool:
        """Verify file checksum."""
        actual = self.calculate_checksum(file_path)
        return actual.lower() == expected_checksum.lower()

    def _parse_build_prop(self, content: str) -> Dict[str, str]:
        """Parse build.prop file."""
        props = {}
        for line in content.split("\n"):
            line = line.strip()
            if line and "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                props[key.strip()] = value.strip()
        return props

    def get_rom_version(self, rom_path: Path) -> Optional[str]:
        """Extract ROM version from metadata."""
        info = self.get_rom_info(rom_path)
        if info and "build_prop" in info:
            build_prop = info["build_prop"]
            return build_prop.get("ro.build.version.release", "Unknown")
        return None

    def get_rom_fingerprint(self, rom_path: Path) -> Optional[str]:
        """Extract ROM fingerprint."""
        info = self.get_rom_info(rom_path)
        if info and "build_prop" in info:
            return info["build_prop"].get("ro.build.fingerprint")
        return None
