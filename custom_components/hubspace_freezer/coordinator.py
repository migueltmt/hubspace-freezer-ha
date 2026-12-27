"""Reads freezers from the running Hubspace integration."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from . import freezer
from .const import DOMAIN, HUBSPACE_DOMAIN

_LOGGER = logging.getLogger(__name__)


class FreezerCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Serve the freezers that the Hubspace integration keeps up to date.

    It only reads that integration's memory, so it adds no cloud traffic, and it
    looks the connection up each time, so it survives a reload of Hubspace.
    """

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=10),
        )

    def _apis(self) -> list[Any]:
        bridges = self.hass.data.get(HUBSPACE_DOMAIN) or {}
        return [
            bridge.api for bridge in bridges.values() if getattr(bridge, "authorized", 0)
        ]

    async def _async_update_data(self) -> dict[str, Any]:
        """Collect the freezers."""
        apis = self._apis()
        if not apis:
            raise UpdateFailed("The Hubspace integration is not connected")
        found: dict[str, Any] = {}
        for api in apis:
            for device_id in api.known_afero_device_ids:
                device = api.get_afero_device(device_id)
                if freezer.is_freezer(device):
                    found[device_id] = device
        return found

    def uses_fahrenheit(self, device_id: str) -> bool:
        """Tell the unit in which Hubspace reports this freezer."""
        return self._api_for(device_id).temperature_unit.value == "fahrenheit"

    def _api_for(self, device_id: str) -> Any:
        for api in self._apis():
            if device_id in api.known_afero_device_ids:
                return api
        raise HomeAssistantError("The freezer is not connected to Hubspace")

    async def async_send(
        self, device_id: str, key: tuple[str, str | None], value: Any
    ) -> None:
        """Send one change to the freezer."""
        api = self._api_for(device_id)
        try:
            response = await api.devices.update_afero_api(
                device_id, [freezer.build_state(key, value)]
            )
        except Exception as err:
            raise HomeAssistantError(f"Hubspace did not answer: {err}") from err
        if not response or response.status >= 400:
            raise HomeAssistantError("Hubspace rejected the change")
        freezer.apply_state(api.get_afero_device(device_id), key, value)
        self.async_update_listeners()
