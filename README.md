# Solaarchy

Every connected Logitech device at a glance, in the
[Omarchy](https://omarchy.org/) bar: how much battery each one has left, which
ones are awake, and the keyboard backlight — one click away, without opening an
app. Read through [Solaar](https://github.com/pwr-Solaar/Solaar).

<img src="screenshots/tour.gif" alt="A tour of the Solaarchy panel: the devices, a keyboard's drawer, the Circadian page, the bar icon picker, Settings, and the auto bar icon switching to the mouse while the keyboard sleeps" width="361">

- Battery level, charging state and a charge bar for each device
- Live updates: a device that switches off or goes to sleep shows as **Asleep**
  right away with its last reading; one that wakes, or a receiver plugged in or
  out, triggers a fresh read. No fast polling.
- One notification per discharge when a device drops below the low-battery
  threshold, one more at 5 %, and optionally when a device disconnects or
  comes back
- Keyboard backlight on/off: the bulb next to each keyboard's name, or
  right-click the bar icon
- A Bluetooth mouse or keyboard that came up without its Logitech ID, which
  happens on the first connection after pairing, is pointed out in the panel
  with a **Reconnect** button, instead of silently missing
- **A drawer per device**, grouped by what the device can do: Circadian for a
  keyboard, Hide this device, and room for add-ons
- **[Add-ons](#add-ons):** built in, curated, or any you install or write
  yourself, each with its own switch in Settings
- **Circadian**, the first built-in add-on: every backlit keyboard lights up at
  civil dusk and goes dark at civil dawn, worked out offline for where you are
- **LED Effects**, a built-in add-on for mice with LED effects: a master switch on the
  row, one effect cycler for all zones, and a hue slider
- **Haptics**, a built-in add-on for mice with a haptic motor (MX Master 4):
  pulses for the alerts and desktop events you pick, and the level per mouse
- Settings in the panel, behind the gear; the bar icon picker behind the big
  icon; a one-click way to open Solaar
- An **auto** bar icon that shows the keyboard, the mouse, or both, whichever
  are on
- The widget hides itself while no receiver is plugged in and no Logitech
  device is connected or paired over Bluetooth (optional), or, if you prefer,
  as soon as no device is connected
- Last readings survive shell restarts

Solaarchy ships no vendor logos and is not affiliated with, or endorsed by,
Logitech or the Solaar project.

## Screenshots

<table>
  <tr>
    <td align="center" valign="top">
      <img src="screenshots/panel.png" alt="The devices: a keyboard with its backlight bulb, and a charging MX Master 4" width="344"><br>
      <sub>Every device's battery, charging, and the keyboard's bulb</sub>
    </td>
    <td align="center" valign="top">
      <img src="screenshots/bar-tooltip.png" alt="Tooltip on the bar icon listing each device's battery and the backlight state" width="300"><br>
      <sub>Hover the bar icon for every battery level at a glance</sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top">
      <img src="screenshots/drawer.png" alt="A keyboard's drawer: the Lighting section with Circadian, other capabilities, and Hide this device" width="344"><br>
      <sub>Each device has a drawer: Circadian for the keyboard, and room for add-ons</sub>
    </td>
    <td align="center" valign="top">
      <img src="screenshots/addons/circadian.png" alt="The Circadian page: today as a 24-hour strip, the timing and the location" width="344"><br>
      <sub>Circadian: today as a strip, the timing, and where you are</sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top">
      <img src="screenshots/panel-backlight-hint.png" alt="The bulb's tooltip with the backlight state and Circadian's times" width="344"><br>
      <sub>The bulb switches the backlight; its tooltip has Circadian's times</sub>
    </td>
    <td align="center" valign="top">
      <img src="screenshots/panel-asleep.png" alt="A sleeping keyboard keeps its last reading, and the auto bar icon shows only the mouse" width="361"><br>
      <sub>A sleeping keyboard keeps its last reading; the auto icon shows the mouse that's awake</sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top">
      <img src="screenshots/icon-picker.png" alt="The bar icon picker: Solaar's icon, auto and the device icons, and two SVGs of the user's own" width="344"><br>
      <sub>The bar icon: Solaar's own, auto, a device icon, or any SVG you add with <b>+</b></sub>
    </td>
    <td align="center" valign="top">
      <img src="screenshots/settings.png" alt="Settings: built-in add-ons, notifications, the bar, and curated add-ons" width="344"><br>
      <sub>Settings: built-in add-ons, notifications, the bar, curated add-ons</sub>
    </td>
  </tr>
</table>

The panel follows whichever Omarchy theme you pick.

## Requirements

- Omarchy with the Quattro shell
- **Solaar**, from the official Arch repositories:

  ```sh
  omarchy pkg add solaar
  ```

  It brings the Python library Solaarchy reads through and the udev rule that
  lets your user access Logitech receivers. Log out and back in (or replug the
  receiver) after installing it for the first time.

- Recommended: keep the Solaar app running in the background, so your other
  Solaar settings are re-applied when a device reconnects. (Its saved backlight
  can be out of date; Solaarchy puts the light back itself.) Add this to
  `~/.config/hypr/autostart.lua`:

  ```lua
  o.launch_on_start("solaar --window=hide")
  ```

## Install

```sh
omarchy plugin add https://github.com/C50NK4/Solaarchy.git --enable
```

## Usage

| On the bar icon | Does                               |
| --------------- | ---------------------------------- |
| Left-click      | Open or close the panel            |
| Right-click     | Toggle the keyboard backlight      |
| Middle-click    | Open Solaar                        |

In the panel:

- The **bulb** next to a keyboard's name switches its backlight.
- The **chevron** at the end of a device's row, or a click on the row, opens
  its drawer:
  - Circadian for that keyboard (follow or skip), when that built-in add-on
    is on
  - **Hide this device**, for a pairing you don't care about; Settings brings
    it back
  - a section per capability something fills, such as an
    [add-on](addons/ADDONS.md), and the device's other capabilities on one
    line
- The **gear** opens Settings: the built-in add-ons, notifications, the bar,
  hidden devices, and the curated and other add-ons.
- The **big icon** opens the bar icon picker.
- **Solaar** on the DEVICES line opens Solaar, for pairing, buttons, DPI and
  everything else.

Arrow keys move between controls, Enter activates, and Escape goes back a
page or closes.

The panel can also be opened from a script:

```sh
omarchy-shell shell summon io.github.c50nk4.solaarchy '{}'
```

## Configure

Everything below is in the panel's Settings, and every setting can also be
set from the terminal:

```sh
omarchy bar set io.github.c50nk4.solaarchy icon mouse
omarchy bar set io.github.c50nk4.solaarchy lowThreshold 20
omarchy bar set io.github.c50nk4.solaarchy hideWhenDisconnected false --json
omarchy bar move io.github.c50nk4.solaarchy --section right
```

| Setting                | Default  | Meaning                                                                            |
| ---------------------- | -------- | ---------------------------------------------------------------------------------- |
| `icon`                 | `solaar` | Bar icon, see below                                                                |
| `customIcon`           | *(empty)*| File name of your own SVG, without `.svg`. Overrides `icon` while set              |
| `customIconDir`        | *(empty)*| Folder scanned for your own SVGs. Empty means `~/.config/omarchy/solaarchy/icons`  |
| `lowThreshold`         | `15`     | Battery % at or below which the icon turns urgent and a notification is sent      |
| `notifyLowBattery`     | `true`   | Notify once per discharge below `lowThreshold`                                     |
| `notifyCritical`       | `true`   | Notify once more at 5 %                                                            |
| `notifyConnection`     | `false`  | Notify when a device has had no link for 5 minutes, and when it comes back         |
| `refreshIntervalSec`   | `300`    | Backup poll. Connection changes are picked up immediately either way               |
| `hideWhenDisconnected` | `true`   | Hide the widget while no receiver is plugged in and no Logitech device is connected or paired over Bluetooth |
| `hideWhenNoneOnline`   | `false`  | Also hide the widget while no device is connected, even with a receiver plugged in or a device paired. A sleeping device is not connected |
| `circadian`            | `true`   | Built-in add-on: backlight on at civil dusk, off at civil dawn, see [Circadian](#circadian) |
| `circadianOffset`      | `0`      | Minutes the light goes on before dusk and off after dawn (−120 to 120; negative: after and before) |
| `circadianLocation`    | *(empty)*| `lat, lon` for dusk and dawn. Empty means Omarchy's weather location, else your timezone's city |
| `led`                  | `false`  | Built-in add-on: a mouse's LED effects and colour, see [LED Effects](#led-effects) |
| `haptics`              | `false`  | Built-in add-on: pulses on a mouse with a haptic motor, see [Haptics](#haptics) |
| `haptic…`              | *(see page)* | Each event's waveform (`hapticWorkspace`, `hapticBell`, …: a waveform name or `off`), `hapticPauseFullscreen`, `hapticNotificationApps`; set on the Haptics page |
| `devices`              | `{}`     | Per-device choices made in the drawers, by device id: `circadian` (`false` skips), `hidden` |

Connected and disconnected notifications wait 5 minutes because Solaarchy
can't tell a device that fell asleep from one that was switched off; a
reconnect is only announced for a device whose disconnect was.

### Bar icons

| Icons                                                              | Values                                                               |
| ------------------------------------------------------------------ | -------------------------------------------------------------------- |
| Solaar's own icon (default)                                        | `solaar`                                                             |
| Auto: the keyboard, the mouse, or both, after the devices online   | `auto`, `auto-outline`                                               |
| Mouse, filled and outline                                          | `mouse`, `mouse-outline`                                             |
| Keyboard, filled and outline                                       | `keyboard`, `keyboard-outline`                                       |
| Keyboard + mouse, filled and outline                               | `combo`, `combo-outline`                                             |

Sources and licenses: [THIRD_PARTY.md](THIRD_PARTY.md).

### Your own bar icon

Solaarchy ships no vendor logos — no Logitech mark, no anyone else's. Those are
trademarks, and a plugin that hands them out is distributing artwork it has no
licence to, however small the icon is. Solaar itself takes the same line: it
uses the word "Logitech" to say what hardware it supports, and every icon it
ships is its own.

That leaves a real wish unserved: plenty of people are fond of their hardware
and want its mark in their own bar. So instead of shipping the artwork,
Solaarchy renders whatever SVG **you** supply.

Click the big icon at the top of the panel to open the bar icon picker, and
click **+** under **YOUR OWN**. Pick an `.svg` file, and it is copied into
`~/.config/omarchy/solaarchy/icons/` and selected right away — no terminal, no
config file.

Every `.svg` in that folder is a tile of its own, so keep as many as you like
and switch between them in one click. Copying files in by hand works just as
well, and the folder is watched, so anything you add or remove shows up without
restarting the shell. From the terminal:

```sh
omarchy bar set io.github.c50nk4.solaarchy customIcon my-logo   # the file name, no .svg
omarchy bar set io.github.c50nk4.solaarchy customIcon ""        # back to the built-in icon
```

Notes:

- The icon takes your Omarchy theme's bar colour, exactly like every built-in
  icon, and turns urgent-red with the rest of the widget on low battery. So a
  single-colour silhouette works best: a multi-colour logo still renders, but
  as one solid shape.
- Proportions come from the file's `viewBox`, so a wide wordmark gets a wide
  slot instead of being squashed.
- What you put there is yours and stays on your machine. Using someone's
  trademark on your own desktop is your call; Solaarchy neither ships nor
  fetches it.

## Add-ons

Solaarchy itself stays small: battery, connections and the keyboard backlight.
Everything else is an add-on, with its controls in a device's drawer or in a
panel of its own. Settings lists them in three groups, each add-on with its own
switch. [The list of add-ons](addons/README.md) has what's available:

- **Built in:** they come with Solaarchy, each in its own folder under
  `addons/`. [Circadian](#circadian) is on by default; [LED Effects](#led-effects)
  and [Haptics](#haptics) are off until you switch them on.
- **Curated:** reviewed for Solaarchy, and listed with links to their
  repository and plugins.omarchy.org page even before you install them.
- **Other:** any other installed Omarchy plugin with a `solaarchy-addon.json`.
  They show up by themselves and work the same, but nobody has reviewed them.

An installed add-on's switch turns its plugin on or off in Omarchy, as
`omarchy plugin enable` and `disable` do. An add-on that is installed but
disabled gets nothing loaded.

### Circadian

Circadian is a built-in add-on, on by default; Settings switches it off.
Every backlit keyboard is switched on at civil dusk and off at civil dawn, when
the sun is 6° below the horizon: the time it gets too dark to see the keys, a
while after sunset and before sunrise. The keyboard still decides by itself when to light
up, as when you switch it on by hand. Circadian only makes sure it is switched
on when you need it, for example when you sit down before dawn.

Its page (the chevron next to its switch in Settings, or in a keyboard's
drawer) draws today as a 24-hour strip, says whether it is daylight or dark
outside and until when, and sets the timing and the location.

- A switch by hand, with the bulb or a right-click, holds until the next dusk
  or dawn.
- A keyboard's drawer can skip it: that keyboard keeps whatever light you
  give it while the rest follow.
- Dusk and dawn are worked out locally, for the first of these that is set:
  `circadianLocation`, then Omarchy's weather location when it has
  coordinates (pick one of the weather panel's suggestions, or run
  `omarchy-weather-location --set <name> <lat,lon>`), then the reference city
  of your timezone (Vienna for `Europe/Vienna`). Dusk moves with latitude as
  well as longitude, so set a location if you live far from that city.
- In polar night or white nights, when the sun stays below or above −6° all
  day, the backlight just stays on or off.
- The bulb's tooltip shows today's switch times.

```sh
omarchy bar set io.github.c50nk4.solaarchy circadian false --json   # on by default
omarchy bar set io.github.c50nk4.solaarchy circadianOffset 30 --json
omarchy bar set io.github.c50nk4.solaarchy circadianLocation "47.07, 15.44"
```

### LED Effects

A mouse with LED effects (Logitech G mice such as the G403, and the RGB-effect
family) gets a bulb on its row and controls in its drawer:

- **The bulb** switches LED control. Off gives the LEDs back to the mouse's own
  firmware, which may keep them lit.
- **The cycler** moves every zone to the same next effect, so they stay in step.
- **The hue slider** shows for the effects that carry a colour.

Changing an effect or colour while control is off turns it back on. The state
comes from Solaar's saved settings, so if the drawer says to, set an effect in
Solaar once. Tested on a G403 HERO; the RGB-effect family is untested on hardware.

### Haptics

A mouse with a haptic motor (the MX Master 4) can pulse when something happens.
Off by default: switch it on in Settings or on its page. Written by
[@hypergol-d](https://github.com/hypergol-d).

- **The switch on its row** turns haptics on or off for that mouse, keeping
  its level for next time. While the add-on is off, the switch shows greyed
  and opens the Haptics page, where the switch at the top turns it on.
- **Its drawer** sets the mouse's haptic level: Off, Low, Med, High or Max.
- **Its page** lists the events, each with the waveform it plays. A row opens
  the waveforms the mouse has, and picking one saves it and plays it.
  - **Alerts:** Solaarchy's low battery, a window asking for attention, the
    terminal bell, critical notices, all notifications, screen sharing.
    The first four are on.
  - **Desktop:** workspace switch, window opened, closed, moved, fullscreen,
    floating, monitor, submap, keyboard layout. All off.
  - **Quiet in fullscreen** mutes the desktop events while a game or a video
    is fullscreen.
  - **Per app:** `slack=knock, spotify=off` gives an app's notifications their
    own waveform, or none.
- **From a script or a keybind:** `addons/haptics/haptics.py play completed`
  in Solaarchy's folder (`list` shows the waveforms). With the add-on on, it
  plays at once through the running player.

Notifications are watched only while a notification event is on, with
`dbus-monitor`, and only the app name and urgency are read, never the text.

### Write your own

An add-on is an ordinary Omarchy plugin with one extra file,
`solaarchy-addon.json`, next to its manifest. [addons/ADDONS.md](addons/ADDONS.md)
describes the API: what a drawer gets, how to reach the device through Solaar,
and the lock every add-on shares.
[addons/skills/solaarchy-addon](addons/skills/solaarchy-addon/SKILL.md) is a
[Claude Code](https://claude.com/claude-code) skill that scaffolds an add-on,
checks it, and walks you through testing it. Link it once:

```sh
ln -s ~/.config/omarchy/plugins/io.github.c50nk4.solaarchy/addons/skills/solaarchy-addon ~/.claude/skills/
```

To get yours curated, [open an issue](https://github.com/C50NK4/Solaarchy/issues)
with its plugin id, its repository and, if it has one, its plugins.omarchy.org
page.

## Supported hardware

Developed and used daily with:

- **Bolt Receiver**
- **MX Keys Mini for Business** (battery + backlight)
- **MX Master 4** (battery)

[DEVICES.md](DEVICES.md) lists what others have run it with; add yours with a
pull request. Beyond that, anything Solaar can see:

- Bolt, Unifying, Nano, Lightspeed and 27 MHz receivers, with every device
  paired to them
- HID++ devices connected by USB cable or Bluetooth

Not supported: receivers Solaar doesn't know (some very basic Nano receivers,
such as the one sold with the M185) and Logitech devices without HID++ (plain
wired mice, most webcams and many headsets).

The backlight switch turns the backlight on or off. "On" is the first on-mode
Solaar offers for the keyboard: Automatic where the keyboard supports it,
otherwise Enabled or Manual. Brightness levels are left to the keyboard and
Solaar.

## How it works, and what it touches

Plugins run unsandboxed inside the Omarchy shell, so here is everything
Solaarchy does:

- **Reading devices:** `solaarchy-status.py` uses Solaar's Python library to
  ask each device for its battery and backlight state. It runs when the panel
  opens, after connection changes, and every `refreshIntervalSec`. The first
  time a device is seen awake it also reads its HID++ feature list (twice, to
  be sure), which is kept with the device so it is not asked again. When one
  device wakes or its backlight is switched, only that device is read. It does not
  change any device setting and never writes Solaar's configuration. Reads are
  serialized with a lock file in a directory only you can write to
  (`$XDG_RUNTIME_DIR`, else `~/.cache/solaarchy`), never a shared one like
  `/tmp`. While another program has a receiver open (the Solaar app, or a
  HID++ daemon such as logiops), every read is double-checked, because its
  HID++ replies could otherwise be mistaken for Solaarchy's own.
- **Watching connections:** `solaarchy-monitor.py` runs for as long as the
  widget is enabled. It opens the Logitech receivers' `/dev/hidraw*` nodes
  read-only and listens for connect/disconnect messages and USB hotplug
  events, using only Python's standard library (about 13 MB). A receiver that
  keeps repeating the same "connected" message is passed on at most every
  5 minutes. It never writes to a device. The kernel stops it together with the
  shell.
- **Bluetooth pairings:** each read also asks BlueZ, read-only over the system
  bus (`busctl … GetManagedObjects`), how many Logitech devices are paired, so
  the widget stays while a Bluetooth keyboard sleeps. It also reads
  `/sys/class/hidraw/*/device/uevent` to spot a connected one the kernel got
  without its ids (see [Troubleshooting](#troubleshooting)); the monitor
  watches for those too.
- **Changing things:** the backlight when you toggle it, and with Circadian
  on (the default) once at dusk and once at dawn; both run
  `solaar config <device> backlight …`, under the same lock as the reads. The
  LED Effects controls and the Haptics level run `solaar config` the same way,
  and only when you use them. Every `solaar config` goes through
  `solaarchy-config.py`: when Solaar has written the setting but the running
  Solaar app never confirms it, it stops waiting after 3 s instead of hanging
  (see [Troubleshooting](#troubleshooting)). `addons/circadian/twilight.py` works
  out those times offline, from your settings, Omarchy's weather location or
  your timezone. Changing a setting in the panel, or picking a bar icon, runs
  `omarchy bar set …`. Opening Solaar runs `uwsm-app -- solaar`.
  **Reconnect** runs `solaarchy-reconnect.py <address>`: it acts only on a
  device BlueZ has paired, knows as Logitech and has connected, asks BlueZ to
  disconnect it (`busctl … org.bluez.Device1 Disconnect`, what
  `bluetoothctl disconnect` does), and waits up to a minute for it to come
  back. Nothing else in Bluetooth is changed.
- **Add-ons:** built-in ones load from Solaarchy's own `addons/` folder.
  When the panel opens, `solaarchy-addons.py` looks for
  `solaarchy-addon.json` in your installed plugins and asks the shell which
  are enabled. A drawer loads an enabled add-on's QML, and its button runs
  `omarchy-shell shell summon <add-on> …`. An add-on's switch in Settings runs
  `omarchy plugin enable|disable <add-on>`, and a curated add-on's links open
  with `xdg-open`.
- **Files:** last readings are saved to
  `~/.local/state/omarchy/solaarchy.json`, and which keyboards Circadian
  switched last to `~/.local/state/omarchy/solaarchy-circadian.json`.
  Settings live in `~/.config/omarchy/shell.json` like every bar widget's.
- **Notifications:** sent with `notify-send -a Solaarchy`.
- **Privileges:** none. No sudo, no udev rule or system service of its own;
  hardware access comes from Solaar's udev rule.

## Troubleshooting

- **"solaar library unavailable"**: Solaar isn't installed, see Requirements.
- **"could not open 046d:…: Permission denied"**: Solaar's udev rule hasn't
  applied yet. Replug the receiver or log out and back in.
- **The widget doesn't appear**: no receiver is plugged in, no Logitech device
  is connected or paired over Bluetooth, and `hideWhenDisconnected` is on; or
  `hideWhenNoneOnline` is on and no device is connected or awake. The panel
  can't be opened then: to get the icon back, connect a device, or run
  `omarchy bar set io.github.c50nk4.solaarchy hideWhenNoneOnline false --json`.
  Otherwise, run
  `omarchy plugin list --json | jq '.[] | select(.id == "io.github.c50nk4.solaarchy")'`
  to check that it's enabled, and `qs log -p "$OMARCHY_PATH/shell" --tail 100`
  for errors.
- **Backlight turns back on or off by itself**: the Solaar app is not
  running, or was running with a different saved setting. Start it as shown
  under Requirements.
- **"The Solaar app didn't confirm the last change"**: `solaar config`
  writes a setting to the device and then hands it to the running Solaar app,
  which saves it and puts it back after the device sleeps. A Solaar app that
  has gone stale, seen after a receiver was replugged and devices re-paired
  while it ran, never answers. The device has the change; the app may put
  its old setting back later. Restart Solaar: quit it from its window or tray
  icon, or `pkill -x solaar`, then `uwsm-app -- solaar --window=hide`.
  Before 1.2.0 this showed as "Could not switch the backlight" after 15 s.
- **A Bluetooth mouse or keyboard works but Solaar and Solaarchy don't see
  it**: on the first connection after pairing, BlueZ can hand the device to
  the kernel before it has read the device's ids, so it shows up as vendor
  and product `0000`. Logitech's driver and Solaar's udev rule both go by
  those ids, so Solaar skips it (`solaar show`: "No supported device found").
  BlueZ has the ids by then, so connecting once more fixes it, for good, until
  the device is paired again. The panel says so and has a **Reconnect**
  button. Once the link is down, the device only comes back when you move or
  click it, so do that when the panel asks. By hand:
  `bluetoothctl disconnect <address>`, then move or click the device. To check
  what the kernel got, `grep -H HID_ID /sys/class/hidraw/*/device/uevent`:
  `0005:00000000:00000000` is the broken one, `0005:0000046D:…` is right.

## Tests

The Python helpers have unit tests that need no hardware, Solaar or BlueZ:

```sh
python3 -m unittest discover -s tests
```

## Update

```sh
omarchy plugin update io.github.c50nk4.solaarchy
```

## Remove

```sh
omarchy plugin remove io.github.c50nk4.solaarchy
rm -f ~/.local/state/omarchy/solaarchy.json ~/.local/state/omarchy/solaarchy-circadian.json
```

Removing the plugin stops the connection watcher with it. Solaar itself is
left installed.

To only take it off the bar and keep it installed:

```sh
omarchy plugin disable io.github.c50nk4.solaarchy
```

## License

Code: [MIT](LICENSE). Icons: see [THIRD_PARTY.md](THIRD_PARTY.md).
