# Nothing Device Manager - API Documentation

## Python API

### Device Management

#### DeviceManager

```python
from nothing_device_manager.device.manager import DeviceManager

manager = DeviceManager()

# Detect connected devices
devices = manager.refresh_devices()

# Get all devices
all_devices = manager.get_devices()

# Get specific device
device = manager.get_device(serial="ABC123")

# Get detailed info
info = manager.get_device_info(serial="ABC123")

# Reboot device
manager.reboot_device(serial="ABC123", mode="bootloader")

# Wait for device
manager.wait_for_device(serial="ABC123", timeout=30)

# Watch for device changes
def on_devices_changed(devices):
    print(f"Devices changed: {len(devices)} connected")

manager.watch_devices(on_devices_changed)
```

### Communication

#### CommunicationManager

```python
from nothing_device_manager.communication.communicator import CommunicationManager
from nothing_device_manager.device.models import DeviceState

comm = CommunicationManager(device_serial="ABC123")

# Flash partition
success, msg = comm.flash_rom_partition(
    partition="boot_a",
    image_path="/path/to/boot.img",
    device_state=DeviceState.FASTBOOT
)

# Verify device ready
success, msg = comm.verify_device_ready(DeviceState.FASTBOOT)

# Get device info
fb_info = comm.get_device_info_fastboot()
adb_info = comm.get_device_info_adb()

# Reboot operations
comm.reboot_to_bootloader()
comm.reboot_to_system()
```

#### AdbDriver

```python
from nothing_device_manager.communication.adb_driver import AdbDriver

adb = AdbDriver(device_serial="ABC123")

# Properties
props = adb.get_properties()
version = adb.get_property("ro.build.version.release")

# Shell commands
success, output = adb.shell_command("ls /system/app")

# File operations
adb.push_file("/local/file.apk", "/data/local/tmp/file.apk")
adb.pull_file("/data/local/file.log", "/local/file.log")

# Package management
packages = adb.list_packages()
adb.install_apk("/path/to/app.apk")
adb.uninstall_package("com.example.app")

# Device info
battery = adb.get_battery_level()
storage = adb.get_storage_info()

# Reboot
adb.reboot("bootloader")  # or "recovery", "system"
```

#### FastbootDriver

```python
from nothing_device_manager.communication.fastboot_driver import FastbootDriver

fb = FastbootDriver(device_serial="ABC123")

# Variables
vars = fb.get_variables()
product = fb.get_variable("product")

# Flashing
success, msg = fb.flash_partition("boot", "/path/to/boot.img")
success, msg = fb.erase_partition("userdata")
success, msg = fb.format_partition("cache", "ext4")

# Slot management
success, msg = fb.set_active_slot("a")

# Reboot
fb.reboot()
fb.reboot_bootloader()

# Status
is_ready = fb.is_device_ready()
```

### ROM Management

#### RomManager

```python
from nothing_device_manager.update.rom_manager import RomManager
from pathlib import Path

rom_mgr = RomManager(rom_dir=Path("/roms"))

# List ROMs
roms = rom_mgr.list_roms()

# Get ROM info
info = rom_mgr.get_rom_info(Path("/roms/rom.zip"))

# Extract images
success, images = rom_mgr.extract_images(
    rom_path=Path("/roms/rom.zip"),
    extract_to=Path("/tmp/extract")
)

# Extract payload
success, payload_path = rom_mgr.extract_payload(
    rom_path=Path("/roms/rom.zip"),
    extract_to=Path("/tmp/extract")
)

# Verification
checksum = rom_mgr.calculate_checksum(Path("/roms/rom.zip"))
is_valid = rom_mgr.verify_checksum(Path("/roms/rom.zip"), "abc123...")

# Metadata
version = rom_mgr.get_rom_version(Path("/roms/rom.zip"))
fingerprint = rom_mgr.get_rom_fingerprint(Path("/roms/rom.zip"))
```

### Flashing

#### FlashingEngine

