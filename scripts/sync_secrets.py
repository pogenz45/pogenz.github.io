#!/usr/bin/env python3
"""Sync gitignored local secrets/configs with a dedicated PRIVATE Git vault repo.

Pure Python 3 standard library (zero external dependencies) so a brand-new
device can run `python scripts/sync_secrets.py pull` right after cloning the
main project repository — even before creating any Python virtualenv.

Security invariants:
1. NEVER prints secret file contents or accepts embedded credentials/PATs in URLs.
2. HARD-BLOCKS pushing to the main project repository (`pogenz.github.io` or current `origin`).
3. Before every `push` to GitHub, verifies via an unauthenticated GitHub API probe
   that the target repo is NOT public (refuses HTTP 200 with `private=false`).
4. Always clones/stages inside an OS temporary directory outside the workspace
   and cleans it up immediately in `finally`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from typing import Any

DEFAULT_VAULT_REPO = "https://github.com/pogenz45/ai-video-tiktok-secrets.git"
DEFAULT_VAULT_BRANCH = "main"
ENV_VAULT_REPO_VAR = "AI_VIDEO_TIKTOK_SECRETS_REPO"

# Hard-blocked substrings so secrets can NEVER be pushed into the main code repo
FORBIDDEN_VAULT_MARKERS: tuple[str, ...] = ("pogenz.github.io",)

# Core 8 gitignored local config & credential files required on every device
REQUIRED_SECRET_FILES: tuple[str, ...] = (
    "publisher/.env",
    "publisher/config/channels.json",
    "publisher/.secrets/youtube_client_secret.json",
    "publisher/.secrets/youtube_client_secret_stickman.json",
    "publisher/.secrets/youtube_token.json",
    "publisher/.secrets/youtube_token_stickman.json",
    "mit_family_uploader_bot/.env",
    "telegram_bridge_bot/.env",
)

# Optional anti-duplicate runtime state files (synced only when --include-state is passed)
OPTIONAL_STATE_FILES: tuple[str, ...] = (
    "uploader_bot/data/upload_state.json",
    "uploader_bot/data/upload_history.jsonl",
    "publisher/data/publisher.db",
    "emulator_bot/data/seen_updates.json",
    "stickman_video_bot/data/seen_episodes.json",
    "mit_family_uploader_bot/data/upload_state.json",
    "mit_family_uploader_bot/data/upload_history.jsonl",
)

EMBEDDED_CRED_RE = re.compile(r"://[^/@\s]+:[^/@\s]+@|(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]+")
GITHUB_SLUG_RE = re.compile(
    r"^(?:https?://(?:[^/@\s]+@)?github\.com/|git@github\.com:)([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$"
)


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def find_workspace_root(start: Path | None = None) -> Path:
    candidate = Path(__file__).resolve().parent.parent
    if (candidate / "AGENTS.md").exists() or (candidate / ".git").exists():
        return candidate
    cur = (start or Path.cwd()).resolve()
    for parent in [cur, *cur.parents]:
        if (parent / "AGENTS.md").exists() or (parent / ".git").exists():
            return parent
    return candidate


def _sha256_short(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:10]


def _normalize_repo_url(url: str) -> str:
    clean = url.strip().rstrip("/")
    if clean.lower().endswith(".git"):
        clean = clean[:-4]
    # Strip optional username@ in https://user@github.com/... for reliable comparison
    clean = re.sub(r"^(https?://)[^/@\s]+@", r"\1", clean, flags=re.IGNORECASE)
    return clean.casefold()


def parse_github_slug(repo_url: str) -> tuple[str, str] | None:
    m = GITHUB_SLUG_RE.match(repo_url.strip())
    if not m:
        return None
    return m.group(1), m.group(2)


def _get_main_origin_url(workspace_root: Path) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(workspace_root), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except Exception:
        pass
    return None


def assert_safe_vault_repo(repo_url: str, workspace_root: Path) -> None:
    """Reject URLs with embedded credentials, main-repo targets, or forbidden code repos."""
    raw = (repo_url or "").strip()
    if not raw:
        raise ValueError("Vault repository URL không được để trống.")
    if EMBEDDED_CRED_RE.search(raw):
        raise ValueError(
            "Từ chối URL chứa mật khẩu hoặc GitHub PAT nhúng trực tiếp. "
            "Hãy dùng URL sạch và xác thực qua Git Credential Manager / SSH key / gh auth."
        )
    norm_target = _normalize_repo_url(raw)
    for marker in FORBIDDEN_VAULT_MARKERS:
        if marker.casefold() in norm_target:
            raise ValueError(
                f"CHẶN BẢO MẬT: Cấm đồng bộ file bí mật vào kho mã nguồn chính ('{marker}')."
            )
    main_origin = _get_main_origin_url(workspace_root)
    if main_origin and _normalize_repo_url(main_origin) == norm_target:
        raise ValueError(
            "CHẶN BẢO MẬT: Repo đích trùng với `origin` của kho mã nguồn chính. "
            "Bắt buộc dùng một repo Git PRIVATE riêng biệt."
        )


def assert_github_repo_is_private(repo_url: str, *, timeout: int = 15) -> str:
    """Before pushing secrets to GitHub, verify via unauthenticated API probe that repo is NOT public."""
    slug = parse_github_slug(repo_url)
    if slug is None:
        return "local_or_non_github"
    owner, repo = slug
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    req = urllib.request.Request(api_url, headers={"User-Agent": "ai-video-tiktok-secrets-guard"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="replace"))
            if payload.get("private") is False:
                raise RuntimeError(
                    f"CHẶN BẢO MẬT KHẨN CẤP: Repo '{owner}/{repo}' đang ở chế độ PUBLIC (công khai)! "
                    "TUYỆT ĐỐI KHÔNG đẩy file .env/.secrets lên repo public. "
                    "Hãy chuyển repo sang Private trong GitHub Settings trước khi chạy lại."
                )
            return "verified_private_api"
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403, 404):
            # Unauthenticated 404/401/403 on github.com means repo is private (or rate-limited without public exposure)
            return f"verified_private_http_{exc.code}"
        raise RuntimeError(f"Không xác minh được trạng thái Private của '{owner}/{repo}' (HTTP {exc.code}).") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Lỗi mạng khi xác minh trạng thái Private của '{owner}/{repo}': {exc.reason}") from exc


def _run_git(args: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = os.environ.get("GIT_TERMINAL_PROMPT", "1")
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(f"Lệnh git thất bại (`git {' '.join(args)}`): {err}")
    return proc


def _remove_readonly_onerror(func: Any, path: str, _exc_info: Any) -> None:
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass


def _make_temp_dir(prefix: str = "ai_video_tiktok_vault_") -> Path:
    return Path(tempfile.mkdtemp(prefix=prefix))


def _cleanup_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path, onerror=_remove_readonly_onerror)


def _target_file_list(include_state: bool) -> list[str]:
    files = list(REQUIRED_SECRET_FILES)
    if include_state:
        files.extend(OPTIONAL_STATE_FILES)
    return files


def _clone_vault(repo_url: str, branch: str, dest: Path) -> bool:
    """Clone vault repo shallowly into dest. Returns True if target branch already has commits, False if empty."""
    ls_proc = subprocess.run(
        ["git", "ls-remote", "--heads", repo_url, branch],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    branch_exists_remotely = (ls_proc.returncode == 0) and bool(ls_proc.stdout.strip())
    if branch_exists_remotely:
        _run_git(["clone", "--depth", "1", "--branch", branch, repo_url, str(dest)])
        return True

    _run_git(["clone", "--depth", "1", repo_url, str(dest)])
    head_check = subprocess.run(
        ["git", "-C", str(dest), "rev-parse", "--verify", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    if head_check.returncode != 0:
        _run_git(["-C", str(dest), "checkout", "-B", branch])
        return False
    cur_br = _run_git(["-C", str(dest), "branch", "--show-current"]).stdout.strip()
    if cur_br and cur_br != branch:
        _run_git(["-C", str(dest), "checkout", "-B", branch])
    return True


def cmd_status(workspace_root: Path, *, repo_url: str, include_state: bool, as_json: bool) -> int:
    files = _target_file_list(include_state)
    rows: list[dict[str, Any]] = []
    present = 0
    missing_req = 0
    for rel in files:
        full = workspace_root / rel
        is_req = rel in REQUIRED_SECRET_FILES
        exists = full.is_file()
        if exists:
            present += 1
        elif is_req:
            missing_req += 1
        rows.append(
            {
                "path": rel,
                "required": is_req,
                "exists": exists,
                "bytes": full.stat().st_size if exists else 0,
                "sha256_short": _sha256_short(full) if exists else None,
            }
        )

    payload = {
        "workspace_root": workspace_root.as_posix(),
        "vault_repo": repo_url,
        "required_total": len(REQUIRED_SECRET_FILES),
        "required_missing": missing_req,
        "checked_total": len(files),
        "present_total": present,
        "files": rows,
    }
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("=== Private Secrets Vault Status ===")
        print(f"Workspace : {payload['workspace_root']}")
        print(f"Vault Repo: {repo_url}")
        print(
            f"Summary   : {present}/{len(files)} file có mặt "
            f"(bắt buộc còn thiếu: {missing_req}/{len(REQUIRED_SECRET_FILES)})"
        )
        for r in rows:
            tag = "OK     " if r["exists"] else ("MISSING" if r["required"] else "OPT-NO ")
            kind = "REQ" if r["required"] else "OPT"
            extra = f"{r['bytes']:>7} B | sha256:{r['sha256_short']}" if r["exists"] else "-"
            print(f"  [{tag}] ({kind}) {r['path']:<56} | {extra}")
    return 0 if missing_req == 0 else 1


def cmd_push(
    workspace_root: Path,
    *,
    repo_url: str,
    branch: str,
    include_state: bool,
    dry_run: bool,
    commit_message: str | None,
    allow_missing: bool,
    skip_privacy_check: bool = False,
) -> int:
    assert_safe_vault_repo(repo_url, workspace_root)
    privacy_status = "skipped_by_flag" if skip_privacy_check else assert_github_repo_is_private(repo_url)

    files = _target_file_list(include_state)
    missing_req = [rel for rel in REQUIRED_SECRET_FILES if not (workspace_root / rel).is_file()]
    if missing_req and not allow_missing:
        raise FileNotFoundError(
            "Thiếu file cấu hình bắt buộc trên máy cục bộ: " + ", ".join(missing_req)
        )

    existing_files = [rel for rel in files if (workspace_root / rel).is_file()]
    if dry_run:
        print(f"=== Sync Secrets PUSH [DRY-RUN] ({privacy_status}) ===")
        print(f"Target Vault: {repo_url} (branch={branch})")
        for rel in existing_files:
            p = workspace_root / rel
            print(f"  [WOULD_PUSH] {rel} ({p.stat().st_size} B, sha256:{_sha256_short(p)})")
        return 0

    tmp_dir = _make_temp_dir("ai_video_tiktok_vault_push_")
    try:
        vault_dir = tmp_dir / "vault"
        _clone_vault(repo_url, branch, vault_dir)

        # Ensure vault README warns clearly against ever making it public
        readme_path = vault_dir / "README.md"
        if not readme_path.exists():
            readme_path.write_text(
                "# AI_video_tiktok — Private Secrets Vault\n\n"
                "> **CẢNH BÁO BẢO MẬT:** Kho này chỉ lưu các file `.env`, `channels.json` và OAuth `.secrets/` nội bộ.\n"
                "> **TUYỆT ĐỐI GIỮ Ở CHẾ ĐỘ PRIVATE** — không chuyển sang Public và không chia sẻ ra ngoài.\n\n"
                "Đồng bộ về máy mới bằng lệnh trong repo chính:\n"
                "```powershell\n"
                "python scripts/sync_secrets.py pull --run-doctor\n"
                "```\n",
                encoding="utf-8",
            )

        manifest_entries: list[dict[str, Any]] = []
        for rel in existing_files:
            src = workspace_root / rel
            dst = vault_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            manifest_entries.append(
                {
                    "path": rel,
                    "bytes": src.stat().st_size,
                    "sha256_short": _sha256_short(src),
                }
            )

        # Check if any secret/config files (or README) actually changed before updating timestamped manifest
        _run_git(["-C", str(vault_dir), "add", "-A"])
        diff_check = subprocess.run(
            ["git", "-C", str(vault_dir), "diff", "--cached", "--quiet"],
            capture_output=True,
            check=False,
        )
        manifest_path = vault_dir / "vault_manifest.json"
        if diff_check.returncode == 0 and manifest_path.exists():
            print(f"[NO-OP] Vault repo đã khớp 100% ({len(existing_files)} file, không có thay đổi mới).")
            return 0

        # Store non-secret metadata index (paths + sizes + short hashes only)
        meta = {
            "updated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "file_count": len(manifest_entries),
            "include_state": include_state,
            "files": manifest_entries,
        }
        manifest_path.write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        _run_git(["-C", str(vault_dir), "add", "-A"])

        # Ensure git user config exists locally inside temp clone (fallback if machine lacks global user.name)
        name_chk = subprocess.run(["git", "-C", str(vault_dir), "config", "user.name"], capture_output=True, text=True)
        if name_chk.returncode != 0 or not name_chk.stdout.strip():
            _run_git(["-C", str(vault_dir), "config", "user.name", "AI_video_tiktok Secrets Sync"])
        mail_chk = subprocess.run(["git", "-C", str(vault_dir), "config", "user.email"], capture_output=True, text=True)
        if mail_chk.returncode != 0 or not mail_chk.stdout.strip():
            _run_git(["-C", str(vault_dir), "config", "user.email", "secrets-sync@local"])

        msg = commit_message or (
            f"chore(vault): sync {len(existing_files)} local secret/config files "
            f"({datetime.now().strftime('%Y-%m-%d %H:%M')})"
        )
        _run_git(["-C", str(vault_dir), "commit", "-m", msg])
        _run_git(["-C", str(vault_dir), "push", "-u", "origin", branch])
        short_hash = _run_git(["-C", str(vault_dir), "rev-parse", "--short", "HEAD"]).stdout.strip()

        print(f"=== Sync Secrets PUSH [OK] ({privacy_status}) ===")
        print(f"Vault Repo : {repo_url} (branch={branch}, commit={short_hash})")
        print(f"Pushed     : {len(existing_files)} file (nội dung được ẩn hoàn toàn)")
        for entry in manifest_entries:
            print(f"  - {entry['path']:<56} | {entry['bytes']:>7} B | sha256:{entry['sha256_short']}")
        return 0
    finally:
        _cleanup_dir(tmp_dir)


def _run_doctors(workspace_root: Path) -> None:
    pub_py = workspace_root / "publisher" / ".venv" / "Scripts" / "python.exe"
    if not pub_py.exists():
        pub_py = workspace_root / "publisher" / ".venv" / "bin" / "python"
    root_py = workspace_root / ".venv" / "Scripts" / "python.exe"
    if not root_py.exists():
        root_py = workspace_root / ".venv" / "bin" / "python"
    if not root_py.exists():
        root_py = Path(sys.executable)

    if pub_py.exists():
        print("\n--- Chạy uploader_bot.bot doctor ---")
        subprocess.run([str(pub_py), "-m", "uploader_bot.bot", "doctor"], cwd=str(workspace_root), check=False)
    else:
        print("\n[INFO] Chưa thấy publisher/.venv -> bỏ qua uploader_bot.bot doctor (hãy tạo venv trước).")

    print("\n--- Chạy mit_family_uploader_bot.cli doctor ---")
    subprocess.run([str(root_py), "-m", "mit_family_uploader_bot.cli", "doctor"], cwd=str(workspace_root), check=False)

    tg_cli = workspace_root / "telegram_bridge_bot" / "cli.py"
    if tg_cli.exists():
        print("\n--- Chạy telegram_bridge_bot doctor ---")
        subprocess.run([str(root_py), str(tg_cli), "doctor"], cwd=str(workspace_root), check=False)


def cmd_pull(
    workspace_root: Path,
    *,
    repo_url: str,
    branch: str,
    include_state: bool,
    dry_run: bool,
    backup: bool,
    run_doctor: bool,
) -> int:
    assert_safe_vault_repo(repo_url, workspace_root)
    files = _target_file_list(include_state)

    tmp_dir = _make_temp_dir("ai_video_tiktok_vault_pull_")
    try:
        vault_dir = tmp_dir / "vault"
        has_commits = _clone_vault(repo_url, branch, vault_dir)
        if not has_commits:
            raise RuntimeError("Repo Private đang trống (chưa có commit nào). Hãy chạy `push` từ máy nguồn trước.")

        short_hash = _run_git(["-C", str(vault_dir), "rev-parse", "--short", "HEAD"]).stdout.strip()
        backup_root = workspace_root / ".secrets_backup" / datetime.now().strftime("%Y%m%d_%H%M%S")
        copied = 0
        unchanged = 0
        backed_up = 0
        missing_in_vault: list[str] = []

        mode_lbl = "DRY-RUN" if dry_run else "APPLIED"
        print(f"=== Sync Secrets PULL [{mode_lbl}] ===")
        print(f"Vault Repo : {repo_url} (branch={branch}, commit={short_hash})")
        print(f"Workspace  : {workspace_root.as_posix()}")

        for rel in files:
            src = vault_dir / rel
            dst = workspace_root / rel
            if not src.is_file():
                if rel in REQUIRED_SECRET_FILES:
                    missing_in_vault.append(rel)
                continue

            src_hash = _sha256_short(src)
            if dst.is_file() and _sha256_short(dst) == src_hash:
                unchanged += 1
                print(f"  [SAME   ] {rel:<56} | {src.stat().st_size:>7} B | sha256:{src_hash}")
                continue

            action = "WOULD_WRITE" if dry_run else ("UPDATED" if dst.is_file() else "CREATED")
            if not dry_run:
                if dst.is_file() and backup:
                    bkp = backup_root / rel
                    bkp.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(dst, bkp)
                    backed_up += 1
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            copied += 1
            print(f"  [{action:<7}] {rel:<56} | {src.stat().st_size:>7} B | sha256:{src_hash}")

        print(
            f"Summary    : written={copied}, unchanged={unchanged}, "
            f"backed_up={backed_up}, missing_required_in_vault={len(missing_in_vault)}"
        )
        if backed_up > 0:
            print(f"Backup dir : {backup_root} (gitignored)")
        if missing_in_vault:
            print("Cảnh báo thiếu file bắt buộc trong vault:", ", ".join(missing_in_vault), file=sys.stderr)
            return 1
    finally:
        _cleanup_dir(tmp_dir)

    if run_doctor and not dry_run:
        _run_doctors(workspace_root)
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_repo = os.environ.get(ENV_VAULT_REPO_VAR, "").strip() or DEFAULT_VAULT_REPO
    parser = argparse.ArgumentParser(
        description="Đồng bộ an toàn 8 file .env/.secrets/channels.json giữa máy cục bộ và repo Git Private."
    )
    parser.add_argument(
        "--repo",
        default=default_repo,
        help=f"URL sạch của repo Git Private (mặc định: {DEFAULT_VAULT_REPO} hoặc biến {ENV_VAULT_REPO_VAR}).",
    )
    parser.add_argument("--branch", default=DEFAULT_VAULT_BRANCH, help="Nhánh trên repo Private (mặc định: main).")
    parser.add_argument(
        "--workspace",
        type=Path,
        default=None,
        help="Đường dẫn thư mục dự án (mặc định tự nhận diện từ vị trí script).",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_st = sub.add_parser("status", help="Kiểm tra tình trạng 8 file cấu hình bí mật trên máy cục bộ (không in nội dung).")
    p_st.add_argument("--include-state", action="store_true", help="Kiểm tra thêm các file trạng thái chống trùng.")
    p_st.add_argument("--json", dest="as_json", action="store_true", help="Xuất JSON.")

    p_push = sub.add_parser("push", help="Đẩy 8 file cấu hình bí mật từ máy cục bộ lên repo Git Private.")
    p_push.add_argument("--include-state", action="store_true", help="Đẩy kèm các file trạng thái chống trùng.")
    p_push.add_argument("--dry-run", action="store_true", help="Chỉ mô phỏng danh sách file sẽ đẩy, không thay đổi remote.")
    p_push.add_argument("--message", "-m", default=None, help="Commit message tùy chỉnh cho repo Private.")
    p_push.add_argument("--allow-missing", action="store_true", help="Vẫn đẩy nếu máy cục bộ thiếu 1 vài file trong 8 file.")

    p_pull = sub.add_parser("pull", help="Kéo 8 file cấu hình bí mật từ repo Git Private về đúng vị trí trên máy này.")
    p_pull.add_argument("--include-state", action="store_true", help="Kéo kèm các file trạng thái chống trùng nếu có trong vault.")
    p_pull.add_argument("--dry-run", action="store_true", help="Chỉ xem trước file nào sẽ tạo/cập nhật, chưa ghi ổ đĩa.")
    p_pull.add_argument("--no-backup", action="store_true", help="Không sao lưu file cũ vào .secrets_backup/ khi ghi đè.")
    p_pull.add_argument("--run-doctor", action="store_true", help="Tự chạy uploader_bot, mit_family & telegram_bridge doctor sau khi kéo xong.")

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    args = parse_args(argv)
    workspace_root = (args.workspace or find_workspace_root()).resolve()

    if args.command == "status":
        return cmd_status(
            workspace_root,
            repo_url=args.repo,
            include_state=args.include_state,
            as_json=args.as_json,
        )
    if args.command == "push":
        return cmd_push(
            workspace_root,
            repo_url=args.repo,
            branch=args.branch,
            include_state=args.include_state,
            dry_run=args.dry_run,
            commit_message=args.message,
            allow_missing=args.allow_missing,
        )
    if args.command == "pull":
        return cmd_pull(
            workspace_root,
            repo_url=args.repo,
            branch=args.branch,
            include_state=args.include_state,
            dry_run=args.dry_run,
            backup=not args.no_backup,
            run_doctor=args.run_doctor,
        )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
