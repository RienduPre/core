"""Constants for the HA HEMS integration."""

from __future__ import annotations

from homeassistant.const import CONF_NAME

DOMAIN = "ha_hems"
DEFAULT_NAME = "HA HEMS"

CONF_HOME_CONSUMPTION_POWER_ENTITY = "home_consumption_power_entity"
CONF_GRID_POWER_ENTITY = "grid_power_entity"
CONF_SOLAR_PRODUCTION_POWER_ENTITY = "solar_production_power_entity"
CONF_BATTERY_POWER_ENTITY = "battery_power_entity"
CONF_BATTERY_SOC_ENTITY = "battery_soc_entity"
CONF_EV_CHARGER_POWER_ENTITY = "ev_charger_power_entity"
CONF_ELECTRICITY_PRICE_ENTITY = "electricity_price_entity"

HEMS_ENTITY_FIELDS: tuple[str, ...] = (
    CONF_HOME_CONSUMPTION_POWER_ENTITY,
    CONF_GRID_POWER_ENTITY,
    CONF_SOLAR_PRODUCTION_POWER_ENTITY,
    CONF_BATTERY_POWER_ENTITY,
    CONF_BATTERY_SOC_ENTITY,
    CONF_EV_CHARGER_POWER_ENTITY,
    CONF_ELECTRICITY_PRICE_ENTITY,
)

TITLE_FIELD = CONF_NAME
