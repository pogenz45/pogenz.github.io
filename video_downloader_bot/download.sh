#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
VENV_PY="${SCRIPT_DIR}/.venv/bin/python"

if [[ ! -x "${VENV_PY}" ]]; then
  echo "[ERROR] Chưa thấy môi trường ${VENV_PY}." >&2
  echo "Hãy chạy: uv venv --python 3.12 --seed video_downloader_bot/.venv && uv pip install --python video_downloader_bot/.venv/bin/python -r video_downloader_bot/requirements.txt" >&2
  exit 1
fi

export PATH="$HOME/.local/bin:$HOME/.local/node/bin:$PATH"
export PYTHONPATH="${ROOT_DIR}${PYTHONPATH:+:$PYTHONPATH}"
exec "${VENV_PY}" -m video_downloader_bot "$@"
