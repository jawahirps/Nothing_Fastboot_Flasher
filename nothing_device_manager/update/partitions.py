"""Partition management and handling."""

import logging
from typing import List, Dict, Optional
from nothing_device_manager.device.profile import PartitionInfo, DeviceProfile, DEVICE_PROFILES

logger = logging.getLogger(__name__)


class PartitionManager:
    """Manages device partitions and flashing sequence."""

    def __init__(self, device_profile: DeviceProfile):
        self.profile = device_profile
        self.partitions = device_profile.partitions

    def get_flash_sequence(self, full_rom: bool = True) -> List[str]:
        """Get recommended flashing sequence for partitions."""
        sequence = []

        # Priority order: bootloader, boot, firmware, then logical partitions
        priority_order = ["bootloader", "boot", "firmware", "recovery"]
        other_partitions = []

        for partition_name in self.partitions.keys():
            partition = self.partitions[partition_name]

            if any(priority in partition_name for priority in priority_order):
                sequence.append(partition_name)
            else:
                other_partitions.append(partition_name)

        # Add other partitions
        sequence.extend(other_partitions)

        return sequence

    def get_critical_partitions(self) -> List[str]:
        """Get list of critical partitions that must flash successfully."""
        return [
            name for name, partition in self.partitions.items()
            if partition.critical
        ]

    def get_slotted_partitions(self) -> List[str]:
        """Get list of slotted partitions (A/B)."""
        return [
            name for name, partition in self.partitions.items()
            if partition.is_slotted
        ]

    def get_logical_partitions(self) -> List[str]:
        """Get list of logical partitions (super)."""
        return [
            name for name, partition in self.partitions.items()
            if partition.is_logical
        ]

    def get_partition_info(self, partition_name: str) -> Optional[PartitionInfo]:
        """Get information about a partition."""
        return self.partitions.get(partition_name)

    def should_erase_partition(self, partition_name: str) -> bool:
        """Determine if partition should be erased before flashing."""
        partition = self.get_partition_info(partition_name)
        if not partition:
            return False

        # Typically erase userdata and cache partitions
        return partition_name in ["userdata", "cache"]

    def get_slot_variants(self, partition_name: str) -> List[str]:
        """Get A/B slot variants of a partition."""
        variants = []
        partition = self.get_partition_info(partition_name)

        if partition and partition.is_slotted:
            variants.append(f"{partition_name}_a")
            variants.append(f"{partition_name}_b")

        return variants

    def validate_partition_set(self, partition_names: List[str]) -> tuple:
        """Validate that provided partitions exist and are compatible."""
        invalid = []
        for name in partition_names:
            if name not in self.partitions:
                invalid.append(name)

        if invalid:
            return False, f"Invalid partitions: {invalid}"

        return True, "All partitions valid"

    def get_partition_order_for_device(self) -> Dict[str, int]:
        """Get recommended flashing order for this device."""
        order = {}
        sequence = self.get_flash_sequence()

        for i, partition in enumerate(sequence):
            order[partition] = i

        return order


def get_partition_manager_for_device(device_codename: str) -> Optional[PartitionManager]:
    """Get partition manager for a specific device."""
    profile = None

    for p in DEVICE_PROFILES.values():
        if p.codename.lower() == device_codename.lower():
            profile = p
            break

    if profile:
        return PartitionManager(profile)

    return None
