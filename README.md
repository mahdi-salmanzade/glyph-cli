<div align="center">

# glyph-cli

> Control 137 LEDs directly from your terminal. No SDK. No app sandbox. Pure sysfs.

<br>

<img src="glyph-svg/nothing-glyph.svg" width="320" alt="Nothing Glyph LED Matrix">

<br><br>

**v1.0.0** &nbsp;&middot;&nbsp; Nothing Phone (4a) Pro &nbsp;&middot;&nbsp; Magisk Module &nbsp;&middot;&nbsp; Shell + Web

</div>

<br>

---

## What is this

GlyphCLI is a Magisk module that gives you raw, unrestricted control over the 137-LED matrix on the Nothing Phone (4a) Pro. It bypasses the Ketchum SDK entirely, writing directly to the AW20144 sysfs interface. Includes 30+ commands, a web control panel, a background daemon, audio visualizer, games, and text rendering on a 13x13 circular grid.

---

## Hardware

| Component | Details |
|:--|:--|
| LED Controller | AW20144 (LITEON) |
| Bus | I2C-0, address `0x0020` |
| Chip ID | `0x74`, Hardware T0 |
| Physical LEDs | **137** (circular mask of 13x13 grid) |
| Brightness | 12-bit PWM per LED (0-4095), 8-bit global (0-255) |
| Red Indicator | Separate PMIC LED at `/sys/class/leds/red` |
| sysfs Path | `/sys/class/leds/matrix-leds/` |
| Target Device | Nothing Phone (4a) Pro &mdash; A069P / FroggerPro |

The 13x13 logical grid has 169 cells, but only 137 are physically wired. The circular mask cuts the corners:

```
Row  0:  5 LEDs   cols 4-8       ·  ·  ·  ·  o  o  o  o  o  ·  ·  ·  ·
Row  1:  9 LEDs   cols 2-10      ·  ·  o  o  o  o  o  o  o  o  o  ·  ·
Row  2: 11 LEDs   cols 1-11      ·  o  o  o  o  o  o  o  o  o  o  o  ·
Row  3: 11 LEDs   cols 1-11      ·  o  o  o  o  o  o  o  o  o  o  o  ·
Row  4: 13 LEDs   cols 0-12      o  o  o  o  o  o  o  o  o  o  o  o  o
Row  5: 13 LEDs   cols 0-12      o  o  o  o  o  o  o  o  o  o  o  o  o
Row  6: 13 LEDs   cols 0-12      o  o  o  o  o  o  o  o  o  o  o  o  o
Row  7: 13 LEDs   cols 0-12      o  o  o  o  o  o  o  o  o  o  o  o  o
Row  8: 13 LEDs   cols 0-12      o  o  o  o  o  o  o  o  o  o  o  o  o
Row  9: 11 LEDs   cols 1-11      ·  o  o  o  o  o  o  o  o  o  o  o  ·
Row 10: 11 LEDs   cols 1-11      ·  o  o  o  o  o  o  o  o  o  o  o  ·
Row 11:  9 LEDs   cols 2-10      ·  ·  o  o  o  o  o  o  o  o  o  ·  ·
Row 12:  5 LEDs   cols 4-8       ·  ·  ·  ·  o  o  o  o  o  ·  ·  ·  ·
                                 5 + 9 + 11 + 11 + 13×5 + 11 + 11 + 9 + 5 = 137
```

Physical LED indices run sequentially left-to-right, top-to-bottom: row 0 is indices 0-4, row 1 is 5-13, and so on through row 12 at 132-136. See the full coordinate map in [`glyph-svg/nothing-glyph-map.json`](glyph-svg/nothing-glyph-map.json).

---

## Install

Flash through Magisk Manager:

```
GlyphCLI-v1.0.0.zip
```

Or via adb:

```bash
adb push GlyphCLI-v1.0.0.zip /data/local/tmp/
adb shell su -c magisk --install-module /data/local/tmp/GlyphCLI-v1.0.0.zip
```

No reboot required. All commands require root (`su`).

---

## Commands

### Basic Control

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-fill.svg" width="200" alt="Fill">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph on</kbd> `[brightness]` | Turn on all LEDs (global 0-255, default 255) |
| <kbd>glyph off</kbd> | Turn off everything |
| <kbd>glyph brightness</kbd> `[0-255]` | Get or set global brightness |

</td>
</tr>
</table>

