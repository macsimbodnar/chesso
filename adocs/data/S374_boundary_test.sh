#!/usr/bin/env bash
#
# S374: the sandbox test of the boundary's two launch scripts, `adocs/data/S126_boundary.sh`
# (stages `drift` and `ltc`) and `adocs/data/S374_near_drift.sh` (the near point), without a game
# and without a compile. It clones the tree into <sandbox>, commits there both scripts and the
# near series file, puts in place a stub `fastchess.sh` that prints what it was handed and
# `SPRT-RUN-DONE` (marked `--skip-worktree`, so the commit's `fastchess.sh` stays the real one
# and the scripts' check that the harness has not moved since `81db9a3` reads the real
# history), and sets up
# `.ref-builds/`: the two references as git worktrees holding copies of the real binaries read
# from <main>/.ref-builds/ (read only), and the candidate as a worktree holding a shell stub that
# answers `id name Chesso <HEAD> native` and a bench total. Each case runs a script and checks its
# exit status, its marker, a line of its output, and whether the stub was reached. The banner
# cases read S267's own consoles (`S267_drift.log`, `S267_ltc.log`), real banners of both regimes,
# with the sandbox's HEAD at `81db9a3`, which is what those runs played; the near banner reads a
# doctored copy.
#
#   adocs/data/S374_boundary_test.sh <sandbox> <main>
#
# <sandbox> must not exist; nothing is deleted by this script. <main> is the tree whose
# `.ref-builds/1680439`, `.ref-builds/81db9a3` and `books/noob_3moves.epd` are copied. The
# machine pins (kernel, fastchess, cores) are the real machine's, so this passes only where the
# scripts would launch. A run case reaches the load wait, so it waits while the one-minute load
# average is over 3.00, up to ten minutes. Prints one line a case and `S374-TEST: <n> of <m>
# passed`; exits 0 only when all pass. Counts exit codes and lines; no chess judgement.

set -uo pipefail

sandbox="${1:-}"
main="${2:-}"
[[ -n "$sandbox" && -n "$main" ]] || { echo "usage: $0 <sandbox> <main>" >&2; exit 2; }
[[ ! -e "$sandbox" ]] || { echo "$sandbox exists; give a new path" >&2; exit 2; }
here="$(cd -- "$(dirname -- "$0")" && pwd)"
src_tree="$(cd -- "$here/../.." && pwd)"
bench="4299093"
pin_near="c7bee3484686f5d70f8ae65b301ba9b4150f0acbd67bfecb78c2c662d81b61af"

mkdir -p "$sandbox" || exit 2
sandbox="$(cd -- "$sandbox" && pwd)"
clone="$sandbox/clone"
G() { git -C "$clone" -c user.name=s374-test -c user.email=s374-test@invalid -c commit.gpgSign=false -c core.hooksPath=/dev/null "$@"; }
die() { echo "S374-TEST: setup failed: $*" >&2; exit 2; }

echo "S374 boundary sandbox test, $(date '+%Y-%m-%d %H:%M:%S %z'), tree $(git -C "$src_tree" rev-parse --short HEAD)"
for s in S126_boundary.sh S374_near_drift.sh; do echo "$s sha256 $(sha256sum "$here/$s" | cut -d' ' -f1)"; done

git clone -q --no-hardlinks "$src_tree" "$clone" || die "clone"
cp "$here/S126_boundary.sh" "$here/S374_near_drift.sh" "$here/S374_drift_near.tsv" "$clone/adocs/data/" || die "copy scripts"
cat > "$clone/fastchess.sh" << 'EOF'
#!/usr/bin/env bash
echo "STUB-FASTCHESS CAND=$CAND REF=$REF ROUNDS=$ROUNDS TC=${TC:-unset} HASH=${HASH:-unset} CONCURRENCY=$CONCURRENCY OUT=$OUT cwd=$PWD"
echo "SPRT-RUN-DONE stub $OUT"
EOF
chmod +x "$clone/fastchess.sh" "$clone/adocs/data/S126_boundary.sh" "$clone/adocs/data/S374_near_drift.sh"
G update-index --skip-worktree fastchess.sh || die "skip-worktree"
G add adocs/data/S126_boundary.sh adocs/data/S374_near_drift.sh adocs/data/S374_drift_near.tsv \
  && G commit -q -m "S374 sandbox: the two scripts and the near series file" || die "commit"
