import os
import shutil
import tempfile
import subprocess
from pathlib import Path, PurePosixPath


MAX_FILE_SIZE = 100 * 1024 * 1024


def push_directory(token, owner, repo, source, repo_prefix, commit_msg):
    work = tempfile.mkdtemp(prefix="gitpush_git_")
    askpass = os.path.join(work, "askpass.sh")
    checkout = os.path.join(work, "repository")

    env = os.environ.copy()
    env.update({
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ASKPASS": askpass,
        "GIT_USERNAME": owner,
        "GIT_TOKEN": token,
    })

    def run(args):
        return subprocess.run(
            args,
            env=env,
            capture_output=True,
            text=True,
            timeout=900
        )

    try:
        prefix = PurePosixPath(repo_prefix) if repo_prefix else PurePosixPath("")

        if prefix.is_absolute() or ".." in prefix.parts or ":" in str(prefix):
            return False, 0, "Invalid repository subfolder path."

        files = []

        for root, dirs, names in os.walk(source, followlinks=False):
            for dirname in dirs:
                dirpath = os.path.join(root, dirname)
                if os.path.islink(dirpath):
                    return False, 0, f"Symbolic link directory is not supported: {dirname}"

            dirs[:] = [d for d in dirs if d != ".git"]

            for name in names:
                full = os.path.join(root, name)

                if os.path.islink(full):
                    return False, 0, f"Symbolic links are not supported: {name}"

                size = os.path.getsize(full)

                if size > MAX_FILE_SIZE:
                    return False, 0, f"File exceeds GitHub's 100 MB limit: {name}"

                rel = os.path.relpath(full, source).replace("\\", "/")
                files.append((full, rel))

        if not files:
            return False, 0, "No files found."

        with open(askpass, "w") as f:
            f.write(
                '#!/bin/sh\n'
                'case "$1" in\n'
                '  *Username*) printf "%s\\n" "$GIT_USERNAME" ;;\n'
                '  *) printf "%s\\n" "$GIT_TOKEN" ;;\n'
                'esac\n'
            )

        os.chmod(askpass, 0o700)

        clone = run([
            "git", "-c", "credential.helper=",
            "clone", "--depth", "1",
            f"https://github.com/{owner}/{repo}.git",
            checkout
        ])

        if clone.returncode != 0:
            return False, 0, clone.stderr.strip() or "Git clone failed."

        # Preserve the repository's current branch; use main for an empty repo.
        branch_result = run([
            "git", "-C", checkout, "symbolic-ref", "--short", "HEAD"
        ])

        if branch_result.returncode == 0:
            branch_name = branch_result.stdout.strip()
        else:
            branch_name = "main"
            branch = run(["git", "-C", checkout, "switch", "-c", branch_name])
            if branch.returncode != 0:
                return False, 0, branch.stderr.strip() or "Could not create main branch."

        destination = os.path.join(checkout, *prefix.parts)
        os.makedirs(destination, exist_ok=True)

        for full, rel in files:
            target = os.path.join(destination, *PurePosixPath(rel).parts)

            if os.path.commonpath([checkout, os.path.realpath(target)]) != checkout:
                return False, 0, f"Unsafe destination path: {rel}"

            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(full, target)

        # Stage only files supplied by the upload source.
        # Preserve existing repository files and avoid accidental deletions.
        repo_paths = []

        for full, rel in files:
            rel_path = PurePosixPath(rel)
            repo_rel = (prefix / rel_path).as_posix() if prefix.parts else rel_path.as_posix()
            repo_paths.append(repo_rel)

        for start in range(0, len(repo_paths), 300):
            batch = repo_paths[start:start + 300]
            add = run([
                "git", "-C", checkout, "add", "-f", "--", *batch
            ])

            if add.returncode != 0:
                return False, 0, add.stderr.strip() or "Git add failed."

        changed = run([
            "git", "-C", checkout, "diff", "--cached", "--quiet"
        ])

        if changed.returncode == 0:
            return True, len(files), "No changes; repository is already up to date."

        if changed.returncode != 1:
            return False, 0, "Could not check staged changes."

        name = run(["git", "-C", checkout, "config", "user.name"])
        email = run(["git", "-C", checkout, "config", "user.email"])

        env["GIT_AUTHOR_NAME"] = name.stdout.strip() or owner
        env["GIT_COMMITTER_NAME"] = env["GIT_AUTHOR_NAME"]
        env["GIT_AUTHOR_EMAIL"] = email.stdout.strip() or f"{owner}@users.noreply.github.com"
        env["GIT_COMMITTER_EMAIL"] = env["GIT_AUTHOR_EMAIL"]

        commit = run([
            "git", "-C", checkout, "commit",
            "-m", commit_msg or "Upload project via GIT-PUSH"
        ])

        if commit.returncode != 0:
            return False, 0, commit.stderr.strip() or "Git commit failed."

        push = None
        for attempt in range(1, 4):
            push = run([
                "git",
                "-c", "http.version=HTTP/1.1",
                "-c", "http.postBuffer=524288000",
                "-c", "credential.helper=",
                "-C", checkout, "push", "origin",
                f"HEAD:refs/heads/{branch_name}"
            ])

            if push.returncode == 0:
                break

            error = (push.stderr or "").lower()
            retryable = any(term in error for term in (
                "http 408", "http 500", "http 502", "http 503",
                "http 504", "timed out", "timeout",
                "unexpected disconnect", "connection reset",
                "remote end hung up"
            ))

            if not retryable or attempt == 3:
                return False, 0, push.stderr.strip() or "Git push failed."

            import time
            time.sleep(attempt * 5)

        if push is None or push.returncode != 0:
            return False, 0, "Git push failed after retries."

        return True, len(files), "Upload completed successfully."

    except subprocess.TimeoutExpired:
        return False, 0, "Git operation timed out."
    except Exception as e:
        return False, 0, str(e)
    finally:
        env.pop("GIT_TOKEN", None)
        shutil.rmtree(work, ignore_errors=True)
