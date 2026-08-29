"""Progress tracking and event system."""

import logging
from typing import Callable, Optional, Any, Dict, List
from datetime import datetime
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class ProgressEvent:
    """Represents a progress update event."""

    timestamp: datetime
    stage: str
    current: int
    total: int
    device_serial: str
    percentage: float
    message: str = ""
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.total > 0:
            self.percentage = (self.current / self.total) * 100
        else:
            self.percentage = 0.0

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        data = asdict(self)
        data["timestamp"] = self.timestamp.isoformat()
        return data


class ProgressTracker:
    """Tracks progress of operations across multiple devices."""

    def __init__(self):
        self.listeners: List[Callable[[ProgressEvent], None]] = []
        self.events: List[ProgressEvent] = []
        self.device_progress: Dict[str, ProgressEvent] = {}

    def subscribe(self, callback: Callable[[ProgressEvent], None]) -> None:
        """Subscribe to progress events."""
        self.listeners.append(callback)

    def unsubscribe(self, callback: Callable[[ProgressEvent], None]) -> None:
        """Unsubscribe from progress events."""
        if callback in self.listeners:
            self.listeners.remove(callback)

    def report(
        self,
        stage: str,
        current: int,
        total: int,
        device_serial: str,
        message: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Report progress update."""
        event = ProgressEvent(
            timestamp=datetime.now(),
            stage=stage,
            current=current,
            total=total,
            device_serial=device_serial,
            message=message,
            metadata=metadata or {},
        )

        self.events.append(event)
        self.device_progress[device_serial] = event

        # Notify listeners
        for listener in self.listeners:
            try:
                listener(event)
            except Exception as e:
                logger.error(f"Error in progress listener: {e}")

        logger.debug(
            f"Progress: {device_serial} - {stage} ({current}/{total}) {event.percentage:.1f}%"
        )

    def get_device_progress(self, device_serial: str) -> Optional[ProgressEvent]:
        """Get current progress for a device."""
        return self.device_progress.get(device_serial)

    def get_all_progress(self) -> Dict[str, ProgressEvent]:
        """Get progress for all devices."""
        return self.device_progress.copy()

    def get_events(
        self,
        device_serial: Optional[str] = None,
        stage: Optional[str] = None,
    ) -> List[ProgressEvent]:
        """Get filtered events."""
        filtered = self.events

        if device_serial:
            filtered = [e for e in filtered if e.device_serial == device_serial]

        if stage:
            filtered = [e for e in filtered if e.stage == stage]

        return filtered

    def clear_device_progress(self, device_serial: str) -> None:
        """Clear progress for a device."""
        if device_serial in self.device_progress:
            del self.device_progress[device_serial]

    def clear_all(self) -> None:
        """Clear all tracking data."""
        self.events.clear()
        self.device_progress.clear()
