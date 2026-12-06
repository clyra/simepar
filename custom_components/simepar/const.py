"""Constantes da integração Simepar."""
from datetime import timedelta

DOMAIN = "simepar"

CONF_CITYCODE = "citycode"

ATTRIBUTION = "Dados fornecidos pelo SIMEPAR"
DEFAULT_NAME = "Simepar"

UPDATE_INTERVAL = timedelta(minutes=15)

# Ícones (weather-icons) usados pelo SIMEPAR -> condições do Home Assistant.
ICON_TO_CONDITION = {
    "wi-day-sunny": "sunny",
    "wi-night-clear": "clear-night",
    "wi-day-sunny-overcast": "partlycloudy",
    "wi-day-cloudy": "partlycloudy",
    "wi-day-cloudy-high": "partlycloudy",
    "wi-night-alt-partly-cloudy": "partlycloudy",
    "wi-night-partly-cloudy": "partlycloudy",
    "wi-night-alt-cloudy": "cloudy",
    "wi-night-cloudy": "cloudy",
    "wi-cloudy": "cloudy",
    "wi-cloud": "cloudy",
    "wi-sprinkle": "rainy",
    "wi-showers": "rainy",
    "wi-day-rain": "rainy",
    "wi-day-showers": "rainy",
    "wi-day-sprinkle": "rainy",
    "wi-night-alt-rain": "rainy",
    "wi-night-alt-showers": "rainy",
    "wi-night-alt-sprinkle": "rainy",
    "wi-night-rain": "rainy",
    "wi-rain": "pouring",
    "wi-thunderstorm": "lightning-rainy",
    "wi-storm-showers": "lightning-rainy",
    "wi-day-thunderstorm": "lightning-rainy",
    "wi-day-storm-showers": "lightning-rainy",
    "wi-night-alt-thunderstorm": "lightning-rainy",
    "wi-night-alt-storm-showers": "lightning-rainy",
    "wi-lightning": "lightning",
    "wi-day-lightning": "lightning",
    "wi-night-alt-lightning": "lightning",
    "wi-fog": "fog",
    "wi-day-fog": "fog",
    "wi-night-fog": "fog",
    "wi-windy": "windy",
    "wi-strong-wind": "windy",
    "wi-hail": "hail",
    "wi-day-hail": "hail",
    "wi-night-alt-hail": "hail",
    "wi-snow": "snowy",
    "wi-tornado": "exceptional",
}

# Se o ícone for desconhecido, tenta pela descrição em português.
# A ordem importa: o primeiro termo encontrado vence.
TEXT_TO_CONDITION = (
    ("granizo", "hail"),
    ("trovoada", "lightning-rainy"),
    ("tempestade", "lightning-rainy"),
    ("temporal", "lightning-rainy"),
    ("forte", "pouring"),
    ("chuva", "rainy"),
    ("garoa", "rainy"),
    ("chuvisco", "rainy"),
    ("nevoeiro", "fog"),
    ("neblina", "fog"),
    ("parcialmente", "partlycloudy"),
    ("poucas nuvens", "partlycloudy"),
    ("algumas nuvens", "partlycloudy"),
    ("nublado", "cloudy"),
    ("encoberto", "cloudy"),
    ("vento", "windy"),
    ("claro", "sunny"),
    ("sol", "sunny"),
)

# Direção do vento em português (L = leste, O = oeste) -> graus.
WIND_BEARING = {
    "N": 0.0, "NNE": 22.5, "NE": 45.0, "ENE": 67.5, "LNE": 67.5,
    "E": 90.0, "L": 90.0, "ESE": 112.5, "LSE": 112.5, "SE": 135.0,
    "SSE": 157.5, "S": 180.0, "SSO": 202.5, "SO": 225.0, "OSO": 247.5,
    "O": 270.0, "ONO": 292.5, "NO": 315.0, "NNO": 337.5,
}
