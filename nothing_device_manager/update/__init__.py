"""Update management and ROM handling module."""

from nothing_device_manager.update.rom_manager import RomManager
from nothing_device_manager.update.flashing import FlashingEngine
from nothing_device_manager.update.partitions import PartitionManager
from nothing_device_manager.update.verifier import RomVerifier
from nothing_device_manager.update.rollback import RollbackManager, RollbackSnapshot
from nothing_device_manager.update.batch_flasher import BatchFlasher, BatchFlashJob
from nothing_device_manager.update.ota_manager import OTAManager, OTAPackageInfo

__all__ = [
    "RomManager",
    "FlashingEngine",
    "PartitionManager",
    "RomVerifier",
    "RollbackManager",
    "RollbackSnapshot",
    "BatchFlasher",
    "BatchFlashJob",
    "OTAManager",
    "OTAPackageInfo",
]
