#!/usr/bin/env bash
# Run TradingAgents (my fork) for research, with my settings:
#   * built from source into data/tradingagents/ (git-ignored), never installed globally
#   * all sessions, memory and config kept in data/tradingagents/home (git-ignored)
#   * sync to a Tauric account OFF, update check OFF
#   * my skills from code/project/tradingagents/skills/ installed on every run
#   * keys come ONLY from the environment (rule R20): TAURIC_API_KEY, or a model
#     provider's key such as ANTHROPIC_API_KEY. Never put a key in this file.
#
# Usage:  code/project/tradingagents/run.sh -p "question"      (one question)
#         code/project/tradingagents/run.sh                   (interactive)
# TradingAgents researches and answers; it cannot place trades.
# Educational only. Not investment advice.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BASE="$ROOT/data/tradingagents"
SRC="${TA_SRC:-$BASE/src}"
REPO="https://github.com/davidchristianbettsjr-beep/tradingagents"

if [ ! -f "$SRC/dist/cli/main.js" ]; then
  mkdir -p "$BASE"
  if [ ! -d "$SRC/.git" ] && [ ! -f "$SRC/package.json" ]; then
    (cd / && GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 "$REPO" "$SRC")
  fi
  (cd "$SRC" && npm ci --ignore-scripts --no-audit --no-fund && npm run build) >&2
fi

export TRADINGAGENTS_HOME="$BASE/home"
export TRADINGAGENTS_SYNC=off
export TRADINGAGENTS_NO_UPDATE_CHECK=1
mkdir -p "$TRADINGAGENTS_HOME/skills"
cp -R "$ROOT/code/project/tradingagents/skills/." "$TRADINGAGENTS_HOME/skills/"

exec node "$SRC/dist/cli/main.js" "$@"
