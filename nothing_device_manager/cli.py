"""Command-line interface for Nothing Device Manager."""

import logging
import json
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress

from nothing_device_manager.device.manager import DeviceManager
from nothing_device_manager.update.rom_manager import RomManager
from nothing_device_manager.config.settings import Settings
from nothing_device_manager.monitoring.logger import setup_logging

console = Console()
logger = logging.getLogger(__name__)


@click.group()
@click.option("--config-dir", type=click.Path(), help="Configuration directory")
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging")
@click.pass_context
def cli(ctx, config_dir, verbose):
    """Nothing Device Manager - ROM flasher and device management tool."""
    ctx.ensure_object(dict)

    # Setup logging
    log_level = logging.DEBUG if verbose else logging.INFO
    setup_logging(level=log_level)

    # Setup settings
    settings = Settings(config_dir)
    ctx.obj["settings"] = settings

    # Setup device manager
    device_manager = DeviceManager()
    ctx.obj["device_manager"] = device_manager


@cli.group()
def devices():
    """Device management commands."""
    pass


@devices.command("list")
@click.option("--json-output", is_flag=True, help="Output as JSON")
@click.pass_context
def list_devices(ctx, json_output):
    """List connected devices."""
    device_manager = ctx.obj["device_manager"]

    with console.status("[bold green]Detecting devices..."):
        devices_list = device_manager.refresh_devices()

    if not devices_list:
        console.print("[yellow]No devices detected[/yellow]")
        return

    if json_output:
        output = [
            {
                "serial": d.serial_number,
                "state": d.state,
                "model": d.model,
                "android_version": d.android_version,
            }
            for d in devices_list
        ]
        console.print(json.dumps(output, indent=2))
        return

    # Create table
    table = Table(title="Connected Devices")
    table.add_column("Serial", style="cyan")
    table.add_column("Model", style="magenta")
    table.add_column("State", style="green")
    table.add_column("Android", style="yellow")

    for device in devices_list:
        table.add_row(
            device.serial_number,
            device.model or "Unknown",
            device.state,
            device.android_version or "Unknown",
        )

    console.print(table)
    console.print(f"\n[bold]Total: {len(devices_list)} device(s)[/bold]")


@devices.command("info")
@click.argument("serial")
@click.pass_context
def device_info(ctx, serial):
    """Get detailed device information."""
    device_manager = ctx.obj["device_manager"]

    device_manager.refresh_devices()
    device = device_manager.get_device(serial)

    if not device:
        console.print(f"[red]Device {serial} not found[/red]")
        return

    info = device_manager.get_device_info(serial)

    # Display device info
    console.print(f"\n[bold cyan]Device: {device.model}[/bold cyan]")
    console.print(f"Serial: {device.serial_number}")
    console.print(f"State: {device.state}")
    console.print(f"Manufacturer: {device.manufacturer}")
    console.print(f"Android Version: {device.android_version}")
    console.print(f"Build: {device.build_version}")

    if device.battery_level is not None:
        console.print(f"Battery: {device.battery_level}%")


@cli.group()
def roms():
    """ROM management commands."""
    pass


@roms.command("list")
@click.option("--rom-dir", type=click.Path(), help="ROM directory")
@click.pass_context
def list_roms(ctx, rom_dir):
    """List available ROMs."""
    settings = ctx.obj["settings"]

    if not rom_dir:
        rom_dir = settings.get_rom_cache_dir()
    else:
        rom_dir = Path(rom_dir)

    rom_manager = RomManager(rom_dir)

    with console.status("[bold green]Scanning ROMs..."):
        roms_list = rom_manager.list_roms()

    if not roms_list:
        console.print(f"[yellow]No ROMs found in {rom_dir}[/yellow]")
        return

    # Create table
    table = Table(title="Available ROMs")
    table.add_column("Filename", style="cyan")
    table.add_column("Size (MB)", style="yellow")
    table.add_column("Version", style="green")

    for rom in roms_list:
        version = rom.get("build_prop", {}).get("ro.build.version.release", "Unknown")
        table.add_row(
            rom["filename"],
            f"{rom['size_mb']:.1f}",
            version,
        )

    console.print(table)


