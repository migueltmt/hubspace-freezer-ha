"""Freezer logic on top of the raw Hubspace device. No Home Assistant imports."""

from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Any

DEVICE_CLASS = "freezer"

MODE = ("mode", None)
SUPER = ("super-cold", "super-cold")
FREEZER_TARGET = ("temperature", "freezer-target")
FRIDGE_TARGET = ("temperature", "fridge-target")

# Highest value each range can hold in Celsius. In Fahrenheit the maximum is
# always above it, which tells which unit the cloud used for the range.
_CELSIUS_MAX = {FREEZER_TARGET: -5.0, FRIDGE_TARGET: 20.0}


@dataclass(frozen=True)
class TargetRange:
    """Limits of a target temperature."""

    minimum: float
    maximum: float
    step: float


def is_freezer(device: Any) -> bool:
    """Tell whether a raw Hubspace device is a freezer."""
    return getattr(device, "device_class", None) == DEVICE_CLASS


def get_state(device: Any, key: tuple[str, str | None]) -> Any:
    """Return the value of a state, or None when it is not reported."""
    for state in device.states:
        if (state.functionClass, state.functionInstance) == key:
            return state.value
    return None


def _get_function(device: Any, key: tuple[str, str | None]) -> dict | None:
    for function in device.functions or []:
        if (function.get("functionClass"), function.get("functionInstance")) == key:
            return function
    return None


def supports(device: Any, key: tuple[str, str | None]) -> bool:
    """Tell whether the device offers a control."""
    return _get_function(device, key) is not None


def get_options(device: Any, key: tuple[str, str | None]) -> list[str]:
    """Return the values that a category control accepts."""
    function = _get_function(device, key)
    return [value["name"] for value in function["values"]] if function else []


def get_range(
    device: Any, key: tuple[str, str | None], fahrenheit: bool
) -> TargetRange | None:
    """Return the limits of a target temperature in the unit in use."""
    function = _get_function(device, key)
    if not function or not function.get("values"):
        return None
    raw = function["values"][0].get("range") or {}
    if "min" not in raw or "max" not in raw:
        return None
    low, high, step = float(raw["min"]), float(raw["max"]), float(raw.get("step") or 1)
    if fahrenheit and high <= _CELSIUS_MAX[key]:
        # The states come in Fahrenheit but the limits came in Celsius.
        low, high, step = round(low * 9 / 5 + 32), round(high * 9 / 5 + 32), 1.0
    return TargetRange(float(low), float(high), step)


def build_state(key: tuple[str, str | None], value: Any) -> dict[str, Any]:
    """Build the state that the Hubspace cloud expects."""
    return {
        "functionClass": key[0],
        "functionInstance": key[1],
        "lastUpdateTime": int(time.time() * 1000),
        "value": value,
    }


def apply_state(device: Any, key: tuple[str, str | None], value: Any) -> None:
    """Store an accepted value until the next poll confirms it."""
    for state in device.states:
        if (state.functionClass, state.functionInstance) == key:
            state.value = value
            return
