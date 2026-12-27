"""Base entity."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import freezer
from .const import DOMAIN
from .coordinator import FreezerCoordinator


class FreezerEntity(CoordinatorEntity[FreezerCoordinator]):
    """A control of one freezer."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: FreezerCoordinator,
        device_id: str,
        key: tuple[str, str | None],
        translation_key: str,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self._device_id = device_id
        self._key = key
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{device_id}_{translation_key}"
        device = coordinator.data[device_id]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device.friendly_name,
            manufacturer=device.manufacturerName,
            model=device.model or device.default_name,
        )

    @property
    def _device(self) -> Any | None:
        return (self.coordinator.data or {}).get(self._device_id)

    @property
    def _value(self) -> Any:
        return freezer.get_state(self._device, self._key) if self._device else None

    @property
    def available(self) -> bool:
        """Follow the freezer's own connection."""
        return (
            super().available
            and self._device is not None
            and freezer.get_state(self._device, ("available", None)) is not False
        )

    async def _send(self, value: Any) -> None:
        await self.coordinator.async_send(self._device_id, self._key, value)
