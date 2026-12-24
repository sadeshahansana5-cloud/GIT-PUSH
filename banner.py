# ─────────────────────────────────────────
# GIT-PUSH — SADESHA EDITION
# Neon Cyber Terminal Banner
# ─────────────────────────────────────────

import shutil
import textwrap

from config import (
    TOOL_NAME, VERSION, DEV_NAME, DEV_BRAND, DEV_GITHUB,
    DEV_TELEGRAM, DEV_CHANNEL, DEV_GROUP, DEV_EMAIL,
    DEV_YOUTUBE, DEV_WHATSAPP, COPYRIGHT
)

# ── Neon Color Palette ─────────────────────

G   = "\033[38;5;46m"
R   = "\033[38;5;196m"
O   = "\033[38;5;208m"
W   = "\033[38;5;255m"
CY  = "\033[38;5;51m"
P   = "\033[38;5;141m"
B   = "\033[1m"
DIM = "\033[2m"
RST = "\033[0m"

# ── Logo ───────────────────────────────────

ASCII_ART = f"""{G}{B}
  ██████╗ ██╗████████╗      ██████╗ ██╗   ██╗███████╗██╗  ██╗
 ██╔════╝ ██║╚══██╔══╝      ██╔══██╗██║   ██║██╔════╝██║  ██║
 ██║  ███╗██║   ██║   █████╗██████╔╝██║   ██║███████╗███████║
 ██║   ██║██║   ██║   ╚════╝██╔═══╝ ██║   ██║╚════██║██╔══██║
 ╚██████╔╝██║   ██║         ██║     ╚██████╔╝███████║██║  ██║
  ╚═════╝ ╚═╝   ╚═╝         ╚═╝      ╚═════╝ ╚══════╝╚═╝  ╚═╝
{RST}"""

TITLE_ROW = f"{TOOL_NAME}  v{VERSION}  |  GITHUB UPLOADER"

INFO_ROWS = [
    ("TOOL", TOOL_NAME, G),
    ("VERSION", VERSION, CY),
    ("MAINTAINER", DEV_NAME, O),
    ("BRAND", DEV_BRAND, P),
]

LINK_ROWS = [
    ("GITHUB", DEV_GITHUB, G),
    ("TELEGRAM", DEV_TELEGRAM, CY),
    ("CHANNEL", DEV_CHANNEL, O),
    ("GROUP", DEV_GROUP, O),
    ("YOUTUBE", DEV_YOUTUBE, R),
    ("WHATSAPP", DEV_WHATSAPP, G),
    ("EMAIL", DEV_EMAIL, W),
]

LINK_ROWS = [
    row for row in LINK_ROWS if str(row[1]).strip()
]

# ── Terminal Layout ────────────────────────

def _terminal_width():
    return max(40, shutil.get_terminal_size((80, 24)).columns - 4)


def _calc_width():
    label_w = max(
        len(row[0]) for row in INFO_ROWS + LINK_ROWS
    )

    content = [
        len(TITLE_ROW),
        len(COPYRIGHT),
    ]

    for label, value, _ in INFO_ROWS + LINK_ROWS:
        content.append(label_w + len(str(value)) + 4)

    return min(
        max(54, max(content) + 2),
        _terminal_width()
    ), label_w


# ── Banner Box ─────────────────────────────

def _info_box():
    width, label_w = _calc_width()
    inner = width - 2

    def border(color=O):
        print(f"  {color}{B}╭{'─' * inner}╮{RST}")

    def bottom(color=O):
        print(f"  {color}{B}╰{'─' * inner}╯{RST}")

    def center(text, color=G):
        text = str(text)
        lines = textwrap.wrap(
            text, width=inner - 4
        ) or [""]

        for line in lines:
            left = (inner - len(line)) // 2
            right = inner - len(line) - left

            print(
                f"  {O}{B}│{RST}"
                f"{' ' * left}{color}{B}{line}{RST}"
                f"{' ' * right}"
                f"{O}{B}│{RST}"
            )

    def data(label, value, color):
        available = max(10, inner - label_w - 6)

        lines = textwrap.wrap(
            str(value), width=available
        ) or [""]

        for index, line in enumerate(lines):
            current_label = label if index == 0 else ""
            prefix = (
                f" {O}{B}{current_label:<{label_w}}{RST}"
                f" {DIM}│{RST} "
            )

            used = len(current_label.ljust(label_w)) + 4 + len(line)
            padding = max(0, inner - used)

            print(
                f"  {O}{B}│{RST}{prefix}"
                f"{color}{line}{RST}"
                f"{' ' * padding}"
                f"{O}{B}│{RST}"
            )

    print()
    border()
    center(TITLE_ROW)
    print(f"  {O}{B}├{'─' * inner}┤{RST}")

    for label, value, color in INFO_ROWS:
        data(label, value, color)

    if LINK_ROWS:
        print(f"  {O}{B}├{'─' * inner}┤{RST}")

        for label, value, color in LINK_ROWS:
            data(label, value, color)

    print(f"  {O}{B}├{'─' * inner}┤{RST}")
    center(COPYRIGHT, O)
    bottom()
    print()


# ── Public Function ────────────────────────

def show_banner():
    print(ASCII_ART)
    _info_box()
