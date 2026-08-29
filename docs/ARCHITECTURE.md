# Nothing Device Manager - Architecture Documentation

## Overview

Nothing Device Manager is a modular, cross-platform ROM flashing and device management system. It evolves the existing shell scripts into a production-grade Python application with support for device detection, progress monitoring, rollback capabilities, and extensibility to multiple Android device manufacturers.

## Core Architecture

### Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interfaces                          │
├─────────────────┬──────────────────┬───────────────────────┤
│   CLI (Click)   │   GUI (Electron) │   REST API/WebSocket  │
└────────┬────────┴─────────┬────────┴──────────┬────────────┘
         │                  │                   │
         └──────────────────┼───────────────────┘
                            │
         ┌──────────────────▼────────────────────┐
         │   Application Logic Layer             │
         ├──────────────────────────────────────┤
         │  • FlashingEngine                    │
         │  • RomManager                        │
         │  • PartitionManager                  │
         │  • DeviceManager                     │
         └──────────────────┬────────────────────┘
                            │
         ┌──────────────────▼────────────────────┐
         │   Communication Abstraction Layer     │
         ├──────────────────────────────────────┤
         │  • CommunicationManager              │
         │  • AdbDriver                         │
         │  • FastbootDriver                    │
         │  • UsbDriver (future)                │
         └──────────────────┬────────────────────┘
                            │
         ┌──────────────────▼────────────────────┐
         │   Device Layer                       │
         ├──────────────────────────────────────┤
         │  • DeviceManager                     │
         │  • Device Models                     │
         │  • Device Profiles                   │
         └──────────────────┬────────────────────┘
                            │
         ┌──────────────────▼────────────────────┐
         │   System Layer                       │
         ├──────────────────────────────────────┤
         │  ADB • Fastboot • libusb • adb over IP│
         └──────────────────────────────────────┘
```

## Module Organization

### `nothing_device_manager/`

#### Core Packages

1. **`device/`** - Device detection and management
   - `manager.py` - DeviceManager for device detection and listing
   - `models.py` - Pydantic models for Device, DeviceState, DeviceInfo
   - `profile.py` - Device profiles and partition definitions
   
2. **`communication/`** - Protocol abstraction layer
   - `communicator.py` - CommunicationManager (unified interface)
   - `adb_driver.py` - AdbDriver for ADB protocol
   - `fastboot_driver.py` - FastbootDriver for Fastboot protocol
   
3. **`update/`** - ROM management and flashing
   - `rom_manager.py` - ROM file handling, extraction, verification
   - `flashing.py` - FlashingEngine for ROM flashing operations
   - `partitions.py` - PartitionManager for partition handling
   
4. **`config/`** - Configuration management
   - `settings.py` - Settings class for app configuration
   
5. **`monitoring/`** - Progress tracking and logging
   - `progress.py` - ProgressTracker for real-time updates
   - `logger.py` - Logging configuration

#### User Interface

6. **`cli.py`** - Command-line interface (Click-based)

## Key Design Patterns

### 1. Abstraction Pattern (Communication)

The **CommunicationManager** provides a unified interface to multiple communication protocols (ADB, Fastboot, USB). This allows:
- Switching protocols transparently
- Adding new protocols without affecting upper layers
- Protocol-specific error handling

```python
# Usage pattern
communicator = CommunicationManager(device_serial)
success, msg = communicator.flash_rom_partition(
    partition="boot",
    image_path="/path/to/boot.img",
    device_state=DeviceState.FASTBOOT
)
```

### 2. Plugin/Registry Pattern (Device Profiles)

Device profiles are registered in a central registry, allowing:
- Dynamic device support
- Community-contributed profiles
- Version-based compatibility

```python
# Profile registration
DEVICE_PROFILES = {
    "nothing_phone_1": NOTHING_PHONE_1_PROFILE,
    "nothing_phone_2": NOTHING_PHONE_2_PROFILE,
}
```

### 3. Observer Pattern (Progress Tracking)

ProgressTracker uses callbacks for event notification:
- Real-time progress updates
- Multiple listeners support
- Decoupled progress consumers

```python
tracker.subscribe(lambda event: print(f"{event.stage}: {event.percentage}%"))
tracker.report("flashing", current=1, total=5, device_serial="ABC123")
```

### 4. State Machine Pattern (Device State)

Device states represent operational modes:
- DISCONNECTED, CONNECTED, BOOTLOADER, FASTBOOT, OFFLINE, UNAUTHORIZED

Different operations available per state.

## Data Flow

### ROM Flashing Workflow

```
User Input (CLI/GUI)
    │
    ▼
