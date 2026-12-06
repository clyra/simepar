"""Entidade weather do SIMEPAR."""
from __future__ import annotations

import logging
import time
from typing import Any

from homeassistant.components.weather import (
    Forecast,
    SingleCoordinatorWeatherEntity,
    WeatherEntityFeature,
)
from homeassistant.const import (
    CONF_NAME,
    UnitOfLength,
    UnitOfPrecipitationDepth,
    UnitOfPressure,
    UnitOfSpeed,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import (
    ATTRIBUTION,
    CONF_CITYCODE,
    DOMAIN,
    ICON_TO_CONDITION,
    TEXT_TO_CONDITION,
    WIND_BEARING,
)
from .coordinator import SimeparConfigEntry, SimeparCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SimeparConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Cria a entidade weather de um município."""
    async_add_entities([SimeparWeather(entry.runtime_data, entry)])


def _float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _bearing(value: Any) -> float | str | None:
    if value is None:
        return None
    return WIND_BEARING.get(str(value).upper(), value)


def _condition(icon: str | None, text: str | None) -> str | None:
    if icon and icon in ICON_TO_CONDITION:
        return ICON_TO_CONDITION[icon]
    if text:
        lowered = text.lower()
        for term, condition in TEXT_TO_CONDITION:
            if term in lowered:
                return condition
    _LOGGER.debug("Condição desconhecida do SIMEPAR: ícone=%s texto=%s", icon, text)
    return None


def device_info(entry: SimeparConfigEntry) -> DeviceInfo:
    """Dispositivo (serviço) que agrupa as entidades de um município."""
    citycode = entry.data[CONF_CITYCODE]
    return DeviceInfo(
        identifiers={(DOMAIN, citycode)},
        name=entry.data.get(CONF_NAME, entry.title),
        manufacturer="SIMEPAR",
        entry_type=DeviceEntryType.SERVICE,
        configuration_url=f"https://www.simepar.br/simepar/forecast_by_counties/{citycode}",
    )


def _iso(timestamp: int) -> str:
    return dt_util.utc_from_timestamp(timestamp).isoformat()


class SimeparWeather(SingleCoordinatorWeatherEntity[SimeparCoordinator]):
    """Condições atuais e previsão diária e horária do SIMEPAR."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True
    _attr_name = None
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_native_precipitation_unit = UnitOfPrecipitationDepth.MILLIMETERS
    _attr_native_pressure_unit = UnitOfPressure.HPA
    _attr_native_wind_speed_unit = UnitOfSpeed.KILOMETERS_PER_HOUR
    _attr_native_visibility_unit = UnitOfLength.KILOMETERS
    _attr_supported_features = (
        WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY
    )

    def __init__(self, coordinator: SimeparCoordinator, entry: SimeparConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = entry.data[CONF_CITYCODE]
        self._attr_device_info = device_info(entry)

    # ---- dados de apoio -------------------------------------------------

    @property
    def _current(self) -> dict:
        return (self.coordinator.data or {}).get("current") or {}

    @property
    def _hour(self) -> dict:
        """Entrada da previsão horária correspondente à hora atual."""
        hourly = (self.coordinator.data or {}).get("hourly") or []
        if not hourly:
            return {}
        now = time.time()
        current = hourly[0]
        for entry in hourly:
            if entry["timestamp"] <= now:
                current = entry
            else:
                break
        return current

    # ---- condições atuais -----------------------------------------------

    @property
    def condition(self) -> str | None:
        hour = self._hour
        return _condition(hour.get("icon"), hour.get("condition"))

    @property
    def native_temperature(self) -> float | None:
        return _float(self._current.get("temperature"))

    @property
    def native_apparent_temperature(self) -> float | None:
        return _float(self._current.get("feels_like"))

    @property
    def humidity(self) -> float | None:
        return _float(self._hour.get("humidity"))

    @property
    def native_pressure(self) -> float | None:
        return _float(self._hour.get("pressure"))

    @property
    def native_wind_speed(self) -> float | None:
        return _float(self._current.get("wind_speed"))

    @property
    def native_wind_gust_speed(self) -> float | None:
        return _float(self._current.get("wind_gust"))

    @property
    def wind_bearing(self) -> float | str | None:
        return _bearing(self._current.get("wind_bearing"))

    @property
    def uv_index(self) -> float | None:
        return _float(self._hour.get("uv_index"))

    @property
    def native_visibility(self) -> float | None:
        return _float(self._hour.get("visibility"))

    # ---- previsões ------------------------------------------------------

    @callback
    def _async_forecast_daily(self) -> list[Forecast] | None:
        daily = (self.coordinator.data or {}).get("daily") or []
        start_of_today = dt_util.start_of_local_day().timestamp()
        return [
            Forecast(
                datetime=_iso(day["timestamp"]),
                condition=_condition(day.get("icon"), day.get("condition")),
                native_temperature=_float(day.get("max_temp")),
                native_templow=_float(day.get("min_temp")),
                native_precipitation=_float(day.get("precipitation")),
                precipitation_probability=_float(day.get("chance_of_rain")),
                native_wind_speed=_float(day.get("wind_speed")),
                wind_bearing=_bearing(day.get("wind_bearing")),
            )
            for day in daily
            if day["timestamp"] >= start_of_today - 43200
        ] or None

    @callback
    def _async_forecast_hourly(self) -> list[Forecast] | None:
        hourly = (self.coordinator.data or {}).get("hourly") or []
        since = time.time() - 3600
        return [
            Forecast(
                datetime=_iso(hour["timestamp"]),
                condition=_condition(hour.get("icon"), hour.get("condition")),
                native_temperature=_float(hour.get("temperature")),
                native_apparent_temperature=_float(hour.get("feels_like")),
                native_precipitation=_float(hour.get("precipitation")),
                precipitation_probability=_float(hour.get("chance_of_rain")),
                humidity=_float(hour.get("humidity")),
                native_pressure=_float(hour.get("pressure")),
                native_wind_speed=_float(hour.get("wind_speed")),
                native_wind_gust_speed=_float(hour.get("wind_gust")),
                wind_bearing=_bearing(hour.get("wind_bearing")),
                uv_index=_float(hour.get("uv_index")),
            )
            for hour in hourly
            if hour["timestamp"] >= since
        ] or None
