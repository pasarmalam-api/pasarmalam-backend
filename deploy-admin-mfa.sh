#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! git diff --cached --quiet; then
  printf '%s\n' 'Other changes are staged. Nothing was changed; ask for a release review.'
  exit 1
fi
PYTHON="${PYTHON:-/c/Users/yongd/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe}"
"$PYTHON" prepare_admin_mfa_release.py
git apply --cached --check admin-mfa-release.patch
git apply --cached admin-mfa-release.patch
git diff --cached --stat
git commit -m "Add admin authenticator two-factor authentication and recovery codes"
git push origin main
