# Extending Nothing Device Manager

This guide explains how to extend the system with new devices, protocols, and features.

## Adding Device Support

### 1. Create Device Profile

Add a new device profile in `nothing_device_manager/device/profile.py`:

```python
from nothing_device_manager.device.profile import (
    DeviceProfile, PartitionInfo, PartitionType, UpdateMechanism
)

XIAOMI_REDMI_PROFILE = DeviceProfile(
    manufacturer="Xiaomi",
    model="Redmi Note 12",
    codename="redmi_note_12",
    description="Qualcomm Snapdragon 6...",
    android_version_min=12,
    android_version_max=14,
    supported_updates=[
        UpdateMechanism.FASTBOOT_FLASH,
        UpdateMechanism.OTA_PACKAGE,
    ],
    partitions={
        "boot_a": PartitionInfo(
            name="boot_a",
            type=PartitionType.BOOT,
            is_slotted=True,
            critical=True
        ),
        # ... more partitions
    },
    has_ab_slots=True,
    has_dynamic_partitions=True,
    supports_rollback=True,
)

# Register the profile
register_device_profile("redmi_note_12", XIAOMI_REDMI_PROFILE)
```

### 2. Define Partitions

Each device needs complete partition definitions:

```python
partitions={
    "boot_a": PartitionInfo(
        name="boot_a",
        type=PartitionType.BOOT,
        size_mb=64,
        is_slotted=True,
        is_logical=False,
        flash_method="fastboot",
        critical=True,
    ),
    "super_a": PartitionInfo(
        name="super_a",
        type=PartitionType.SUPER,
        is_slotted=True,
        is_logical=True,
        flash_method="fastboot",
    ),
    # ... more partitions
}
```

### 3. Test Device Support

```python
from nothing_device_manager.device.profile import get_device_profile
from nothing_device_manager.update.partitions import PartitionManager

profile = get_device_profile("redmi_note_12")
partition_mgr = PartitionManager(profile)

# Test flash sequence
sequence = partition_mgr.get_flash_sequence()
print(f"Flash order: {sequence}")

# Test critical partitions
critical = partition_mgr.get_critical_partitions()
print(f"Critical: {critical}")
```

## Adding Communication Protocols

### 1. Create New Driver

Implement the driver interface:

```python
# nothing_device_manager/communication/edl_driver.py

class EdlDriver:
    """Emergency Download Mode driver."""
    
    def __init__(self, device_serial: str):
        self.device_serial = device_serial
    
    def wait_for_device(self, timeout: int = 30) -> bool:
        """Wait for EDL device."""
        # Implementation
        pass
    
    def flash_partition(self, partition: str, image_path: str) -> Tuple[bool, str]:
        """Flash via EDL."""
        # Implementation
        pass
```

### 2. Register Protocol

Add to `CommunicationManager`:

```python
# In nothing_device_manager/communication/communicator.py

class CommunicationManager:
    def __init__(self, device_serial: str):
        self.device_serial = device_serial
        self.adb = AdbDriver(device_serial)
        self.fastboot = FastbootDriver(device_serial)
        self.edl = EdlDriver(device_serial)  # New protocol
```

### 3. Update Flash Logic

```python
def flash_rom_partition(self, partition, image_path, device_state):
    if device_state == DeviceState.FASTBOOT:
        return self.fastboot.flash_partition(partition, image_path)
    elif device_state == DeviceState.CONNECTED:
        return self.adb.flash_partition(partition, image_path)
    elif device_state == "edl":  # New state
        return self.edl.flash_partition(partition, image_path)
```

## Adding Update Mechanisms

### 1. Extend UpdateMechanism Enum

```python
# In nothing_device_manager/device/profile.py

class UpdateMechanism(str, Enum):
    FASTBOOT_FLASH = "fastboot_flash"
    ADB_SIDELOAD = "adb_sideload"
    OTA_PACKAGE = "ota_package"
    EDL = "edl"
    CUSTOM_RECOVERY = "custom_recovery"  # New mechanism
```

### 2. Implement Handler

```python
# In nothing_device_manager/update/flashing.py

def _flash_via_recovery(self, rom_path: Path) -> bool:
    """Flash ROM via custom recovery."""
    # Implementation
    pass

def _flash_images(self, images):
    # Existing code...
    
    if "CUSTOM_RECOVERY" in self.partition_manager.profile.supported_updates:
        return self._flash_via_recovery(rom_path)
```

## Adding CLI Commands

### 1. Create New Command Group

