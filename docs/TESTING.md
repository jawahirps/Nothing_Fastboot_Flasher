# Testing Guide for Nothing Device Manager

This guide covers testing strategies, test execution, and contribution guidelines for tests.

## Testing Levels

### 1. Unit Tests

Test individual components in isolation.

```python
# tests/test_rom_manager.py
def test_calculate_checksum(tmp_path):
    manager = RomManager(tmp_path)
    test_file = tmp_path / "test.img"
    test_file.write_bytes(b"content")
    
    checksum = manager.calculate_checksum(test_file)
    assert len(checksum) == 64
```

**Coverage:**
- Device models and data structures
- ROM handling and verification
- Partition management
- Configuration and settings
- Error handling

**Run:**
```bash
pytest tests/test_device_manager.py -v
pytest tests/test_rom_manager.py -v
```

### 2. Integration Tests

Test multiple components working together.

```python
# tests/test_integration.py
def test_rom_flashing_workflow(device_fixture, rom_fixture):
    rom_mgr = RomManager(Path("/roms"))
    flasher = FlashingEngine(device_fixture, rom_mgr, partition_mgr)
    
    result = flasher.flash_rom(rom_fixture)
    assert result.success
```

**Coverage:**
- Device detection and communication
- ROM verification and flashing
- Rollback and recovery
- Multi-device operations

**Run:**
```bash
pytest tests/test_integration.py -v
```

### 3. End-to-End Tests

Test complete workflows on real or simulated devices.

```bash
pytest tests/test_e2e.py -v -m "not skip_ci"
```

**Coverage:**
- Full ROM flashing workflow
- Error recovery scenarios
- Rollback functionality
- Batch operations

## Test Fixtures

Common test fixtures in `conftest.py`:

```python
@pytest.fixture
def mock_device():
    """Mock device for testing."""
    return Device(
        serial_number="MOCK123",
        state=DeviceState.CONNECTED,
        manufacturer="Test",
        model="MockDevice",
    )

@pytest.fixture
def mock_rom(tmp_path):
    """Mock ROM file for testing."""
    rom_path = tmp_path / "test_rom.zip"
    rom_path.write_bytes(b"mock rom content")
    return rom_path
```

## Running Tests

### Run All Tests
```bash
pytest
```

### Run Specific Test File
```bash
pytest tests/test_device_manager.py
```

### Run Specific Test Function
```bash
pytest tests/test_device_manager.py::TestDeviceManager::test_device_manager_initialization
```

### Run Tests with Specific Marker
```bash
pytest -m "unit"  # Run only unit tests
pytest -m "not slow"  # Skip slow tests
```

### Run with Coverage Report
```bash
pytest --cov=nothing_device_manager --cov-report=html
```

### Run in Verbose Mode
```bash
pytest -vv --tb=long
```

## Test Organization

```
tests/
├── __init__.py
├── conftest.py                 # Shared fixtures and configuration
├── test_device_manager.py      # Device management tests
├── test_rom_manager.py         # ROM handling tests
├── test_flashing.py            # Flashing workflow tests
├── test_communication.py       # ADB/Fastboot driver tests
├── test_integration.py         # Multi-component tests
├── test_e2e.py                # End-to-end workflow tests
└── mocks/
    ├── mock_adb.py            # Mock ADB responses
    ├── mock_fastboot.py       # Mock Fastboot responses
    └── mock_devices.py        # Mock device profiles
```

## Writing Tests

### Basic Test Template

```python
import pytest
from nothing_device_manager.device.manager import DeviceManager

class TestMyFeature:
    """Tests for MyFeature."""
    
    @pytest.mark.unit
    def test_basic_functionality(self):
        """Test basic functionality."""
        manager = DeviceManager()
        result = manager.get_devices()
        assert isinstance(result, list)
    
    @pytest.mark.integration
    def test_with_other_components(self, mock_device):
        """Test interaction with other components."""
        # Use fixture
        assert mock_device.serial_number == "MOCK123"
    
    @pytest.mark.parametrize("input,expected", [
        ("test1", True),
        ("test2", False),
    ])
    def test_multiple_inputs(self, input, expected):
        """Test with multiple inputs."""
        result = some_function(input)
        assert result == expected
```

### Using Fixtures

```python
@pytest.fixture
def device_manager():
    """Provide a DeviceManager instance."""
    return DeviceManager()

def test_with_fixture(device_manager):
    """Test using provided fixture."""
    devices = device_manager.get_devices()
    assert isinstance(devices, list)
```