mkdir -p "$clone/books" && cp "$main/books/noob_3moves.epd" "$clone/books/" || die "book"

head7="$(G -c core.abbrev=7 rev-parse --short HEAD)"
synthetic_cache()
{
  printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=%s\nCMAKE_BUILD_TYPE:STRING=Release\nCMAKE_CXX_FLAGS_RELEASE:STRING=-O3 -DNDEBUG\n' \
    "${2:-OFF}" > "$1/build/CMakeCache.txt"
}
add_ref()
{
  local r="$1"
  G worktree add -q --detach "$clone/.ref-builds/$r" "$r" || die "worktree $r"
  mkdir -p "$clone/.ref-builds/$r/build/src" || die "mkdir $r"
  cp "$main/.ref-builds/$r/build/src/chesso" "$clone/.ref-builds/$r/build/src/chesso" || die "copy $r"
  synthetic_cache "$clone/.ref-builds/$r"
}
add_ref 1680439
add_ref 81db9a3
G worktree add -q --detach "$clone/.ref-builds/$head7" HEAD || die "worktree candidate"
mkdir -p "$clone/.ref-builds/$head7/build/src"
cand="$clone/.ref-builds/$head7/build/src/chesso"
cat > "$cand" << EOF
#!/bin/sh
if [ "\${1:-}" = bench ]; then echo "$bench nodes 1000000 nps"; exit 0; fi
while read -r l; do case "\$l" in uci) echo "id name Chesso $head7 native"; echo uciok ;; quit) exit 0 ;; esac; done
EOF
chmod +x "$cand"
synthetic_cache "$clone/.ref-builds/$head7"
pin="$(sha256sum "$cand" | cut -d' ' -f1)"
cfile="$clone/.tuning/s126_boundary_candidate.env"
echo "sandbox HEAD $head7, candidate stub sha256 $pin"
echo

passed=0
total=0
# run_case <name> <ok|refused|reached> <regex the output must hold> -- <env and args...>
run_case()
{
  local name="$1" want="$2" re="$3" log rc ok=1
  shift 4
  total=$((total + 1))
  log="$sandbox/case_$total.log"
  sleep 1 # one OUT stamp per second; a second run in the same second would be refused for that
  env "$@" > "$log" 2>&1
  rc=$?
  case "$want" in
    ok) ((rc == 0)) && grep -qE "^S(126|374)-(CHECK|BANNER)-OK" "$log" || ok=0 ;;
    refused) ((rc != 0)) && grep -qE "^(SPRT-RUN-FAILED|S(126|374)-CHECK-FAILED|S(126|374)-BANNER-MISMATCH): " "$log" || ok=0
             ! grep -q "^STUB-FASTCHESS" "$log" || ok=0 ;;
    reached) ((rc == 0)) && grep -q "^STUB-FASTCHESS" "$log" && grep -q "^SPRT-RUN-DONE stub" "$log" || ok=0 ;;
  esac
  grep -qE -- "$re" "$log" || ok=0
  if ((ok)); then passed=$((passed + 1)); echo "PASS $total $name: rc $rc"; else echo "FAIL $total $name: rc $rc"; fi
  grep -E "^(SPRT-RUN|S126-|S374-|STUB-FASTCHESS|held|to build|wrote|kept)" "$log" | sed "s#$sandbox#<sandbox>#g; s#$src_tree/##g; s/^/    /"
}
check_file() # <name> <condition result>
{
  total=$((total + 1))
  if (($2)); then passed=$((passed + 1)); echo "PASS $total $1"; else echo "FAIL $total $1"; fi
}
B="$clone/adocs/data/S126_boundary.sh"
N="$clone/adocs/data/S374_near_drift.sh"

