"""Sensores de chuva do SIMEPAR."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfPrecipitationDepth
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, CONF_CITYCODE
from .coordinator import SimeparConfigEntry, SimeparCoordinator
from .weather import device_info


def _float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _day(data: dict, offset: int) -> dict:
    """Previsão diária: a página do SIMEPAR começa sempre pelo dia de hoje."""
    daily = data.get("daily") or []
    return daily[offset] if len(daily) > offset else {}


@dataclass(frozen=True, kw_only=True)
class SimeparSensorDescription(SensorEntityDescription):
    value_fn: Callable[[dict], float | None]


SENSORS: tuple[SimeparSensorDescription, ...] = (
    SimeparSensorDescription(
        key="rain_now",
        translation_key="rain_now",
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _float((d.get("current") or {}).get("precipitation")),
    ),
    SimeparSensorDescription(
        key="rain_today",
        translation_key="rain_today",
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        value_fn=lambda d: _float(_day(d, 0).get("precipitation")),
    ),
    SimeparSensorDescription(
        key="rain_tomorrow",
        translation_key="rain_tomorrow",
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        value_fn=lambda d: _float(_day(d, 1).get("precipitation")),
    ),
    SimeparSensorDescription(
        key="rain_chance_today",
        translation_key="rain_chance_today",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _float(_day(d, 0).get("chance_of_rain")),
    ),
    SimeparSensorDescription(
        key="rain_chance_tomorrow",
        translation_key="rain_chance_tomorrow",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _float(_day(d, 1).get("chance_of_rain")),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SimeparConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Cria os sensores de chuva de um município."""
    async_add_entities(
        SimeparSensor(entry.runtime_data, entry, description) for description in SENSORS
    )


class SimeparSensor(CoordinatorEntity[SimeparCoordinator], SensorEntity):
    """Um valor de chuva do SIMEPAR."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True
    entity_description: SimeparSensorDescription

    def __init__(
        self,
        coordinator: SimeparCoordinator,
        entry: SimeparConfigEntry,
        description: SimeparSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.data[CONF_CITYCODE]}_{description.key}"
        self._attr_device_info = device_info(entry)

    @property
    def native_value(self) -> float | None:
        return self.entity_description.value_fn(self.coordinator.data or {})
