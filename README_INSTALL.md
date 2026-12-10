# Draconater Watch Face: Install Guide (for AI agents and humans)

This guide lets an AI agent with shell access, or a person, install the **Draconater** watch face on a Wear OS watch. It also covers how to rebuild the watch face from source.

The face was built and tested on a **Samsung Galaxy Watch6 Classic (SM-R960)**.

---

## 1. What's in this package

| Path | What it is |
|---|---|
| `Draconater-watchface.apk` | Prebuilt APK, if present. It is not in the git repo: build it with `source/build.sh` or take it from a release. |
| `tools/install_windows.bat` | Windows installer. Downloads `adb` on first run. |
| `tools/install.sh` | macOS/Linux installer. Needs `adb` on PATH. |
| `source/` | Full source: asset generator, XML generator, resources, fonts, signing key, build script |
| `previews/` | Preview images: default theme, weather states, colour themes |

### Features
- Digital time (24h/12h follows the watch setting), with the date in the watch's language.
- A **green dragon eye** that reacts to the weather:
  - **open**: clear, sunny, windy, unknown, or no weather data
  - **half-closed**: cloudy, partly cloudy, fog, mist
  - **closed**: rain, heavy rain, light rain, thunderstorm, snow, sleet
- **Watch battery** arc on the left, using the built-in `[BATTERY_PERCENT]`.
- **Phone battery** arc on the right. This is a complication slot and needs a third-party provider app (see §5).
- **Second time zone**, chosen in Customize: São Paulo (default), London, Paris, New York, Los Angeles, Tokyo, Dubai, Sydney.
- **Temperature, always in °C**. If the watch is set to °F, the face converts it.
- **6 colour themes**, chosen in Customize → Colours: Noite Arcana (purple/blue, default), Abismo, Fogo, Esmeralda, Sangue, Gelo.
- A runic ring with the motto *Rhiazo · Rhiata · Rhosvezu* and *Draconater*.
- Ambient mode keeps only the time, the date and the second time zone.

---

## 2. Requirements

- **Watch:** Wear OS **5 or newer** (API 34+). The face uses Watch Face Format **v2** (needed for the weather data). This covers Galaxy Watch4 and newer running One UI 6 Watch or later, and Pixel Watch 2 and newer on Wear OS 5.
  - Older watches (Wear OS 4) will refuse the APK, because `minSdkVersion` is 34.
  - Tizen watches (Gear S2/S3, Gear Sport, the original Galaxy Watch and Watch Active) are **not supported**.
- **Computer:** Windows, macOS or Linux, on the **same Wi-Fi network** as the watch.
- **Network note for agents:** `adb` must run on a machine that can reach the watch's LAN IP.
  - A sandboxed or cloud VM usually **cannot** reach it. In the original install, the agent's Linux VM on the user's PC had no LAN route.
  - The solution was to write `.bat` files into a folder the agent could access, then run them **natively on Windows** by double-clicking in File Explorer through computer use.

---

## 3. Prepare the watch (the user must do this by hand)

1. **Settings → About watch → Software** → tap **Software version** 5 times. "Developer mode turned on" appears.
2. **Settings → Developer options** → turn on **ADB debugging** and **Wireless debugging**. Accept the prompt.
3. In **Wireless debugging**, note the **IP address & port** on the main screen. This is the **CONNECT port**.
4. Tap **Pair new device**. A **6-digit code** and a **different IP:port** appear. This is the **PAIRING port**. Keep this screen open until pairing finishes.

> ⚠️ **The most common mistake is mixing up the two ports.** Pairing only works with the port shown *under the code*. Connecting only works with the port on the *main* Wireless debugging screen.
> - Using the connect port for `adb pair` gives `error: protocol fault (couldn't read status message)`.
> - Using an old or wrong port for `adb connect` gives a timeout (10060) or "actively refused" (10061).
>
> The connect port **changes every time Wireless debugging is toggled off and on**. When that happens, ask the user for the new port.
>
> Pairing is remembered, so you only need to pair once per computer.

---

## 4. Install

### Windows

```bat
cd tools
install_windows.bat pair    <WATCH_IP>:<PAIRING_PORT> <CODE>   & rem pairing port + code
install_windows.bat install <WATCH_IP>:<CONNECT_PORT>          & rem connect port
```

On first run the script downloads `platform-tools-latest-windows.zip` from `dl.google.com` (about 8 MB). This is a download, so get the user's OK first. The script writes `install_log.txt`.

### macOS / Linux

```bash
cd tools
./install.sh pair    <WATCH_IP>:<PAIRING_PORT> <CODE>
./install.sh install <WATCH_IP>:<CONNECT_PORT>
```

**Success looks like:**

```
Performing Streamed Install
Success
package:<your package name>   (default: com.example.draconater.watchface)
```

### Activate on the watch
1. Long-press the current watch face.
2. Swipe to the end and tap **+ Add watch face**.
3. Choose **Draconater**.

### Updating
Run `install … install <IP:CONNECT_PORT>` again. It uses `adb install -r`. Updates install over the old version only if the APK is signed with the same key and has the same package name. If you sign with a different key, uninstall the old version first:

```
adb uninstall <your package name>
```

### Afterwards
Tell the user to turn **Wireless debugging off**, because it uses battery and leaves the watch open to connections on the network.

---

## 5. Phone battery (needed for the right-hand arc)

Neither Wear OS nor Samsung includes a phone-battery data source for watch faces. The user needs **Phone Battery Complication** by amoledwatchfaces (`com.weartools.phonebattcomp`):

