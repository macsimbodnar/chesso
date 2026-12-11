#!/bin/bash
# S403 item (11), the reading its first session did not take: the fast suite run once in a fresh clone,
# and what bytecode it leaves. Taken by the coordinator on 2026-12-11 on the tree S440 leaves, since on
# c1f26a2 the suite was red on the MacBook.
#
#   bash adocs/data/S403_fresh_clone.sh CLONE > adocs/data/S403_fresh_clone.txt 2>&1
#
# CLONE is a clone made for this and nothing else, its HEAD the tree to read, never the main checkout:
# the script configures and builds `build/` there and runs `ctest -L fast`. It reads `__pycache__/` and
# `*.pyc` in the clone outside `build/`, and under Apple's cache prefix (~/Library/Caches/com.apple.python,
# where Xcode's python3 writes bytecode unless told otherwise) for paths of the clone, before and after.
# Last line FRESH-DONE or FRESH-FAILED.
set -u
clone="${1:?usage: S403_fresh_clone.sh CLONE}"
cd "$clone" || exit 2
name="$(basename "$PWD")"
apple() { find "$HOME/Library/Caches/com.apple.python" -name '*.pyc' -path "*$name*" 2>/dev/null | wc -l | tr -d ' '; }
caches() { find . -name __pycache__ -not -path './build*' | tr '\n' ' '; }
state() { echo "# load $(sysctl -n vm.loadavg), $(pmset -g batt | head -2 | tr '\n' ' ')"; }
echo "# fresh clone $(git rev-parse --short HEAD), $(date '+%Y-%m-%d %H:%M:%S %Z')"
state
echo "# __pycache__ before: [$(caches)]"
echo "# Apple cache before: $(apple) .pyc under $name"
git submodule update --init 2>&1 | tail -2
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache 2>&1 | tail -2
cmake --build build -j8 2>&1 | tail -2
ctest --test-dir build -L fast --output-on-failure > ../"$name"_ctest.txt 2>&1
rc=$?
echo "# ctest exit $rc"
grep -E 'tests passed|tests failed|Total Test time|\*\*\*Failed|\*\*\*Timeout|Skipped' ../"$name"_ctest.txt
echo "# __pycache__ after: [$(caches)]"
echo "# .pyc anywhere in the clone outside build: $(find . -name '*.pyc' -not -path './build*' | wc -l | tr -d ' ')"
echo "# Apple cache after: $(apple) .pyc under $name"
echo "# git status --short lines: $(git status --short | wc -l | tr -d ' ')"
git status --short | head -5
state
[ $rc -eq 0 ] && echo FRESH-DONE || echo FRESH-FAILED
