"""The HA HEMS integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, HEMS_ENTITY_FIELDS, TITLE_FIELD

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


@dataclass(slots=True)
class HaHemsRuntimeData:
    """Runtime data for HA HEMS."""

    name: str
    entity_mappings: dict[str, str]


type HaHemsConfigEntry = ConfigEntry[HaHemsRuntimeData]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the HA HEMS component."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HaHemsConfigEntry) -> bool:
    """Set up HA HEMS from a config entry."""
    entry.runtime_data = HaHemsRuntimeData(
        name=entry.data[TITLE_FIELD],
        entity_mappings={
            field: entity_id
            for field in HEMS_ENTITY_FIELDS
            if (entity_id := entry.data.get(field)) is not None
        },
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HaHemsConfigEntry) -> bool:
    """Unload a config entry."""
    return True
