"""Tests for ROM management."""

import pytest
from pathlib import Path
from nothing_device_manager.update.rom_manager import RomManager


class TestRomManager:
    """Test suite for RomManager."""

    def test_rom_manager_initialization(self, tmp_path):
        """Test RomManager can be initialized."""
        manager = RomManager(tmp_path)
        assert manager.rom_dir == tmp_path
        assert tmp_path.exists()

    def test_list_empty_roms(self, tmp_path):
        """Test listing ROMs from empty directory."""
        manager = RomManager(tmp_path)
        roms = manager.list_roms()
        assert isinstance(roms, list)
        assert len(roms) == 0

    def test_calculate_checksum(self, tmp_path):
        """Test checksum calculation."""
        manager = RomManager(tmp_path)

        # Create a test file
        test_file = tmp_path / "test.img"
        test_file.write_bytes(b"test content")

        checksum = manager.calculate_checksum(test_file)
        assert isinstance(checksum, str)
        assert len(checksum) == 64  # SHA256 hex length

    def test_verify_checksum(self, tmp_path):
        """Test checksum verification."""
        manager = RomManager(tmp_path)

        # Create a test file
        test_file = tmp_path / "test.img"
        test_file.write_bytes(b"test content")

        checksum = manager.calculate_checksum(test_file)

        # Verify correct checksum
        is_valid = manager.verify_checksum(test_file, checksum)
        assert is_valid

        # Verify incorrect checksum
        is_valid = manager.verify_checksum(test_file, "wrongchecksum")
        assert not is_valid

    def test_parse_build_prop(self):
        """Test build.prop parsing."""
        manager = RomManager(Path("/tmp"))

        content = """
[ro.product.model]=[Test Device]
[ro.build.version.release]=[12]
[ro.product.manufacturer]=[TestMfg]
"""
        props = manager._parse_build_prop(content)

        assert props.get("ro.product.model") == "Test Device"
        assert props.get("ro.build.version.release") == "12"
        assert props.get("ro.product.manufacturer") == "TestMfg"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
