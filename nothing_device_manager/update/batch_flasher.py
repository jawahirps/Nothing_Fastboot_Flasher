"""Batch flashing for multiple devices."""

import logging
from pathlib import Path
from typing import List, Dict, Callable, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

from nothing_device_manager.device.models import Device, FlashResult
from nothing_device_manager.update.flashing import FlashingEngine

logger = logging.getLogger(__name__)


@dataclass
class BatchFlashJob:
    """Represents a single device flashing job in a batch."""

    device: Device
    rom_path: Path
    verify_only: bool = False
    auto_reboot: bool = True
    result: Optional[FlashResult] = None


class BatchFlasher:
    """Handles flashing multiple devices."""

    def __init__(self, max_parallel: int = 1):
        self.max_parallel = max_parallel
        self.jobs: List[BatchFlashJob] = []
        self.results: Dict[str, FlashResult] = {}
        self.progress_callback: Optional[Callable] = None

    def add_job(
        self,
        device: Device,
        rom_path: Path,
        verify_only: bool = False,
        auto_reboot: bool = True,
    ) -> None:
        """Add a device to the batch."""
        job = BatchFlashJob(
            device=device,
            rom_path=Path(rom_path),
            verify_only=verify_only,
            auto_reboot=auto_reboot,
        )
        self.jobs.append(job)
        logger.info(f"Added job for {device.serial_number}")

    def set_progress_callback(self, callback: Callable[[str, int, int], None]) -> None:
        """Set progress callback."""
        self.progress_callback = callback

    def flash_all(self, sequential: bool = True) -> Dict[str, FlashResult]:
        """
        Flash all devices.

        Args:
            sequential: If True, flash devices one at a time. Otherwise parallel.

        Returns:
            Dictionary of serial -> FlashResult
        """
        if not self.jobs:
            logger.warning("No jobs to flash")
            return {}

        logger.info(
            f"Starting batch flash: {len(self.jobs)} devices, "
            f"{'sequential' if sequential else 'parallel'}"
        )

        self.results = {}

        if sequential:
            self._flash_sequential()
        else:
            self._flash_parallel()

        return self.results

    def _flash_sequential(self) -> None:
        """Flash devices sequentially."""
        total = len(self.jobs)

        for i, job in enumerate(self.jobs, 1):
            self._report_progress(f"Flashing {i}/{total}", i, total)
            result = self._flash_single_device(job)
            self.results[job.device.serial_number] = result

    def _flash_parallel(self) -> None:
        """Flash devices in parallel."""
        total = len(self.jobs)

        with ThreadPoolExecutor(max_workers=self.max_parallel) as executor:
            futures = {
                executor.submit(self._flash_single_device, job): job
                for job in self.jobs
            }

            completed = 0
            for future in as_completed(futures):
                completed += 1
                job = futures[future]
                self._report_progress(f"Completed {completed}/{total}", completed, total)

                try:
                    result = future.result()
                    self.results[job.device.serial_number] = result
                except Exception as e:
                    logger.error(f"Error flashing {job.device.serial_number}: {e}")
                    result = FlashResult(
                        success=False,
                        device_serial=job.device.serial_number,
                        operation="batch_flash",
                        error_message=str(e),
                    )
                    self.results[job.device.serial_number] = result

    def _flash_single_device(self, job: BatchFlashJob) -> FlashResult:
        """Flash a single device."""
        try:
            logger.info(
                f"Flashing {job.device.serial_number}: {job.rom_path.name}"
            )

            # Import here to avoid circular dependency
            from nothing_device_manager.update.rom_manager import RomManager
            from nothing_device_manager.update.partitions import (
                get_partition_manager_for_device,
            )

            rom_mgr = RomManager(job.rom_path.parent)
            partition_mgr = get_partition_manager_for_device(
                job.device.device_name
            )

            if not partition_mgr:
                return FlashResult(
                    success=False,
                    device_serial=job.device.serial_number,
                    operation="batch_flash",
                    error_message=f"Unknown device: {job.device.device_name}",
                )

            engine = FlashingEngine(job.device, rom_mgr, partition_mgr)
            result = engine.flash_rom(
                job.rom_path,
                verify_only=job.verify_only,
                auto_reboot=job.auto_reboot,
            )

            return result

        except Exception as e:
            logger.error(f"Error in batch flash for {job.device.serial_number}: {e}")
            return FlashResult(
                success=False,
                device_serial=job.device.serial_number,
                operation="batch_flash",
                error_message=str(e),
            )

    def _report_progress(self, stage: str, current: int, total: int) -> None:
        """Report progress."""
        if self.progress_callback:
            self.progress_callback(stage, current, total)

        logger.debug(f"{stage}: {current}/{total}")

    def get_summary(self) -> Dict:
        """Get batch result summary."""
        total = len(self.results)
        successful = sum(1 for r in self.results.values() if r.success)
        failed = total - successful

        return {
            "total": total,
            "successful": successful,
            "failed": failed,
            "success_rate": (successful / total * 100) if total > 0 else 0,
            "results": self.results,
        }

    def print_summary(self) -> None:
        """Print batch result summary."""
        summary = self.get_summary()

        logger.info("=" * 60)
        logger.info("Batch Flash Summary")
        logger.info("=" * 60)
        logger.info(f"Total Devices: {summary['total']}")
        logger.info(f"Successful: {summary['successful']}")
        logger.info(f"Failed: {summary['failed']}")
        logger.info(f"Success Rate: {summary['success_rate']:.1f}%")
        logger.info("=" * 60)

        for serial, result in self.results.items():
            status = "✓ SUCCESS" if result.success else "✗ FAILED"
            duration = f"{result.duration_seconds:.1f}s"
            logger.info(f"{serial}: {status} ({duration})")
            if not result.success and result.error_message:
                logger.info(f"  Error: {result.error_message}")
