"""Super freeze / super cool."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import FreezerConfigEntry, freezer
from .entity import FreezerEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FreezerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Super."""
    coordinator = entry.runtime_data
    async_add_entities(
        SuperSwitch(coordinator, device_id, freezer.SUPER, "super")
        for device_id, device in coordinator.data.items()
        if freezer.supports(device, freezer.SUPER)
    )


class SuperSwitch(FreezerEntity, SwitchEntity):
    """Cool down as fast as possible."""

    @property
    def is_on(self) -> bool | None:
        """Tell whether Super is running."""
        return None if self._value is None else self._value == "on"

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Start Super."""
        await self._send("on")

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stop Super."""
        await self._send("off")