```python
from nothing_device_manager.update.flashing import FlashingEngine
from nothing_device_manager.device.manager import DeviceManager
from nothing_device_manager.update.rom_manager import RomManager
from nothing_device_manager.update.partitions import PartitionManager
from nothing_device_manager.device.profile import get_device_profile

# Setup
device_mgr = DeviceManager()
devices = device_mgr.refresh_devices()
device = devices[0]

rom_mgr = RomManager(Path("/roms"))
profile = get_device_profile("spacewar")
partition_mgr = PartitionManager(profile)

# Create engine
engine = FlashingEngine(device, rom_mgr, partition_mgr)

# Setup progress callback
def on_progress(stage, current, total):
    print(f"{stage}: {current}/{total}")

engine.set_progress_callback(on_progress)

# Flash ROM
result = engine.flash_rom(
    rom_path=Path("/roms/rom.zip"),
    verify_only=False,
    auto_reboot=True
)

# Check result
if result.success:
    print(f"Flash successful in {result.duration_seconds:.1f}s")
else:
    print(f"Flash failed: {result.error_message}")

# Rollback
engine.rollback_to_previous()
```

### Progress Tracking

#### ProgressTracker

```python
from nothing_device_manager.monitoring.progress import ProgressTracker

tracker = ProgressTracker()

# Subscribe to events
def on_progress(event):
    print(f"{event.stage}: {event.percentage:.1f}%")

tracker.subscribe(on_progress)

# Report progress
tracker.report(
    stage="flashing",
    current=3,
    total=10,
    device_serial="ABC123",
    message="Flashing boot partition"
)

# Get current progress
progress = tracker.get_device_progress("ABC123")
print(f"Current: {progress.percentage:.1f}%")

# Get all progress
all_progress = tracker.get_all_progress()

# Filter events
events = tracker.get_events(device_serial="ABC123", stage="flashing")
```

### Configuration

#### Settings

```python
from nothing_device_manager.config.settings import Settings

settings = Settings()

# Tool paths
settings.update_tools(adb_path="/usr/bin/adb")

# Update settings
settings.update_updates(verify_checksum=True, rollback_enabled=True)

# Custom settings
settings.set_custom("last_rom_path", "/path/to/rom.zip")
last_rom = settings.get_custom("last_rom_path")

# Directories
temp_dir = settings.ensure_temp_dir()
cache_dir = settings.get_rom_cache_dir()
```

## CLI Commands

### Device Commands

```bash
# List connected devices
nothing-flasher devices list
nothing-flasher devices list --json-output

# Get device info
nothing-flasher devices info ABC123
```

### ROM Commands

```bash
# List ROMs
nothing-flasher roms list
nothing-flasher roms list --rom-dir /path/to/roms
```

### Flash Commands

```bash
# Flash ROM
nothing-flasher flash rom /path/to/rom.zip
nothing-flasher flash rom /path/to/rom.zip --serial ABC123

# Verify ROM only
nothing-flasher flash rom /path/to/rom.zip --verify-only

# Don't reboot after flash
nothing-flasher flash rom /path/to/rom.zip --no-reboot
```

### Global Options

```bash
# Use custom config directory
nothing-flasher --config-dir ~/.config/flasher devices list

# Enable verbose logging
nothing-flasher -v devices list

# Show version
nothing-flasher version
```

## Data Models

### Device

```python
class Device(BaseModel):
    serial_number: str
    manufacturer: str = "Unknown"
    model: str = "Unknown"
    state: DeviceState
    connection_mode: ConnectionMode
    android_version: Optional[str]
    sdk_level: Optional[int]
    battery_level: Optional[int]
    storage_total: Optional[int]
    storage_available: Optional[int]
    is_rooted: bool = False
```

### FlashResult

```python
class FlashResult(BaseModel):
    success: bool
    device_serial: str
    operation: str
    started_at: datetime
    completed_at: Optional[datetime]
    duration_seconds: float
    error_message: Optional[str]
    warnings: list
```

### ProgressEvent

```python
@dataclass
class ProgressEvent:
    timestamp: datetime
    stage: str
    current: int
    total: int
    device_serial: str
    percentage: float
    message: str = ""
    metadata: Dict[str, Any]
```

## Error Handling

All operations return (success, message) tuples or raise exceptions:

```python
# Using tuple returns
success, msg = driver.flash_partition("boot", "/path/to/boot.img")
if not success:
    print(f"Error: {msg}")

# Using exceptions
try:
    result = engine.flash_rom(rom_path)
except Exception as e:
    print(f"Error: {e}")
```

## Logging

Enable detailed logging:

```python
from nothing_device_manager.monitoring.logger import setup_logging
import logging

setup_logging(
    log_dir="/tmp/flasher-logs",
    level=logging.DEBUG,
    console=True
)
```

Logs are written to:
- `flasher.log` - Main application log
- `devices.log` - Device-specific operations
