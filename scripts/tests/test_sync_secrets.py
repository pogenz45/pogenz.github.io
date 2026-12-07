from __future__ import annotations

import io
import json
from pathlib import Path
import subprocess
import sys
import urllib.error

import pytest

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from scripts import sync_secrets as ss


def _populate_dummy_secrets(root: Path, suffix: str = "v1") -> None:
    for rel in ss.REQUIRED_SECRET_FILES:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"dummy_{rel}_{suffix}\n", encoding="utf-8")


def test_security_guards_block_main_repo_embedded_creds_and_public_github(tmp_path: Path, monkeypatch) -> None:
    # 1. Block main code repo marker
    with pytest.raises(ValueError, match="pogenz.github.io"):
        ss.assert_safe_vault_repo("https://github.com/pogenz45/pogenz.github.io.git", tmp_path)

    # 2. Block URL matching workspace origin
    monkeypatch.setattr(ss, "_get_main_origin_url", lambda _ws: "https://github.com/user/main-code-repo.git")
    with pytest.raises(ValueError, match="trùng với `origin`"):
        ss.assert_safe_vault_repo("https://github.com/user/main-code-repo", tmp_path)

    # 3. Block embedded PAT / password in URL
    with pytest.raises(ValueError, match="PAT"):
        ss.assert_safe_vault_repo("https://user:ghp_1234567890abcdefghij@github.com/pogenz45/secrets.git", tmp_path)
    with pytest.raises(ValueError, match="PAT"):
        ss.assert_safe_vault_repo("https://github_pat_abcdef123456@github.com/pogenz45/secrets.git", tmp_path)

    # 4. Block PUBLIC GitHub repo (HTTP 200 with private=False)
    class _FakePublicResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({"full_name": "pogenz45/oops-public", "private": False}).encode("utf-8")

    monkeypatch.setattr(ss.urllib.request, "urlopen", lambda req, timeout=15: _FakePublicResp())
    with pytest.raises(RuntimeError, match="PUBLIC"):
        ss.assert_github_repo_is_private("https://github.com/pogenz45/oops-public.git")

    # 5. Allow PRIVATE GitHub repo (unauthenticated HTTP 404)
    def _raise_404(req, timeout=15):
        raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, io.BytesIO(b""))

    monkeypatch.setattr(ss.urllib.request, "urlopen", _raise_404)
    assert ss.assert_github_repo_is_private("https://github.com/pogenz45/ai-video-tiktok-secrets.git") == "verified_private_http_404"


def test_end_to_end_push_and_pull_roundtrip_with_local_bare_vault(tmp_path: Path) -> None:
    bare_vault = tmp_path / "vault.git"
    subprocess.run(["git", "init", "--bare", str(bare_vault)], check=True, capture_output=True)

    src_ws = tmp_path / "machine_a"
    dst_ws = tmp_path / "machine_b"
    src_ws.mkdir()
    dst_ws.mkdir()
    _populate_dummy_secrets(src_ws, suffix="v1")

    # Status on source passes, status on empty destination fails (missing 7 required)
    assert ss.main(["--workspace", str(src_ws), "--repo", str(bare_vault), "status"]) == 0
    assert ss.main(["--workspace", str(dst_ws), "--repo", str(bare_vault), "status"]) == 1

    # Push from machine A into fresh empty bare vault
    assert ss.main(["--workspace", str(src_ws), "--repo", str(bare_vault), "push"]) == 0
    # Second identical push is a clean no-op
    assert ss.main(["--workspace", str(src_ws), "--repo", str(bare_vault), "push"]) == 0

    # Dry-run pull on machine B leaves disk untouched
    assert ss.main(["--workspace", str(dst_ws), "--repo", str(bare_vault), "pull", "--dry-run"]) == 0
    assert not (dst_ws / "publisher/.env").exists()

    # Real pull on machine B restores all 7 files byte-for-byte
    assert ss.main(["--workspace", str(dst_ws), "--repo", str(bare_vault), "pull"]) == 0
    assert ss.main(["--workspace", str(dst_ws), "--repo", str(bare_vault), "status"]) == 0
    for rel in ss.REQUIRED_SECRET_FILES:
        assert (dst_ws / rel).read_text(encoding="utf-8") == (src_ws / rel).read_text(encoding="utf-8")

    # Updating machine A and pulling again creates a backup of the overwritten file in .secrets_backup/
    (src_ws / "publisher/.env").write_text("dummy_publisher/.env_v2\n", encoding="utf-8")
    assert ss.main(["--workspace", str(src_ws), "--repo", str(bare_vault), "push"]) == 0
    assert ss.main(["--workspace", str(dst_ws), "--repo", str(bare_vault), "pull"]) == 0
    assert (dst_ws / "publisher/.env").read_text(encoding="utf-8") == "dummy_publisher/.env_v2\n"
    backups = list((dst_ws / ".secrets_backup").rglob(".env"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "dummy_publisher/.env_v1\n"
