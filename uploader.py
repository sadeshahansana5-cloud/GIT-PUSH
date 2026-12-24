# ─────────────────────────────────────────
#  GIT-PUSH — uploader.py
#  Dev: Md. Mainul Islam (CODEX-M41NUL)
# ─────────────────────────────────────────

import os, sys, zipfile, tempfile, shutil
from github_api import upload_file, get_file_sha
from utils      import print_success, print_error, print_info, print_warn, \
                       step_progress, progress_bar, confirm, animated_dots
from watermark  import add_watermark
from git_engine import push_directory

G   = "\033[92m"
R   = "\033[91m"
O   = "\033[38;5;208m"
W   = "\033[97m"
B   = "\033[1m"
RST = "\033[0m"


def _read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def _upload_single(token, owner, repo, local_path, repo_path, commit_msg):
    try:
        content = _read_bytes(local_path)
    except Exception as e:
        print_error(f"Cannot read: {e}")
        return False
    sha     = get_file_sha(token, owner, repo, repo_path)
    ok, _   = upload_file(token, owner, repo, repo_path, content, commit_msg, sha)
    return ok


def upload_single_file(token, owner, repo, local_path, repo_path, commit_msg):
    progress_bar("Uploading file", total=20)
    ok = _upload_single(token, owner, repo, local_path, repo_path, commit_msg)
    if ok:
        print_success(f"Uploaded : {repo_path}")
        _watermark_prompt(token, owner, repo)
    else:
        print_error(f"Failed   : {repo_path}")
    return ok


def upload_folder(token, owner, repo, local_folder, repo_prefix, commit_msg):
    animated_dots("Preparing Git bulk upload", duration=2)

    total = 0
    for root, dirs, files in os.walk(local_folder, followlinks=False):
        dirs[:] = [d for d in dirs if d != ".git"]
        total += sum(
            1 for name in files
            if not os.path.islink(os.path.join(root, name))
        )

    ok, count, message = push_directory(
        token, owner, repo, local_folder, repo_prefix, commit_msg
    )

    if ok:
        print_success(message)
        _watermark_prompt(token, owner, repo)
        return count, 0, count

    print_error(message)
    return 0, total, total


def safe_extract_zip(zf, destination):
    import stat
    from pathlib import PurePosixPath

    infos = zf.infolist()

    if len(infos) > 20000:
        raise ValueError("ZIP contains too many entries (limit: 20,000).")

    total_size = sum(info.file_size for info in infos)
    if total_size > 1024 * 1024 * 1024:
        raise ValueError("ZIP uncompressed size exceeds 1 GB limit.")

    destination = os.path.realpath(destination)

    for info in infos:
        name = info.filename

        if not name or "\\\\" in name or name.startswith("/"):
            raise ValueError(f"Unsafe ZIP path: {name!r}")

        path = PurePosixPath(name)

        if ".." in path.parts or ":" in path.parts[0]:
            raise ValueError(f"Unsafe ZIP path: {name!r}")

        mode = info.external_attr >> 16
        if stat.S_ISLNK(mode):
            raise ValueError(f"Symbolic links are not allowed: {name}")

        target = os.path.realpath(os.path.join(destination, *path.parts))

        if os.path.commonpath([destination, target]) != destination:
            raise ValueError(f"ZIP path escapes destination: {name}")

        if info.is_dir():
            os.makedirs(target, exist_ok=True)
        else:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with zf.open(info) as source, open(target, "wb") as output:
                shutil.copyfileobj(source, output)


def upload_zip(token, owner, repo, zip_path, repo_prefix, commit_msg):
    if not zipfile.is_zipfile(zip_path):
        print_error("Invalid ZIP file.")
        return 0, 0, 0

    tmp_dir = tempfile.mkdtemp(prefix="gitpush_")
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            safe_extract_zip(zf, tmp_dir)

        # Preserve the exact paths stored inside the ZIP archive.
        return upload_folder(token, owner, repo, tmp_dir, repo_prefix, commit_msg)

    except (ValueError, zipfile.BadZipFile, OSError) as e:
        print_error(f"ZIP extraction failed: {e}")
        return 0, 0, 0

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _watermark_prompt(token, owner, repo):
    """Ask user if they want to add UPLOADED_WITH.md to the repo."""
    print()
    if confirm("Add 'Uploaded with GIT-PUSH' credit file to this repo?"):
        ok = add_watermark(token, owner, repo)
        if ok:
            print_success("UPLOADED_WITH.md added to repo.")
        else:
            print_error("Could not add credit file.")
