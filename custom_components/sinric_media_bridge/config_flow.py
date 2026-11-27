import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from .const import *


class SinricFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input:
            if len(user_input[CONF_DEVICE_ID].strip()) != 24:
                errors[CONF_DEVICE_ID] = "bad_device_id"
            else:
                return self.async_create_entry(title="Sinric Media Bridge", data=user_input)
        schema = vol.Schema({
            vol.Required(CONF_APP_KEY): str,
            vol.Required(CONF_APP_SECRET): str,
            vol.Required(CONF_DEVICE_ID): str,
            vol.Required(CONF_ENTITY): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="media_player")
            ),
            vol.Optional(CONF_IP, default=""): str,
            vol.Optional(CONF_ZONE, default="main"): str,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
