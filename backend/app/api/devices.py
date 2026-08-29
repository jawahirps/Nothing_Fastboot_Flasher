"""Device management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request
from typing import List
import logging

from app.schemas import DeviceResponse, DeviceListResponse, DeviceHealthResponse
from nothing_device_manager import DeviceManager

logger = logging.getLogger(__name__)
router = APIRouter()


def get_device_manager(request: Request) -> DeviceManager:
    """Get device manager instance from app state."""
    return request.app.state.device_manager


@router.get("/list", response_model=DeviceListResponse)
async def list_devices(device_manager: DeviceManager = Depends(get_device_manager)):
    """List all connected devices."""
    try:
        devices = device_manager.get_devices()
        device_responses = [
            DeviceResponse(
                serial_number=device.serial_number,
                manufacturer=device.manufacturer,
                model=device.model,
                state=device.state.value,
                android_version=device.android_version,
                sdk_level=device.sdk_level,
                battery_level=device.battery_level,
                bootloader_version=device.bootloader_version,
                device_name=device.device_name,
            )
            for device in devices
        ]
        return DeviceListResponse(devices=device_responses, total=len(device_responses))
    except Exception as e:
        logger.error(f"Error listing devices: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{serial_number}", response_model=DeviceResponse)
async def get_device(
    serial_number: str,
    device_manager: DeviceManager = Depends(get_device_manager)
):
    """Get device information by serial number."""
    try:
        devices = device_manager.get_devices()
        for device in devices:
            if device.serial_number == serial_number:
                return DeviceResponse(
                    serial_number=device.serial_number,
                    manufacturer=device.manufacturer,
                    model=device.model,
                    state=device.state.value,
                    android_version=device.android_version,
                    sdk_level=device.sdk_level,
                    battery_level=device.battery_level,
                    bootloader_version=device.bootloader_version,
                    device_name=device.device_name,
                )
        raise HTTPException(status_code=404, detail="Device not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting device {serial_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{serial_number}/reboot")
async def reboot_device(
    serial_number: str,
    mode: str = "system",
    device_manager: DeviceManager = Depends(get_device_manager)
):
    """Reboot a device."""
    try:
        device = device_manager.get_device(serial_number)
        if not device:
            raise HTTPException(status_code=404, detail="Device not found")

        if mode == "bootloader":
            device_manager.reboot_to_bootloader(device)
        elif mode == "recovery":
            device_manager.reboot_to_recovery(device)
        else:
            device_manager.reboot_system(device)

        return {"status": "success", "message": f"Device rebooting to {mode}"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rebooting device {serial_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{serial_number}/health", response_model=DeviceHealthResponse)
async def check_device_health(
    serial_number: str,
    device_manager: DeviceManager = Depends(get_device_manager)
):
    """Check device health status."""
    try:
        from nothing_device_manager.safety import DeviceHealthChecker

        device = device_manager.get_device(serial_number)
        if not device:
            raise HTTPException(status_code=404, detail="Device not found")

        health_checker = DeviceHealthChecker()
        battery_ok, battery_level = health_checker.check_battery(device)
        storage_ok, storage_available = health_checker.check_storage(device)
        thermal_ok, thermal_status = health_checker.check_thermal(device)
        auth_ok = health_checker.check_authorization(device)

        issues = []
        if not battery_ok:
            issues.append(f"Low battery: {battery_level}%")
        if not storage_ok:
            issues.append(f"Low storage: {storage_available}MB available")
        if not thermal_ok:
            issues.append(f"Thermal issue: {thermal_status}")
        if not auth_ok:
            issues.append("Device not authorized for ADB")

        healthy = all([battery_ok, storage_ok, thermal_ok, auth_ok])

        return DeviceHealthResponse(
            serial_number=serial_number,
            healthy=healthy,
            battery_level=battery_level,
            storage_available=storage_available,
            thermal_status=thermal_status,
            issues=issues,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking device health {serial_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
