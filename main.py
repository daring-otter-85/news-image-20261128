#!/usr/bin/env python3
"""Render THE DAILY GLOBE front page for Saturday 28 November 2026.

Draws a 1024x576 newspaper front page with Pillow and saves it as
``entry.png``. No network access and no timestamps are involved, so two
runs of this script produce a byte-identical PNG.

Usage:
    python3 main.py
        Writes entry.png next to this script.

    MAKEFUN_OUTPUT_DIR=/some/dir python3 main.py
        Writes entry.png into /some/dir instead. The directory is
        created when it does not exist; when the variable names an
        existing file the script exits with status 1 and a plain
        message instead of a traceback.
"""

import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 576
PAPER = (247, 242, 231)
INK = (17, 17, 17)
ACCENT = (139, 26, 26)
MUTED = (96, 90, 78)
CONTENT_LEFT = 28
CONTENT_RIGHT = 996

DATE_LINE = "SATURDAY, NOVEMBER 28, 2026"
TAGLINE = "THE WORLD IN ONE PAGE"
EDITION = "LATE EDITION"
FOOTER = "Every story on this page was first reported on Saturday 28 November 2026"

LEAD = {
    "kicker": "GULF OF OMAN · THE BLOCKADE",
    "headline": "U.S. FIRES ON SHIP RUNNING IRAN BLOCKADE",
    "deck": (
        "A U.S. aircraft fired precision munitions into the stern of the "
        "Palau-flagged M/V Pacific Archer in the Gulf of Oman, disabling "
        "its propulsion while the crew was left unharmed."
    ),
}

STORIES = [
    {
        "kicker": "TAIPEI · THE ELECTION",
        "headline": "CHIANG WAN-AN RE-ELECTED AS TAIPEI MAYOR",
        "deck": (
            "Chiang Wan-an is re-elected with more than 53% of the vote; "
            "the KMT wins 11 of 22 seats, the DPP 10."
        ),
    },
    {
        "kicker": "KYIV · THE WAR",
        "headline": "RUSSIAN DRONES HIT KYIV AS ZELENSKY QUESTIONS TRUMP",
        "deck": (
            "162 drones launched overnight, 141 intercepted; 10 killed, "
            "55 injured. Zelensky queries Trump calling Putin a "
            "\u201cfriend\u201d."
        ),
    },
    {
        "kicker": "KUNAR · AFGHANISTAN",
        "headline": "BLAST AT AFGHAN SCHOOL KILLS SEVEN, WOUNDS 97",
        "deck": (
            "A blast at a school in Kunar province kills seven people "
            "and wounds 97."
        ),
    },
    {
        "kicker": "U.S. EAST COAST · THE WEATHER",
        "headline": "THANKSGIVING STORM LEAVES A MILLION IN THE DARK",
        "deck": (
            "A nor'easter knocks out power to nearly a million at its "
            "peak and pushes the 100th Macy's parade to Saturday."
        ),
    },
]

SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
]
SERIF_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
SERIF_ITALIC = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
]
SANS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def pick_font(paths, size):
    """Return the first usable TrueType font from paths, else the default."""
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, ValueError):
            continue
    return ImageFont.load_default(size=size)


def load_fonts():
    """Load every typeface the page needs, at its display size."""
    return {
        "masthead": pick_font(SERIF_BOLD, 62),
        "dateline": pick_font(SANS_BOLD, 14),
        "lead_kicker": pick_font(SANS_BOLD, 15),
        "lead_headline": pick_font(SERIF_BOLD, 38),
        "lead_deck": pick_font(SERIF, 18),
        "kicker": pick_font(SANS_BOLD, 12),
        "headline": pick_font(SERIF_BOLD, 22),
        "deck": pick_font(SERIF, 14),
        "footer": pick_font(SERIF_ITALIC, 13),
    }


def wrap(draw, text, font, width):
    """Greedy word wrap; returns lines that each fit inside width."""
    lines = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_centred(draw, lines, font, y, fill, leading):
    """Draw lines centred on the page; return the y below the block."""
    for line in lines:
        draw.text((PAGE_W / 2, y), line, font=font, fill=fill, anchor="ma")
        y += leading
    return y


