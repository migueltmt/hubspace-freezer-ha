"""Freeze / Cool mode."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import FreezerConfigEntry, freezer
from .entity import FreezerEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FreezerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the mode."""
    coordinator = entry.runtime_data
    async_add_entities(
        ModeSelect(coordinator, device_id, freezer.MODE, "mode")
        for device_id, device in coordinator.data.items()
        if freezer.supports(device, freezer.MODE)
    )


class ModeSelect(FreezerEntity, SelectEntity):
    """Work as a freezer or as a refrigerator."""

    @property
    def options(self) -> list[str]:
        """Return the modes of this model."""
        return freezer.get_options(self._device, freezer.MODE) if self._device else []

    @property
    def current_option(self) -> str | None:
        """Return the current mode."""
        return self._value

    async def async_select_option(self, option: str) -> None:
        """Change the mode."""
        await self._send(option)