1. Install it on **both the phone and the watch**, then open each one once. The watch app does not work on its own.
   - Shortcut: `install_windows.bat store <IP:CONNECT_PORT>` (or `./install.sh store …`) opens its Play Store page on the watch.
2. On the watch: long-press the face → **Customize** → tap the right-hand slot (PHONE) → **Phone Battery Complication** → **Phone Battery**.
   - Do **not** pick "Watch Battery", or the Samsung "Battery" entry. Those show the *watch's* battery.
3. The app refreshes about every 5 minutes, so the first value can take a moment.

To check which provider the slot is bound to, run `install … logs <IP:PORT>` and look for:

```
DWF:WearComplicationProvider: [N:RANGED_VALUE] <provider component>
```

- `…sysui…BatteryProviderService` means the watch battery (wrong choice).
- `com.weartools.phonebattcomp/…` means the phone battery (correct).

---

## 6. Troubleshooting (learned the hard way)

| Symptom | Cause | Fix |
|---|---|---|
| Tapping the face in the picker does nothing | The watch rejects the face's metadata. Logcat shows: `defaultDataSourcePolicy.systemDataSourceFallbackDefaultType EMPTY must be in the supportedTypes list` | In `<DefaultProviderPolicy>`, `defaultSystemProviderType` must be one of the slot's `supportedTypes`. Already fixed here: `EMPTY` provider with type `SHORT_TEXT`. |
| A value shows `false` (e.g. `false%`) | An expression failed to evaluate. `max()`/`min()` **do not exist** in WFF. | Use only supported functions: `round floor ceil fract abs clamp sqrt cbrt pow log sin deg rad numberFormat`. This build uses `clamp(x, 1, 1000000)` instead of `max(1, x)`. |
| `adb pair` → `protocol fault` | Wrong port (the connect port was used instead of the pairing port), or the code expired | Reopen **Pair new device** and use the port shown under the code. |
| `adb connect` → 10060 timeout / 10061 refused | Old port, or Wireless debugging is off | Ask for the current port on the main Wireless debugging screen. |
| Face shows an old version after update | The face is cached | Switch to another face, then back to Draconater. |
| `Warning: overly large asset: watch face preview 450x450` | Preview image too big | Keep `preview.png` at about 300×300 (already done). |

**General debug loop:** reproduce the problem on the watch, then collect logs with `adb logcat -d -v time -t 8000` and grep for:
- `DWF` (the Samsung Declarative Watch Face runtime)
- `WearServices`
- `draconater`
- `Failed to add favorite`

---

## 7. Rebuild from source

The build runs on Debian/Ubuntu. Google Maven and Gradle are **not** required. It uses the plain `aapt` (v1) from apt, which builds resource-only APKs fine.

```bash
sudo apt install aapt apksigner zipalign android-sdk-platform-23 fontconfig
pip install cairocffi pillow xmlschema
git clone --depth 1 https://github.com/google/watchface.git /tmp/watchface   # for schema validation
cd source && WFF_REPO=/tmp/watchface ./build.sh
# -> source/build/Draconater-watchface.apk
```

### Where to change things

| File | What it controls |
|---|---|
| `source/gen_xml.py` | Layout positions and font sizes; the city list (`CITIES`); weather→eye mapping (`RAIN`, `CLOUD` condition codes); complication slot; manifest (package name, `versionCode`). **Bump `versionCode` on every update.** |
| `source/gen_assets.py` | Colour themes (`THEMES`: primary, watch accent, phone/world accent, decoration); dragon eye drawing; runic ring text (`RING_WORDS`); background. Its `draw_face()` preview mirrors the XML layout, so keep both in sync. |
| `source/proj/res/raw/watchface.xml` | Generated. Do not edit by hand; edit `gen_xml.py` instead. |

### Technical notes
- WFF: canvas `450×450`.
- `AndroidManifest.xml`:
  - `<property android:name="com.google.wear.watchface.format.version" android:value="2"/>`
  - `android:hasCode="false"`
  - `minSdkVersion` 34
- Theme colours are referenced as `[CONFIGURATION.theme.0..3]`.
- The decoration layer `bg_tint.png` is white, tinted at runtime with `tintColor`.
- Weather condition codes (`[WEATHER.CONDITION]`):

  | Code | Condition | Code | Condition |
  |---|---|---|---|
  | 0 | unknown | 8 | sunny |
  | 1 | clear | 9 | thunderstorm |
  | 2 | cloudy | 10 | sleet |
  | 3 | fog | 11 | light snow |
  | 4 | heavy rain | 12 | light rain |
  | 5 | heavy snow | 13 | mist |
  | 6 | rain | 14 | partly cloudy |
  | 7 | snow | 15 | windy |

- `[WEATHER.TEMPERATURE_UNIT]`: 1 = °C, 2 = °F.
- **Personal settings are kept out of git.** Copy `source/local.env.example` to `source/local.env` and set:
  - `PACKAGE_NAME`
  - `PUBLISHER`
  - `KEYSTORE`, `KEY_ALIAS`, `KEYSTORE_PASS`, `KEY_PASS`

  `local.env`, `*.jks` and built APKs are in `.gitignore`. Without `local.env`, `build.sh` uses defaults and creates `debug.jks` on first build. Keep that keystore: you need the same key to install updates over an existing copy.
- Fonts:
  - Orbitron, Rajdhani and Noto Sans Runic are all under the SIL Open Font License, taken from github.com/google/fonts.
  - Orbitron was instanced to weight 700. Rajdhani was subset to Latin-1.
