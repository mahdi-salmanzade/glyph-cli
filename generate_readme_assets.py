#!/usr/bin/env python3
"""
generate_readme_assets.py — Generate showcase SVGs for the GlyphCLI README.

Reads the blank SVG template (glyph-svg/nothing-glyph-blank.svg), computes
per-LED brightness for 24 different showcases, and writes the results to
docs/showcase/.

Nothing Phone (4a) Pro — 137 LEDs in a circular 13x13 grid, 12-bit PWM (0-4095).
"""

import math
import os
import re
import random
import shutil

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = os.path.join(BASE_DIR, "glyph-svg", "nothing-glyph-blank.svg")
LOGO_PATH = os.path.join(BASE_DIR, "glyph-svg", "nothing-glyph.svg")
SHOWCASE_DIR = os.path.join(BASE_DIR, "docs", "showcase")

NUM_LEDS = 137
MAX_B = 4095

# ---------------------------------------------------------------------------
# Grid mapping — circular 13x13 mask
# ---------------------------------------------------------------------------
ROW_WIDTHS = [5, 9, 11, 11, 13, 13, 13, 13, 13, 11, 11, 9, 5]
ROW_COL_START = [4, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 4]
ROW_OFFSETS = []
_off = 0
for w in ROW_WIDTHS:
    ROW_OFFSETS.append(_off)
    _off += w

# Pre-compute bidirectional maps
_INDEX_TO_RC: dict[int, tuple[int, int]] = {}
_RC_TO_INDEX: dict[tuple[int, int], int] = {}
for row in range(13):
    cs = ROW_COL_START[row]
    for i in range(ROW_WIDTHS[row]):
        col = cs + i
        idx = ROW_OFFSETS[row] + i
        _INDEX_TO_RC[idx] = (row, col)
        _RC_TO_INDEX[(row, col)] = idx


def rc2led(row: int, col: int) -> int:
    """Convert grid (row, col) to physical LED index, or -1 if dead."""
    return _RC_TO_INDEX.get((row, col), -1)


def led2rc(index: int) -> tuple[int, int]:
    """Convert physical LED index to (row, col)."""
    return _INDEX_TO_RC.get(index, (-1, -1))


# ---------------------------------------------------------------------------
# 5x7 bitmap font
# ---------------------------------------------------------------------------
FONT: dict[str, list[int]] = {
    '0': [0x3E, 0x51, 0x49, 0x45, 0x3E],
    '1': [0x00, 0x42, 0x7F, 0x40, 0x00],
    '2': [0x42, 0x61, 0x51, 0x49, 0x46],
    '3': [0x21, 0x41, 0x45, 0x4B, 0x31],
    '4': [0x18, 0x14, 0x12, 0x7F, 0x10],
    '5': [0x27, 0x45, 0x45, 0x45, 0x39],
    '6': [0x3C, 0x4A, 0x49, 0x49, 0x30],
    '7': [0x01, 0x71, 0x09, 0x05, 0x03],
    '8': [0x36, 0x49, 0x49, 0x49, 0x36],
    '9': [0x06, 0x49, 0x49, 0x29, 0x1E],
    'A': [0x7E, 0x11, 0x11, 0x11, 0x7E],
    'B': [0x7F, 0x49, 0x49, 0x49, 0x36],
    'C': [0x3E, 0x41, 0x41, 0x41, 0x22],
    'D': [0x7F, 0x41, 0x41, 0x22, 0x1C],
    'E': [0x7F, 0x49, 0x49, 0x49, 0x41],
    'F': [0x7F, 0x09, 0x09, 0x01, 0x01],
    'G': [0x3E, 0x41, 0x41, 0x51, 0x32],
    'H': [0x7F, 0x08, 0x08, 0x08, 0x7F],
    'I': [0x00, 0x41, 0x7F, 0x41, 0x00],
    'J': [0x20, 0x40, 0x41, 0x3F, 0x01],
    'K': [0x7F, 0x08, 0x14, 0x22, 0x41],
    'L': [0x7F, 0x40, 0x40, 0x40, 0x40],
    'M': [0x7F, 0x02, 0x04, 0x02, 0x7F],
    'N': [0x7F, 0x04, 0x08, 0x10, 0x7F],
    'O': [0x3E, 0x41, 0x41, 0x41, 0x3E],
    'P': [0x7F, 0x09, 0x09, 0x09, 0x06],
    'Q': [0x3E, 0x41, 0x51, 0x21, 0x5E],
    'R': [0x7F, 0x09, 0x19, 0x29, 0x46],
    'S': [0x46, 0x49, 0x49, 0x49, 0x31],
    'T': [0x01, 0x01, 0x7F, 0x01, 0x01],
    'U': [0x3F, 0x40, 0x40, 0x40, 0x3F],
    'V': [0x1F, 0x20, 0x40, 0x20, 0x1F],
    'W': [0x3F, 0x40, 0x38, 0x40, 0x3F],
    'X': [0x63, 0x14, 0x08, 0x14, 0x63],
    'Y': [0x07, 0x08, 0x70, 0x08, 0x07],
    'Z': [0x61, 0x51, 0x49, 0x45, 0x43],
    ':': [0x00, 0x36, 0x36, 0x00, 0x00],
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00],
}


