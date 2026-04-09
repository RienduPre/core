"""Test the HA HEMS config flow."""

from unittest.mock import AsyncMock

from homeassistant import config_entries
from homeassistant.components.ha_hems.const import (
    CONF_BATTERY_POWER_ENTITY,
    CONF_ELECTRICITY_PRICE_ENTITY,
    CONF_GRID_POWER_ENTITY,
    CONF_HOME_CONSUMPTION_POWER_ENTITY,
    DOMAIN,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from tests.common import MockConfigEntry

USER_INPUT = {
    CONF_NAME: "My HEMS",
    CONF_HOME_CONSUMPTION_POWER_ENTITY: "sensor.home_consumption_power",
    CONF_GRID_POWER_ENTITY: "sensor.grid_power",
    CONF_BATTERY_POWER_ENTITY: "sensor.battery_power",
    CONF_ELECTRICITY_PRICE_ENTITY: "sensor.electricity_price",
}

UPDATED_USER_INPUT = {
    CONF_NAME: "My Updated HEMS",
    CONF_HOME_CONSUMPTION_POWER_ENTITY: "sensor.home_consumption_power",
    CONF_GRID_POWER_ENTITY: "sensor.grid_import_power",
    CONF_BATTERY_POWER_ENTITY: "sensor.battery_charge_power",
    CONF_ELECTRICITY_PRICE_ENTITY: "sensor.spot_price",
}


async def test_form(hass: HomeAssistant, mock_setup_entry: AsyncMock) -> None:
    """Test we get the form and can create an entry."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        USER_INPUT,
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == USER_INPUT[CONF_NAME]
    assert result["data"] == USER_INPUT
    assert len(mock_setup_entry.mock_calls) == 1


async def test_form_single_instance_allowed(hass: HomeAssistant) -> None:
    """Test only a single HA HEMS config entry is allowed."""
    config_entry = MockConfigEntry(
        domain=DOMAIN, data=USER_INPUT, title=USER_INPUT[CONF_NAME]
    )
    config_entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_form_duplicate_entity(hass: HomeAssistant) -> None:
    """Test duplicate entity selections are rejected."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_NAME: "My HEMS",
            CONF_HOME_CONSUMPTION_POWER_ENTITY: "sensor.same_entity",
            CONF_GRID_POWER_ENTITY: "sensor.same_entity",
        },
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "duplicate_entity"}


async def test_options_flow(hass: HomeAssistant) -> None:
    """Test updating the HA HEMS config entry via options."""
    config_entry = MockConfigEntry(
        domain=DOMAIN, data=USER_INPUT, title=USER_INPUT[CONF_NAME]
    )
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(config_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        UPDATED_USER_INPUT,
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {}
    assert config_entry.data == UPDATED_USER_INPUT
    assert config_entry.title == UPDATED_USER_INPUT[CONF_NAME]
