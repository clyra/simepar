"""Coordinator que busca os dados do SIMEPAR."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_CITYCODE, DOMAIN, UPDATE_INTERVAL
from .pysimepar import PySimepar, SimeparError

_LOGGER = logging.getLogger(__name__)

type SimeparConfigEntry = ConfigEntry[SimeparCoordinator]


class SimeparCoordinator(DataUpdateCoordinator[dict]):
    """Atualiza periodicamente a previsão de um município."""

    config_entry: SimeparConfigEntry

    def __init__(self, hass: HomeAssistant, entry: SimeparConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{entry.data[CONF_CITYCODE]}",
            update_interval=UPDATE_INTERVAL,
        )
        self.client = PySimepar(entry.data[CONF_CITYCODE])

    async def _async_update_data(self) -> dict:
        # requests é bloqueante: roda fora do event loop.
        try:
            return await self.hass.async_add_executor_job(self.client.update)
        except SimeparError as err:
            raise UpdateFailed(str(err)) from err
