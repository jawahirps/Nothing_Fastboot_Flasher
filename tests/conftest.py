"""Shared test configuration and fixtures."""

import pytest
from pathlib import Path
from nothing_device_manager.device.models import Device, DeviceState
from nothing_device_manager.device.manager import DeviceManager


@pytest.fixture
def tmp_rom_dir(tmp_path):
    """Provide temporary ROM directory."""
    rom_dir = tmp_path / "roms"
    rom_dir.mkdir()
    return rom_dir


@pytest.fixture
def mock_device():
    """Provide mock connected device."""
    return Device(
        serial_number="MOCK123456",
        state=DeviceState.CONNECTED,
        manufacturer="Nothing",
        model="Phone (1)",
        device_name="spacewar",
        android_version="13",
        sdk_level=33,
        battery_level=85,
    )


@pytest.fixture
def mock_bootloader_device():
    """Provide mock device in bootloader mode."""
    return Device(
        serial_number="MOCK789ABC",
        state=DeviceState.BOOTLOADER,
        manufacturer="Nothing",
        model="Phone (1)",
        device_name="spacewar",
        bootloader_version="1.0.0",
    )


@pytest.fixture
def mock_offline_device():
    """Provide mock offline device."""
    return Device(
        serial_number="MOCKOFFLINE",
        state=DeviceState.OFFLINE,
        manufacturer="Unknown",
        model="Unknown",
    )


@pytest.fixture
def device_manager(tmp_path):
    """Provide DeviceManager instance."""
    manager = DeviceManager()
    return manager


@pytest.fixture
def mock_rom_file(tmp_path):
    """Provide mock ROM file."""
    rom_file = tmp_path / "mock_rom.zip"
    rom_file.write_bytes(b"fake rom content")
    return rom_file


@pytest.fixture
def mock_rom_path(tmp_path):
    """Provide mock ROM directory with files."""
    rom_dir = tmp_path / "roms"
    rom_dir.mkdir()

    # Create fake ROM files
    rom1 = rom_dir / "rom_v1.zip"
    rom1.write_bytes(b"rom v1 content")

    rom2 = rom_dir / "rom_v2.zip"
    rom2.write_bytes(b"rom v2 content")

    return rom_dir


@pytest.fixture
def backup_dir(tmp_path):
    """Provide backup directory."""
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()
    return backup_dir


@pytest.fixture
def config_dir(tmp_path):
    """Provide configuration directory."""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    return config_dir


# Markers for selective test running
def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line("markers", "unit: unit tests")
    config.addinivalue_line("markers", "integration: integration tests")
    config.addinivalue_line("markers", "device: tests requiring device")
    config.addinivalue_line("markers", "slow: slow running tests")
    config.addinivalue_line("markers", "skip_ci: skip in CI environment")


# Hooks for test reporting
def pytest_collection_modifyitems(config, items):
    """Modify test collection."""
    # Skip device tests if not in device test mode
    if not config.getoption("--with-device"):
        skip_device = pytest.mark.skip(reason="need --with-device option")
        for item in items:
            if "device" in item.keywords:
                item.add_marker(skip_device)


def pytest_addoption(parser):
    """Add custom command-line options."""
    parser.addoption(
        "--with-device",
        action="store_true",
        default=False,
        help="Run tests that require device connection",
    )