```python
# In nothing_device_manager/cli.py

@cli.group()
def advanced():
    """Advanced operations."""
    pass

@advanced.command("unlock-bootloader")
@click.argument("serial")
@click.pass_context
def unlock_bootloader(ctx, serial):
    """Unlock device bootloader."""
    console.print(f"[bold]Unlocking bootloader for {serial}[/bold]")
    # Implementation
```

### 2. Add to CLI

```bash
nothing-flasher advanced unlock-bootloader ABC123
```

## Creating Custom Plugins

### 1. Plugin Structure

```
my_plugin/
├── __init__.py
├── device_profile.py
├── custom_driver.py
└── cli_commands.py
```

### 2. Plugin Registration

```python
# my_plugin/__init__.py

def register_plugin():
    """Register plugin with Nothing Device Manager."""
    from nothing_device_manager.device.profile import register_device_profile
    from my_plugin.device_profile import MY_DEVICE_PROFILE
    
    register_device_profile("my_device", MY_DEVICE_PROFILE)
```

## Testing Extensions

### 1. Unit Tests

```python
# tests/test_new_device.py

import pytest
from nothing_device_manager.device.profile import get_device_profile
from nothing_device_manager.update.partitions import PartitionManager

def test_device_profile():
    profile = get_device_profile("my_device")
    assert profile is not None
    assert profile.codename == "my_device"

def test_partition_manager():
    profile = get_device_profile("my_device")
    pm = PartitionManager(profile)
    
    sequence = pm.get_flash_sequence()
    assert len(sequence) > 0
    
    critical = pm.get_critical_partitions()
    assert "boot_a" in critical
```

### 2. Integration Tests

```python
# tests/test_integration.py

def test_device_detection(mock_adb):
    """Test device detection with mock ADB."""
    manager = DeviceManager()
    devices = manager.refresh_devices()
    
    assert len(devices) > 0
    assert devices[0].state == DeviceState.CONNECTED
```

## Best Practices

### 1. Device Profiles

- **Complete partition definitions** - List all partitions on the device
- **Correct partition types** - Use appropriate PartitionType
- **Mark critical partitions** - Boot, bootloader, recovery
- **Support verification** - Ensure ROM verification works
- **Test on real device** - Verify profile before committing

### 2. Communication Drivers

- **Implement all methods** - Required methods must be implemented
- **Handle errors gracefully** - Return (success, message) tuples
- **Log operations** - Use logging.debug/info/error
- **Timeout support** - All operations need timeouts
- **State validation** - Check device state before operations

### 3. Update Mechanisms

- **Validate prerequisites** - Check device readiness
- **Report progress** - Call progress callbacks
- **Graceful fallback** - Try alternative methods
- **Document limitations** - Note any restrictions
- **Test thoroughly** - Test on multiple devices

### 4. CLI Commands

- **Clear naming** - Use descriptive command names
- **Help text** - Provide good --help descriptions
- **Error messages** - Clear, actionable error messages
- **Progress feedback** - Show what's happening
- **Confirmation prompts** - For destructive operations

## Troubleshooting Extensions

### Device Not Recognized

```python
# Debug device detection
from nothing_device_manager.device.manager import DeviceManager

manager = DeviceManager()
devices = manager.refresh_devices()

for device in devices:
    print(f"Serial: {device.serial_number}")
    print(f"Model: {device.model}")
    print(f"Device name: {device.device_name}")
```

### Partition Flashing Fails

```python
# Check partition definitions
from nothing_device_manager.device.profile import get_device_profile
from nothing_device_manager.update.partitions import PartitionManager

profile = get_device_profile("device_code")
pm = PartitionManager(profile)

# Verify sequence
sequence = pm.get_flash_sequence()
for partition in sequence:
    info = pm.get_partition_info(partition)
    print(f"{partition}: {info.type} (critical: {info.critical})")
```

### Communication Issues

```python
# Test ADB connectivity
from nothing_device_manager.communication.adb_driver import AdbDriver

adb = AdbDriver("serial_number")
props = adb.get_properties()

if props:
    print("ADB connected successfully")
    for key in sorted(props.keys())[:5]:
        print(f"  {key}: {props[key]}")
```

## Contributing Extensions

When contributing new device support or features:

1. Fork the repository
2. Create a feature branch
3. Add device profile or feature
4. Add tests for the extension
5. Document the addition
6. Submit a pull request

Include:
- Device specification (CPU, RAM, storage)
- ROM format (payload.bin, recovery, etc.)
- A/B slot support
- Dynamic partition support
- Test results from real device

## Resources

- **Device Documentation** - Check manufacturer specs
- **ROM Analysis** - Extract and analyze ROM to determine partitions
- **ADB/Fastboot Docs** - Understand protocol capabilities
- **Community Forums** - XDA-Developers, etc.
- **Source Code** - Review existing device profiles for patterns
