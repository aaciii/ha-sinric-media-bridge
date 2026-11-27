import logging
import re

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import *

_LOGGER = logging.getLogger(__name__)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    from sinricpro import SinricPro, SinricProTV, SinricProConfig

    d = entry.data
    mp = d[CONF_ENTITY]

    async def svc(service, **data):
        try:
            await hass.services.async_call(
                "media_player", service, {"entity_id": mp, **data}, blocking=True
            )
            return True
        except Exception as err:
            _LOGGER.error("%s failed: %s", service, err)
            return False

    def level() -> float:
        st = hass.states.get(mp)
        return float(st.attributes.get("volume_level") or 0) if st else 0.0

    async def yxc_power(state: bool) -> bool:
        ip = (d.get(CONF_IP) or "").strip()
        if not ip:
            _LOGGER.error("No receiver IP configured for direct power fallback")
            return False
        zone = (d.get(CONF_ZONE) or "main").strip()
        url = (f"http://{ip}/YamahaExtendedControl/v1/{zone}/setPower"
               f"?power={'on' if state else 'standby'}")
        try:
            async with async_get_clientsession(hass).get(url, timeout=10) as r:
                data = await r.json(content_type=None)
            return data.get("response_code") == 0
        except Exception as err:
            _LOGGER.error("YXC setPower failed: %s", err)
            return False

    async def on_power(state: bool) -> bool:
        if await svc("turn_on" if state else "turn_off"):
            return True
        _LOGGER.warning("Entity power service failed; trying direct Yamaha API")
        return await yxc_power(state)

    async def on_volume(volume: int) -> bool:
        return await svc("volume_set", volume_level=max(0, min(100, volume)) / 100)

    async def on_adjust(delta: int):
        new = max(0.0, min(1.0, level() + delta / 100))
        ok = await svc("volume_set", volume_level=new)
        return {"success": ok, "volume": round(new * 100)}

    async def on_mute(mute: bool) -> bool:
        return await svc("volume_mute", is_volume_muted=mute)

    async def on_input(name: str) -> bool:
        st = hass.states.get(mp)
        sources = st.attributes.get("source_list", []) if st else []
        wanted = _norm(name)
        match = next((s for s in sources if _norm(s) == wanted), None)
        if match is None:
            _LOGGER.warning("No source matching %r in %s", name, sources)
            return False
        return await svc("select_source", source=match)

    async def on_media(control: str) -> bool:
        m = {"Play": "media_play", "Pause": "media_pause", "Stop": "media_stop",
             "Next": "media_next_track", "Previous": "media_previous_track"}
        return await svc(m[control]) if control in m else False

    tv = SinricProTV(d[CONF_DEVICE_ID].strip())
    tv.on_power_state(on_power)
    tv.on_volume(on_volume)
    tv.on_adjust_volume(on_adjust)
    tv.on_mute(on_mute)
    tv.on_select_input(on_input)
    tv.on_media_control(on_media)

    sinric = SinricPro.get_instance()
    sinric.add(tv)
    cfg = SinricProConfig(app_key=d[CONF_APP_KEY].strip(), app_secret=d[CONF_APP_SECRET].strip())
    task = hass.async_create_background_task(sinric.begin(cfg), "sinric_media_bridge")
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = (sinric, task)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    sinric, task = hass.data[DOMAIN].pop(entry.entry_id)
    try:
        await sinric.stop()
    finally:
        task.cancel()
    return True
