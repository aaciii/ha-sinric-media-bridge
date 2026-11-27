# Install guide (Home Assistant OS)

## 1. Sinric Pro and Alexa (one time)

1. Sign in at https://portal.sinric.pro
2. Devices > Add Device. Type: **TV**. Name it what you will say, e.g. `Receiver`. Save.
3. Copy the **Device ID** (24 characters).
4. Credentials: copy the **App Key** and **App Secret**.
5. Alexa app > More > Skills & Games > search **Sinric Pro** > Enable and sign in.
6. Say: "Alexa, discover my devices".

## 2. Receiver prep

1. Give the receiver a DHCP reservation or static IP in your router and note the IP.
2. On the receiver, set Setup > Network > **Network Standby** = On so it can be woken over the network.

## 3. Copy files to Home Assistant

### Option A: Samba share add-on

1. Settings > Add-ons > Add-on Store > install **Samba share**, set a username/password, start it.
2. Open `\\homeassistant.local\config` (Mac: `smb://homeassistant.local/config`).
3. Create `custom_components` if it does not exist. Delete any old `sinric_media_bridge` folder inside it.
4. Copy this repo's `custom_components/sinric_media_bridge` folder into it.

### Option B: HACS custom repository

1. HACS > three-dot menu > Custom repositories.
2. Add `https://github.com/aaciii/ha-sinric-media-bridge` as type **Integration**.
3. Download it, then continue below.

## 4. Activate

1. If you installed an older version, delete its entry under Settings > Devices & Services.
2. Settings > System > Restart > full Home Assistant restart. Wait a few minutes; HA installs the `sinricpro` package on first start.
3. Settings > Devices & Services > Add Integration > **Sinric Media Bridge**.
4. Enter App Key, App Secret, Device ID, your MusicCast media_player entity, the Receiver IP (recommended) and Zone (`main`).
5. Check Settings > System > Logs, filtering for `sinric`.

## 5. Test

- "Alexa, turn on Receiver"
- "Alexa, set Receiver volume to 30"
- "Alexa, mute Receiver"
- "Alexa, switch Receiver input to HDMI 1"

Input names must match the entity's `source_list` (Developer Tools > States). Matching ignores case, spaces and punctuation.

## Troubleshooting

- **Integration not listed:** wrong folder path or no full restart. Refresh the browser.
- **`does not support action media_player.turn_on`:** the bridge falls back to the receiver's HTTP API. Make sure Receiver IP is set and Network Standby is On.
- **Alexa says not responding:** a callback returned failure. Read the log and recheck keys and Device ID.
- **Reload fails:** restart Home Assistant instead.