def render_text(text: str) -> dict[int, int]:
    """Render text onto the grid using the 5x7 bitmap font.

    Characters are placed at rows 3-9 (7 rows), each character is
    5 columns wide + 1 space column.  The text block is horizontally
    centered on the 13-column grid.

    Returns a dict mapping LED physical index -> brightness (0-4095).
    """
    text = text.upper()
    # Build the pixel bitmap for the full string
    char_width = 6  # 5 data + 1 space
    total_px_width = len(text) * char_width - 1  # no trailing space
    if total_px_width < 0:
        total_px_width = 0

    # Center horizontally
    start_col = (13 - total_px_width) // 2

    brightness: dict[int, int] = {}
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[' '])
        col_offset = start_col + ci * char_width
        for gc in range(5):
            col = col_offset + gc
            if col < 0 or col > 12:
                continue
            col_data = glyph[gc]
            for gr in range(7):
                if col_data & (1 << gr):
                    row = 3 + gr
                    if row > 12:
                        continue
                    led = rc2led(row, col)
                    if led >= 0:
                        brightness[led] = MAX_B
    return brightness


# ---------------------------------------------------------------------------
# 3x5 compact bitmap font — variable-width, 5 rows tall
# ---------------------------------------------------------------------------
# Each glyph is a list of column bitmasks (bit 0 = top row, bit 4 = bottom).
# Width = len(glyph).  Digits are 3 cols, colon is 1 col.
FONT_COMPACT: dict[str, list[int]] = {
    '0': [0x1F, 0x11, 0x1F],
    '1': [0x12, 0x1F, 0x10],
    '2': [0x1D, 0x15, 0x17],
    '3': [0x15, 0x15, 0x1F],
    '4': [0x07, 0x04, 0x1F],
    '5': [0x17, 0x15, 0x1D],
    '6': [0x1F, 0x15, 0x1D],
    '7': [0x01, 0x01, 0x1F],
    '8': [0x1F, 0x15, 0x1F],
    '9': [0x17, 0x15, 0x1F],
    ':': [0x0A],
    ' ': [0x00],
}


