"""The TrueNAS Scale integration."""
from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import TrueNASAPI, TrueNASAPIError
from .const import (
    CONF_API_KEY,
    CONF_VERIFY_SSL,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_VERIFY_SSL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up TrueNAS Scale from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    # Get configuration
    host = entry.data[CONF_HOST]
    api_key = entry.data[CONF_API_KEY]
    port = entry.data.get(CONF_PORT, DEFAULT_PORT)
    verify_ssl = entry.data.get(CONF_VERIFY_SSL, DEFAULT_VERIFY_SSL)
    scan_interval = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)

    # Create API client
    session = async_get_clientsession(hass, verify_ssl=verify_ssl)
    api = TrueNASAPI(
        host=host,
        api_key=api_key,
        port=port,
        verify_ssl=verify_ssl,
        session=session,
    )

    # Test connection
    try:
        await api.get_system_info()
    except TrueNASAPIError as err:
        _LOGGER.error("Failed to connect to TrueNAS: %s", err)
        return False

    # Create coordinator
    coordinator = TrueNASDataUpdateCoordinator(
        hass,
        api=api,
        scan_interval=scan_interval,
    )

    # Fetch initial data
    await coordinator.async_config_entry_first_refresh()

    # Store coordinator
    hass.data[DOMAIN][entry.entry_id] = coordinator

    # Forward entry setup to platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register update listener
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        coordinator: TrueNASDataUpdateCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
        await coordinator.api.close()

    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    await async_unload_entry(hass, entry)
    await async_setup_entry(hass, entry)


class TrueNASDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching TrueNAS data."""

    def __init__(
        self,
        hass: HomeAssistant,
        api: TrueNASAPI,
        scan_interval: int,
    ) -> None:
        """Initialize."""
        self.api = api
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from TrueNAS."""
        try:
            data = {}

            # Get system info
            data["system_info"] = await self.api.get_system_info()

            # Get system stats (CPU, memory, load)
            data["system_stats"] = await self.api.get_system_stats()

            # Get storage pools
            data["pools"] = await self.api.get_pools()

            # Get available updates
            data["updates"] = await self.api.get_available_updates()

            # Get installed apps
            data["apps"] = await self.api.get_apps()

            # Get disks
            data["disks"] = await self.api.get_disks()

            # Get services
            data["services"] = await self.api.get_services()

            return data

        except TrueNASAPIError as err:
            raise UpdateFailed(f"Error communicating with TrueNAS: {err}") from err