run_case "S126 check drift" ok "held        reference .*1680439" -- bash "$B" check drift "$bench"
run_case "S126 check ltc, no candidate file yet" ok "candidate   not yet held" -- bash "$B" check ltc
run_case "S374 check, no candidate file yet" ok "held        reference .*81db9a3" -- bash "$N" check
run_case "S374 near before the drift stage" refused "no .*s126_boundary_candidate.env" -- bash "$N" near
run_case "S126 ltc before the drift stage" refused "no .*s126_boundary_candidate.env" -- bash "$B" ltc
run_case "S126 drift, wrong bench" refused "benches '$bench', not 4299092" -- bash "$B" drift 4299092
check_file "a refused drift wrote no candidate file" "$([[ ! -e "$cfile" ]] && echo 1 || echo 0)"
run_case "S126 drift: reaches fastchess.sh against 1680439" reached "CAND=$head7 REF=1680439 ROUNDS=1000 TC=unset HASH=unset CONCURRENCY=12" -- bash "$B" drift "$bench"
drift_case="$total"
check_file "drift wrote head, bench and the candidate's sha256" \
  "$([[ "$(cat "$cfile" 2> /dev/null)" == "$(printf 'head=%s\nbench=%s\ncand_sha256=%s' "$head7" "$bench" "$pin")" ]] && echo 1 || echo 0)"
last_out="$(sed -n 's/^STUB-FASTCHESS .* OUT=\([^ ]*\) .*/\1/p' "$sandbox/case_$drift_case.log")"
check_file "drift's preflight.txt holds the candidate's flags line and the compiler" \
  "$(grep -q '^cmake       candidate CMAKE_CXX_FLAGS_RELEASE:STRING=-O3 -DNDEBUG$' "$last_out/preflight.txt" \
     && grep -q '^compiler    c++ is .*; g++ ' "$last_out/preflight.txt" \
     && grep -q '^recipe      git log 81db9a3..HEAD .*: empty$' "$last_out/preflight.txt" && echo 1 || echo 0)"
run_case "S126 drift relaunched on the same HEAD" reached "kept        .tuning/s126_boundary_candidate.env" -- bash "$B" drift "$bench"

# The run sheet's order: a series row appended between the runs makes the next run refuse.
printf 'a row\n' >> "$clone/adocs/data/S267_drift.tsv"
run_case "S374 near, a row appended to S267_drift.tsv after the drift stage" refused "tracked files differ from HEAD: adocs/data/S267_drift.tsv$" -- bash "$N" near
run_case "S126 ltc, a row appended to S267_drift.tsv" refused "tracked files differ from HEAD: adocs/data/S267_drift.tsv$" -- bash "$B" ltc
G checkout -q -- adocs/data/S267_drift.tsv
run_case "S374 near: reaches fastchess.sh against 81db9a3" reached "CAND=$head7 REF=81db9a3 ROUNDS=1000 TC=unset HASH=unset CONCURRENCY=12" -- bash "$N" near
printf 'a row\n' >> "$clone/adocs/data/S374_drift_near.tsv"
run_case "S126 ltc, a row appended to S374_drift_near.tsv after the near point" refused "tracked files differ from HEAD: adocs/data/S374_drift_near.tsv$" -- bash "$B" ltc
G checkout -q -- adocs/data/S374_drift_near.tsv
run_case "S126 ltc: reaches fastchess.sh at 32+0.32, Hash 64" reached "CAND=$head7 REF=1680439 ROUNDS=1000 TC=32\\+0\\.32 HASH=64 CONCURRENCY=12" -- bash "$B" ltc
run_case "S126 check ltc, candidate file present" ok "held        candidate .*sha256 $pin" -- bash "$B" check ltc

cp "$cfile" "$sandbox/cfile.saved"
sed -i "s/^cand_sha256=.*/cand_sha256=$(printf '0%.0s' {1..64})/" "$cfile"
run_case "S374 near, the file's sha256 not the binary's" refused "not cand_sha256" -- bash "$N" near
run_case "S126 ltc, the file's sha256 not the binary's" refused "not cand_sha256" -- bash "$B" ltc
sed -i "s/^head=.*/head=deadbee/" "$cfile"
run_case "S126 ltc, the file names another HEAD" refused "a commit landed" -- bash "$B" ltc
run_case "S126 drift, the file names another HEAD" refused "a commit landed" -- bash "$B" drift "$bench"
cp "$sandbox/cfile.saved" "$cfile"
echo "extra=1" >> "$cfile"
run_case "S374 near, a fourth key in the file" refused "is not head=, bench= or cand_sha256=" -- bash "$N" near
cp "$sandbox/cfile.saved" "$cfile"

