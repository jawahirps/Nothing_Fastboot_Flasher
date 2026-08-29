"""Application settings and configuration management."""

import os
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class ToolSettings(BaseModel):
    """Settings for external tools."""

    adb_path: str = Field(default="adb", description="Path to ADB executable")
    fastboot_path: str = Field(default="fastboot", description="Path to fastboot executable")
    temp_dir: str = Field(default="/tmp/nothing-flasher", description="Temporary directory for flashing")
    rom_cache_dir: Optional[str] = None
    max_parallel_devices: int = Field(default=1, description="Max devices to flash in parallel")


class UpdateSettings(BaseModel):
    """Settings for ROM updates."""

    verify_checksum: bool = Field(default=True, description="Verify ROM checksums before flashing")
    verify_signature: bool = Field(default=False, description="Verify ROM signatures (GPG)")
    auto_backup: bool = Field(default=True, description="Auto-backup before flashing")
    rollback_enabled: bool = Field(default=True, description="Enable rollback capability")
    slot_a_priority: bool = Field(default=True, description="Prioritize slot A for flashing")


class Settings:
    """Application-wide settings manager."""

    def __init__(self, config_dir: Optional[str] = None):
        self.config_dir = Path(config_dir or self._get_default_config_dir())
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.config_file = self.config_dir / "settings.json"

        self.tools = ToolSettings()
        self.updates = UpdateSettings()
        self.custom_settings: Dict[str, Any] = {}

        self._load_settings()

    def _get_default_config_dir(self) -> str:
        """Get default configuration directory."""
        if os.name == "nt":  # Windows
            return os.path.expandvars(r"%APPDATA%\Nothing\Flasher")
        else:  # Linux/macOS
            return os.path.expanduser("~/.config/nothing-flasher")

    def _load_settings(self) -> None:
        """Load settings from configuration file."""
        if self.config_file.exists():
            try:
                with open(self.config_file, "r") as f:
                    data = json.load(f)

                if "tools" in data:
                    self.tools = ToolSettings(**data["tools"])
                if "updates" in data:
                    self.updates = UpdateSettings(**data["updates"])
                if "custom" in data:
                    self.custom_settings = data["custom"]

                logger.info(f"Loaded settings from {self.config_file}")

            except Exception as e:
                logger.warning(f"Failed to load settings: {e}. Using defaults.")
        else:
            self._save_settings()

    def _save_settings(self) -> None:
        """Save settings to configuration file."""
        try:
            data = {
                "tools": self.tools.model_dump(),
                "updates": self.updates.model_dump(),
                "custom": self.custom_settings,
            }

            with open(self.config_file, "w") as f:
                json.dump(data, f, indent=2)

            logger.info(f"Saved settings to {self.config_file}")

        except Exception as e:
            logger.error(f"Failed to save settings: {e}")

    def set_custom(self, key: str, value: Any) -> None:
        """Set a custom setting."""
        self.custom_settings[key] = value
        self._save_settings()

    def get_custom(self, key: str, default: Any = None) -> Any:
        """Get a custom setting."""
        return self.custom_settings.get(key, default)

    def update_tools(self, **kwargs) -> None:
        """Update tool settings."""
        for key, value in kwargs.items():
            if hasattr(self.tools, key):
                setattr(self.tools, key, value)
        self._save_settings()

    def update_updates(self, **kwargs) -> None:
        """Update update settings."""
        for key, value in kwargs.items():
            if hasattr(self.updates, key):
                setattr(self.updates, key, value)
        self._save_settings()

    def ensure_temp_dir(self) -> Path:
        """Ensure temporary directory exists."""
        temp_path = Path(self.tools.temp_dir)
        temp_path.mkdir(parents=True, exist_ok=True)
        return temp_path

    def get_rom_cache_dir(self) -> Path:
        """Get ROM cache directory."""
        if self.tools.rom_cache_dir:
            cache_dir = Path(self.tools.rom_cache_dir)
        else:
            cache_dir = self.config_dir / "rom_cache"

        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir
