# ─────────────────────────────────────────
#  GIT-PUSH — menu.py
#  Maintainer: Sadesha Hansana
# ─────────────────────────────────────────

import os, sys, time, unicodedata, shutil, textwrap
from config      import TOKEN_FILE
from github_api  import validate_token, get_repos, create_repo
from uploader    import upload_single_file, upload_folder, upload_zip
from auth        import load_token, save_token, delete_token
from utils       import (clear, print_success, print_error, print_info,
                          print_warn, separator, prompt, pause,
                          progress_bar, animated_dots, ICON)
from banner      import show_banner

G   = "\033[92m"
R   = "\033[91m"
O   = "\033[38;5;208m"
W   = "\033[97m"
B   = "\033[1m"
DIM = "\033[2m"
RST = "\033[0m"
CY  = "\033[38;5;51m"
P   = "\033[38;5;141m"


# ── Repo selector ──────────────────────────────────────────────────────────────

def select_repo(token):
    animated_dots("Loading repositories", duration=2)
    repos = get_repos(token)

    if not repos:
        print_error("No repositories found.")
        return None

    terminal = shutil.get_terminal_size((48, 24)).columns
    width = max(30, min(48, terminal - 4))
    inner = width - 2

    def border(left="├", right="┤"):
        print(f"  {O}{B}{left}{'─' * inner}{right}{RST}")

    def display_width(value):
        total = 0
        for char in value:
            category = unicodedata.category(char)

            if category in ("Mn", "Me", "Cf", "Cc"):
                continue

            if category == "Co":
                total += 1
            elif unicodedata.east_asian_width(char) in ("W", "F"):
                total += 2
            else:
                total += 1

        return total

    def row(styled, plain):
        used = display_width(plain)
        padding = max(0, inner - used)

        print(
            f"  {O}{B}│{RST}"
            f"{styled}"
            f"{' ' * padding}"
            f"{O}{B}│{RST}"
        )
    print()
    border("╭", "╮")
    row(
        f"  {W}{B}󰊤 YOUR REPOSITORIES{RST}",
        "  󰊤 YOUR REPOSITORIES"
    )
    row(
        f"  {DIM}Total repositories:{RST} {CY}{B}{len(repos)}{RST}",
        f"  Total repositories: {len(repos)}"
    )
    border()

    def fit_name(value, max_width):
        value = str(value)
        if display_width(value) <= max_width:
            return value

        result = ""
        used = 0
        for char in value:
            char_width = display_width(char)
            if used + char_width > max_width - 1:
                break
            result += char
            used += char_width

        return result + "…"

    for i, r in enumerate(repos, 1):
        full_name = str(r.get("full_name", "Unknown")).split("/", 1)[-1]
        prefix = f"  [{i:02d}] "

        private = bool(r.get("private"))

        if private:
            status_plain = "󰌾 PRIVATE"
            status_styled = f"{R}{B}󰌾 PRIVATE{RST}"
        else:
            status_plain = "󰖟 PUBLIC"
            status_styled = f"{G}{B}󰖟 PUBLIC{RST}"

        prefix_width = display_width(prefix)
        status_width = display_width(status_plain)

        name_width = max(
            1,
            inner - prefix_width - status_width - 2
        )

        short_name = fit_name(full_name, name_width)

        plain = (
            prefix + short_name
            + " " * max(
                1,
                inner - prefix_width
                - display_width(short_name)
                - status_width
            )
            + status_plain
        )

        styled = (
            f"{O}{B}{prefix}{RST}"
            f"{W}{B}{short_name}{RST}"
            + " " * max(
                1,
                inner - prefix_width
                - display_width(short_name)
                - status_width
            )
            + status_styled
        )

        row(styled, plain)


    border("╰", "╯")
    print()

    choice = prompt(
        f"Select repository [1-{len(repos)}]",
        example="1"
    )

    try:
        idx = int(choice) - 1
        if 0 <= idx < len(repos):
            owner, name = repos[idx]["full_name"].split("/", 1)
            return owner, name
    except (ValueError, IndexError, KeyError):
        pass

    print_error("Invalid selection.")
    return None



# ── Menu header ────────────────────────────────────────────────────────────────

def _menu_header(username):
    width = 48

    def border(left, right):
        print(f"  {O}{B}{left}{'─' * width}{right}{RST}")

    def row(styled, plain):
        padding = max(0, width - len(plain))
        print(
            f"  {O}{B}│{RST}"
            f"{styled}{' ' * padding}"
            f"{O}{B}│{RST}"
        )

    title_plain = "  ◆ MAIN MENU  —  GIT-PUSH"
    title_styled = f"  {G}{B}◆ MAIN MENU{RST}  {W}—  GIT-PUSH{RST}"

    prefix_plain = "  󰊤 Logged in as: "
    safe_username = str(username)[:width - len(prefix_plain)]
    user_plain = prefix_plain + safe_username
    user_styled = (
        f"  {W}󰊤{RST} {DIM}Logged in as:{RST} "
        f"{CY}{B}{safe_username}{RST}"
    )

    print()
    border("╭", "╮")
    row(title_styled, title_plain)
    row(user_styled, user_plain)
    border("╰", "╯")
    print()


def _option(num, label, desc, icon="◆", color=G):
    print(
        f"  {O}{B}[{num}]{RST}  "
        f"{color}{B}{icon}  {label}{RST}"
    )
    print(f"        {DIM}{W}{desc}{RST}\n")


# ── Main menu loop ─────────────────────────────────────────────────────────────

def show_menu(token, username):
    while True:
        clear()
        show_banner()
        _menu_header(username)
        _option("1", "Upload File",   "Upload a single file to a GitHub repo", ICON["upload"], G)
        _option("2", "Upload Folder", "Upload all files inside a folder to a GitHub repo", ICON["folder"], CY)
        _option("3", "Upload ZIP",    "Extract a ZIP and upload all contents to a GitHub repo", ICON["file"], O)
        _option("4", "Create Repo",   "Create a new GitHub repository", f"{W}{ICON["github"]}{RST}", P)
        _option("5", "Settings",      "Manage your GitHub token", ICON["settings"], CY)
        _option("0", "Exit",          "Quit GIT-PUSH", "⏻", R)
        separator()

        choice = prompt("Select option", color=G)

        if   choice == "1": _handle_upload_file(token, username)
        elif choice == "2": _handle_upload_folder(token, username)
        elif choice == "3": _handle_upload_zip(token, username)
        elif choice == "4": _handle_create_repo(token)
        elif choice == "5":
            new_token, new_username = _handle_settings(token, username)
            if new_token:
                token    = new_token
                username = new_username
        elif choice == "0": _exit_tool(); break
        else:
            print_warn("Invalid option.")
            pause()


# ── Option 1: Upload File ──────────────────────────────────────────────────────

def _handle_upload_file(token, username):
    clear(); show_banner()
    print(f"\n  {G}{B}[ UPLOAD FILE ]{RST}\n")
    separator()

    result = select_repo(token)
    if not result: pause(); return
    owner, repo = result

    file_path = prompt("Enter file path", example="/sdcard/myproject/main.py")
    if not file_path: print_error("No path entered."); pause(); return
    file_path = os.path.expandvars(os.path.expanduser(file_path))
    if not os.path.isfile(file_path): print_error(f"File not found: {file_path}"); pause(); return

    fname      = os.path.basename(file_path)
    repo_path  = prompt("Repo destination path", example=fname)
    if not repo_path: repo_path = fname

    commit_msg = prompt("Commit message", example=f"Add {fname}")
    if not commit_msg: commit_msg = f"Upload {fname} via GIT-PUSH"

    print()
    progress_bar("Uploading", total=20)
    ok = upload_single_file(token, owner, repo, file_path, repo_path, commit_msg)
    if ok:
        print_success(f"Uploaded to: github.com/{owner}/{repo}/blob/main/{repo_path}")
    pause()


# ── Option 2: Upload Folder ────────────────────────────────────────────────────

def _handle_upload_folder(token, username):
    clear(); show_banner()
    print(f"\n  {G}{B}[ UPLOAD FOLDER ]{RST}\n")
    separator()

    result = select_repo(token)
    if not result: pause(); return
    owner, repo = result

    folder_path = prompt("Enter folder path", example="/sdcard/myproject/")
    if not folder_path: print_error("No path entered."); pause(); return
    folder_path = os.path.expandvars(os.path.expanduser(folder_path))
    if not os.path.isdir(folder_path): print_error(f"Folder not found: {folder_path}"); pause(); return

    repo_prefix = prompt("Repo subfolder (leave blank for root)", example="src")
    commit_msg  = prompt("Commit message", example="Upload project files")
    if not commit_msg: commit_msg = "Upload folder via GIT-PUSH"

    print()
    ok, fail, total = upload_folder(token, owner, repo, folder_path, repo_prefix, commit_msg)
    print()
    print_success(f"Done. Uploaded: {ok}/{total}  |  Failed: {fail}")
    if ok > 0:
        print_success(f"Repo: github.com/{owner}/{repo}")
    pause()


# ── Option 3: Upload ZIP ───────────────────────────────────────────────────────

def _handle_upload_zip(token, username):
    clear(); show_banner()
    print(f"\n  {G}{B}[ UPLOAD ZIP ]{RST}\n")
    separator()

    result = select_repo(token)
    if not result: pause(); return
    owner, repo = result

    zip_path = prompt("Enter ZIP file path", example="/sdcard/myproject.zip")
    if not zip_path: print_error("No path entered."); pause(); return
    zip_path = os.path.expandvars(os.path.expanduser(zip_path))
    if not os.path.isfile(zip_path): print_error(f"File not found: {zip_path}"); pause(); return

    repo_prefix = prompt("Repo subfolder (leave blank for root)", example="")
    commit_msg  = prompt("Commit message", example="Upload project from ZIP")
    if not commit_msg: commit_msg = "Upload ZIP contents via GIT-PUSH"

    print()
    animated_dots("Extracting ZIP and uploading", duration=2)
    print()
    ok, fail, total = upload_zip(token, owner, repo, zip_path, repo_prefix, commit_msg)
    print()
    print_success(f"Done. Uploaded: {ok}/{total}  |  Failed: {fail}")
    if ok > 0:
        print_success(f"Repo: github.com/{owner}/{repo}")
    pause()


# ── Option 4: Create Repo ──────────────────────────────────────────────────────

def _handle_create_repo(token):
    clear(); show_banner()
    print(f"\n  {G}{B}[ CREATE REPO ]{RST}\n")
    separator()

    repo_name   = prompt("Enter repository name", example="my-new-project")
    if not repo_name: print_error("No name entered."); pause(); return

    description = prompt("Enter description (optional)", example="My awesome project")
    vis         = prompt("Visibility — public or private", example="public")
    private     = vis.lower().strip() == "private"

    print()
    animated_dots("Creating repository", duration=2)
    ok, data = create_repo(token, repo_name, description, private)
    if ok:
        print_success(f"Repo created: {data.get('html_url', '')}")
    else:
        print_error(f"Failed: {data.get('message', 'Unknown error')}")
    pause()


# ── Option 5: Settings ─────────────────────────────────────────────────────────

def _handle_settings(token, username):
    """Returns (new_token, new_username) or (token, username) if unchanged."""
    while True:
        clear(); show_banner()
        print(f"\n  {G}{B}[ SETTINGS ]{RST}\n")
        separator()

        # Show current token info
        masked = token[:4] + "*" * (len(token) - 8) + token[-4:] if len(token) > 8 else "****"
        print(f"  {W}Logged in as : {G}{B}{username}{RST}")
        print(f"  {W}Token        : {DIM}{masked}{RST}")
        print(f"  {W}Token file   : {DIM}{TOKEN_FILE}{RST}")
        print()
        separator()
        print()
        _option("1", "Update Token", "Replace current token with a new one")
        _option("2", "Remove Token", "Delete saved token (will ask on next launch)")
        _option("0", "Back",         "Return to main menu")
        separator()

        choice = prompt("Select option", color=G)

        if choice == "1":
            new_token = prompt("Enter new GitHub token", example="ghp_xxxxxxxxxxxx")
            if not new_token: print_error("No token entered."); time.sleep(1); continue

            animated_dots("Validating token", duration=2)
            ok, new_username = validate_token(new_token)
            if not ok:
                print_error("Invalid token.")
                time.sleep(1); continue

            save_token(new_token)
            print_success(f"Token updated. Logged in as: {new_username}")
            time.sleep(1)
            return new_token, new_username

        elif choice == "2":
            confirm = prompt("Type YES to confirm token removal", example="YES")
            if confirm.strip().upper() == "YES":
                delete_token()
                print_success("Token removed.")
                print_warn("You will be asked to login on next launch.")
                time.sleep(2)
                return token, username
            else:
                print_info("Cancelled.")
                time.sleep(1)

        elif choice == "0":
            return token, username

        else:
            print_warn("Invalid option.")
            time.sleep(0.5)


# ── Exit ───────────────────────────────────────────────────────────────────────

def _exit_tool():
    print(f"\n  {G}{B}Goodbye from GIT-PUSH!{RST}")
    print(f"  {O}github.com/sadeshahansana5-cloud{RST}\n")
