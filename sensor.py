"""
Support for the Simepar service.

"""
from datetime import timedelta
import logging
import json
import pysimepar

import voluptuous as vol

from homeassistant.components.sensor import PLATFORM_SCHEMA
from homeassistant.const import (
    ATTR_ATTRIBUTION, CONF_NAME, UnitOfTemperature )
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.entity import Entity
from homeassistant.util import Throttle

REQUIREMENTS = ['pysimepar']

_LOGGER = logging.getLogger(__name__)

CONF_ATTRIBUTION = "Data provided by Simepar"
CONF_CITYCODE = "citycode"

DEFAULT_NAME = 'simepar'

MIN_TIME_BETWEEN_UPDATES = timedelta(seconds=120)

MAP_CONDITION = {
    'wi wi-day-sunny': 'sunny',
    'wi wi-night-clear': 'clear-night',
    'wi wi-day-sunny-overcast': 'sunny',
    'wi wi-night-alt-partly-cloudy': 'partlycloudy',
    'wi wi-night-alt-cloudy': 'cloudy',
    'wi wi-rain': 'pouring',
    'wi wi-night-alt-rain': 'rainy',
    'wi wi-day-rain': 'rainy',
    'wind': 'windy',
    'wi wi-cloudy': 'cloudy',
    'wi wi-day-cloudy': 'partlycloudy',
    'wi wi-cloudy': 'cloudy',
    'wi wi-thunderstorm': 'lightning',
    'tornado': None
}

SENSOR_TYPES = {
    'weather_now': ['Condition Now', None],
    'weather_today': ['Condition Today', None],
    'weather_tomorrow': ['Condition Tomorrow', None],
    'temp_now': ['Temperature Now', UnitOfTemperature.CELSIUS],
    'temp_max_today': ['Temperature Max Today', UnitOfTemperature.CELSIUS],
    'temp_min_today': ['Temperature Min Today', UnitOfTemperature.CELSIUS],
    'temp_max_tomorrow': ['Temperature Max Tomorrow', UnitOfTemperature.CELSIUS],
    'temp_min_tomorrow': ['Temperature Min Tomorrow', UnitOfTemperature.CELSIUS],
    'wind_speed_now': ['Wind speed', 'm/s'],
    'wind_bearing_now': ['Wind bearing', '°'],
    'humidity_now': ['Humidity', '%'],
    'pressure_now': ['Pressure', 'mbar'],
    'rain_now': ['Rain Now', 'mm'],
    'rain_today': ['Rain Today', 'mm'],
    'rain_chance_today': ['Chance of Rain Today', '%'],
    'rain_tomorrow': ['Rain Tomorrow', 'mm'],
    'rain_chance_tomorrow': ['Chance of Rain Tomorrow', '%'],
    'uv_index_now': ['UV index now', None],
    'uv_index_today': ['UV index today', None],
    'uv_index_tomorrow': ['UV index tomorrow', None]
}

PLATFORM_SCHEMA = PLATFORM_SCHEMA.extend({
    vol.Required(CONF_CITYCODE): cv.string,
    vol.Optional(CONF_NAME, default=DEFAULT_NAME): cv.string,
})


def setup_platform(hass, config, add_entities, discovery_info=None):
    """Set up the Simepar sensor."""
    
    name = config.get(CONF_NAME)
    
    sm = SimeparData(config.get(CONF_CITYCODE))

    if not sm:
        _LOGGER.error("Unable to connect to Simepar")
        return

    dev = []
    for key in SENSOR_TYPES.keys():
        dev.append(SimeparSensor(name, sm, key))

    add_entities(dev, True)

class SimeparSensor(Entity):
    """Implementation of an Simepar sensor."""

    def __init__(self, name, weather_data, sensor_type):
        """Initialize the sensor."""
        self.client_name = name
        self._name = SENSOR_TYPES[sensor_type][0]
        self.sm_client = weather_data
        self.type = sensor_type
        self._state = None
        self._unit_of_measurement = SENSOR_TYPES[sensor_type][1]
        #_LOGGER.error("Simepar iniciado")

    @property
    def name(self):
        """Return the name of the sensor."""
        return '{} {}'.format(self.client_name, self._name)
        #return '{}'.format(self._name)

    @property
    def state(self):
        """Return the state of the device."""
        return self._state

    @property
    def unit_of_measurement(self):
        """Return the unit of measurement of this entity, if any."""
        return self._unit_of_measurement

    @property
    def device_state_attributes(self):
        """Return the state attributes."""
        return {
            ATTR_ATTRIBUTION: CONF_ATTRIBUTION,
        }

    def update(self):
        """Get the latest data from Simepar and updates the states."""

        try:
            #_LOGGER.error("Simepar update iniciado")
            self.sm_client.update()
        except:
            _LOGGER.error("Error when calling Simepar to update data")
            return

        d = self.sm_client.data

        try:
            if self.type == 'weather_now':
                self._state = d['hourly'][0]['condition']
            elif self.type == 'weather_today':
                self._state = d['daily'][0]['condition']
            elif self.type == 'weather_tomorrow':
                self._state = d['daily'][1]['condition']
            elif self.type == 'temp_now':
                self._state = d['current']['temperature']
            elif self.type == 'temp_max_today':
                self._state = d['daily'][0]['max_temp'] 
            elif self.type == 'temp_min_today':
                self._state = d['daily'][0]['min_temp']
            elif self.type == 'temp_max_tomorrow':
                self._state = d['daily'][1]['max_temp']
            elif self.type == 'temp_min_tomorrow':
                self._state = d['daily'][1]['min_temp']
            elif self.type == 'pressure_now':
                self._state = d['hourly'][0]['pressure']
            elif self.type == 'humidity_now':
                self._state = d['hourly'][0]['humidity']
            elif self.type == 'wind_speed_now':
                self._state = d['hourly'][0]['wind_speed']
            elif self.type == 'wind_bearing_now':
                self._state = d['hourly'][0]['wind_bearing']
            elif self.type == 'rain_now':
                self._state = d['current']['precipitation']
            elif self.type == 'rain_today':
                self._state = d['daily'][0]['precipitation']
            elif self.type == 'rain_tomorrow':
                self._state = d['daily'][1]['precipitation']
            elif self.type == 'rain_chance_today':
               self._state = d['daily'][0]['chance_of_rain']
            elif self.type == 'rain_chance_tomorrow':
               self._state = d['daily'][1]['chance_of_rain']
#            elif self.type == 'uv_index_now':
#                self._state = 0
#            elif self.type == 'uv_index_today':
#                self._state = 0
#            elif self.type == 'uv_index_tomorrow':
#                self._state = 0


        except KeyError:
            self._state = None
            _LOGGER.warning(
                "Condition is currently not available: %s", self.type)


class SimeparData:
    """Get the latest data from Simepar."""

    def __init__(self, citycode):
        """Initialize the data object."""

        self.data = {}
        self.simepar = pysimepar.PySimepar(citycode)

    @Throttle(MIN_TIME_BETWEEN_UPDATES)
    def update(self):
        """Get the latest data from Simepar."""
        try:
            #_LOGGER.error("Simepar hora de fazer o update")
            self.simepar.update()
            self.data = self.simepar.data
            #_LOGGER.error("Simepar update finalizado")

        except:
            _LOGGER.error("Unable to connect to Simepar.")
            self.data  = { 'temperature_now': '1000', 'rain_now': '1000', 'rain_today': '1000' }

    #@property
    #def units(self):
        #"""Get the unit system of returned data."""
        #return self.data.json.get('flags').get('units')