### LED Control

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-gradient.svg" width="200" alt="Gradient">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph set</kbd> `<idx> <0-4095>` | Set single LED by physical index (0-136) |
| <kbd>glyph fill</kbd> `[brightness]` | Fill all 137 LEDs at one brightness |
| <kbd>glyph level</kbd> `<n> [bright]` | Light the first N LEDs |
| <kbd>glyph range</kbd> `<start> <end> [bright]` | Light a contiguous range |
| <kbd>glyph frame</kbd> `<values\|@file>` | Write raw 137-value frame |

</td>
</tr>
</table>

### Red Indicator LED

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-morse-SOS.svg" width="200" alt="Red LED">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph red on</kbd> `[0-255]` | Solid red LED |
| <kbd>glyph red blink</kbd> `[bright] [on_ms off_ms]` | Hardware-timed blink via kernel timer trigger |
| <kbd>glyph red off</kbd> | Red LED off |

The red indicator LED is on a separate PMIC controller, independent of the 137-LED Glyph matrix.

</td>
</tr>
</table>

### Text & Display

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-print-HI.svg" width="200" alt="Print HI">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph print</kbd> `<text> [speed] [bright]` | Scrolling marquee across the grid |
| <kbd>glyph number</kbd> `<num> [brightness]` | Display a centered number |
| <kbd>glyph clock</kbd> `[brightness]` | Live digital clock (HH:MM) |
| <kbd>glyph clock --analog</kbd> | Analog clock with hour markers and hands |
| <kbd>glyph countdown</kbd> `<secs> [bright]` | Countdown timer with blink at zero |

Uses a 5x7 bitmap font rendered onto rows 3-9 of the grid.

</td>
</tr>
</table>

### Patterns

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-alternate.svg" width="200" alt="Alternate">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph alternate</kbd> `[step] [bright]` | Every Nth LED |
| <kbd>glyph gradient</kbd> `[max]` | Smooth brightness ramp 0 to max |
| <kbd>glyph progress</kbd> `<0-100> [bright]` | Progress bar (percentage of 137 LEDs) |

</td>
</tr>
</table>

### Animations

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-wave.svg" width="200" alt="Wave">
</td>
<td>

All animations run until <kbd>Ctrl+C</kbd>.

| Command | Description |
|:--|:--|
| <kbd>glyph breathe</kbd> `[speed] [max] [min]` | Breathing pulse (global brightness ramp) |
| <kbd>glyph wave</kbd> `[speed] [wavelength]` | Traveling sine wave |
| <kbd>glyph sweep</kbd> `[speed] [brightness]` | Fill and unfill sweep |
| <kbd>glyph snake</kbd> `[speed] [length]` | Moving lit segment with gradient tail |
| <kbd>glyph sparkle</kbd> `[speed] [density%]` | Random sparkle |
| <kbd>glyph strobe</kbd> `[speed] [brightness]` | Rapid flash |
| <kbd>glyph rain</kbd> `[speed] [density]` | Matrix-style digital rain |
| <kbd>glyph fireworks</kbd> `[speed]` | Expanding ring bursts |
| <kbd>glyph heartbeat</kbd> `[speed]` | Pulsing heart shape |

</td>
</tr>
</table>

### Games

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-pong.svg" width="200" alt="Pong">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph gameoflife</kbd> `[speed]` | Conway's Game of Life with wraparound and auto-reseed |
| <kbd>glyph pong</kbd> `[speed]` | Auto-playing Pong with AI paddles |
| <kbd>glyph dice</kbd> `[brightness]` | Animated dice roll (1-6) |

</td>
</tr>
</table>

### Reactive

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-battery-75.svg" width="200" alt="Battery">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph battery</kbd> | Display battery percentage as lit LEDs |
| <kbd>glyph cpu</kbd> `[interval_ms]` | Live CPU load meter |
| <kbd>glyph notify</kbd> | Flash pattern on incoming notifications (logcat) |
| <kbd>glyph visualizer</kbd> `[speed]` | Audio-reactive 13-column EQ with peak dots |
| <kbd>glyph dashboard</kbd> `[interval_ms]` | Three concentric rings: battery, CPU, network |

</td>
</tr>
</table>

### Morse & Signals

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-morse-SOS.svg" width="200" alt="Morse SOS">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph morse</kbd> `<text> [bright] [unit_ms]` | Transmit text as Morse code (dits and dahs via global brightness) |

</td>
</tr>
</table>

### Daemon

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-breathe.svg" width="200" alt="Daemon">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph daemon start</kbd> `[--mode]` | Run an animation in the background |
| <kbd>glyph daemon stop</kbd> | Kill the background process |
| <kbd>glyph daemon status</kbd> | Check if daemon is running |

