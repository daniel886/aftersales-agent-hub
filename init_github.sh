#!/usr/bin/env bash
set -euo pipefail

REPO_NAME="aftersales-agent-hub"

echo ">>> Creating GitHub repo: $REPO_NAME"
gh repo create "$REPO_NAME" --public --source=. --remote=origin --push || {
  echo ">>> Repo may already exist; trying push..."
  git remote add origin "https://github.com/$(gh api user -q .login)/$REPO_NAME.git" 2>/dev/null || true
  git push -u origin main
}

echo ">>> Done! https://github.com/$(gh api user -q .login)/$REPO_NAME"