DeviceManager.refresh_devices()  ← Detect connected devices
    │
    ▼
RomManager.get_rom_info()  ← Validate ROM file
    │
    ▼
FlashingEngine.flash_rom()
    │
    ├─→ Verify device readiness
    ├─→ Prepare device (reboot if needed)
    ├─→ Extract ROM images
    ├─→ For each partition:
    │   └─→ CommunicationManager.flash_rom_partition()
    │       └─→ AdbDriver or FastbootDriver.flash_partition()
    ├─→ Verify flash success
    ├─→ Reboot device
    │
    ▼
FlashResult with status and duration
```

### Device Detection Workflow

```
DeviceManager.refresh_devices()
    │
    ├─→ _get_adb_devices()
    │   ├─→ Run "adb devices -l"
    │   ├─→ Parse output
    │   ├─→ Populate via ADB properties
    │   └─→ Return Device objects
    │
    ├─→ _get_fastboot_devices()
    │   ├─→ Run "fastboot devices -l"
    │   ├─→ Parse output
    │   ├─→ Populate via fastboot variables
    │   └─→ Return Device objects
    │
    ▼
List[Device] with full metadata
```

## Technology Stack

### Backend
- **Python 3.9+** - Core language
- **Pydantic** - Data validation
- **Click/Typer** - CLI framework
- **SQLAlchemy** - Database ORM (future)

### Communication
- **pyadb** - ADB interface
- **pyusb** - USB device detection
- **subprocess** - Process management

### Frontend (Future Phases)
- **Electron + React** - Cross-platform GUI (Phase 5)
- **WebSocket** - Real-time updates

### Storage
- **SQLite** - Device metadata cache
- **JSON** - Configuration and profiles
- **Local filesystem** - ROM cache

## Extensibility Points

### 1. Adding New Device Support

```python
# In nothing_device_manager/device/profile.py

CUSTOM_DEVICE_PROFILE = DeviceProfile(
    manufacturer="YourMfg",
    model="YourModel",
    codename="your_code",
    partitions={...},
    supported_updates=[...],
)

register_device_profile("your_code", CUSTOM_DEVICE_PROFILE)
```

### 2. Adding New Communication Protocol

```python
# Create new driver
class EdlDriver:
    def __init__(self, device_serial):
        self.device_serial = device_serial
    
    def flash_partition(self, partition, image_path):
        # EDL-specific implementation
        pass

# Add to CommunicationManager
communicator.edl = EdlDriver(serial)
```

### 3. Adding New Update Mechanism

Extend `UpdateMechanism` enum and implement handler in `FlashingEngine`.

## Configuration Management

Settings are stored in platform-specific directories:
- **Windows**: `%APPDATA%\Nothing\Flasher\settings.json`
- **Linux/macOS**: `~/.config/nothing-flasher/settings.json`

Settings include:
- Tool paths (adb, fastboot)
- Update preferences (verification, rollback)
- Cache directories
- Custom settings

## Error Handling

Multi-level error handling:
1. **Protocol level** - AdbDriver/FastbootDriver return (success, message)
2. **Operation level** - FlashingEngine tracks critical vs. non-critical failures
3. **Application level** - CLI provides user-friendly error messages
4. **Logging** - All errors logged to rotating log files

## Future Enhancements (Phases 4-8)

1. **Phase 4** - Multi-device support (Xiaomi, OnePlus, Samsung, etc.)
2. **Phase 5** - GUI application (Electron/PyQt)
3. **Phase 6** - OTA and cloud integration
4. **Phase 7** - Advanced safety features and data preservation
5. **Phase 8** - Comprehensive testing and documentation

## Dependencies

### External Tools Required
- `adb` (Android Debug Bridge)
- `fastboot` (Fastboot tool)

### Python Dependencies
- See `requirements.txt` for complete list

## Performance Considerations

1. **Partition Flashing** - Sequential flashing maintains simplicity (parallel in Phase 5)
2. **Device Detection** - Caches device list to reduce repeated subprocess calls
3. **ROM Extraction** - Streams from ZIP to avoid excessive memory usage
4. **Progress Tracking** - Lightweight event system with minimal overhead

## Security

1. **ROM Verification** - SHA256 checksums and optional GPG signatures
2. **Device Authorization** - Respects ADB authorization prompts
3. **Configuration** - Sensitive settings stored in user home directory
4. **Logging** - Avoids logging sensitive device info or credentials

## Testing Strategy (Phase 8)

- Unit tests for individual components
- Integration tests for workflows
- E2E tests with real/mock devices
- Compatibility matrix testing