def render_text_compact(text: str, start_row: int = 4) -> dict[int, int]:
    """Render text using the 3x5 compact font on specified rows.

    Characters are placed consecutively with no inter-character spacing
    and centered horizontally on the 13-column grid.
    Rows 4-8 (the widest) have all 13 columns available.

    Returns a dict mapping LED physical index -> brightness (0-4095).
    """
    glyphs = [FONT_COMPACT.get(ch, FONT_COMPACT[' ']) for ch in text]
    total_width = sum(len(g) for g in glyphs)
    start_col = (13 - total_width) // 2

    brightness: dict[int, int] = {}
    col = start_col
    for glyph in glyphs:
        for gc, col_data in enumerate(glyph):
            c = col + gc
            if c < 0 or c > 12:
                continue
            for gr in range(5):
                if col_data & (1 << gr):
                    row = start_row + gr
                    if row > 12:
                        continue
                    led = rc2led(row, c)
                    if led >= 0:
                        brightness[led] = MAX_B
        col += len(glyph)
    return brightness


# ---------------------------------------------------------------------------
# SVG template loading and manipulation
# ---------------------------------------------------------------------------
def load_template() -> str:
    """Read the blank SVG template as text."""
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return f.read()


def apply_brightness(svg_template: str, led_brightness: dict[int, int]) -> str:
    """Apply per-LED brightness to the SVG template.

    Brightness is conveyed purely via fill color — no opacity.
    Brightness 1-4095 maps to fill #555555-#f4f4f4.
    LEDs not in the dict (or brightness 0) stay off at #1a1d25.
    """
    # Replace the style block to remove .on/.off class rules
    new_style = (
        '<style>\n'
        '    .bg { fill: #000000; }\n'
        '    .led { shape-rendering: geometricPrecision; }\n'
        '  </style>'
    )
    svg = re.sub(
        r'<style>.*?</style>',
        new_style,
        svg_template,
        flags=re.DOTALL,
    )

    # For each LED rect, set fill color directly
    def _replace_rect(match: re.Match) -> str:
        full = match.group(0)
        idx_m = re.search(r'data-index="(\d+)"', full)
        if idx_m is None:
            return full
        idx = int(idx_m.group(1))
        b = led_brightness.get(idx, 0)

        if b > 0:
            # Map brightness 1-4095 to fill #555555-#f4f4f4
            t = b / MAX_B
            lo, hi = 0x55, 0xF4
            val = int(lo + (hi - lo) * t)
            val = max(lo, min(hi, val))
            fill = f"#{val:02x}{val:02x}{val:02x}"
            cls = "led on"
        else:
            fill = "#1a1d25"
            cls = "led off"

        # Update class
        full = re.sub(r'class="[^"]*"', f'class="{cls}"', full)
        # Update or add inline fill
        if 'fill="' in full:
            full = re.sub(r'fill="[^"]*"', f'fill="{fill}"', full)
        else:
            full = full.replace('/>', f' fill="{fill}"/>')
        # Remove any existing opacity attribute
        full = re.sub(r'\s*opacity="[^"]*"', '', full)

        return full

    svg = re.sub(r'<rect\s+id="led-\d+"[^/]*/>', _replace_rect, svg)
    return svg


def save_svg(svg_string: str, filename: str) -> None:
    """Save SVG string to docs/showcase/."""
    os.makedirs(SHOWCASE_DIR, exist_ok=True)
    path = os.path.join(SHOWCASE_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg_string)
    print(f"  -> {path}")


# ---------------------------------------------------------------------------
# Showcase generators
# ---------------------------------------------------------------------------

def showcase_fill() -> dict[int, int]:
    """All 137 LEDs at full brightness."""
    return {i: MAX_B for i in range(NUM_LEDS)}


def showcase_gradient() -> dict[int, int]:
    """Linear ramp from 0 to 4095 across indices 0-136."""
    return {i: int(MAX_B * i / (NUM_LEDS - 1)) for i in range(NUM_LEDS)}


def showcase_snake() -> dict[int, int]:
    """Indices 60-71 lit with gradient (71=full, 60=dim)."""
    br: dict[int, int] = {}
    for i in range(60, 72):
        t = (i - 60) / 11.0
        br[i] = int(400 + (MAX_B - 400) * t)
    return br


def showcase_wave() -> dict[int, int]:
    """Sinusoidal brightness across all LEDs."""
    return {
        i: int(2048 + 2047 * math.sin(i * 2 * math.pi / 20))
        for i in range(NUM_LEDS)
    }


