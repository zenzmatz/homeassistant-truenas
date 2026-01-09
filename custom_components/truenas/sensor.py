"""Sensor platform for TrueNAS Scale integration."""
from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfInformation, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import TrueNASDataUpdateCoordinator
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up TrueNAS sensors based on a config entry."""
    coordinator: TrueNASDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[SensorEntity] = []

    # System sensors
    entities.append(TrueNASCPUSensor(coordinator, entry))
    entities.append(TrueNASMemorySensor(coordinator, entry))
    entities.append(TrueNASLoadSensor(coordinator, entry, "1"))
    entities.append(TrueNASLoadSensor(coordinator, entry, "5"))
    entities.append(TrueNASLoadSensor(coordinator, entry, "15"))
    entities.append(TrueNASUptimeSensor(coordinator, entry))
    entities.append(TrueNASUpdatesSensor(coordinator, entry))

    # Storage pool sensors
    if coordinator.data and "pools" in coordinator.data:
        for pool in coordinator.data["pools"]:
            entities.append(TrueNASPoolUsageSensor(coordinator, entry, pool))

    async_add_entities(entities)


class TrueNASBaseSensor(CoordinatorEntity, SensorEntity):
    """Base class for TrueNAS sensors."""

    def __init__(
        self,
        coordinator: TrueNASDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_has_entity_name = True

        system_info = coordinator.data.get("system_info", {})
        hostname = system_info.get("hostname", "TrueNAS")

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"TrueNAS {hostname}",
            manufacturer="iXsystems",
            model="TrueNAS Scale",
            sw_version=system_info.get("version", "unknown"),
        )


class TrueNASCPUSensor(TrueNASBaseSensor):
    """Sensor for CPU usage."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:chip"

    def __init__(
        self,
        coordinator: TrueNASDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_cpu_usage"
        self._attr_name = "CPU Usage"

    @property
    def native_value(self) -> float | None:
        """Return the CPU usage."""
        stats = self.coordinator.data.get("system_stats", {})
        cpu_data = stats.get("cpu", {})
        
        if not cpu_data:
            return None

        # Parse netdata response
        data = cpu_data.get("data", [])
        if data and len(data) > 0:
            # Get the latest data point
            latest = data[-1]
            if len(latest) > 1:
                # Calculate total CPU usage (100 - idle)
                # Netdata returns: [timestamp, user, system, nice, iowait, irq, softirq, steal, guest, guest_nice, idle]
                try:
                    # Sum all non-idle CPU percentages
                    cpu_busy = sum(latest[1:]) if len(latest) > 1 else 0
                    return round(cpu_busy, 1)
                except (ValueError, TypeError):
                    pass

        return None


class TrueNASMemorySensor(TrueNASBaseSensor):
    """Sensor for memory usage."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:memory"

    def __init__(
        self,
        coordinator: TrueNASDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_memory_usage"
        self._attr_name = "Memory Usage"

    @property
    def native_value(self) -> float | None:
        """Return the memory usage percentage."""
        stats = self.coordinator.data.get("system_stats", {})
        memory_data = stats.get("memory", {})
        
        if not memory_data:
            return None

        # Parse netdata response
        data = memory_data.get("data", [])
        if data and len(data) > 0:
            latest = data[-1]
            if len(latest) > 1:
                try:
                    # Calculate memory usage percentage
                    used = latest[1] if len(latest) > 1 else 0
                    return round(used, 1)
                except (ValueError, TypeError):
                    pass

        return None


class TrueNASLoadSensor(TrueNASBaseSensor):
    """Sensor for system load average."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:gauge"

    def __init__(
        self,
        coordinator: TrueNASDataUpdateCoordinator,
        entry: ConfigEntry,
        interval: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._interval = interval
        self._attr_unique_id = f"{entry.entry_id}_load_{interval}"
        self._attr_name = f"System Load ({interval} min)"

    @property
    def native_value(self) -> float | None:
        """Return the system load."""
        stats = self.coordinator.data.get("system_stats", {})
        load_data = stats.get("load", {})
        
        if not load_data:
            return None

        # Parse netdata response
        data = load_data.get("data", [])
        if data and len(data) > 0:
            latest = data[-1]
            # Map interval to data index: 1min=1, 5min=2, 15min=3
            idx_map = {"1": 1, "5": 2, "15": 3}
            idx = idx_map.get(self._interval, 1)
            
            if len(latest) > idx:
                try:
                    return round(latest[idx], 2)
                except (ValueError, TypeError):
                    pass

        return None


class TrueNASUptimeSensor(TrueNASBaseSensor):
    """Sensor for system uptime."""

    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_icon = "mdi:clock-outline"

    def __init__(
        self,
        coordinator: TrueNASDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_uptime"
        self._attr_name = "Uptime"

    @property
    def native_value(self) -> int | None:
        """Return the uptime in seconds."""
        system_info = self.coordinator.data.get("system_info", {})
        uptime_seconds = system_info.get("uptime_seconds")
        
        if uptime_seconds is not None:
            return int(uptime_seconds)
        
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional attributes."""
        system_info = self.coordinator.data.get("system_info", {})
        uptime_seconds = system_info.get("uptime_seconds", 0)
        
        if uptime_seconds:
            uptime_delta = timedelta(seconds=uptime_seconds)
            days = uptime_delta.days
            hours, remainder = divmod(uptime_delta.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            
            return {
                "formatted": f"{days}d {hours}h {minutes}m",
                "days": days,
                "hours": hours,
                "minutes": minutes,
            }
        
        return {}


class TrueNASUpdatesSensor(TrueNASBaseSensor):
    """Sensor for available updates."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:package-up"

    def __init__(
        self,
        coordinator: TrueNASDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_available_updates"
        self._attr_name = "Available Updates"

    @property
    def native_value(self) -> int:
        """Return the number of available updates."""
        updates = self.coordinator.data.get("updates", {})
        
        if updates and updates.get("status") == "AVAILABLE":
            return 1
        
        return 0

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional attributes."""
        updates = self.coordinator.data.get("updates", {})
        
        if updates and updates.get("status") == "AVAILABLE":
            return {
                "version": updates.get("version"),
                "changelog": updates.get("changelog", "")[:500],  # Truncate long changelogs
                "status": updates.get("status"),
            }
        
        return {"status": "UP_TO_DATE"}


class TrueNASPoolUsageSensor(TrueNASBaseSensor):
    """Sensor for storage pool usage."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:database"

    def __init__(
        self,
        coordinator: TrueNASDataUpdateCoordinator,
        entry: ConfigEntry,
        pool: dict,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._pool_name = pool["name"]
        self._attr_unique_id = f"{entry.entry_id}_pool_{self._pool_name}_usage"
        self._attr_name = f"Pool {self._pool_name} Usage"

    @property
    def native_value(self) -> float | None:
        """Return the pool usage percentage."""
        pools = self.coordinator.data.get("pools", [])
        
        for pool in pools:
            if pool["name"] == self._pool_name:
                # Calculate usage percentage
                total = pool.get("size", 0)
                allocated = pool.get("allocated", 0)
                
                if total > 0:
                    usage = (allocated / total) * 100
                    return round(usage, 1)
        
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional attributes."""
        pools = self.coordinator.data.get("pools", [])
        
        for pool in pools:
            if pool["name"] == self._pool_name:
                return {
                    "name": pool.get("name"),
                    "status": pool.get("status"),
                    "healthy": pool.get("healthy", False),
                    "size": self._format_bytes(pool.get("size", 0)),
                    "allocated": self._format_bytes(pool.get("allocated", 0)),
                    "free": self._format_bytes(pool.get("free", 0)),
                }
        
        return {}

    @staticmethod
    def _format_bytes(bytes_value: int) -> str:
        """Format bytes to human readable format."""
        for unit in ["B", "KB", "MB", "GB", "TB", "PB"]:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} PB"
