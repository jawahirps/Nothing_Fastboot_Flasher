"""Tests for device management."""

import pytest
from pathlib import Path
from nothing_device_manager.device.manager import DeviceManager
from nothing_device_manager.device.models import Device, DeviceState


class TestDeviceManager:
    """Test suite for DeviceManager."""

    def test_device_manager_initialization(self):
        """Test DeviceManager can be initialized."""
        manager = DeviceManager()
        assert manager is not None
        assert len(manager.devices) == 0

    def test_get_devices(self):
        """Test getting device list."""
        manager = DeviceManager()
        devices = manager.get_devices()
        assert isinstance(devices, list)

    def test_get_device_by_serial(self):
        """Test getting device by serial number."""
        manager = DeviceManager()

        # Create a test device
        device = Device(
            serial_number="TEST123",
            state=DeviceState.CONNECTED,
            manufacturer="Test",
            model="TestDevice",
        )
        manager.devices["TEST123"] = device

        # Retrieve it
        retrieved = manager.get_device("TEST123")
        assert retrieved is not None
        assert retrieved.serial_number == "TEST123"

    def test_get_nonexistent_device(self):
        """Test getting non-existent device."""
        manager = DeviceManager()
        device = manager.get_device("NONEXISTENT")
        assert device is None

    def test_watch_devices(self):
        """Test device watching callback."""
        manager = DeviceManager()
        called = []

        def callback(devices):
            called.append(True)

        manager.watch_devices(callback)
        assert len(manager.listeners) == 1


class TestDeviceModels:
    """Test suite for Device models."""

    def test_device_creation(self):
        """Test Device model creation."""
        device = Device(
            serial_number="ABC123",
            manufacturer="Nothing",
            model="Phone (1)",
            state=DeviceState.CONNECTED,
        )
        assert device.serial_number == "ABC123"
        assert device.manufacturer == "Nothing"
        assert device.state == DeviceState.CONNECTED

    def test_device_state_enum(self):
        """Test DeviceState enum."""
        assert DeviceState.CONNECTED.value == "connected"
        assert DeviceState.BOOTLOADER.value == "bootloader"
        assert DeviceState.DISCONNECTED.value == "disconnected"

    def test_device_optional_fields(self):
        """Test Device optional fields."""
        device = Device(
            serial_number="ABC123",
            state=DeviceState.CONNECTED,
        )
        assert device.android_version is None
        assert device.battery_level is None
        assert device.is_rooted is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