def showcase_breathe() -> dict[int, int]:
    """All LEDs at 60% brightness (2457)."""
    return {i: 2457 for i in range(NUM_LEDS)}


def showcase_rain() -> dict[int, int]:
    """For each column, pick random start row, light 3-4 LEDs downward."""
    random.seed(42)  # deterministic
    br: dict[int, int] = {}
    for col in range(13):
        start_row = random.randint(0, 9)
        trail_len = random.randint(3, 4)
        for offset in range(trail_len):
            row = start_row + offset
            if row > 12:
                break
            led = rc2led(row, col)
            if led >= 0:
                # Head is brightest, tail dims
                t = 1.0 - (offset / trail_len)
                br[led] = int(MAX_B * t)
    return br


def showcase_print_hi() -> dict[int, int]:
    """Render 'HI' centered using the bitmap font."""
    return render_text("HI")


def showcase_number_42() -> dict[int, int]:
    """Render '42' centered using the bitmap font."""
    return render_text("42")


def showcase_clock_digital() -> dict[int, int]:
    """Render '12:30' using compact 3x5 font on rows 4-8 (full-width rows)."""
    return render_text_compact("12:30", start_row=4)


def showcase_clock_analog() -> dict[int, int]:
    """Analog clock face.

    - Center dot at (6,6)
    - Hour markers at 12 positions on radius ~5.5
    - Hour hand dot (inner ring r=3) pointing to 10 o'clock
    - Minute hand dot (outer ring r=5) at 6 o'clock position
    """
    br: dict[int, int] = {}
    cx, cy = 6, 6

    # Center dot
    led = rc2led(cy, cx)
    if led >= 0:
        br[led] = MAX_B

    # Hour markers at 12 positions (clock: 12 at top)
    for h in range(12):
        angle = math.radians(h * 30 - 90)  # 12 o'clock = -90 deg
        r = 5.5
        mr = int(round(cy + r * math.sin(angle)))
        mc = int(round(cx + r * math.cos(angle)))
        led = rc2led(mr, mc)
        if led >= 0:
            br[led] = 1200  # dim markers

    # Hour hand at 10 o'clock (300 degrees from 3-o'clock, or -90 + 10*30 = 210 deg from east)
    angle_10 = math.radians(10 * 30 - 90)
    hr = int(round(cy + 3 * math.sin(angle_10)))
    hc = int(round(cx + 3 * math.cos(angle_10)))
    led = rc2led(hr, hc)
    if led >= 0:
        br[led] = MAX_B

    # Minute hand at 6 o'clock (180 deg from north = 90 deg from east)
    angle_6 = math.radians(6 * 30 - 90)
    mr = int(round(cy + 5 * math.sin(angle_6)))
    mc = int(round(cx + 5 * math.cos(angle_6)))
    led = rc2led(mr, mc)
    if led >= 0:
        br[led] = MAX_B

    return br


def showcase_gameoflife() -> dict[int, int]:
    """Glider at (2,2) and blinker at (7,7).

    Glider: (0,1),(1,2),(2,0),(2,1),(2,2) offset to (2,2)
    Blinker: (7,7),(7,8),(7,9)
    """
    cells = set()
    # Glider at offset (2,2): add (row_off, col_off) to each cell
    for dr, dc in [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]:
        cells.add((2 + dr, 2 + dc))
    # Blinker
    for pos in [(7, 7), (7, 8), (7, 9)]:
        cells.add(pos)

    br: dict[int, int] = {}
    for r, c in cells:
        led = rc2led(r, c)
        if led >= 0:
            br[led] = MAX_B
    return br