Modes: `--viz`, `--monitor`, `--rain`, `--breathe`, `--snake`, `--gameoflife`, `--pong`, `--fireworks`, `--sparkle`

</td>
</tr>
</table>

### Web Panel

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-rings.svg" width="200" alt="Web Panel">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph server start</kbd> | Launch HTTP server on port 8080 |
| <kbd>glyph server stop</kbd> | Stop the server |
| <kbd>glyph server status</kbd> | Show server status and URL |

Access the web panel at `http://<phone-ip>:8080` from any browser on the same network.

</td>
</tr>
</table>

### Utility

<table>
<tr>
<td width="220" align="center">
<img src="docs/showcase/showcase-snake.svg" width="200" alt="Utility">
</td>
<td>

| Command | Description |
|:--|:--|
| <kbd>glyph map</kbd> | Interactive LED mapper (type index, see it light up) |
| <kbd>glyph record</kbd> `<file> [interval]` | Record live frames to a file |
| <kbd>glyph play</kbd> `<file> [speed] [loop]` | Play back recorded frames |
| <kbd>glyph pipe</kbd> | Read 137-value frames from stdin |
| <kbd>glyph status</kbd> | Device and hardware info |
| <kbd>glyph reg</kbd> | Dump AW20144 register contents |

</td>
</tr>
</table>

---

## Showcase Gallery

<div align="center">

<table>
<tr>
<td align="center" width="220">
<img src="docs/showcase/showcase-fill.svg" width="200"><br>
<sub>Fill</sub>
</td>
<td align="center" width="220">
<img src="docs/showcase/showcase-gradient.svg" width="200"><br>
<sub>Gradient</sub>
</td>
<td align="center" width="220">
<img src="docs/showcase/showcase-wave.svg" width="200"><br>
<sub>Wave</sub>
</td>
<td align="center" width="220">
<img src="docs/showcase/showcase-breathe.svg" width="200"><br>
<sub>Breathe</sub>
</td>
</tr>
<tr>
<td align="center">
<img src="docs/showcase/showcase-snake.svg" width="200"><br>
<sub>Snake</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-rain.svg" width="200"><br>
<sub>Rain</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-fireworks.svg" width="200"><br>
<sub>Fireworks</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-heartbeat.svg" width="200"><br>
<sub>Heartbeat</sub>
</td>
</tr>
<tr>
<td align="center">
<img src="docs/showcase/showcase-rings.svg" width="200"><br>
<sub>Rings</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-spiral.svg" width="200"><br>
<sub>Spiral</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-equalizer.svg" width="200"><br>
<sub>Equalizer</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-alternate.svg" width="200"><br>
<sub>Alternate</sub>
</td>
</tr>
<tr>
<td align="center">
<img src="docs/showcase/showcase-print-HI.svg" width="200"><br>
<sub>Print &mdash; HI</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-number-42.svg" width="200"><br>
<sub>Number &mdash; 42</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-clock-digital.svg" width="200"><br>
<sub>Clock &mdash; Digital</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-clock-analog.svg" width="200"><br>
<sub>Clock &mdash; Analog</sub>
</td>
</tr>
<tr>
<td align="center">
<img src="docs/showcase/showcase-gameoflife.svg" width="200"><br>
<sub>Game of Life</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-pong.svg" width="200"><br>
<sub>Pong</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-dice-5.svg" width="200"><br>
<sub>Dice &mdash; 5</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-morse-SOS.svg" width="200"><br>
<sub>Morse &mdash; SOS</sub>
</td>
</tr>
<tr>
<td align="center">
<img src="docs/showcase/showcase-battery-75.svg" width="200"><br>
<sub>Battery &mdash; 75%</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-cpu-60.svg" width="200"><br>
<sub>CPU &mdash; 60%</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-progress-60.svg" width="200"><br>
<sub>Progress &mdash; 60%</sub>
</td>
<td align="center">
<img src="docs/showcase/showcase-nothing-logo.svg" width="200"><br>
<sub>Nothing Logo</sub>
</td>
</tr>
</table>

</div>

---

## The Circular Grid

<div align="center">
<img src="glyph-svg/nothing-glyph-blank.svg" width="400" alt="Nothing Glyph Blank Grid">
</div>

The Nothing Phone (4a) Pro uses a 13x13 logical grid, but only 137 of the 169 positions have physical LEDs. The remaining 32 cells at the four corners are dead &mdash; they fall outside the circular PCB mask.

Each LED is addressed by a **physical index** (0-136) that runs sequentially through the grid, skipping dead cells. The kernel driver in `leds_aw20144` handles the 169-to-137 mapping internally when the Nothing SDK sends a full 13x13 array. GlyphCLI bypasses this and writes the 137 physical values directly.

