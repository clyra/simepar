"""Config flow da integração Simepar."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_NAME

from .const import CONF_CITYCODE, DEFAULT_NAME, DOMAIN
from .pysimepar import PySimepar, SimeparError

_LOGGER = logging.getLogger(__name__)

DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_CITYCODE): str,
        vol.Optional(CONF_NAME, default=DEFAULT_NAME): str,
    }
)


class SimeparConfigFlow(ConfigFlow, domain=DOMAIN):
    """Pede o código IBGE do município e valida no SIMEPAR."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            citycode = user_input[CONF_CITYCODE].strip()
            if not citycode.isdigit():
                errors[CONF_CITYCODE] = "invalid_citycode"
            else:
                await self.async_set_unique_id(citycode)
                self._abort_if_unique_id_configured()
                try:
                    await self.hass.async_add_executor_job(PySimepar(citycode).update)
                except SimeparError:
                    _LOGGER.debug("Falha ao validar o município %s", citycode, exc_info=True)
                    errors["base"] = "cannot_connect"
                else:
                    return self.async_create_entry(
                        title=user_input[CONF_NAME],
                        data={CONF_CITYCODE: citycode, CONF_NAME: user_input[CONF_NAME]},
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(DATA_SCHEMA, user_input),
            errors=errors,
        )