def showcase_pong() -> dict[int, int]:
    """Pong game state.

    Left paddle: col 0, rows 4-8
    Right paddle: col 12, rows 5-9
    Ball at (6,6)
    """
    br: dict[int, int] = {}
    # Left paddle
    for row in range(4, 9):
        led = rc2led(row, 0)
        if led >= 0:
            br[led] = MAX_B
    # Right paddle
    for row in range(5, 10):
        led = rc2led(row, 12)
        if led >= 0:
            br[led] = MAX_B
    # Ball
    led = rc2led(6, 6)
    if led >= 0:
        br[led] = MAX_B
    return br


def showcase_dice_5() -> dict[int, int]:
    """Die showing 5: center + four corners."""
    positions = [(6, 6), (4, 4), (4, 8), (8, 4), (8, 8)]
    br: dict[int, int] = {}
    for r, c in positions:
        led = rc2led(r, c)
        if led >= 0:
            br[led] = MAX_B
    return br


def showcase_fireworks() -> dict[int, int]:
    """Radial burst from center (6,6). Brightness = 4095 * (1 - dist/7)."""
    cx, cy = 6, 6
    br: dict[int, int] = {}
    for i in range(NUM_LEDS):
        r, c = led2rc(i)
        dist = math.sqrt((r - cy) ** 2 + (c - cx) ** 2)
        val = MAX_B * (1.0 - dist / 7.0)
        if val > 0:
            br[i] = int(max(0, val))
    return br


def showcase_heartbeat() -> dict[int, int]:
    """Heart shape using manually placed pixels."""
    heart_pixels = [
        (3, 4), (3, 5), (3, 7), (3, 8),
        (4, 3), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8), (4, 9),
        (5, 3), (5, 4), (5, 5), (5, 6), (5, 7), (5, 8), (5, 9),
        (6, 4), (6, 5), (6, 6), (6, 7), (6, 8),
        (7, 5), (7, 6), (7, 7),
        (8, 6),
    ]
    br: dict[int, int] = {}
    for r, c in heart_pixels:
        led = rc2led(r, c)
        if led >= 0:
            br[led] = MAX_B
    return br


def showcase_morse_sos() -> dict[int, int]:
    """First 3 LEDs at full brightness (three dits)."""
    return {0: MAX_B, 1: MAX_B, 2: MAX_B}


def showcase_battery_75() -> dict[int, int]:
    """First 103 LEDs (75% of 137) at full, rest off."""
    count = int(NUM_LEDS * 0.75)  # 102.75 -> 102
    return {i: MAX_B for i in range(count + 1)}  # 103 LEDs


def showcase_cpu_60() -> dict[int, int]:
    """12 dots at radius 4 (middle ring), first 7 bright (60%), rest dim."""
    cx, cy = 6, 6
    br: dict[int, int] = {}
    dots = []
    for h in range(12):
        angle = math.radians(h * 30 - 90)
        r = 4
        mr = int(round(cy + r * math.sin(angle)))
        mc = int(round(cx + r * math.cos(angle)))
        led = rc2led(mr, mc)
        if led >= 0:
            dots.append((h, led))

    for h, led in dots:
        if h < 7:
            br[led] = int(MAX_B * 0.6)
        else:
            br[led] = 400
    return br


def showcase_equalizer() -> dict[int, int]:
    """13 columns with varying heights, filling from bottom upward."""
    heights = [5, 8, 11, 9, 13, 10, 7, 12, 8, 6, 10, 7, 4]
    br: dict[int, int] = {}
    for col in range(13):
        h = heights[col]
        for offset in range(h):
            row = 12 - offset  # bottom to top
            led = rc2led(row, col)
            if led >= 0:
                # Gradient: bottom = dim, top of bar = bright
                t = offset / max(h - 1, 1)
                br[led] = int(800 + (MAX_B - 800) * t)
    return br


def showcase_rings() -> dict[int, int]:
    """Concentric rings by Chebyshev distance from center."""
    cx, cy = 6, 6
    ring_brightness = {0: 4095, 1: 3000, 2: 2000, 3: 1000}
    default_br = 400
    br: dict[int, int] = {}
    for i in range(NUM_LEDS):
        r, c = led2rc(i)
        dist = max(abs(r - cy), abs(c - cx))
        br[i] = ring_brightness.get(dist, default_br)
    return br


