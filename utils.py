# ─────────────────────────────────────────
# GIT-PUSH — SADESHA EDITION UI ENGINE
# Modern Neon Terminal Interface
# ─────────────────────────────────────────

import sys
import time
import os
import shutil

# ── Color Palette ──────────────────────────

G   = "\033[38;5;46m"
R   = "\033[38;5;196m"
O   = "\033[38;5;208m"
W   = "\033[38;5;255m"
B   = "\033[1m"
DIM = "\033[2m"
CY  = "\033[38;5;51m"
P   = "\033[38;5;141m"
RST = "\033[0m"

# ── Icons ──────────────────────────────────

ICON = {
    "success": "✔",
    "error":   "✖",
    "info":    "ℹ",
    "warn":    "⚠",
    "arrow":   "➜",
    "folder":  "󰉋",
    "file":    "󰈔",
    "upload":  "󰕒",
    "github":  "󰊤",
    "settings":"󰒓",
    "star":    "★",
    "loading": "⠋",
}

SPINNER = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]


# ── Terminal ───────────────────────────────

def clear():
    os.system("clear")


def terminal_width():
    return max(40, min(shutil.get_terminal_size((80, 24)).columns, 100))


def separator(width=None, color=O):
    width = width or min(60, terminal_width() - 4)
    print(f"  {color}{B}{'━' * width}{RST}")


def section(title, icon="◆", color=G):
    print()
    separator(color=color)
    print(f"  {color}{B}{icon}  {title.upper()}{RST}")
    separator(color=color)
    print()


# ── Status Messages ────────────────────────

def print_success(msg):
    print(f"  {G}{B}{ICON['success']} SUCCESS {RST}{W}{msg}{RST}")


def print_error(msg):
    print(f"  {R}{B}{ICON['error']} ERROR   {RST}{W}{msg}{RST}")


def print_info(msg):
    print(f"  {CY}{B}{ICON['info']} INFO    {RST}{W}{msg}{RST}")


def print_warn(msg):
    print(f"  {O}{B}{ICON['warn']} WARNING {RST}{W}{msg}{RST}")


# ── Spinner Animation ──────────────────────

def animated_dots(label, duration=3, color=G):
    end_at = time.monotonic() + duration
    frames = [".", "..", "...", ""]
    i = 0

    try:
        while time.monotonic() < end_at:
            dots = frames[i % len(frames)]

            sys.stdout.write(
                f"\r  {color}{B}{label}{dots:<3}{RST}"
            )
            sys.stdout.flush()
            time.sleep(0.25)
            i += 1

        sys.stdout.write(
            f"\r  {G}{B}{ICON['success']} {RST}"
            f"{W}{label}{RST}  {G}Completed!{RST}          \n"
        )
        sys.stdout.flush()

    except KeyboardInterrupt:
        sys.stdout.write(
            f"\r  {O}{B}{ICON['warn']} Cancelled.{RST}                    \n"
        )
        sys.stdout.flush()
        raise


# ── Progress Bar ──────────────────────────

def progress_bar(label, total=30, color=G):
    total = max(1, total)
    bar_width = 30

    for i in range(total + 1):
        filled = int(bar_width * i / total)
        pct = int(100 * i / total)
        bar = "━" * filled + "─" * (bar_width - filled)

        if pct < 40:
            bc = R
        elif pct < 75:
            bc = O
        else:
            bc = G

        sys.stdout.write(
            f"\r  {bc}{B}{bar[:filled]}{RST}"
            f"{DIM}{bar[filled:]}{RST} "
            f"{W}{pct:3d}%{RST}  {DIM}{label}{RST}"
        )
        sys.stdout.flush()
        time.sleep(0.04)

    print()


# ── File Upload Progress ───────────────────

def step_progress(label, current, total, color=G):
    total = max(1, total)
    current = max(0, min(current, total))

    bar_width = 24
    filled = int(bar_width * current / total)
    pct = int(100 * current / total)

    bar = "━" * filled + "─" * (bar_width - filled)

    sys.stdout.write(
        f"\r  {O}{B}[{current:3d}/{total:3d}]{RST} "
        f"{color}{bar[:filled]}{RST}"
        f"{DIM}{bar[filled:]}{RST} "
        f"{W}{pct:3d}%  {label[:35]}{RST}"
    )
    sys.stdout.flush()

    if current >= total:
        print()


# ── Installer Progress ─────────────────────

def install_progress(label, total=40, color=G):
    total = max(1, total)
    bar_width = 30

    for i in range(total + 1):
        filled = int(bar_width * i / total)
        pct = int(100 * i / total)
        bar = "━" * filled + "─" * (bar_width - filled)

        bc = R if pct < 40 else O if pct < 80 else G

        sys.stdout.write(
            f"\r  {CY}{label[:20]:<20}{RST} "
            f"{bc}{bar}{RST} {W}{pct:3d}%{RST}"
        )
        sys.stdout.flush()
        time.sleep(0.04)

    print()


# ── Input Interface ────────────────────────

def prompt(msg, color=O, example=None):
    if example:
        print(f"\n  {DIM}Example: {W}{example}{RST}")

    return input(
        f"\n  {G}❯{RST} {color}{B}{msg}{RST}  "
    ).strip()


def pause(msg="Press ENTER to continue..."):
    input(f"\n  {DIM}{msg}{RST}")


def confirm(msg):
    ans = input(
        f"\n  {O}{B}?{RST} {W}{msg} [Y/N]: {RST}"
    ).strip()

    return ans.upper() == "Y"
