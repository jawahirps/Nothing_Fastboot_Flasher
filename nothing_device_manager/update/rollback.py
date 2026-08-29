"""Rollback and snapshot management for device recovery."""

import json
import logging
from pathlib import Path
from typing import Optional, Dict, Tuple
from datetime import datetime
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class RollbackSnapshot:
    """Represents a device state snapshot for rollback."""

    timestamp: datetime
    device_serial: str
    rom_version: str
    rom_fingerprint: str
    active_slot: str
    partitions_hash: Dict[str, str]
    rom_path: str
    rom_checksum: str
    notes: str = ""

    def to_dict(self):
        data = asdict(self)
        data["timestamp"] = self.timestamp.isoformat()
        return data


class RollbackManager:
    """Manages device rollback capability."""

    def __init__(self, backup_dir: Path):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.snapshot_index_file = self.backup_dir / "snapshots.json"
        self.snapshots = self._load_snapshots()

    def create_snapshot(
        self,
        device_serial: str,
        rom_version: str,
        rom_fingerprint: str,
        active_slot: str,
        rom_path: str,
        rom_checksum: str,
        notes: str = "",
    ) -> Tuple[bool, str, Optional[RollbackSnapshot]]:
        """Create a rollback snapshot."""
        try:
            snapshot = RollbackSnapshot(
                timestamp=datetime.now(),
                device_serial=device_serial,
                rom_version=rom_version,
                rom_fingerprint=rom_fingerprint,
                active_slot=active_slot,
                partitions_hash={},
                rom_path=rom_path,
                rom_checksum=rom_checksum,
                notes=notes,
            )

            # Store snapshot
            snapshot_id = f"{device_serial}_{snapshot.timestamp.timestamp()}"
            self.snapshots[snapshot_id] = snapshot

            self._save_snapshots()
            logger.info(f"Created rollback snapshot: {snapshot_id}")

            return True, f"Snapshot created: {snapshot_id}", snapshot

        except Exception as e:
            logger.error(f"Error creating snapshot: {e}")
            return False, f"Failed to create snapshot: {str(e)}", None

    def get_snapshots(self, device_serial: str) -> list:
        """Get all snapshots for a device."""
        return [
            snapshot
            for snapshot in self.snapshots.values()
            if snapshot.device_serial == device_serial
        ]

    def get_latest_snapshot(self, device_serial: str) -> Optional[RollbackSnapshot]:
        """Get latest snapshot for a device."""
        snapshots = self.get_snapshots(device_serial)
        if not snapshots:
            return None

        return max(snapshots, key=lambda s: s.timestamp)

    def delete_snapshot(self, snapshot_id: str) -> Tuple[bool, str]:
        """Delete a snapshot."""
        try:
            if snapshot_id in self.snapshots:
                del self.snapshots[snapshot_id]
                self._save_snapshots()
                return True, "Snapshot deleted"
            else:
                return False, "Snapshot not found"

        except Exception as e:
            logger.error(f"Error deleting snapshot: {e}")
            return False, str(e)

    def cleanup_old_snapshots(self, device_serial: str, keep: int = 3) -> int:
        """Keep only latest N snapshots per device."""
        snapshots = self.get_snapshots(device_serial)

        if len(snapshots) <= keep:
            return 0

        # Sort by timestamp, keep latest
        sorted_snapshots = sorted(snapshots, key=lambda s: s.timestamp, reverse=True)
        to_delete = sorted_snapshots[keep:]

        deleted = 0
        for snapshot in to_delete:
            # Find snapshot ID
            for snapshot_id, snap in self.snapshots.items():
                if snap == snapshot:
                    del self.snapshots[snapshot_id]
                    deleted += 1
                    break

        self._save_snapshots()
        logger.info(f"Cleaned up {deleted} old snapshots for {device_serial}")
        return deleted

    def _load_snapshots(self) -> Dict[str, RollbackSnapshot]:
        """Load snapshots from disk."""
        snapshots = {}

        try:
            if self.snapshot_index_file.exists():
                with open(self.snapshot_index_file, "r") as f:
                    data = json.load(f)

                for snapshot_id, snapshot_data in data.items():
                    snapshot_data["timestamp"] = datetime.fromisoformat(
                        snapshot_data["timestamp"]
                    )
                    snapshots[snapshot_id] = RollbackSnapshot(**snapshot_data)

        except Exception as e:
            logger.warning(f"Error loading snapshots: {e}")

        return snapshots

    def _save_snapshots(self) -> None:
        """Save snapshots to disk."""
        try:
            data = {
                snapshot_id: snapshot.to_dict()
                for snapshot_id, snapshot in self.snapshots.items()
            }

            with open(self.snapshot_index_file, "w") as f:
                json.dump(data, f, indent=2)

        except Exception as e:
            logger.error(f"Error saving snapshots: {e}")

    def calculate_partition_hashes(self, device, partitions: list) -> Dict[str, str]:
        """Calculate hashes of partition images."""
        hashes = {}

        # This would typically be done during flashing
        # Simplified implementation for now
        logger.debug(f"Calculating hashes for {len(partitions)} partitions")

        return hashes