def showcase_progress_60() -> dict[int, int]:
    """LED indices 0 to 82 (60%) lit."""
    count = int(NUM_LEDS * 0.60)  # 82.2 -> 82
    return {i: MAX_B for i in range(count + 1)}


def showcase_alternate() -> dict[int, int]:
    """Even indices on, odd off."""
    return {i: MAX_B for i in range(NUM_LEDS) if i % 2 == 0}


def showcase_spiral() -> dict[int, int]:
    """Serpentine traversal: even rows L->R, odd rows R->L.

    Brightness fades from 4095 to 400 across the path.
    """
    path: list[int] = []
    for row in range(13):
        cs = ROW_COL_START[row]
        w = ROW_WIDTHS[row]
        cols = list(range(cs, cs + w))
        if row % 2 == 1:
            cols = cols[::-1]
        for col in cols:
            led = rc2led(row, col)
            if led >= 0:
                path.append(led)

    br: dict[int, int] = {}
    n = len(path)
    for step, led in enumerate(path):
        t = step / max(n - 1, 1)
        br[led] = int(MAX_B - (MAX_B - 400) * t)
    return br


# ---------------------------------------------------------------------------
# Main — generate all showcases
# ---------------------------------------------------------------------------

SHOWCASES: list[tuple[str, object]] = [
    ("showcase-fill.svg", showcase_fill),
    ("showcase-gradient.svg", showcase_gradient),
    ("showcase-snake.svg", showcase_snake),
    ("showcase-wave.svg", showcase_wave),
    ("showcase-breathe.svg", showcase_breathe),
    ("showcase-rain.svg", showcase_rain),
    ("showcase-print-HI.svg", showcase_print_hi),
    ("showcase-number-42.svg", showcase_number_42),
    ("showcase-clock-digital.svg", showcase_clock_digital),
    ("showcase-clock-analog.svg", showcase_clock_analog),
    ("showcase-gameoflife.svg", showcase_gameoflife),
    ("showcase-pong.svg", showcase_pong),
    ("showcase-dice-5.svg", showcase_dice_5),
    ("showcase-fireworks.svg", showcase_fireworks),
    ("showcase-heartbeat.svg", showcase_heartbeat),
    ("showcase-morse-SOS.svg", showcase_morse_sos),
    ("showcase-battery-75.svg", showcase_battery_75),
    ("showcase-cpu-60.svg", showcase_cpu_60),
    ("showcase-equalizer.svg", showcase_equalizer),
    ("showcase-rings.svg", showcase_rings),
    ("showcase-progress-60.svg", showcase_progress_60),
    ("showcase-alternate.svg", showcase_alternate),
    ("showcase-spiral.svg", showcase_spiral),
]


def main() -> None:
    os.makedirs(SHOWCASE_DIR, exist_ok=True)
    template = load_template()

    print(f"Generating {len(SHOWCASES) + 1} showcase SVGs...")
    print(f"  Template: {TEMPLATE_PATH}")
    print(f"  Output:   {SHOWCASE_DIR}/")
    print()

    for filename, gen_fn in SHOWCASES:
        print(f"  [{filename}]")
        brightness = gen_fn()
        svg = apply_brightness(template, brightness)
        save_svg(svg, filename)

    # showcase-nothing-logo.svg — copy the logo SVG
    print("  [showcase-nothing-logo.svg]")
    logo_dest = os.path.join(SHOWCASE_DIR, "showcase-nothing-logo.svg")
    shutil.copy2(LOGO_PATH, logo_dest)
    print(f"  -> {logo_dest}")

    print()
    print(f"Done. {len(SHOWCASES) + 1} files written to {SHOWCASE_DIR}/")


if __name__ == "__main__":
    main()
