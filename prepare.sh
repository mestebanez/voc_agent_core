#!/usr/bin/env bash
set -euo pipefail

if [[ ! -f app/agent/main.py ]]; then
  echo "Copy app/agent/main.py from this bundle first." >&2
  exit 1
fi
repo_dir="app/agent/voc_repo"
if [[ -e "$repo_dir" ]]; then
  echo "$repo_dir already exists. Remove it to refresh upstream." >&2
  exit 1
fi
git clone --depth 1 https://github.com/mguozhen/voc-amazon-reviews.git "$repo_dir"
rm -rf "$repo_dir/.git"
# Install dependencies into the generated uv-managed application environment.
# Locate the pyproject.toml used by the generated agent template.
if [[ -f app/pyproject.toml ]]; then
  cd app
  uv add bedrock-agentcore strands-agents
  uv add -r agent/voc_repo/requirements.txt
elif [[ -f pyproject.toml ]]; then
  uv add bedrock-agentcore strands-agents
  uv add -r "$repo_dir/requirements.txt"
else
  echo "No pyproject.toml found. Add upstream requirements to your generated agent's dependencies manually." >&2
fi
echo "Prepared. Configure VOC_API_KEY and BEDROCK_MODEL_ID for the deployed Runtime."
