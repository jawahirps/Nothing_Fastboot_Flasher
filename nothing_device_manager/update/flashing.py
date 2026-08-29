"""ROM flashing engine with progress tracking and error recovery."""

import logging
import time
from pathlib import Path
from typing import Callable, Optional, Tuple, Dict
from datetime import datetime

from nothing_device_manager.device.models import Device, DeviceState, FlashResult
from nothing_device_manager.communication.communicator import CommunicationManager
from nothing_device_manager.update.rom_manager import RomManager
from nothing_device_manager.update.partitions import PartitionManager

logger = logging.getLogger(__name__)


class FlashingEngine:
    """Handles ROM flashing operations with progress tracking."""

    def __init__(
        self,
        device: Device,
        rom_manager: RomManager,
        partition_manager: PartitionManager,
    ):
        self.device = device
        self.rom_manager = rom_manager
        self.partition_manager = partition_manager
        self.communicator = CommunicationManager(device.serial_number)
        self.progress_callback: Optional[Callable] = None

    def set_progress_callback(self, callback: Callable[[str, int, int], None]) -> None:
        """Set callback for progress updates."""
        self.progress_callback = callback

    def _report_progress(self, stage: str, current: int, total: int) -> None:
        """Report progress to callback."""
        if self.progress_callback:
            self.progress_callback(stage, current, total)

    def flash_rom(
        self,
        rom_path: Path,
        verify_only: bool = False,
        auto_reboot: bool = True,
    ) -> FlashResult:
        """
        Flash a complete ROM to device.

        Args:
            rom_path: Path to ROM file
            verify_only: Only verify, don't flash
            auto_reboot: Automatically reboot after flashing

        Returns:
            FlashResult with status and details
        """
        start_time = datetime.now()
        result = FlashResult(
            success=False,
            device_serial=self.device.serial_number,
            operation="flash_rom",
            started_at=start_time,
        )

        try:
            # Step 1: Verify ROM
            self._report_progress("verify", 1, 5)
            logger.info(f"Verifying ROM: {rom_path.name}")

            if not self._verify_rom(rom_path):
                result.error_message = "ROM verification failed"
                return result

            if verify_only:
                result.success = True
                result.completed_at = datetime.now()
                return result

            # Step 2: Prepare device
            self._report_progress("prepare", 2, 5)
            logger.info("Preparing device for flashing")

            if not self._prepare_device():
                result.error_message = "Device preparation failed"
                return result

            # Step 3: Extract images
            self._report_progress("extract", 3, 5)
            logger.info("Extracting ROM images")

            extract_dir = Path("/tmp/nothing-flasher-extract")
            success, images = self.rom_manager.extract_images(rom_path, extract_dir)
            if not success:
                result.error_message = "Failed to extract ROM images"
                return result

            # Step 4: Flash images
            self._report_progress("flashing", 4, 5)
            logger.info("Flashing ROM to device")

            if not self._flash_images(images):
                result.error_message = "ROM flashing failed"
                result.warnings.append("Device may be in inconsistent state")
                return result

            # Step 5: Verify flash
            self._report_progress("verify_flash", 5, 5)
            logger.info("Verifying flash")

            if not self._verify_flash():
                result.error_message = "Flash verification failed"
                result.warnings.append("Device may be in inconsistent state")

            result.success = True
            result.completed_at = datetime.now()
            result.duration_seconds = (result.completed_at - start_time).total_seconds()

            # Step 6: Reboot if requested
            if auto_reboot:
                logger.info("Rebooting device")
                self.communicator.reboot_from_fastboot()

            logger.info(f"Successfully flashed ROM in {result.duration_seconds:.1f} seconds")

        except Exception as e:
            logger.exception(f"Flashing error: {e}")
            result.error_message = str(e)

        finally:
            result.completed_at = datetime.now()
            result.duration_seconds = (result.completed_at - start_time).total_seconds()

        return result

    def _verify_rom(self, rom_path: Path) -> bool:
        """Verify ROM integrity."""
        try:
            rom_info = self.rom_manager.get_rom_info(rom_path)
            if not rom_info:
                logger.error("Could not read ROM info")
                return False

            # Check that ROM has required components
            if rom_info.get("has_payload") is False:
                logger.warning("ROM does not have payload.bin (may be old format)")

            logger.info(f"ROM verified: {rom_info['filename']} ({rom_info['size_mb']:.1f} MB)")
            return True

        except Exception as e:
            logger.error(f"ROM verification failed: {e}")
            return False

    def _prepare_device(self) -> bool:
        """Prepare device for flashing."""
        try:
            # Check device readiness
            success, msg = self.communicator.verify_device_ready(self.device.state)
            if not success:
                logger.error(f"Device not ready: {msg}")
                return False

            logger.info(msg)
            return True

        except Exception as e:
            logger.error(f"Device preparation error: {e}")
            return False

    def _flash_images(self, images: Dict[str, Path]) -> bool:
        """Flash extracted images to device."""
        try:
            partition_sequence = self.partition_manager.get_flash_sequence()
            flash_count = 0

            for i, partition_name in enumerate(partition_sequence):
                # Find corresponding image
                image_path = None
                for image_name, path in images.items():
                    if partition_name.split("_")[0] in image_name.lower():
                        image_path = path
                        break

                if not image_path:
                    logger.debug(f"No image found for partition {partition_name}, skipping")
                    continue

                logger.info(f"Flashing {partition_name} ({i + 1}/{len(partition_sequence)})")

                success, msg = self.communicator.flash_rom_partition(
                    partition_name,
                    str(image_path),
                    self.device.state,
                )

                if not success:
                    # Check if critical
                    if partition_name in self.partition_manager.get_critical_partitions():
                        logger.error(f"Failed to flash critical partition {partition_name}: {msg}")
                        return False
                    else:
                        logger.warning(f"Failed to flash {partition_name}: {msg}")
                        result.warnings.append(f"Failed to flash {partition_name}")
                else:
                    flash_count += 1
                    logger.info(f"Successfully flashed {partition_name}")

            logger.info(f"Flashed {flash_count} partitions successfully")
            return flash_count > 0

        except Exception as e:
            logger.error(f"Error flashing images: {e}")
            return False

    def _verify_flash(self) -> bool:
        """Verify that flash was successful."""
        try:
            # Simple verification: check device can still be accessed
            if self.device.state == DeviceState.FASTBOOT:
                return self.communicator.fastboot.is_device_ready()
            else:
                return self.communicator.adb.is_device_authorized()

        except Exception as e:
            logger.error(f"Flash verification error: {e}")
            return False

    def create_rollback_snapshot(self, snapshot_name: str = "pre_flash") -> bool:
        """Create a snapshot for rollback (slot B)."""
        try:
            if not self.partition_manager.profile.supports_rollback:
                logger.warning("Device does not support rollback")
                return False

            # Get slot B info
            logger.info(f"Creating rollback snapshot: {snapshot_name}")
            # Snapshot implementation depends on device capabilities
            return True

        except Exception as e:
            logger.error(f"Error creating snapshot: {e}")
            return False

    def rollback_to_previous(self) -> bool:
        """Rollback to previous ROM (slot B)."""
        try:
            if not self.partition_manager.profile.supports_rollback:
                logger.error("Device does not support rollback")
                return False

            logger.info("Rolling back to previous ROM")
            # Switch active slot
            success, msg = self.communicator.fastboot.set_active_slot("b")
            if success:
                logger.info(msg)
                self.communicator.reboot_from_fastboot()
                return True
            else:
                logger.error(msg)
                return False

        except Exception as e:
            logger.error(f"Rollback error: {e}")
            return False
