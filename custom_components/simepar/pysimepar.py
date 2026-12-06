"""Cliente do SIMEPAR, embutido a partir da biblioteca pysimepar.

Faz o scraping da página de previsão por município do SIMEPAR. O código é
síncrono (requests): no Home Assistant ele deve rodar num executor.
"""
from __future__ import annotations

import json
import logging
import re

import requests
from bs4 import BeautifulSoup

_LOGGER = logging.getLogger(__name__)

BASE_URL = "https://www.simepar.br/simepar/forecast_by_counties/"


class SimeparError(Exception):
    """Falha ao buscar ou interpretar a previsão do SIMEPAR."""


class PySimepar:
    """Busca as condições atuais e a previsão de um município."""

    def __init__(self, city_code, timeout: int = 30):

        self.city_code = city_code
        self.forecast_url = BASE_URL + str(self.city_code)
        self.json_re = re.compile(r'.*json.*(\{.*a\>\"\}).*')
        self.forecast_icon_re = re.compile(r'.*wi\s(wi[\w|-]*)\s.*')
        self.forecast_cond_re = re.compile(r'.*title="([\w|\s]*)".*')
        self.forecast_temp_re = re.compile(r'.*data:\s\[([\d,-]*)\].*')
        self.digit_re = re.compile(r'[\d|.]+')
        self.direction_re = re.compile(r'[N|S|L|O|E]+')
        self.tz_fix = 10800
        self.timeout = timeout

        self.forecast_headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Referer": "https://www.simepar.br",
            "X-Requested-With": "XMLHttpRequest",
        }

        self.data = {'current': None, 'hourly': None, 'daily': None}

    def update(self):
        """Busca a página e preenche self.data. Lança SimeparError em caso de falha."""

        try:
            r = requests.get(self.forecast_url, headers=self.forecast_headers, timeout=self.timeout)
            r.raise_for_status()
        except requests.RequestException as err:
            raise SimeparError(f"Erro ao acessar o SIMEPAR: {err}") from err

        r.encoding = "utf-8"
        self.data = self.parse(r.text)
        return self.data

    def parse(self, html: str) -> dict:
        """Interpreta o HTML da página de previsão."""

        try:
            s = BeautifulSoup(html, 'html.parser')
            ji = self.json_re.search(html)
            j = json.loads(ji.groups()[0])
            forecast_list = [j[i] for i in j.keys()]
            forecast_temp_list = self.forecast_temp_re.findall(html)

            return {
                'current': self.get_current_conditions(s),
                'hourly': self.get_hourly_forecast(s),
                'daily': self.get_daily_forecast(s, forecast_list, forecast_temp_list),
            }
        except Exception as err:  # o layout da página mudou ou veio incompleto
            _LOGGER.debug("Falha ao interpretar a página do SIMEPAR", exc_info=True)
            raise SimeparError(f"Não foi possível interpretar a previsão: {err!r}") from err

    def get_current_conditions(self, s):

        # dia, temperatura
        current_conditions = s.find(class_='container cc')
        current_temp = self.digit_re.findall(current_conditions.find(class_='currentTemp').text)[0]

        # sensacao termica, vento, rajada, precipitacao
        other_current_conditions = s.find(class_='info-gradient collapse in acci').find_all('span')
        current_feels_like = self.digit_re.findall(other_current_conditions[1].text.strip())[0]
        current_precipitation = self.digit_re.findall(other_current_conditions[3].text.strip())[0]
        wind = other_current_conditions[5].text.strip()
        current_wind_bearing = self.direction_re.findall(wind)[0]
        current_wind_speed = self.digit_re.findall(wind)[0]
        current_wind_gust = self.digit_re.findall(other_current_conditions[7].text.strip())[0]

        return {'temperature': current_temp,
                'feels_like': current_feels_like,
                'precipitation': current_precipitation,
                'wind_bearing': current_wind_bearing,
                'wind_speed': current_wind_speed,
                'wind_gust': current_wind_gust}

    def get_hourly_forecast(self, s):

        hourly_forecast = []
        hourly_info = []

        today = s.find(class_='table-hourly tab-pane active')
        today_timestamp = int(self.digit_re.findall(today.attrs['id'])[0]) + self.tz_fix

        hourly_extra = today.find_all(class_='collapse ah-body')
        for index, hour in enumerate(today.find_all(class_='ah-header')):
            hourly_info.append([hour, hourly_extra[index]])

        tomorrow = s.find(class_='table-hourly tab-pane')
        hourly_extra = tomorrow.find_all(class_='collapse ah-body')
        for index, hour in enumerate(tomorrow.find_all(class_='ah-header')):
            hourly_info.append([hour, hourly_extra[index]])

        timestamp = today_timestamp + int(
            self.digit_re.findall(hourly_info[0][0].find(class_='ah-time').text)[0]) * 3600

        for i in hourly_info:
            tmp = i[0].find(class_='ah-temp')
            temperature = self.digit_re.findall(tmp.text.strip())[0]
            icon = i[0].find('i').attrs['class'][1]
            condition = i[0].find('i').attrs['title'].strip()
            precipitation = self.digit_re.findall(i[0].find(class_='ah-prec').text)[0]
            wind = i[0].find(class_='ah-wind').text
            wind_bearing = self.direction_re.findall(wind)[0]
            wind_speed = self.digit_re.findall(wind)[0]
            extra_val = i[1].find_all(class_="val")
            feels_like = self.digit_re.findall(extra_val[0].text.strip())[0]
            humidity = self.digit_re.findall(extra_val[1].text.strip())[0]
            chance_rain = self.digit_re.findall(extra_val[2].text.strip())[0]
            wind_gust = self.digit_re.findall(extra_val[3].text.strip())[0]
            pressure = self.digit_re.findall(extra_val[4].text.strip())[0]
            uv_index = (self.digit_re.findall(extra_val[5].text.strip()) or [None])[0]
            visibility = (self.digit_re.findall(extra_val[6].text.strip()) or [None])[0]

            hourly_forecast.append({'timestamp': timestamp, 'temperature': temperature, 'icon': icon,
                                    'condition': condition, 'precipitation': precipitation,
                                    'wind_bearing': wind_bearing, 'wind_speed': wind_speed,
                                    'feels_like': feels_like, 'humidity': humidity,
                                    'chance_of_rain': chance_rain, 'wind_gust': wind_gust,
                                    'pressure': pressure, 'uv_index': uv_index,
                                    'visibility': visibility})

            timestamp += 3600

        return hourly_forecast

    def get_daily_forecast(self, s, forecast_list, forecast_temp_list):

        daily_info = []
        daily_forecast = []
        # hoje
        daily_info.append(s.find(class_='tab-pane active daily_infos-wrapper'))

        # próximos 14 dias
        for nextday in s.find_all(class_='tab-pane daily_infos-wrapper'):
            daily_info.append(nextday)

        for x, day in enumerate(daily_info):
            timestamp = int(day.attrs['id']) + self.tz_fix
            vals = day.find_all(class_='val')
            precipitation = self.digit_re.findall(vals[1].text.strip())[0]
            chance_rain = self.digit_re.findall(vals[2].text.strip())[0]
            wind = vals[3].text.strip()
            wind_bearing = self.direction_re.findall(wind)[0]
            wind_speed = self.digit_re.findall(wind)[0]
            condition = self.forecast_cond_re.search(forecast_list[x]).groups()[0]
            icon = self.forecast_icon_re.search(forecast_list[x]).groups()[0]
            max_temp = forecast_temp_list[0].split(",")[x]
            min_temp = forecast_temp_list[1].split(",")[x]

            daily_forecast.append({'timestamp': timestamp, 'condition': condition, 'icon': icon,
                                   'max_temp': max_temp, 'min_temp': min_temp,
                                   'precipitation': precipitation, 'chance_of_rain': chance_rain,
                                   'wind_bearing': wind_bearing, 'wind_speed': wind_speed})

        return daily_forecast