The full coordinate map with pixel positions, row/column assignments, and physical indices is available in [`glyph-svg/nothing-glyph-map.json`](glyph-svg/nothing-glyph-map.json).

---

## How It Works

The Glyph LED matrix is driven by an **AW20144** LED controller from LITEON, connected via I2C at bus 0, address `0x0020`. The kernel module `leds_aw20144` exposes the following sysfs interface at `/sys/class/leds/matrix-leds/`:

| File | Purpose |
|:--|:--|
| `frame_brightness` | Write 137 space-separated values (0-4095), one per physical LED |
| `brightness` | Global brightness (0-255) |
| `single_brightness` | Set one LED: write `"index value"` |
| `operating_mode` | Power on (`1`) / off (`0`) |
| `effect` | Firmware effects (e.g. `aw20144_all_rgb_on.bin`) |
| `imax` | Maximum current control (0-15) |

### Architecture

```
Nothing SDK Path:
  App  -->  GlyphMatrixManager  -->  IGlyphService (AIDL)  -->  NtGlyphServiceImpl  -->  sysfs
                                      com.nothing.ketchum

GlyphCLI Path:
  Shell  --------->  sysfs (direct, no middleware)
```

Nothing's SDK (`com.nothing.ketchum`) sends a 13x13 (169-element) brightness array through the `IGlyphService` AIDL interface. The service writes to the AW20144 kernel driver, which maps the 169 logical pixels to 137 physical LEDs. GlyphCLI skips all of that and writes the 137 values directly via sysfs.

---

## Web Control Panel

Start the web server:

```bash
su -c glyph server start
```

The server binds to `0.0.0.0:8080` using `toybox nc` and serves a self-contained HTML panel. Access it from any browser on the same network at `http://<phone-ip>:8080`.

### REST API

| Method | Endpoint | Body | Description |
|:--|:--|:--|:--|
| GET | `/api/status` | &mdash; | Returns JSON with mode, brightness, frame, battery, CPU, RAM, temp, daemon status |
| POST | `/api/cmd` | `{"cmd":"...", "args":"..."}` | Execute any glyph command |
| POST | `/api/pixel` | `{"led": N, "brightness": V}` | Set a single LED |
| POST | `/api/frame` | `{"frame": [v0, v1, ...v136]}` | Write a full 137-value frame |

The web panel provides a visual 13x13 grid where you can tap individual LEDs, launch animations, view system stats, and control the daemon &mdash; all from your browser.

---

## Reverse Engineering Notes

The AW20144 LED controller was discovered by probing a rooted Nothing Phone (4a) Pro:

- The `aw882xx` entries in logcat are the audio smart PA (speaker amplifier), not LEDs
- The `aw86927` is the haptic motor driver
- The actual LED driver is `aw20144` at I2C-0 address `0x0020`
- Chip ID reads as `0x74`, hardware version T0, manufacturer LITEON
- Decompiled `GlyphNotification.apk` and traced through the `com.nothing.ketchum` SDK
- Device model `A069P` maps to SDK codename `25111p` (internal name: FroggerPro)
- The SDK uses 12-bit brightness values (0-4095) per pixel
- `frame_num 137` in `dmesg` confirmed the physical LED count
- The 13x13 to 137 mapping is handled in the kernel driver, not in userspace
- The red indicator LED is on a separate PMIC controller at `/sys/class/leds/red` with hardware timer blink support

---

## Contributing

**Adding new patterns:** Write a new `cmd_<name>` function in `system/bin/glyph`. Use `fb_clear`, `fb_set_led`, `fb_set_pixel`, and `fb_flush` to manipulate the framebuffer. For animations, add a `trap 'cmd_off; exit 0' INT TERM` and loop with `_sleep_ms`.

**SVG testing on desktop:** The [`glyph-svg/nothing-glyph-blank.svg`](glyph-svg/nothing-glyph-blank.svg) template can be used to preview patterns without a phone. Each `<rect>` has `data-index`, `data-row`, and `data-col` attributes for programmatic control. Run `python3 generate_readme_assets.py` to regenerate all showcase SVGs after making changes.

**Web panel:** Edit `system/etc/glyph-web/panel.html` for the web interface. It is a single self-contained HTML file with inline CSS and JavaScript.

---

## License

MIT

---

<div align="center">
<sub>Built by <a href="https://github.com/mahdi-salmanzade">Mahdi Salmanzade</a> &mdash; reverse-engineered from bare metal</sub>
</div>
