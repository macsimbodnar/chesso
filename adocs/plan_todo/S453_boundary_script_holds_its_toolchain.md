id:         S453
goal:       the next block boundary's launch script holds the toolchain that builds its candidate, as it holds both binaries: each tool `PATH` resolves is recorded and held against the reference build's, the compiler cmake uses is named by its own version line, the candidate's cmake lines are compared with the reference's by the script, its header says only what is true of the variables it leaves unrefused, and the reading of `preflight.txt` is a tracked step, not only the untracked run sheet's
accepts:    (1) a failing case first, observed red on the 2026-12-11 scripts' form before the fix: in the sandbox of `adocs/data/S374_boundary_test.sh`'s form, a `PATH` whose first entry holds a planted `c++` (or `ld`, `cmake`, `ninja`, `ccache`) is not refused by `adocs/data/S126_boundary.sh` in `drift` mode with the candidate absent; (2) the next boundary's script refuses before any build, with its marker, if any of the compiler, the C compiler, the assembler, the linker, `ar`, cmake and ninja resolves to a path other than the one the reference build's `CMakeCache.txt` records (`CMAKE_CXX_COMPILER`, `CMAKE_C_COMPILER`, `CMAKE_ASM_COMPILER`, `CMAKE_LINKER`, `CMAKE_AR`, `CMAKE_MAKE_PROGRAM`, `CMAKE_COMMAND`); the reference's cache records ccache only as the launcher's name, `ccache`, with no path, so ccache's resolved path is held against a path the script pins in its header and refused if it differs; each resolved path and its `readlink -f` target are written to `preflight.txt`; (3) after the candidate's build the script refuses, with its marker, unless the candidate's compiler and flags lines in its `CMakeCache.txt` equal the reference's, and it records the version line printed by the binary named in the candidate's `CMAKE_CXX_COMPILER`, not by whatever `g++` `PATH` finds; (4) the script's header states which variables it leaves unrefused and why, with no claim that every shell sets them (`TMPDIR` is allowed by choice); (5) the run sheet is untracked, so the reading of `preflight.txt` becomes tracked in two places: the script prints, as its last check before the first game, the tool lines, the cmake lines and the compiler line it holds, each beside its pinned value; and `DEV_MANUAL.md`'s "Running a boundary's readings again" lists reading that block of the console as a step before the first reading; (6) the sandbox test gains the cases of (1) to (3), each refusal observed, and its count is recorded; (7) `DEV_MANUAL.md`'s "Running a boundary's readings again" and `MANUAL.md` checked; both gated builds green and `./clang-format.sh --check` clean
touches:    adocs/data/ (the next boundary's launch scripts and their sandbox test, new files), DEV_MANUAL.md
excludes:   editing `adocs/data/S126_boundary.sh`, `adocs/data/S374_near_drift.sh` or `adocs/data/S374_boundary_test.sh`, which stay byte for byte as they ran on 2026-12-11 (the record stays; the fix lands in the next boundary's script or in the harness); any change to `fastchess.sh` unless it lands inside part II's harness batch under that batch's one 1000-game A/A (DEC-143); any change to the engine
decisions:  DEC-143, DEC-171, DEC-235, DEC-422, DEC-423
closes:     <!-- none: found by S374's fast checks, 2026-12-11, not an audit -->
blocks:
paused_by:
author:
done:

## Why

S374's fast checks found two gaps in the 2026-12-11 boundary scripts and nothing fixes them (S374's step file,
"What the fast check left for part two").

- **`PATH` is not held.** `adocs/data/S126_boundary.sh` `hold_side` builds a side only when its binary is absent.
  With both references cached, only the candidate is built, and the drift stage writes the candidate's sha256 from
  that build. A `PATH` that resolves another compiler would build the candidate with it, and every later hold
  would pass. On 2026-12-11 the coordinator checked by hand instead: before run 1, `command -v` of `c++`, `g++`,
  `cc`, `gcc`, `as`, `ld`, `cmake`, `ninja`, `git`, `ccache` and `make`, each under `/usr/bin`; after run 1, the
  candidate's ten cmake lines equal to the reference's.
- **The compiler line names the wrong binary.** `adocs/data/S126_boundary.sh` records `g++ --version` from `PATH`,
  not the version of the compiler cmake actually used. On 2026-12-11 `readlink -f` gives one file for both,
  `/usr/bin/x86_64-linux-gnu-g++-13`.
- **A false sentence.** `adocs/data/S126_boundary.sh`'s header leaves `TMPDIR` unrefused "since every shell sets
  them", and `adocs/data/S374_near_drift.sh` `build_names` points to that header. A shell of S374's session had no
  `TMPDIR`.
- **Nothing tracked reads `preflight.txt`.** The run sheet, which is untracked, did not ask for it; the coordinator
  read it by hand.

The reference builds record each tool's path. `.ref-builds/81db9a3/build/CMakeCache.txt` reads `/usr/bin/c++`,
`/usr/bin/cc` for C and the assembler, `/usr/bin/ld`, `/usr/bin/ar`, `/usr/bin/ninja` and `/usr/bin/cmake`. It
records ccache only as `CMAKE_CXX_COMPILER_LAUNCHER`'s value, `ccache`, with no path. The same build's
`CMakeFiles/3.28.3/CMakeCXXCompiler.cmake` records the compiler's version, 13.3.0.

## Class (BUGS as DEC-171 scopes it)

**A filler.** It is not reachable in ordinary play or on the UCI surface, and it moves no reported score, move or
line: on 2026-12-11 the hand checks held. It can move what a boundary's runs play only if `PATH` resolves another
tool, which nothing checks. It goes in the harness batch beside S451, and it must land before the next boundary
that builds a candidate.

## Amendment, 2026-12-17 (DEC-448, by the coordinator)

Written with the next boundary's own scripts and not held by the harness batch's A/A. Two facts since 2026-12-11:

- **The harness holds part of this already.** S361's `ref_cache_ok` compares a cached reference's compiler, its
  `--version` line and its release flags with the candidate's build and rebuilds it on a difference, and both scripts
  refuse a `build/` that is not plain Release. What stays this step's is `PATH` itself, ccache, the linker and the
  other tools, and the tracked reading of `preflight.txt`.
- **The compiler moved.** The machine's g++ went from `13.3.0-6ubuntu2~24.04.1` to `.2` on 2026-12-16 at 22:22, and
  the cached `1680439`, `7214ce5`, `81db9a3` and `0dca1a5` are builds of `.1`, each with a recorded sha256. A run on
  one of those names rebuilds it, so a hold on the recorded bytes refuses from now on. Before the next reading of the
  drift series: the pinned reference is built by both compilers, their code compared without the comment section, and
  the new sha256 pinned beside the old with that reading. The four `.1` binaries are kept aside on the workstation.
