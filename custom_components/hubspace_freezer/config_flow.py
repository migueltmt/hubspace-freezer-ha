"""Config flow. It asks for no password: the Hubspace integration has the session."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import DOMAIN, HUBSPACE_DOMAIN


class FreezerConfigFlow(ConfigFlow, domain=DOMAIN):
    """Confirm the setup."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the only step."""
        if not self.hass.config_entries.async_entries(HUBSPACE_DOMAIN):
            return self.async_abort(reason="hubspace_missing")
        if user_input is None:
            return self.async_show_form(step_id="user")
        return self.async_create_entry(title="Hubspace Freezer", data={})