run_case "S126 ltc, TC in the environment" refused "TC is set" -- TC=4+0.04 bash "$B" ltc
run_case "S374 near, GIT_CONFIG_COUNT in the environment" refused "GIT_CONFIG_COUNT is set" -- GIT_CONFIG_COUNT=0 bash "$N" near
run_case "S126 drift, CXXFLAGS in the environment" refused "CXXFLAGS is set in the environment \('-O1'\)" -- CXXFLAGS=-O1 bash "$B" drift "$bench"
run_case "S374 near, a CCACHE_ variable in the environment" refused "CCACHE_DISABLE is set" -- CCACHE_DISABLE=1 bash "$N" near
run_case "S126 check ltc, LD_RUN_PATH in the environment" refused "LD_RUN_PATH is set" -- LD_RUN_PATH=/x bash "$B" check ltc
run_case "S374 check, ASM-ATT (no shell name) in the environment" refused "ASM-ATT is set" -- ASM-ATT=as bash "$N" check

# The recipe or the harness moved since 81db9a3: a commit on a side branch, then back.
G checkout -q -b s374-moved || die "branch"
printf '# moved\n' >> "$clone/tools/forfeit_report.py"
G commit -q -am "S374 sandbox: the harness moves" || die "commit moved"
moved7="$(G -c core.abbrev=7 rev-parse --short HEAD)"
run_case "S126 check drift, tools/forfeit_report.py moved" refused "the harness or the build recipe moved since 81db9a3 \(.*: $moved7\)" -- bash "$B" check drift "$bench"
run_case "S374 near, tools/forfeit_report.py moved" refused "the harness or the build recipe moved since 81db9a3" -- bash "$N" near
G checkout -q - || die "checkout back"

# A preflight.txt that cannot be written: the check's next OUT directories made ahead, each
# holding a directory named preflight.txt.
for i in 0 1 2 3 4 5 6 7; do
  mkdir -p "$clone/.tuning/s126_boundary_checks/check_drift_$(date -d "+$i sec" +%Y%m%d_%H%M%S)/preflight.txt"
done
run_case "S126 check drift, preflight.txt not writable" refused "S126-CHECK-FAILED: S126 drift: cannot write .*preflight.txt" -- bash "$B" check drift "$bench"
run_case "S374 near, an argument" refused "usage" -- bash "$N" near extra
run_case "S126, no stage" refused "usage" -- bash "$B"
echo "x" >> "$clone/DEV_MANUAL.md"
run_case "S126 drift, a tracked file edited" refused "tracked files differ from HEAD: DEV_MANUAL.md$" -- bash "$B" drift "$bench"
G checkout -q -- DEV_MANUAL.md
touch "$clone/src/stray.cpp"
run_case "S374 near, an untracked file under src/" refused "untracked files under src/" -- bash "$N" near
rm "$clone/src/stray.cpp"

r="$clone/.ref-builds/81db9a3/build/src/chesso"
cp "$r" "$sandbox/ref_81db9a3.saved"
printf '\0' >> "$r"
run_case "S374 near, the reference one byte longer" refused "not the pinned c7bee348" -- bash "$N" near
cp "$sandbox/ref_81db9a3.saved" "$r"
r="$clone/.ref-builds/1680439/build/src/chesso"
cp "$r" "$sandbox/ref_1680439.saved"
printf '\0' >> "$r"
run_case "S126 ltc, the reference one byte longer" refused "not the pinned cb95391b" -- bash "$B" ltc
cp "$sandbox/ref_1680439.saved" "$r"
synthetic_cache "$clone/.ref-builds/1680439" ON
run_case "S126 drift, the reference configured tune ON" refused "not configured arch native, tune OFF" -- bash "$B" drift "$bench"
synthetic_cache "$clone/.ref-builds/1680439"

