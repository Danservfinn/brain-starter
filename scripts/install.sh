#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${BRAIN_KIT_REPO_URL:-https://github.com/Danservfinn/brain-starter.git}"

if command -v pipx >/dev/null 2>&1; then
  pipx install "git+${REPO_URL}"
elif command -v uv >/dev/null 2>&1; then
  uv tool install "git+${REPO_URL}"
else
  python3 -m venv "${HOME}/.local/share/brain/venv"
  "${HOME}/.local/share/brain/venv/bin/python" -m pip install --upgrade pip
  "${HOME}/.local/share/brain/venv/bin/python" -m pip install "git+${REPO_URL}"
  mkdir -p "${HOME}/.local/bin"
  ln -sf "${HOME}/.local/share/brain/venv/bin/brain-kit" "${HOME}/.local/bin/brain-kit"
  printf 'Installed brain-kit to %s\n' "${HOME}/.local/bin/brain-kit"
fi
