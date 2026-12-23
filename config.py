# ─────────────────────────────────────────
#  GIT-PUSH — config.py
#  Dev: Md. Mainul Islam (CODEX-M41NUL)
# ─────────────────────────────────────────

from datetime import datetime
import os

TOOL_NAME       = "GIT-PUSH"
VERSION         = "2.0.0"
GITHUB_USER     = "M41NUL"
GITHUB_REPO     = "GIT-PUSH"

GITHUB_RAW      = f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/main"
GITHUB_API_BASE = "https://api.github.com"
VERSION_URL     = f"{GITHUB_RAW}/config.py"

TOKEN_FILE      = os.path.expanduser("~/.gitpush_token")

DEV_NAME        = "Sadesha Hansana"
DEV_BRAND       = "SADESHA"
DEV_GITHUB      = "github.com/sadeshahansana5-cloud"
DEV_TELEGRAM    = ""
DEV_CHANNEL     = ""
DEV_GROUP       = ""
DEV_EMAIL       = ""
DEV_YOUTUBE     = ""
DEV_WHATSAPP    = ""

YEAR            = datetime.now().year
COPYRIGHT       = f"© {YEAR} SADESHA. Maintained by Sadesha Hansana."