def rule(draw, y, width=1):
    """A horizontal rule across the content column."""
    draw.line([(CONTENT_LEFT, y), (CONTENT_RIGHT, y)], fill=INK, width=width)


def draw_story(draw, x, y, width, story, fonts):
    """Draw one grid story at (x, y); return the y below the block."""
    draw.text((x, y), story["kicker"], font=fonts["kicker"], fill=ACCENT, anchor="la")
    y += 16
    for line in wrap(draw, story["headline"], fonts["headline"], width):
        draw.text((x, y), line, font=fonts["headline"], fill=INK, anchor="la")
        y += 27
    y += 3
    for line in wrap(draw, story["deck"], fonts["deck"], width):
        draw.text((x, y), line, font=fonts["deck"], fill=INK, anchor="la")
        y += 20
    return y


def render():
    """Build the front page and return it as a Pillow image."""
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)
    fonts = load_fonts()

    draw.rectangle([8, 8, PAGE_W - 9, PAGE_H - 9], outline=INK, width=2)
    draw.rectangle([14, 14, PAGE_W - 15, PAGE_H - 15], outline=INK, width=1)

    draw.text(
        (PAGE_W / 2, 18), "THE DAILY GLOBE",
        font=fonts["masthead"], fill=INK, anchor="ma",
    )

    draw.text((CONTENT_LEFT, 88), DATE_LINE, font=fonts["dateline"], fill=INK, anchor="la")
    draw.text((PAGE_W / 2, 88), TAGLINE, font=fonts["dateline"], fill=MUTED, anchor="ma")
    draw.text((CONTENT_RIGHT, 88), EDITION, font=fonts["dateline"], fill=INK, anchor="ra")

    rule(draw, 108, width=3)
    rule(draw, 113, width=1)

    y = 122
    y = draw_centred(draw, [LEAD["kicker"]], fonts["lead_kicker"], y, ACCENT, 19)
    y += 6
    y = draw_centred(
        draw, wrap(draw, LEAD["headline"], fonts["lead_headline"], 920),
        fonts["lead_headline"], y, INK, 44,
    )
    y += 6
    y = draw_centred(
        draw, wrap(draw, LEAD["deck"], fonts["lead_deck"], 880),
        fonts["lead_deck"], y, INK, 22,
    )

    rule(draw, y + 10)
    grid_top = y + 12
    grid_bottom = 530
    col_w = 460
    left_x = CONTENT_LEFT
    right_x = CONTENT_RIGHT - col_w
    divider_x = (left_x + col_w + right_x) // 2
    row_h = (grid_bottom - grid_top) // 2

    draw.line(
        [(divider_x, grid_top), (divider_x, grid_bottom)],
        fill=MUTED, width=1,
    )
    draw.line(
        [(CONTENT_LEFT, grid_top + row_h), (CONTENT_RIGHT, grid_top + row_h)],
        fill=MUTED, width=1,
    )
    for row in range(2):
        cell_y = grid_top + row * row_h
        draw_story(draw, left_x, cell_y, col_w, STORIES[row * 2], fonts)
        draw_story(draw, right_x, cell_y, col_w, STORIES[row * 2 + 1], fonts)

    rule(draw, 538, width=1)
    draw.text((PAGE_W / 2, 544), FOOTER, font=fonts["footer"], fill=MUTED, anchor="ma")
    return page


def output_directory():
    """Resolve where entry.png goes, honouring MAKEFUN_OUTPUT_DIR."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    target = raw.strip()
    if not target:
        return Path(__file__).resolve().parent
    path = Path(target)
    if path.is_file():
        print(
            f"error: MAKEFUN_OUTPUT_DIR names a file, not a directory: {target}",
            file=sys.stderr,
        )
        raise SystemExit(1)
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(
            f"error: cannot create MAKEFUN_OUTPUT_DIR {target}: {exc}",
            file=sys.stderr,
        )
        raise SystemExit(1)
    return path


def main():
    out_dir = output_directory()
    out_path = out_dir / "entry.png"
    try:
        render().save(out_path, format="PNG")
    except OSError as exc:
        print(f"error: cannot write {out_path}: {exc}", file=sys.stderr)
        raise SystemExit(1)
    print(f"wrote {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
