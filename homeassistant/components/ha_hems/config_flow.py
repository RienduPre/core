"""Config flow for the HA HEMS integration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

import voluptuous as vol

from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_NAME
from homeassistant.helpers import selector

from .const import (
    CONF_BATTERY_POWER_ENTITY,
    CONF_BATTERY_SOC_ENTITY,
    CONF_ELECTRICITY_PRICE_ENTITY,
    CONF_EV_CHARGER_POWER_ENTITY,
    CONF_GRID_POWER_ENTITY,
    CONF_HOME_CONSUMPTION_POWER_ENTITY,
    CONF_SOLAR_PRODUCTION_POWER_ENTITY,
    DEFAULT_NAME,
    DOMAIN,
)

ENTITY_FIELDS: tuple[str, ...] = (
    CONF_HOME_CONSUMPTION_POWER_ENTITY,
    CONF_GRID_POWER_ENTITY,
    CONF_SOLAR_PRODUCTION_POWER_ENTITY,
    CONF_BATTERY_POWER_ENTITY,
    CONF_BATTERY_SOC_ENTITY,
    CONF_EV_CHARGER_POWER_ENTITY,
    CONF_ELECTRICITY_PRICE_ENTITY,
)


class DuplicateEntityMappingError(ValueError):
    """Raised when the same entity is selected for multiple HEMS roles."""


def _entity_selector() -> selector.EntitySelector:
    """Return the entity selector for energy-related sensors."""
    return selector.EntitySelector(selector.EntitySelectorConfig(domain=SENSOR_DOMAIN))


def _build_schema(user_input: Mapping[str, Any] | None = None) -> vol.Schema:
    """Build the config or options form schema."""
    current = dict(user_input or {})

    return vol.Schema(
        {
            vol.Required(CONF_NAME, default=current.get(CONF_NAME, DEFAULT_NAME)): (
                selector.TextSelector()
            ),
            vol.Required(
                CONF_HOME_CONSUMPTION_POWER_ENTITY,
                default=current.get(CONF_HOME_CONSUMPTION_POWER_ENTITY),
            ): _entity_selector(),
            vol.Optional(
                CONF_GRID_POWER_ENTITY,
                default=current.get(CONF_GRID_POWER_ENTITY),
            ): _entity_selector(),
            vol.Optional(
                CONF_SOLAR_PRODUCTION_POWER_ENTITY,
                default=current.get(CONF_SOLAR_PRODUCTION_POWER_ENTITY),
            ): _entity_selector(),
            vol.Optional(
                CONF_BATTERY_POWER_ENTITY,
                default=current.get(CONF_BATTERY_POWER_ENTITY),
            ): _entity_selector(),
            vol.Optional(
                CONF_BATTERY_SOC_ENTITY,
                default=current.get(CONF_BATTERY_SOC_ENTITY),
            ): _entity_selector(),
            vol.Optional(
                CONF_EV_CHARGER_POWER_ENTITY,
                default=current.get(CONF_EV_CHARGER_POWER_ENTITY),
            ): _entity_selector(),
            vol.Optional(
                CONF_ELECTRICITY_PRICE_ENTITY,
                default=current.get(CONF_ELECTRICITY_PRICE_ENTITY),
            ): _entity_selector(),
        }
    )


def _validate_entity_mapping(user_input: dict[str, Any]) -> dict[str, Any]:
    """Validate the selected entities for a HEMS config."""
    selected_entities = [
        cast(str, user_input[field])
        for field in ENTITY_FIELDS
        if field in user_input and user_input[field] is not None
    ]

    if len(selected_entities) != len(set(selected_entities)):
        raise DuplicateEntityMappingError

    return user_input


class HaHemsConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for HA HEMS."""

    VERSION = 1

    @staticmethod
    def async_get_options_flow(config_entry: ConfigEntry) -> HaHemsOptionsFlow:
        """Get the options flow for this handler."""
        return HaHemsOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                validated_input = _validate_entity_mapping(user_input)
            except DuplicateEntityMappingError:
                errors["base"] = "duplicate_entity"
            else:
                return self.async_create_entry(
                    title=validated_input[CONF_NAME],
                    data=validated_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=_build_schema(user_input),
            errors=errors,
        )


class HaHemsOptionsFlow(OptionsFlowWithReload):
    """Handle HA HEMS options."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the HA HEMS options."""
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                validated_input = _validate_entity_mapping(user_input)
            except DuplicateEntityMappingError:
                errors["base"] = "duplicate_entity"
            else:
                self.hass.config_entries.async_update_entry(
                    self.config_entry,
                    data=validated_input,
                    title=validated_input[CONF_NAME],
                )
                return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="init",
            data_schema=_build_schema(self.config_entry.data),
            errors=errors,
        )
