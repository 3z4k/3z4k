#!/usr/bin/env python3
"""Render a Tertil-style dot-matrix hero banner (animated GIF + static PNG)."""

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"

# Canvas & grid geometry (matching TertilDotMatrix pitch=12)
WIDTH, HEIGHT = 1120, 480
SCALE = 2  # 2x supersampling for crisp anti-aliased dots
PITCH = 12
COLS = 91
ROWS = 39
OFFSET_X = (WIDTH - (COLS - 1) * PITCH) / 2.0
OFFSET_Y = (HEIGHT - (ROWS - 1) * PITCH) / 2.0

BG_RGB = np.array([5.0, 5.0, 5.0], dtype=np.float32)  # #050505
WHITE_RGB = np.array([244.0, 244.0, 245.0], dtype=np.float32)  # #f4f4f5
GREEN_RGB = np.array([74.0, 222.0, 128.0], dtype=np.float32)  # #4ade80

FONT_PATHS = (
    Path("/System/Library/Fonts/Menlo.ttc"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
)
FONT_PATH = next((p for p in FONT_PATHS if p.exists()), None)

# Chunky 6x8 bold dot-matrix glyphs (2-dot vertical stems for solid LED/Tertil weight)
GLYPHS = {
    "K": [
        "110011",
        "110110",
        "111100",
        "111000",
        "111100",
        "110110",
        "110011",
        "110011",
    ],
    "A": [
        "011110",
        "110011",
        "110011",
        "111111",
        "111111",
        "110011",
        "110011",
        "110011",
    ],
    "Z": [
        "111111",
        "111111",
        "000110",
        "001100",
        "011000",
        "110000",
        "111111",
        "111111",
    ],
    "E": [
        "111111",
        "111111",
        "110000",
        "111110",
        "111110",
        "110000",
        "111111",
        "111111",
    ],
    "Y": [
        "110011",
        "110011",
        "110011",
        "011110",
        "001100",
        "001100",
        "001100",
        "001100",
    ],
    "L": [
        "110000",
        "110000",
        "110000",
        "110000",
        "110000",
        "110000",
        "111111",
        "111111",
    ],
    "N": [
        "110011",
        "111011",
        "111011",
        "110111",
        "110111",
        "110011",
        "110011",
        "110011",
    ],
    " ": [
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
    ],
}


def ridge(points: list[tuple[float, float]], x: float) -> float:
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return points[-1][1]


def build_grid() -> tuple[np.ndarray, np.ndarray, tuple[float, float]]:
    """Return (kinds[ROWS, COLS], shade[ROWS, COLS], shockwave_origin_xy).
    kinds:
      0 = idle background dot
      1 = bright white dot (#f4f4f5)
      2 = emerald green dot (#4ade80) with soft glow halo
      3 = depth-shaded white mountain body dot
      4 = depth-shaded emerald mountain body dot
    """
    kinds = np.zeros((ROWS, COLS), dtype=np.uint8)
    shade = np.zeros((ROWS, COLS), dtype=np.float32)

    # 1. Layered Himalayan mountain ridgeline in the lower half (rows 19..35)
    rear_peaks = [
        (0, 32.0), (8, 28.0), (15, 31.0), (24, 21.5), (33, 30.0),
        (41, 25.0), (49, 31.0), (59, 19.0), (69, 30.0), (77, 23.5),
        (85, 31.0), (90, 28.0),
    ]
    front_peaks = [
        (0, 34.0), (11, 29.5), (20, 34.0), (32, 26.5), (44, 34.0),
        (54, 25.5), (65, 34.0), (76, 28.5), (86, 34.0), (90, 32.0),
    ]

    max_row = ROWS - 3  # keep bottom margin clean for quiet taglines
    for c in range(COLS):
        rh = ridge(rear_peaks, c)
        fh = ridge(front_peaks, c)
        for r in range(max_row):
            # Rear snowy ridge
            if r >= math.floor(rh):
                depth = r - rh
                if depth < 1.2:
                    kinds[r, c] = 1
                    shade[r, c] = 1.0
                else:
                    fade = max(0.0, 1.0 - depth / 8.5)
                    if fade > 0.08:
                        kinds[r, c] = 3
                        shade[r, c] = fade

            # Front emerald ridge occludes rear ridge
            if r >= math.floor(fh):
                fdepth = r - fh
                if fdepth < 1.15:
                    kinds[r, c] = 2
                    shade[r, c] = 1.0
                else:
                    ffade = max(0.0, 1.0 - fdepth / 7.0)
                    if ffade > 0.08:
                        kinds[r, c] = 4
                        shade[r, c] = ffade
                    else:
                        kinds[r, c] = 0
                        shade[r, c] = 0.0

    # Tallest summit emerald beacon (col=59, row=19)
    summit_col, summit_row = 59, 19
    kinds[summit_row - 1, summit_col] = 2
    kinds[summit_row, summit_col] = 2

    # 2. Bold dot-matrix typography: "KAZE KYLAN" centered at rows 6..13
    text_str = "KAZE KYLAN"
    gap = 2  # 2-col spacing between letters for crisp readability
    total_w = sum(len(GLYPHS[ch][0]) for ch in text_str) + gap * (len(text_str) - 1)
    start_col = (COLS - total_w) // 2
    start_row = 6

    cursor_c = start_col
    for idx, ch in enumerate(text_str):
        glyph = GLYPHS[ch]
        dot_kind = 1 if idx < 4 else 2  # KAZE in crisp white, KYLAN in glowing emerald
        for gr, row_str in enumerate(glyph):
            for gc, bit in enumerate(row_str):
                if bit == "1":
                    kinds[start_row + gr, cursor_c + gc] = dot_kind
                    shade[start_row + gr, cursor_c + gc] = 1.0
        cursor_c += len(glyph[0]) + gap

    origin_x = OFFSET_X + summit_col * PITCH
    origin_y = OFFSET_Y + summit_row * PITCH
    return kinds, shade, (origin_x, origin_y)


def build_hud_overlay() -> Image.Image:
    """Create a transparent RGBA overlay with subtle border, top specular edge, and minimal HUD text."""
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Subtle rounded border matching Tertil smoked glass frame
    d.rounded_rectangle(
        (0, 0, WIDTH - 1, HEIGHT - 1),
        radius=20,
        outline=(255, 255, 255, 30),
        width=1,
    )

    # Top specular refraction highlight (transparent -> white/35 -> transparent)
    for x in range(80, WIDTH - 80):
        u = (x - 80) / (WIDTH - 160)
        alpha = int(88 * math.sin(u * math.pi) ** 1.6)
        overlay.putpixel((x, 1), (255, 255, 255, alpha))

    if FONT_PATH is not None:
        f_hud = ImageFont.truetype(str(FONT_PATH), 12)
        muted = (113, 113, 122, 215)   # zinc-500
        bright = (161, 161, 170, 235)  # zinc-400

        # Top-left status indicator
        d.ellipse((24, 21, 30, 27), fill=(74, 222, 128, 245))
        d.text((38, 17), "3z4k", font=f_hud, fill=bright)

        # Top-right coordinates
        d.text((WIDTH - 24, 17), "27.7172° N, 85.3240° E", font=f_hud, fill=muted, anchor="ra")

        # Bottom quiet taglines
        d.text((24, HEIGHT - 28), "quietly making things.", font=f_hud, fill=muted)
        d.text((WIDTH - 24, HEIGHT - 28), "from nepal, with curiosity.", font=f_hud, fill=muted, anchor="ra")

    return overlay


def render_frame(
    kinds: np.ndarray,
    shade: np.ndarray,
    origin: tuple[float, float],
    phase: float,
    wave_progress: float,
    hud: Image.Image,
) -> Image.Image:
    """Render one frame at 2x supersampling using fast numpy compositing."""
    w2, h2 = WIDTH * SCALE, HEIGHT * SCALE
    canvas = np.empty((h2, w2, 3), dtype=np.float32)
    canvas[:, :] = BG_RGB

    ox, oy = origin

    # Shockwave expanding ring from summit peak (active 0.0 -> 0.80, brief rest before loop)
    wave_active = wave_progress < 0.80
    if wave_active:
        wn = wave_progress / 0.80
        ring_r = wn * 780.0
        wave_fade = max(0.0, 1.0 - wn) * min(1.0, wn * 8.0)
    else:
        ring_r = -1000.0
        wave_fade = 0.0

    def stamp_disk(cx: float, cy: float, radius: float, color: np.ndarray, alpha: float, soft: float = 1.1):
        if alpha <= 0.004 or radius <= 0.1:
            return
        cx2 = cx * SCALE
        cy2 = cy * SCALE
        r2 = radius * SCALE
        pad = int(math.ceil(r2 + soft + 1))
        x0 = max(0, int(math.floor(cx2)) - pad)
        x1 = min(w2, int(math.ceil(cx2)) + pad + 1)
        y0 = max(0, int(math.floor(cy2)) - pad)
        y1 = min(h2, int(math.ceil(cy2)) + pad + 1)
        if x0 >= x1 or y0 >= y1:
            return
        xs = np.arange(x0, x1, dtype=np.float32) - cx2
        ys = np.arange(y0, y1, dtype=np.float32) - cy2
        dist = np.hypot(xs[None, :], ys[:, None])
        cov = np.clip((r2 + soft * 0.5 - dist) / soft, 0.0, 1.0) * alpha
        region = canvas[y0:y1, x0:x1]
        canvas[y0:y1, x0:x1] = region * (1.0 - cov[:, :, None]) + color[None, None, :] * cov[:, :, None]

    for row in range(ROWS):
        y = OFFSET_Y + row * PITCH
        for col in range(COLS):
            x = OFFSET_X + col * PITCH
            kind = int(kinds[row, col])

            # Diagonal shimmer wave (exact TertilDotMatrix formula)
            shimmer = math.sin(phase - (col + row) * 0.16) * 0.5 + 0.5

            # Shockwave ring energy
            wave_energy = 0.0
            if wave_active:
                dist = math.hypot(x - ox, y - oy)
                band = abs(dist - ring_r)
                if band < 54.0:
                    wave_energy = (1.0 - band / 54.0) * wave_fade

            if kind == 0:
                alpha = 0.075 + wave_energy * 0.54
                r = PITCH * (0.10 + wave_energy * 0.105)
                if wave_energy > 0.07:
                    stamp_disk(x, y, r, GREEN_RGB, min(0.90, alpha))
                else:
                    stamp_disk(x, y, r, WHITE_RGB, alpha)
            elif kind == 3:
                # Depth-shaded snowy mountain body
                s = float(shade[row, col])
                alpha = 0.08 + s * (0.30 + shimmer * 0.08) + wave_energy * 0.42
                r = PITCH * (0.11 + s * 0.095 + wave_energy * 0.065)
                color = GREEN_RGB if wave_energy > 0.12 else WHITE_RGB
                stamp_disk(x, y, r, color, min(0.88, alpha))
            elif kind == 4:
                # Depth-shaded emerald front mountain body
                s = float(shade[row, col])
                alpha = 0.08 + s * (0.34 + shimmer * 0.10) + wave_energy * 0.35
                r = PITCH * (0.11 + s * 0.10 + wave_energy * 0.065)
                stamp_disk(x, y, r, GREEN_RGB, min(0.90, alpha))
            elif kind == 1:
                # Primary crisp white dots (#f4f4f5)
                alpha = min(1.0, 0.78 + shimmer * 0.22 + wave_energy * 0.12)
                r = PITCH * (0.26 + shimmer * 0.032 + wave_energy * 0.055)
                stamp_disk(x, y, r, WHITE_RGB, alpha)
            else:
                # Glowing emerald dots (#4ade80) + soft outer halo
                alpha = min(1.0, 0.86 + shimmer * 0.14)
                r = PITCH * (0.27 + shimmer * 0.035 + wave_energy * 0.06)
                halo_alpha = 0.15 + shimmer * 0.08 + wave_energy * 0.22
                stamp_disk(x, y, r + PITCH * 0.18, GREEN_RGB, halo_alpha, soft=3.8)
                stamp_disk(x, y, r, GREEN_RGB, alpha)

    img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
    img = img.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    img = Image.alpha_composite(img.convert("RGBA"), hud).convert("RGB")
    return img


def main() -> None:
    OUT.mkdir(exist_ok=True)
    kinds, shade, origin = build_grid()
    hud = build_hud_overlay()

    n_frames = 60  # 3.0s seamless loop at 20 fps
    frames: list[Image.Image] = []
    for i in range(n_frames):
        u = i / n_frames
        phase = u * 2.0 * math.pi
        frames.append(render_frame(kinds, shade, origin, phase, u, hud))

    # Static reduced-motion poster (mid-wave glow state)
    poster = frames[15]
    poster.save(OUT / "dotmatrix.png", optimize=True)

    # Shared 96-color palette from representative frames
    sample_indices = [0, 12, 24, 36, 48]
    atlas = Image.new("RGB", (WIDTH, HEIGHT * len(sample_indices)))
    for idx, fi in enumerate(sample_indices):
        atlas.paste(frames[fi], (0, idx * HEIGHT))
    palette = atlas.quantize(colors=96, method=Image.Quantize.MEDIANCUT)

    quantized = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    quantized[0].save(
        OUT / "dotmatrix.gif",
        save_all=True,
        append_images=quantized[1:],
        duration=50,  # 20 fps
        loop=0,
        optimize=True,
        disposal=1,
    )

    gif_kb = (OUT / "dotmatrix.gif").stat().st_size // 1024
    png_kb = (OUT / "dotmatrix.png").stat().st_size // 1024
    print(f"Rendered dotmatrix.gif ({gif_kb} KiB, {n_frames} frames @ 20fps) and dotmatrix.png ({png_kb} KiB)")


if __name__ == "__main__":
    main()
