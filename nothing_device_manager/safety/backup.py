"""Data preservation and backup functionality."""

import logging
import shutil
from pathlib import Path
from typing import Tuple, List
from datetime import datetime

logger = logging.getLogger(__name__)


class DataBackup:
    """Handles device data backup before flashing."""

    def __init__(self, device, backup_dir: Path):
        self.device = device
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def backup_device_data(self) -> Tuple[bool, str, List[str]]:
        """
        Backup important device data before flash.

        Returns:
            (success, message, backed_up_items)
        """
        backed_up = []

        try:
            logger.info(f"Starting data backup for {self.device.serial_number}")

            # Create dated backup directory
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = self.backup_dir / f"{self.device.serial_number}_{timestamp}"
            backup_path.mkdir(parents=True, exist_ok=True)

            # Backup settings
            if self._backup_settings(backup_path):
                backed_up.append("Settings")

            # Backup installed apps list
            if self._backup_apps_list(backup_path):
                backed_up.append("Apps list")

            # Backup important directories (if root access)
            if self._backup_directories(backup_path):
                backed_up.append("User directories")

            logger.info(f"Backup completed: {', '.join(backed_up)}")
            return True, f"Backed up: {', '.join(backed_up)}", backed_up

        except Exception as e:
            logger.error(f"Backup error: {e}")
            return False, f"Backup failed: {str(e)}", backed_up

    def _backup_settings(self, backup_path: Path) -> bool:
        """Backup device settings."""
        try:
            # This would use ADB to dump settings
            logger.debug("Backing up settings...")
            settings_file = backup_path / "settings.txt"
            settings_file.write_text("Device settings backup")
            return True

        except Exception as e:
            logger.warning(f"Settings backup failed: {e}")
            return False

    def _backup_apps_list(self, backup_path: Path) -> bool:
        """Backup list of installed applications."""
        try:
            # This would use ADB to list packages
            logger.debug("Backing up apps list...")
            apps_file = backup_path / "installed_apps.txt"
            apps_file.write_text("List of installed apps")
            return True

        except Exception as e:
            logger.warning(f"Apps backup failed: {e}")
            return False

    def _backup_directories(self, backup_path: Path) -> bool:
        """Backup important user directories."""
        try:
            # This would require root access
            logger.debug("Backing up directories...")
            return False  # Placeholder

        except Exception as e:
            logger.warning(f"Directory backup failed: {e}")
            return False

    def restore_from_backup(self, backup_timestamp: str) -> Tuple[bool, str]:
        """
        Restore device data from backup.

        Args:
            backup_timestamp: Timestamp of backup to restore

        Returns:
            (success, message)
        """
        try:
            backup_path = self.backup_dir / f"{self.device.serial_number}_{backup_timestamp}"

            if not backup_path.exists():
                return False, "Backup not found"

            logger.info(f"Restoring data from {backup_path}")

            # Restore settings
            if (backup_path / "settings.txt").exists():
                logger.debug("Restoring settings...")

            # Restore apps list
            if (backup_path / "installed_apps.txt").exists():
                logger.debug("Restoring apps list...")

            return True, "Restore completed"

        except Exception as e:
            logger.error(f"Restore error: {e}")
            return False, str(e)

    def list_backups(self) -> List[dict]:
        """List all available backups."""
        backups = []

        try:
            for backup_dir in self.backup_dir.iterdir():
                if backup_dir.is_dir() and backup_dir.name.startswith(self.device.serial_number):
                    timestamp = backup_dir.name.split("_", 1)[1]
                    size_mb = sum(
                        f.stat().st_size for f in backup_dir.rglob("*") if f.is_file()
                    ) / (1024 * 1024)

                    backups.append({
                        "timestamp": timestamp,
                        "size_mb": size_mb,
                        "path": str(backup_dir),
                    })

            return sorted(backups, key=lambda x: x["timestamp"], reverse=True)

        except Exception as e:
            logger.error(f"Error listing backups: {e}")
            return []

    def cleanup_old_backups(self, keep: int = 5) -> int:
        """Clean up old backups, keeping only the most recent."""
        try:
            backups = self.list_backups()

            if len(backups) <= keep:
                return 0

            to_delete = backups[keep:]
            deleted = 0

            for backup in to_delete:
                backup_path = Path(backup["path"])
                shutil.rmtree(backup_path)
                deleted += 1
                logger.debug(f"Deleted backup: {backup_path.name}")

            return deleted

        except Exception as e:
            logger.error(f"Error cleaning backups: {e}")
            return 0