# The missing reference build: the worktree removed. `check` names it to build; a run builds
# it, here through a stub cmake on PATH -- one that fails, one that builds other bytes.
G worktree remove --force "$clone/.ref-builds/81db9a3" || die "worktree remove"
run_case "S374 check, reference missing" ok "to build    reference" -- bash "$N" check
mkdir -p "$sandbox/stub_fail" "$sandbox/stub_wrong"
printf '#!/bin/sh\nexit 1\n' > "$sandbox/stub_fail/cmake"
cat > "$sandbox/stub_wrong/cmake" << 'EOF'
#!/bin/sh
# configure: cmake -S <dir> -B <dir>/build ...; build: cmake --build <dir>/build ...
if [ "$1" = "-S" ]; then mkdir -p "$4/src"; printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\n' > "$4/CMakeCache.txt"; exit 0; fi
if [ "$1" = "--build" ]; then printf '#!/bin/sh\nwhile read -r l; do case "$l" in uci) echo "id name Chesso 81db9a3 native" ;; quit) exit 0 ;; esac; done\n' > "$2/src/chesso"; chmod +x "$2/src/chesso"; exit 0; fi
exit 1
EOF
chmod +x "$sandbox/stub_fail/cmake" "$sandbox/stub_wrong/cmake"
run_case "S374 near, reference missing, the build fails" refused "building reference 81db9a3 failed" -- PATH="$sandbox/stub_fail:$PATH" bash "$N" near
G worktree remove --force "$clone/.ref-builds/81db9a3" || die "worktree remove 2"
run_case "S374 near, reference missing, built to other bytes" refused "not the pinned c7bee348" -- PATH="$sandbox/stub_wrong:$PATH" bash "$N" near
G worktree remove --force "$clone/.ref-builds/81db9a3" || die "worktree remove 3"
add_ref 81db9a3

# The near banner: S267's drift console doctored to the near point's lines.
near_out="/x/s374_near_test"
sed -e "s/cand-81db9a3/cand-$head7/; s/Chesso 81db9a3 native/Chesso $head7 native/; s/^candidate  81db9a3 /candidate  $head7 /" \
    -e "s/1680439/81db9a3/g; s/^reference  81db9a3  2026-09-26/reference  81db9a3  2026-12-01/" \
    -e "s/ref off (unrecorded: before S273)/ref on/; s#^out        .*#out        $near_out#" \
    "$here/S267_drift.log" > "$sandbox/near_banner.console"
run_case "S374 banner, doctored S267 drift log" ok "S374-BANNER-OK near" -- bash "$N" banner "$near_out" "$sandbox/near_banner.console"
sed "s/^reference  81db9a3  2026-12-01/reference  1680439  2026-09-26/" "$sandbox/near_banner.console" > "$sandbox/near_banner_wrong.console"
run_case "S374 banner, reference line 1680439" refused "no line matching /\\^reference  81db9a3" -- bash "$N" banner "$near_out" "$sandbox/near_banner_wrong.console"
{ cat "$sandbox/near_banner.console"; echo "WARNING: the one-minute load average is 9.00 over 12 cores,"; } > "$sandbox/near_banner_load.console"
run_case "S374 banner, a load warning" refused "warned of load" -- bash "$N" banner "$near_out" "$sandbox/near_banner_load.console"

# The S126 banners against S267's own consoles, with HEAD at 81db9a3 and the candidate file
# naming the binary those runs played.
G checkout -q --detach 81db9a3 || die "checkout 81db9a3"
cp "$here/S126_boundary.sh" "$clone/adocs/data/S126_boundary.sh"
printf 'head=81db9a3\nbench=4707943\ncand_sha256=%s\n' "$pin_near" > "$cfile"
drift_out="$(sed -n 's/^out        //p' "$here/S267_drift.log")"
ltc_out="$(sed -n 's/^out        //p' "$here/S267_ltc.log")"
run_case "S126 banner drift, S267's drift log" ok "S126-BANNER-OK drift" -- bash "$B" banner drift "$drift_out" "$here/S267_drift.log"
run_case "S126 banner ltc, S267's 32+0.32 log" ok "S126-BANNER-OK ltc" -- bash "$B" banner ltc "$ltc_out" "$here/S267_ltc.log"
run_case "S126 banner ltc given the drift log" refused "no line matching /\\^tc 32" -- bash "$B" banner ltc "$drift_out" "$here/S267_drift.log"
sed -i "s/^cand_sha256=.*/cand_sha256=$pin/" "$cfile"
run_case "S126 banner drift, the file's sha256 not the binary's" refused "is not cand_sha256" -- bash "$B" banner drift "$drift_out" "$here/S267_drift.log"

echo
echo "S374-TEST: $passed of $total passed"
((passed == total))
