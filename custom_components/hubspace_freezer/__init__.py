"""Hubspace Freezer: full freezer controls on top of the Hubspace integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .coordinator import FreezerCoordinator

PLATFORMS = [Platform.NUMBER, Platform.SELECT, Platform.SWITCH]

type FreezerConfigEntry = ConfigEntry[FreezerCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: FreezerConfigEntry) -> bool:
    """Set up the freezers."""
    coordinator = FreezerCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    if not coordinator.data:
        raise ConfigEntryNotReady("Hubspace reports no freezer yet")
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FreezerConfigEntry) -> bool:
    """Unload the freezers."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
