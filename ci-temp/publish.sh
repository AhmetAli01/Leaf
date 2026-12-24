#!/usr/bin/env bash
# Pushes the small text results to a throwaway branch.
set -euo pipefail
[ -d ci-out ] || exit 0
cp -r ci-out /tmp/ci-out
git worktree add --detach /tmp/res >/dev/null
cd /tmp/res
git checkout --orphan ci-temp-results-$VARIANT
git rm -rfq . || true
cp -r /tmp/ci-out/. .
git add -A
git commit -qm "[ci skip] results of run $GITHUB_RUN_ID for $GITHUB_SHA"
git push -f origin ci-temp-results-$VARIANT
