#!/usr/bin/env python3
# GIT-PUSH — Startup Diagnostics
# Sadesha Edition

import os
import sys
import shutil
import tempfile
import subprocess
import importlib.util
import urllib.request
import urllib.error
from pathlib import Path

from config import TOKEN_FILE, GITHUB_API_BASE

G = "\033[92m"
R = "\033[91m"
Y = "\033[93m"
C = "\033[96m"
W = "\033[97m"
DIM = "\033[2m"
B = "\033[1m"
RST = "\033[0m"

RESULTS = {"PASS": 0, "FAIL": 0, "WARNING": 0, "INFO": 0}


def report(label, status, detail=""):
    RESULTS[status] += 1

    icons = {
        "PASS": f"{G}✔{RST}",
        "FAIL": f"{R}✖{RST}",
        "WARNING": f"{Y}⚠{RST}",
        "INFO": f"{C}ℹ{RST}",
    }

    colors = {
        "PASS": G,
        "FAIL": R,
        "WARNING": Y,
        "INFO": C,
    }

    line = f"  {icons[status]} {label:<27} "
    line += f"{colors[status]}{status}{RST}"

    if detail:
        line += f" {DIM}- {detail}{RST}"

    print(line)


def check_python():
    report("Python Environment", "PASS", sys.version.split()[0])


def check_git():
    git = shutil.which("git")

    if not git:
        report("Git Installation", "FAIL", "Git not found in PATH")
        return

    try:
        result = subprocess.run(
            ["git", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode == 0:
            report("Git Installation", "PASS", result.stdout.strip())
        else:
            report("Git Installation", "FAIL", "Git command failed")

    except Exception as exc:
        report("Git Installation", "FAIL", str(exc))


def check_dependencies():
    modules = [
        "json", "urllib.request", "zipfile",
        "tempfile", "shutil", "pathlib",
        "subprocess", "datetime"
    ]

    missing = []

    for module in modules:
        try:
            if importlib.util.find_spec(module) is None:
                missing.append(module)
        except (ImportError, ModuleNotFoundError, ValueError):
            missing.append(module)

    if missing:
        report("Python Dependencies", "FAIL", ", ".join(missing))
    else:
        report("Python Dependencies", "PASS", "Required modules available")


def check_project_files():
    required = [
        "main.py", "config.py", "auth.py",
        "updater.py", "github_api.py",
        "uploader.py", "git_engine.py",
        "menu.py", "utils.py", "banner.py",
        "watermark.py"
    ]

    missing = [name for name in required if not (Path(__file__).parent / name).is_file()]

    if missing:
        report("Project Files", "FAIL", ", ".join(missing))
    else:
        report("Project Files", "PASS", f"{len(required)} files found")


def check_assets():
    base = Path(__file__).parent / "assets" / "fonts"

    required = [
        base / "JetBrainsMonoNLNFM-Bold.ttf",
        base / "OFL.txt",
        base / "NERD-FONTS-ATTRIBUTION.txt"
    ]

    missing = [str(p.relative_to(Path(__file__).parent))
               for p in required if not p.is_file() or p.stat().st_size == 0]

    if missing:
        report("Bundled Font Assets", "WARNING", ", ".join(missing))
    else:
        report("Bundled Font Assets", "PASS", "Font and license files found")


def check_internet():
    request = urllib.request.Request(
        GITHUB_API_BASE,
        headers={"User-Agent": "GIT-PUSH-Diagnostics"}
    )

    try:
        with urllib.request.urlopen(request, timeout=8) as response:
            if response.status < 500:
                report("Internet Connection", "PASS", "Network reachable")
            else:
                report("Internet Connection", "WARNING", "Remote server issue")

    except urllib.error.HTTPError as exc:
        if exc.code < 500:
            report("Internet Connection", "PASS", "GitHub reachable")
        else:
            report("Internet Connection", "WARNING", f"HTTP {exc.code}")

    except Exception as exc:
        report("Internet Connection", "WARNING", type(exc).__name__)


def check_github_api():
    request = urllib.request.Request(
        GITHUB_API_BASE,
        headers={"User-Agent": "GIT-PUSH-Diagnostics"}
    )

    try:
        with urllib.request.urlopen(request, timeout=8) as response:
            report("GitHub API", "PASS", f"HTTP {response.status}")

    except urllib.error.HTTPError as exc:
        if exc.code < 500:
            report("GitHub API", "PASS", f"HTTP {exc.code}")
        else:
            report("GitHub API", "WARNING", f"HTTP {exc.code}")

    except Exception as exc:
        report("GitHub API", "WARNING", type(exc).__name__)


def check_token():
    token_path = Path(TOKEN_FILE)

    if not token_path.is_file():
        report("GitHub Authentication", "INFO", "No saved token; login required")
        return

    try:
        token = token_path.read_text().strip()

        if not token:
            report("GitHub Authentication", "WARNING", "Saved token file is empty")
            return

        if os.name == "posix":
            mode = token_path.stat().st_mode & 0o777
            if mode & 0o077:
                report("Token File Permissions", "WARNING",
                       "Token file permissions are broader than 600")

        from github_api import validate_token

        valid, username = validate_token(token)

        if valid:
            report("GitHub Authentication", "PASS",
                   f"Authenticated as {username}")
        else:
            report("GitHub Authentication", "WARNING",
                   "Token invalid or GitHub unavailable")

    except Exception as exc:
        report("GitHub Authentication", "WARNING", type(exc).__name__)


def check_storage():
    locations = [
        ("Home Storage", Path.home()),
        ("Project Storage", Path(__file__).parent),
    ]

    for label, path in locations:
        try:
            if not path.is_dir():
                report(label, "FAIL", "Directory unavailable")
                continue

            with tempfile.TemporaryFile(dir=str(path)):
                pass

            report(label, "PASS", "Read/write test successful")

        except Exception as exc:
            report(label, "FAIL", type(exc).__name__)


def run_diagnostics():
    global RESULTS
    RESULTS = {"PASS": 0, "FAIL": 0, "WARNING": 0, "INFO": 0}

    print()
    print(f"{C}{B}  GIT-PUSH — FULL SYSTEM CHECK{RST}")
    print(f"{DIM}  Running startup diagnostics...{RST}")
    print()

    checks = [
        check_python,
        check_git,
        check_dependencies,
        check_project_files,
        check_assets,
        check_storage,
        check_internet,
        check_github_api,
        check_token,
    ]

    for check in checks:
        try:
            check()
        except Exception as exc:
            report(check.__name__, "WARNING", type(exc).__name__)

    print()
    print(f"{B}  DIAGNOSTIC SUMMARY{RST}")
    print(f"  {G}PASS: {RESULTS['PASS']}{RST}  "
          f"{R}FAIL: {RESULTS['FAIL']}{RST}  "
          f"{Y}WARNING: {RESULTS['WARNING']}{RST}  "
          f"{C}INFO: {RESULTS['INFO']}{RST}")
    print()

    if RESULTS["FAIL"]:
        print(f"  {R}{B}SYSTEM CHECK: ISSUES FOUND{RST}")
    elif RESULTS["WARNING"]:
        print(f"  {Y}{B}SYSTEM CHECK: READY WITH WARNINGS{RST}")
    else:
        print(f"  {G}{B}SYSTEM CHECK: READY{RST}")

    print()

    return RESULTS.copy()


if __name__ == "__main__":
    run_diagnostics()