### Mocking External Dependencies

```python
from unittest.mock import Mock, patch

def test_with_mock():
    """Test with mocked ADB."""
    with patch('nothing_device_manager.communication.adb_driver.subprocess.run') as mock_run:
        mock_run.return_value = Mock(returncode=0, stdout="device")
        # Test code
```

## Continuous Integration

### GitHub Actions Workflow

```yaml
# .github/workflows/tests.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.9', '3.10', '3.11']
    
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install dependencies
        run: |
          pip install -e .
          pip install pytest pytest-cov
      - name: Run tests
        run: pytest --cov=nothing_device_manager
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## Test Coverage Goals

- **Overall**: 80%+ code coverage
- **Core modules**: 90%+ coverage
  - Device management
  - Communication drivers
  - Flashing engine
- **Safety features**: 95%+ coverage
  - Health checks
  - Error recovery
  - Rollback logic

### Check Coverage
```bash
pytest --cov=nothing_device_manager --cov-report=term-missing
```

## Testing Real Devices

### Setup

1. Connect device via USB
2. Enable USB Debugging
3. Authorize ADB connection

### Run Device Tests

```bash
pytest tests/test_e2e.py -m "device" -v
```

### Safe Testing Practices

- Always back up data first
- Test on non-critical devices
- Use `--verify-only` flag when possible
- Monitor device health during tests
- Keep rollback snapshots active

## Troubleshooting Tests

### Import Errors

```bash
# Ensure package is installed in development mode
pip install -e .
```

### Fixture Not Found

```python
# conftest.py must be in tests directory
# Check file exists at: tests/conftest.py
```

### Device Connection Issues

```bash
# Verify device is connected
adb devices

# Check device authorization
adb shell "getprop ro.serialno"
```

### Test Timeouts

```bash
# Increase timeout for slow operations
pytest --timeout=300
```

## Contributing Tests

When contributing:

1. **Write tests first** (TDD approach)
2. **Run full test suite** before submitting PR
3. **Achieve 80%+ coverage** for new code
4. **Use descriptive test names**
5. **Add docstrings** to test functions
6. **Group related tests** in classes
7. **Use fixtures** for common setup

## Test Markers

Mark tests for selective running:

```python
@pytest.mark.unit
def test_simple_function():
    pass

@pytest.mark.integration
def test_multi_component():
    pass

@pytest.mark.device
@pytest.mark.skip_ci
def test_real_device():
    pass

@pytest.mark.slow
def test_long_operation():
    pass
```

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Python unittest](https://docs.python.org/3/library/unittest.html)
- [Mocking Guide](https://docs.python.org/3/library/unittest.mock.html)
- [Coverage.py](https://coverage.readthedocs.io/)

## Example: Complete Test

```python
# tests/test_example.py
import pytest
from pathlib import Path
from unittest.mock import Mock, patch
from nothing_device_manager.update.rom_manager import RomManager
from nothing_device_manager.update.verifier import RomVerifier

class TestRomWorkflow:
    """Complete ROM workflow test."""
    
    @pytest.fixture
    def rom_manager(self, tmp_path):
        """Provide ROM manager."""
        return RomManager(tmp_path)
    
    @pytest.mark.unit
    def test_rom_detection(self, rom_manager, tmp_path):
        """Test ROM type detection."""
        rom_path = tmp_path / "rom.zip"
        rom_path.write_bytes(b"fake rom")
        
        rom_type = rom_manager._detect_rom_type(rom_path)
        # Should be None for non-ZIP
        assert rom_type is None
    
    @pytest.mark.unit
    def test_rom_verification(self):
        """Test ROM verification."""
        verifier = RomVerifier()
        
        with patch.object(verifier, '_detect_rom_type', return_value='payload_bin'):
            rom_path = Path("/fake/rom.zip")
            success, msg, details = verifier.verify_rom(rom_path)
            
            # Should fail for non-existent file
            assert not success
    
    @pytest.mark.integration
    def test_full_workflow(self, rom_manager, tmp_path):
        """Test full ROM handling workflow."""
        rom_path = tmp_path / "test_rom.zip"
        rom_path.write_bytes(b"rom data")
        
        # List ROMs
        roms = rom_manager.list_roms()
        
        # Get info
        info = rom_manager.get_rom_info(rom_path)
        
        assert info is not None
```

This comprehensive testing framework ensures code quality and reliability across all components of Nothing Device Manager.
