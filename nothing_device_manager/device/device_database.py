"""Extended device profile database for multiple manufacturers."""

from nothing_device_manager.device.profile import (
    DeviceProfile, PartitionInfo, PartitionType, UpdateMechanism, DEVICE_PROFILES
)

# Xiaomi Redmi Note Series profiles
XIAOMI_REDMI_NOTE_12_PROFILE = DeviceProfile(
    manufacturer="Xiaomi",
    model="Redmi Note 12",
    codename="redmi_note_12",
    description="Qualcomm Snapdragon 685, 4GB-6GB RAM",
    android_version_min=12,
    android_version_max=14,
    supported_updates=[
        UpdateMechanism.FASTBOOT_FLASH,
        UpdateMechanism.ADB_SIDELOAD,
        UpdateMechanism.OTA_PACKAGE,
    ],
    partitions={
        "boot_a": PartitionInfo(name="boot_a", type=PartitionType.BOOT, is_slotted=True, critical=True),
        "boot_b": PartitionInfo(name="boot_b", type=PartitionType.BOOT, is_slotted=True),
        "system_a": PartitionInfo(name="system_a", type=PartitionType.SYSTEM, is_slotted=True),
        "system_b": PartitionInfo(name="system_b", type=PartitionType.SYSTEM, is_slotted=True),
        "vendor_a": PartitionInfo(name="vendor_a", type=PartitionType.VENDOR, is_slotted=True),
        "vendor_b": PartitionInfo(name="vendor_b", type=PartitionType.VENDOR, is_slotted=True),
        "userdata": PartitionInfo(name="userdata", type=PartitionType.USERDATA),
        "cache": PartitionInfo(name="cache", type=PartitionType.CACHE),
    },
    has_ab_slots=True,
    has_dynamic_partitions=False,
    supports_rollback=True,
    version="1.0",
)

# OnePlus profiles
ONEPLUS_9_PROFILE = DeviceProfile(
    manufacturer="OnePlus",
    model="OnePlus 9",
    codename="lemonade",
    description="Qualcomm Snapdragon 888, 8GB-12GB RAM",
    android_version_min=11,
    android_version_max=14,
    supported_updates=[
        UpdateMechanism.FASTBOOT_FLASH,
        UpdateMechanism.OTA_PACKAGE,
    ],
    partitions={
        "boot_a": PartitionInfo(name="boot_a", type=PartitionType.BOOT, is_slotted=True, critical=True),
        "boot_b": PartitionInfo(name="boot_b", type=PartitionType.BOOT, is_slotted=True),
        "super_a": PartitionInfo(name="super_a", type=PartitionType.SUPER, is_slotted=True, is_logical=True),
        "super_b": PartitionInfo(name="super_b", type=PartitionType.SUPER, is_slotted=True, is_logical=True),
        "userdata": PartitionInfo(name="userdata", type=PartitionType.USERDATA),
    },
    has_ab_slots=True,
    has_dynamic_partitions=True,
    supports_rollback=True,
    version="1.0",
)

# Samsung profiles (limited due to Knox)
SAMSUNG_S21_PROFILE = DeviceProfile(
    manufacturer="Samsung",
    model="Galaxy S21",
    codename="samsung_s21",
    description="Exynos 2100, 8GB-16GB RAM",
    android_version_min=11,
    android_version_max=14,
    supported_updates=[
        UpdateMechanism.OTA_PACKAGE,
    ],
    partitions={
        "boot": PartitionInfo(name="boot", type=PartitionType.BOOT, critical=True),
        "recovery": PartitionInfo(name="recovery", type=PartitionType.RECOVERY),
        "system": PartitionInfo(name="system", type=PartitionType.SYSTEM),
        "vendor": PartitionInfo(name="vendor", type=PartitionType.VENDOR),
        "userdata": PartitionInfo(name="userdata", type=PartitionType.USERDATA),
    },
    has_ab_slots=False,
    has_dynamic_partitions=False,
    supports_rollback=False,
    version="1.0",
)

# Register additional device profiles
EXTENDED_DEVICE_PROFILES = {
    "xiaomi_redmi_note_12": XIAOMI_REDMI_NOTE_12_PROFILE,
    "oneplus_9": ONEPLUS_9_PROFILE,
    "samsung_s21": SAMSUNG_S21_PROFILE,
}

# Merge with existing profiles
DEVICE_PROFILES.update(EXTENDED_DEVICE_PROFILES)


def list_supported_manufacturers() -> list:
    """List all supported manufacturers."""
    manufacturers = set()
    for profile in DEVICE_PROFILES.values():
        manufacturers.add(profile.manufacturer)
    return sorted(list(manufacturers))


def list_devices_by_manufacturer(manufacturer: str) -> list:
    """List all devices from a manufacturer."""
    devices = []
    for profile in DEVICE_PROFILES.values():
        if profile.manufacturer.lower() == manufacturer.lower():
            devices.append({
                "model": profile.model,
                "codename": profile.codename,
                "android_min": profile.android_version_min,
                "android_max": profile.android_version_max,
            })
    return devices


def search_device(query: str) -> list:
    """Search for device by model or codename."""
    results = []
    query_lower = query.lower()

    for profile in DEVICE_PROFILES.values():
        if (query_lower in profile.model.lower() or
            query_lower in profile.codename.lower() or
            query_lower in profile.manufacturer.lower()):
            results.append(profile)

    return results