@cli.group()
def flash():
    """Flashing commands."""
    pass


@flash.command("rom")
@click.argument("rom-path", type=click.Path(exists=True))
@click.option("--serial", "-s", help="Device serial number")
@click.option("--verify-only", is_flag=True, help="Verify ROM without flashing")
@click.option("--no-reboot", is_flag=True, help="Don't reboot after flashing")
@click.pass_context
def flash_rom(ctx, rom_path, serial, verify_only, no_reboot):
    """Flash ROM to device."""
    device_manager = ctx.obj["device_manager"]
    settings = ctx.obj["settings"]

    rom_path = Path(rom_path)

    # Detect device if serial not specified
    if not serial:
        device_manager.refresh_devices()
        devices_list = device_manager.get_devices()

        if not devices_list:
            console.print("[red]No devices found[/red]")
            return

        if len(devices_list) > 1:
            console.print("[yellow]Multiple devices found, using first one[/yellow]")

        serial = devices_list[0].serial_number

    console.print(f"[bold cyan]Flashing ROM to device {serial}[/bold cyan]")
    console.print(f"ROM: {rom_path.name}")

    # TODO: Implement actual flashing
    console.print("[green]ROM flashing would start here (Phase 2)[/green]")


@cli.group()
def rollback():
    """Rollback management commands."""
    pass


@rollback.command("list")
@click.argument("serial")
@click.pass_context
def list_rollbacks(ctx, serial):
    """List available rollback snapshots."""
    from nothing_device_manager.update.rollback import RollbackManager

    settings = ctx.obj["settings"]
    backup_dir = settings.config_dir / "backups"

    rollback_mgr = RollbackManager(backup_dir)
    snapshots = rollback_mgr.get_snapshots(serial)

    if not snapshots:
        console.print(f"[yellow]No rollback snapshots for {serial}[/yellow]")
        return

    table = Table(title=f"Rollback Snapshots - {serial}")
    table.add_column("Date", style="cyan")
    table.add_column("ROM Version", style="magenta")
    table.add_column("Slot", style="green")

    for snapshot in snapshots:
        date_str = snapshot.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        table.add_row(date_str, snapshot.rom_version, snapshot.active_slot)

    console.print(table)


@rollback.command("perform")
@click.argument("serial")
@click.pass_context
def perform_rollback(ctx, serial):
    """Perform rollback to previous ROM."""
    console.print(
        "[bold yellow]Rollback would be performed here[/bold yellow]"
    )
    console.print(f"Device: {serial}")


@cli.group()
def batch():
    """Batch operation commands."""
    pass


@batch.command("flash")
@click.argument("rom-path", type=click.Path(exists=True))
@click.option("--rom-dir", type=click.Path(), help="Directory with ROM files")
@click.pass_context
def batch_flash(ctx, rom_path, rom_dir):
    """Flash ROM to multiple connected devices."""
    device_manager = ctx.obj["device_manager"]

    device_manager.refresh_devices()
    devices_list = device_manager.get_devices()

    if not devices_list:
        console.print("[red]No devices found[/red]")
        return

    console.print(f"[bold cyan]Batch Flash[/bold cyan]")
    console.print(f"ROM: {rom_path}")
    console.print(f"Devices: {len(devices_list)}")

    for device in devices_list:
        console.print(f"  - {device.serial_number} ({device.model})")

    console.print("[green]Batch flashing would start here (Phase 2)[/green]")


@cli.command()
def version():
    """Show version information."""
    from nothing_device_manager import __version__
    console.print(f"Nothing Device Manager v{__version__}")


@cli.command()
def test():
    """Test device connectivity."""
    device_manager = DeviceManager()

    console.print("[bold cyan]Testing device connectivity...[/bold cyan]")

    with console.status("[bold green]Detecting devices..."):
        devices_list = device_manager.refresh_devices()

    if not devices_list:
        console.print("[yellow]No devices detected[/yellow]")
        return

    console.print(f"[green]✓ Detected {len(devices_list)} device(s)[/green]")

    for device in devices_list:
        console.print(f"\n  Serial: {device.serial_number}")
        console.print(f"  State: {device.state}")
        console.print(f"  Model: {device.model}")


if __name__ == "__main__":
    cli(obj={})
