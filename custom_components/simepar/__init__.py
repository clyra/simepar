"""Integração da previsão do tempo do SIMEPAR."""
from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import SimeparConfigEntry, SimeparCoordinator

PLATFORMS = [Platform.SENSOR, Platform.WEATHER]


async def async_setup_entry(hass: HomeAssistant, entry: SimeparConfigEntry) -> bool:
    """Configura uma entrada (um município)."""
    coordinator = SimeparCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SimeparConfigEntry) -> bool:
    """Remove uma entrada."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
