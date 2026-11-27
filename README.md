# Sinric Media Bridge for Home Assistant

Control a Home Assistant `media_player` (for example a Yamaha RX-V583 using the MusicCast integration) with Alexa, for free, by appearing to Alexa as a Sinric Pro **TV** device.

Inspired by [yamaha-alexa-bridge-2](https://github.com/storkpkp/yamaha-alexa-bridge-2) and `homebridge-yamaha-alexa-bridge`, but built as a native Home Assistant custom integration using the official [Sinric Pro Python SDK](https://github.com/sinricpro/python-sdk).

> Status: unofficial, lightly tested starter code.

## How it works

```
Alexa -> Sinric Pro cloud <-> WebSocket <-> this integration -> media_player services in Home Assistant -> receiver
```

The connection to Sinric Pro is outbound, so no ports need to be opened.

## Features

- Power on/off (with direct Yamaha API fallback)
- Absolute and relative volume
- Mute/unmute
- Input selection (matched against the entity's `source_list`)
- Play, pause, stop, next, previous

## Install

See [INSTALL.md](INSTALL.md) for step-by-step instructions (HAOS, Samba, or HACS custom repository).

## Notes

- Only one config entry is supported (the SDK is a singleton). Restart Home Assistant instead of reloading the integration.
- Relative volume ("turn up 5") changes volume by 5 percent.
- Check Sinric Pro's current free-plan limits yourself.

## License

MIT
