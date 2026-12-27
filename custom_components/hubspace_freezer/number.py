"""Target temperatures."""

from __future__ import annotations

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberMode,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import FreezerConfigEntry, freezer
from .entity import FreezerEntity

# Each target only applies in its own mode, as in the app.
TARGETS = {
    "freezer_target": (freezer.FREEZER_TARGET, "freezer"),
    "fridge_target": (freezer.FRIDGE_TARGET, "refrigerator"),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FreezerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the target temperatures."""
    coordinator = entry.runtime_data
    async_add_entities(
        TargetTemperature(coordinator, device_id, key, name, mode)
        for device_id, device in coordinator.data.items()
        for name, (key, mode) in TARGETS.items()
        if freezer.get_range(device, key, coordinator.uses_fahrenheit(device_id))
    )


class TargetTemperature(FreezerEntity, NumberEntity):
    """The temperature set for one mode. It is not a measured temperature."""

    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator, device_id, key, name, mode) -> None:
        """Initialize the target temperature."""
        super().__init__(coordinator, device_id, key, name)
        self._mode_needed = mode
        fahrenheit = coordinator.uses_fahrenheit(device_id)
        limits = freezer.get_range(coordinator.data[device_id], key, fahrenheit)
        self._attr_native_unit_of_measurement = (
            UnitOfTemperature.FAHRENHEIT if fahrenheit else UnitOfTemperature.CELSIUS
        )
        self._attr_native_min_value = limits.minimum
        self._attr_native_max_value = limits.maximum
        self._attr_native_step = limits.step

    @property
    def native_value(self) -> float | None:
        """Return the temperature that is set."""
        return self._value

    async def async_set_native_value(self, value: float) -> None:
        """Set the temperature."""
        if freezer.get_state(self._device, freezer.MODE) != self._mode_needed:
            raise ServiceValidationError(
                f"This temperature applies only in {self._mode_needed} mode"
            )
        await self._send(value)
