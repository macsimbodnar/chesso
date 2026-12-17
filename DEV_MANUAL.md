# Developer manual

Layout, build, test, and the exact commands. `README.md` is the owner's
hand-written introduction and is not this file; `MANUAL.md` is for someone
running the engine rather than changing it. Tool setup and the traps in each
tool are in `TOOLCHAIN.md`. The rules that govern when a number is believable
are in `CLAUDE.md`.

## Layout

| path | what |
|---|---|
| `src/` | the engine. `bitboard.cpp` is move generation, make/unmake and SEE; `search.cpp` is the search; `evaluation.cpp` and `eval_tables.hpp` are the evaluation; `uci.hpp` and `chesso.cpp` are the protocol |
| `tests/` | doctest suites plus `bench_movegen` and `bench_eval`, the generator and evaluation benchmarks |
| `tools/` | measurement and analysis, not shipped with the engine |
| `adocs/` | the workflow state: specs, plan, steps, decisions, testing ledger |
| `adocs/data/` | raw output of runs a decision rests on, kept because regenerating it costs hours of reference search. `adocs/data/README.md` says what each file is |
| `books/` | opening books for match play. `8moves_v3.pgn` is committed and is what `rating.sh` plays; the unbalanced book `fastchess.sh` plays is 175 MB, gitignored, and fetched by `books/fetch_book.sh` against a pinned digest. Every book here comes from `official-stockfish/books` (CC0-1.0) and every one of them, committed or fetched, is pinned by both digests in that script |
| `.ref-builds/` | git worktrees created by `fastchess.sh`, gitignored |
| `.tuning/` | every run's outputs while the run is worked (`OUT` defaults here, DEC-235), gitignored but for the `.py` files `.gitignore` keeps (`!.tuning/*.py`); a finished run goes to the owner's archive, "Archive a finished run" below |
| tool config | tracked when it describes the project, ignored when it describes a machine. `CLAUDE.md` and `.cursor/rules/moltke.mdc` are the two agent pointers at `AGENTS.md`, `.vscode/` is the editor setup; `.claude/settings.local.json` is the one exception and is gitignored. DEC-051 |

Four build directories, all with `ccache` wired in: `build` (Release, the one
that gets measured), `build-debug` (asserts on), `build-prof` (RelWithDebInfo),
`build-tune` (Release with `-DCHESSO_TUNE=ON`, a tuning harness and **not** the
binary anything is measured on — see "The tune build" below). `build_release.sh`
adds `build-release-<arch>` per distributable target and `.pgo/` for the profile;
both are gitignored and neither is what a local measurement runs.

Every build directory also builds `chesso_engine_trace`, the engine's sources a
second time with `CHESSO_TRACE` defined, so `evaluate()` records the
coefficient of every weight it applies (S262, `src/eval_trace.hpp`). `tuner`,
`feature_audit` and `truncation_scan` (S276), `test_eval_trace` and
`test_tuner_gradient` link it; `chesso` never does, in any
configuration, and `build_release.sh` and `fastchess.sh` build `--target chesso`
alone. "What the tuner fits", under the tuner below, has the rest.

Nothing may reconfigure `build` behind your back. VS Code's CMake Tools used to:
it defaults to `${workspaceFolder}/build`, configures on open, and wrote Debug
and `CMAKE_C_COMPILER=gcc-14` into it against the g++ 13.3 DEC-049 pins.
`.vscode/settings.json` now points it at `build-debug`. DEC-052.

## Code style of the engine (`src/`)

Read this before editing `src/`. The owner ruled the refactor of the code that
ends in the engine on 2026-12-10, tests excluded (DEC-408). His request:
"tagliare via le parti morte o ridondanti", "renderlo piu compatto",
"renderlo piu efficiente", "piu omogeneo e lineare da leggere". His rules, in
his words: "lo stile del codice deve rispettare quello mio originale"; "deve
essere data oriented dove e' possibile in modo da evitare branching";
"evitare virtuosismi non necessari, keep it stupid, keep it simple"; "Ninete
oggetti, interfacce e cose simili dove non necessario"; "la semplicita' e le
performance sompra i virtuosismi e pattern e best practice"; "Ridurre i
commenti e cercare di fare in modo che il codice sia semplice e auto
esplicativo, commenti solo dove non e' immediatamente chiaro cosa succede";
"Commenti -> sistemare insieme al codice". His reference is his own 2025
lines on the branch `bitboard`: "uno spunto, una direzione", and "se lo
riesci a migliorare e' meglio". Tests and tools do not end in the engine and
are outside these rules. Rules 1 to 12 are the proposal's twelve as he accepted them; 13 to 15
state his 2025 lines, his answers and his words. Each rule names one line of
`src/` at `2f874677` that it keeps and one that it removes or changes;
`adocs/data/S423_refactor_analysis.md` has the counts by file and the proof
each class of change owes.

1. **Format.** `.clang-format` and `./clang-format.sh --check` decide layout.
   Keeps: `src/data_structures.hpp:34` `// clang-format off` above the FEN
   constants (his, 2025). Removes: `src/eval_tables.hpp:77`, a second
   `// clang-format off` while the one at line 15 is still open, and the extra
   `on` at 206: directives that change nothing.
2. **Names.** snake_case; types end in `_t`; enum values, macros and scalar
   constants UPPER; tables lower; "color", never "colour".
   Keeps: `src/bb_tables.hpp:192` `castling_rights =`. Removes:
   `src/bitboard.hpp:127` `bb_t pinned_pieces(..., int colour);`.
3. **Plain data.** A `struct` with public fields, and free functions. No
   `class`, `virtual`, `namespace`, `enum class` or smart pointer, so a
   file-local name is `static`.
   Keeps: `src/bitboard.cpp:768` `struct castling_rook_t`. Removes:
   `src/bitboard.hpp:203` `enum class repetition_kind_t`,
   `src/transposition_table.cpp:14` `namespace`, and `src/log.hpp:52` `class
   stopwatch_t` (his 2025 line; his words ask for no objects where none is
   needed).
4. **Pointers.** Engine state is passed by pointer.
   Keeps: `src/bitboard.cpp:1897` `bool load_FEN(const std::string& FEN,
   game_t* game, std::string* reason)`. Removes:
   `src/transposition_table.cpp:123` `int tt_worth(const tt_entry_t& entry,
   uint16_t now)`.
5. **Tables over branches.** A table indexed by color, piece or square in
   place of a branch, where the table is not slower; a template only where a
   gain measured above DEC-266's floor needs it.
   Keeps: `src/bitboard.cpp:1048` `board->castling &
   castling_rights[move.from] & castling_rights[move.to]`. Removes:
   `src/bitboard.cpp:31` `&board->bitboards[(color == WHITE) ? W_PAWN :
   B_PAWN]`.
6. **No lambda** but a thread's body.
   Keeps: `src/chesso.cpp:2304` `search_thread = std::thread([search_options]()
   {`. Removes: `src/evaluation.cpp:942` `const auto all = [pawns](bb_t need)
   {`.
7. **One loop form each**, over a bitboard and over the pieces. Over the
   pieces it is his 2025 form.
   Keeps: `src/bitboard.cpp:749` `for (int piece = W_PAWN; piece <= B_KING;
   ++piece) {`. Removes: `src/bitboard.cpp:3264` `for (int piece = 0; piece <
   12; ++piece) {`.
8. **Errors.** Bad input is logged with `LOG_E` and refused; an invariant is
   an `assert`; a check that no input reaches goes.
   Keeps: `src/bitboard.cpp:1908` `LOG_E << "Bad FEN string: " << FEN <<
   END_E;` (his, 2025). Removes: `src/bitboard.cpp:2128` `if
   (half_move.size() < 1) {` (`split_string` yields no empty section).
9. **Headers** hold declarations, structs, constants and inline hot helpers;
   their comments follow rule 10.
   Keeps: `src/bitboard.hpp:13` `const bb_tables_t* game_tables();` under its
   three-line comment. Removes: the 94-line comment block at
   `src/evaluation.hpp:870`.
10. **Comments** say what the code cannot: an encoding, a format rule, a
    hazard, a bound that is not obvious. One to three lines. No step,
    decision or audit id, no history, no measurement, no Markdown, no
    commented-out code; history lives in `adocs/`. The Polyglot table's
    source and splitmix64's dedication, which the provenance record cites in
    place, stay.
    Keeps: `src/search.cpp:108` `0 is not "no previous move" to the index
    arithmetic, it is the real (W_PAWN, a8) cell` (the `S222.` before it
    goes). Removes: `src/utils.cpp:147` `// res += piece_to_char(piece);`.
11. **Length.** A function over 150 lines is a search routine or a parser,
    and reads as labelled stages. The evaluation's term functions keep their
    structure until phase two.
    Keeps: `src/bitboard.cpp:1897` `load_FEN`, a parser of 527 lines.
    Removes: `src/search.cpp:1591` `negamax_at` as 1810 lines with no stage
    labels.
12. **Simple.** Simpler wins over cleverer; faster wins over plainer only
    when measured (DEC-266).
    Keeps: `src/bitboard.cpp:36` `if (tables->knight_attacks[index] &
    pieces[1]) { return true; }`. Removes: `src/evaluation.cpp:3774`
    `std::conditional_t<collect, king_danger_t, no_danger_t>`.
13. **Constants.** A scalar constant is `constexpr` and UPPER, as his 2025
    `static constexpr int MIN`; his `#define` move and bit macros stay.
    Keeps: `src/data_structures.hpp:155` `#define MOVE_FROM(move)`. Removes:
    `src/evaluation.cpp:207` `static constexpr bool trace_build = true;` (a
    lower-case scalar).
14. **The owner's answers.** Test- and tool-only code that moves cleanly
    goes to a support library the tests and tools link; the evaluation's
    and the search's probes stay in the engine. `data_structures.hpp` stays
    one header. His dead debug helpers go; `print_nice_board` and
    `print_move` stay. The zero-weight evaluation terms stay. No step alters
    play.
    Keeps: `src/search.cpp:283` `int search_lmr_reduction_probe(` and
    `src/evaluation.cpp:308` `doubled_file_mg` (all zero). Removes:
    `src/utils.cpp:160` `std::string print_bboard(bb_t board)`.
15. **Comments move with their code.** A commit that changes code fixes the
    comments on it in the same commit.
    Keeps: `src/transposition_table.cpp:122` `// What replacement weighs an
    entry at: its depth, less what its age costs.`, still true when rule 4
    changes the line below it. Removes: `src/eval_tables.hpp:63` `A pawn
    priced at 78`: the pawn is 84 at line 17; the value moved and its
    comment did not.

What each class of change proves before it lands -- object code
byte-identical for a comment-only commit (`tools/object_identity.py`), INV-6
for a behaviour-neutral change, DEC-266's floor for a speed claim -- is in
`adocs/data/S423_refactor_analysis.md` under "The proofs".

The comment-only proof, at `nice -n 19` (four builds of the engine):

```bash
python3 -B tools/object_identity.py --scratch .tuning/oi HEAD~1 HEAD
python3 -B tools/object_identity.py --scratch .tuning/oi HEAD --worktree
```

`--scratch` names a directory that does not exist or is empty. Both sides are
built at one path with no git repository visible, release and tune; exit 0
and `OBJECT-IDENTITY: identical` when every object matches and every `src/`
file whose text differs has the same tokens without its comments, 1 naming
what differs, 2 when it cannot answer. Its docstring lists what it cannot
see: the Debug build, where each `assert` carries its line. The fast test
`test_object_identity` holds it to planted one-token changes and to a unit
built on one side only.

## Build

```bash
cmake --build build -j12
```

**The tests build against `tests/doctest`, a submodule**, which a clone checks
out with `git submodule update --init`; without it the test build stops at the
missing `doctest.h` (GCC: `fatal error: doctest.h: No such file or directory`).
`.gitmodules` names it by `https://github.com/doctest/doctest.git`, and
`git submodule update --init` in a clone with no URL configured takes that one.
S413 showed that the host lists the tag at the pinned commit to a client with
no key (`git ls-remote`), and ran no fetch over that URL. A clone that
initialised the submodule before S413 keeps the old
`git@github.com:doctest/doctest.git` in its `.git/config` when the change
arrives; one that never initialised it has no URL there, before or after. To
follow the change, the first runs `git submodule sync`, which rewrites that URL
and the checked-out submodule's `origin` to the https one, then
`git submodule update --init` as usual; for the second, sync changes nothing and
`git submodule update --init` alone takes the https URL. A clone that already
holds the submodule needs neither to keep building: the build reads the
checked-out files, and by default the pull fetches nothing into a submodule
whose commit did not move. On the workstation `git submodule sync` would also
replace the local path S254 configured, and the submodule line under "Mutation
check" below would then ask GitHub for doctest.

Configure a directory that does not exist yet, with ccache:

```bash
cmake -S . -B build       -DCMAKE_BUILD_TYPE=Release       -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
cmake -S . -B build-debug -DCMAKE_BUILD_TYPE=Debug         -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
cmake -S . -B build-prof  -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
cmake -S . -B build-tune  -DCMAKE_BUILD_TYPE=Release        -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCHESSO_TUNE=ON
```

Do not point CMake at Homebrew clang. Different compiler, different codegen, and
every recorded benchmark becomes incomparable.

**On the workstation, a `clang++-22` build is a compile check, never a measured
binary** (S297). The same `-Wall -Wextra -Werror` catches different things in
the two front ends: GCC 13 does not flag a variable that is only ever
incremented, and clang does (`-Wunused-but-set-variable`). So the owner's macOS
build, Apple clang, stopped in `tools/tuner_trace.hpp` while the workstation's
GCC gate was green. **The check is stage 6 of `tools/gate_extra.sh`** (S298),
so it runs weekly with the rest of that gate; "The extra gate" under Test has
what it configures and how it picks its clang. It builds two scratch
directories, `build-clang` and `build-clang-tune`, with clang, the project's
own flags and libc++, the Mac's standard library. Release, because Debug turns
the unused-* warnings off. Ninja and `-k 0`, so that every error shows at once.
Then both fast suites. Run alone, and then, while fixing what it found, the two
directories it leaves:

```bash
export CLANG_FORMAT_MAJOR=22          # this machine only, DEC-146
STAGES=clang tools/gate_extra.sh      # configures, builds and tests both
cmake --build build-clang      -j12 -- -k 0 && ctest --test-dir build-clang      -L fast --output-on-failure
cmake --build build-clang-tune -j12 -- -k 0 && ctest --test-dir build-clang-tune -L fast --output-on-failure
```

The configure lines are the stage's own, in `clang_half()`, and nowhere else,
so the directories are always configured one way. S297's recipe passed the
compiler as `CC` and `CXX`, which a directory that already exists ignores; the
stage passes it as `-DCMAKE_C_COMPILER` and `-DCMAKE_CXX_COMPILER` and then
refuses a cache that holds anything but clang.

**A second thing clang refuses and GCC does not** (S340): a `static` function
whose only callers sit under an `if constexpr` that is false in the engine
library. S124's endgame family at its identity left `mopup_terms()` and
`scaled_taper()` so, behind `mopup_live` and `endgame_scale_live` (since S369
mop-up ships off zero, `mopup_live` is true and only `scaled_taper()` is left
so), and clang stopped on `-Wunneeded-internal-declaration` in both directories. The form for
it is `[[maybe_unused]]` on the definition, with a comment saying which build
may not need the function, as `pawn_entry_of()` already had; no flag is added
or turned off.

**A test population drawn by the standard library differs under libc++**
(S341). The standard fixes what `std::mt19937` returns from a seed, but not the
algorithm of `std::shuffle` or of any `std::*_distribution`, so one seed draws
other positions under libstdc++ and libc++. A number pinned on such a draw holds
under one library alone: `test_tuner_gradient`'s endgame factor case read green
under GCC over 5717 rows and 4.70154e-6 under clang over 5696, the rows each
library's draw left it. A population a
golden rests on draws from the generator's raw output with arithmetic the tree
states itself, as `tests/test_endgame_positions.hpp`'s `shuffle_squares()` and
the coverage-row programs' `rng() % n` do; a draw whose test holds for any
population may keep the library's. S341's step file has the inventory.
`tools/datagen.cpp` keeps its `std::uniform_int_distribution` on purpose
(DEC-359): a corpus seed replays its games only under the standard library its
`datagen` was built against, and changing the draw would move what every
recorded seed plays under GCC.

**The flags a Release unit compiles with**, as the build directory's
`compile_commands.json` shows them: `-O3 -DNDEBUG` (CMake's own Release flags),
`-std=gnu++20` (`CMAKE_CXX_STANDARD 20` in `CMakeLists.txt`, extensions left on),
the arch flag (`-march=native` in `build/`, `cmake/arch.cmake`, below), the
branch padding `-Wa,-mbranches-within-32B-boundaries` where the arch is `native`
and the assembler takes it (`cmake/arch.cmake`, next paragraph) and
`-Wall -Wextra -Werror` (`CMakeLists.txt`, which turns the three unused-*
warnings off in Debug). `build-tune/` adds `-DCHESSO_TUNE` (`src/CMakeLists.txt`);
`build_release.sh` adds the profile flags (`cmake/pgo.cmake`, below). The arch
flag reaches every target, Debug builds included, and so does the padding, on
the C++ units only (the one assembly file holds data).

**Branches are padded off 32-byte boundaries, and that is a measurement** (S273).
GNU as pads conditional jumps, macro-fused compare-and-jumps and direct
unconditional jumps (its `-malign-branch` default, `jcc+fused+jmp`) so none
crosses or ends on a 32-byte boundary; calls, returns and indirect jumps are not
padded. A jump crossing or ending on such a boundary is the trigger of the
Skylake family's jump-conditional-code erratum, which the workstation's i7-8700K
carries: with the microcode fix it is not kept in the decoded-uop cache. Padded against unpadded in the tree's layout
and four perturbations of it (`-falign-functions=64`, a dummy function in every
unit, the link order reversed, and S270's inline `game_tables()` diff applied),
single-process timings read -1.5 to -3.7 % cycles for +0.5 % instructions, wall
+1.50 to +3.11 %, every layout the same sign. A padded PGO `bmi2` build read
the same sign at a similar size, in a run the machine disturbed. It also takes
most of the layout out of a timing: an unrelated layout change moved cycles by
up to 1.8 % unpadded and by 0.3 % at most padded, inside an A/A's own noise.
**Only `native` takes it; the shipped `bmi2` binary is unpadded** (S274,
DEC-267). `bmi2`'s x86-64-v3 parts include the Skylake family, but also
Haswell, Broadwell, Ice Lake on and Zen3 on, which have no erratum; there the
padding costs +0.8 to +0.9 % instructions and +3 % `.text` in the PGO build, and
what that costs in time has not been measured. `avx2` and `portable` do not
take it either, their parts having no erratum. Configure prints which you have,
and a toolchain whose assembler rejects the flag builds without it and says so.
clang 22 on Linux rejects the `-Wa,` form (it spells the flag without it); Apple
clang on the M1 was not run, and the same guard covers it:

```
-- Branch padding on (-Wa,-mbranches-within-32B-boundaries)
-- Branch padding unavailable: Clang 22.1.8 rejected '-Wa,-mbranches-within-32B-boundaries', built without it
-- Branch padding off for bmi2
```

**A Skylake-family build gains 1.5 to 3 %, and it is one edit away.** A
Skylake-family part (Intel 6th to 10th generation desktop) gains 1.5 to 3 %
wall from the flag, measured single-process on this machine (S273). On such a
machine the default `build/` (`native`) has it already. For a distributable
binary there is no CMake option: in `cmake/arch.cmake`, add
`OR CHESSO_ARCH STREQUAL "bmi2"` to the `if()` that sets
`chesso_branch_pad_flag` (the identical `if()` above it prints the `Arch` line
and is not the one), then run `./build_release.sh bmi2`. Configure then prints
`Branch padding on`, `CHESSO_BRANCH_PAD` records `ON`, every C++ unit carries
the flag, and the binary's `id name` carries `-dirty` from the edit
(`cmake/build_info.cmake`). Passing the flag through `CXXFLAGS` instead reaches
every C++ unit too, but `CHESSO_BRANCH_PAD` still records `OFF`, so the cache
no longer says what was applied. What the flag costs on parts without the
erratum is unmeasured, which is why it does not ship.

A `REF=<sha>` older than S273 builds unpadded, and `fastchess.sh`'s banner says
so on its `padding` line. With `build/` configured `bmi2`, a side built from a
commit from S273's up to but not including S274's own is padded and one from
S274's commit on is not: the reference, and under `CAND` the candidate too,
since `build_ref` builds both sides with `build/`'s arch. The banner says that
too. The difference is about 1.5 to 3 % in single-process timings; a
full-concurrency match was not measured. The readings are in
`adocs/data/S273_timing.txt`.

**No link-time optimization, and that is a measurement** (S270). CMake's
`INTERPROCEDURAL_OPTIMIZATION`, which is `-flto=auto -fno-fat-lto-objects` under
g++ 13.3, was node-identical and 1.59 % slower on the workstation (24
interleaved pairs, CI -1.75 .. -1.44 %; +0.9 to +1.1 % instructions), the
opposite of the M1's clang reading in the 2026-10-08 audit's F03. A full `-j12`
build without ccache took 53.9 s with it and 46.1 s without. The CMake that
enabled it is `adocs/data/S270_lto.diff`, and its comment has the one trap it
carries: `-Werror` does not reach a warning raised at the link-time step unless
the link line repeats it.

## The instruction set, and which binary ships

`-DCHESSO_ARCH=`, four values, and the default is the one that must never be
distributed. `cmake/arch.cmake` is the table and every flag set in it is put to
the compiler by `check_cxx_compiler_flag` before it is used — a silently dropped
flag would leave a target named for an instruction set it does not target.

| `CHESSO_ARCH` | flags | for |
|---|---|---|
| `bmi2` | `-march=x86-64-v3` | **the target that ships to a rating list.** Intel Haswell (2013) onward, AMD Zen3 (2020) onward. Unpadded (DEC-267): branch padding gains a Skylake-family part 1.5 to 3 % (S273), but its cost on the parts without that family's erratum (Haswell, Broadwell, Ice Lake on, Zen3 on) is not measured. A padded build is one edit of `cmake/arch.cmake` away (Build, above) |
| `avx2` | `-march=x86-64-v3 -mno-bmi2` | Zen1 and Zen2, where PEXT and PDEP are microcoded at about 18 cycles against Intel's 3. `__BMI2__` is undefined here and that is the switch S032's magic path keys off |
| `portable` | `-march=x86-64-v2` | the fallback. SSE4.2 and POPCNT, so Nehalem (2008) and Bulldozer (2011) onward |
| `native` | `-march=native`, branch padding | **this machine only, default, never distributed.** `build/` is the directory that gets measured and a local measurement wants the code the machine can run; the same file on anything older than this part raises SIGILL rather than running slowly. `build_release.sh` refuses the name |

The step that added this is S104 and the reason it exists is one number: the
release build carried **no** architecture flag, so `std::popcount` compiled to a
software SWAR popcount and `objdump -d build/src/chesso | grep -c popcnt`
returned **0** at `20d058a`. `count_bits` runs once per piece per evaluation in
the mobility and king-safety loops, in `game_phase`, and throughout move
generation. Configure time says which target you have:

```
-- Arch native (-march=native) -- THIS MACHINE ONLY, never distributed
-- Arch bmi2 (-march=x86-64-v3)
```

The arch flags are directory wide and set before any target exists, so the tests
and the benchmarks are built for the same instruction set as the engine. A
benchmark built for a different target is measuring a different binary.

## The release build: profile-guided, one arch at a time

```bash
./build_release.sh bmi2        # ships. Output: build-release-bmi2/src/chesso
./build_release.sh all         # bmi2, avx2, portable
```

Three passes — instrumented build, workload, optimised build — in **one** build
directory, over a profile under `.pgo/<arch>` which is gitignored and regenerated
per build. A profile is a property of one workload run against one source tree and
a stale one reads as provenance while being noise, so `-Wcoverage-mismatch` is
left as the error `-Werror` makes it: a profile that does not match these sources
stops the build rather than being corrected past. The flags are scoped to
`chesso_engine` and `chesso` rather than added directory wide, so `ctest` and the
tuner stay out of a two-pass build they gain nothing from.

**One directory, and it is load bearing.** GCC names a `.gcda` by mangling the
absolute path of the object that wrote it —
`#home#max#ws#chesso#build-release-bmi2#src#CMakeFiles#chesso_engine.dir#search.cpp.gcda`
— and looks it up under the same name on the way back in. Two build directories
give two different object paths, so every lookup misses, every translation unit
compiles with no profile at all, and the binary is an ordinary `-O3` build wearing
a PGO label. **That is not hypothetical: it is what the first version of this
script did, and it measured as PGO being worth zero.** Pass 3 reconfigures the
same directory.

**`-Wmissing-profile` is the check that catches it, so nothing silences it
tree-wide.** Under `-Werror` a missing profile stops the build, which is the right
outcome — a binary that quietly is not profile-guided is worse than one that does
not build. Blanket-silencing it was the first version of `cmake/pgo.cmake` and it
is what let the two-directory bug hide. Exactly two translation units are exempt,
by name, because the engine binary references none of their symbols: the linker
never pulls their objects out of the static library, their gcov constructors
never run and no `.gcda` can be written for them by any workload. Every caller
of `src/search_params.cpp` sits inside `#ifdef CHESSO_TUNE` (in `command_uci`
and `command_setoption`, `src/chesso.cpp`); `src/leaf_walk.cpp` is called by
`datagen` and `test_leaf_walk` and by no engine binary, though the `SRCS` glob
compiles it into `chesso_engine`. Eight of the ten `.cpp` files in `src/` get a
profile, the error stays live for all eight, and eight is the `profile files`
count the script prints after its workload. A new file in `src/` that no engine
binary links stops pass 3 the same way, and is exempted in `cmake/pgo.cmake`
only for the same reason.

**Release builds work again from S302 (2026-10-30).** From S082's commit, which
added `src/leaf_walk.cpp`, until S302 named it beside `src/search_params.cpp`,
pass 3 stopped on it with `-Werror=missing-profile` and no release binary could
be built; S274's, 2026-10-12, is the last on record before the gap. S302 ran
`portable`, `bmi2` and `avx2` through all three passes, and each binary's
`chesso bench` total equals `build/`'s.

**The workload is the part that decides whether PGO is worth anything.** It is a
fixed-depth search — depth 10, `PGO_DEPTH` overrides — over **400 positions, 16
from each of the 25 values of the phase column `adocs/data/S018_raw.tsv`
recorded**, the engine's own `game_phase()` under that file's phase weights;
the file is 13522 positions chesso actually reached in 210 of its own games.
The script prints the workload's size as it runs: the
sum over the positions of the last `info ... nodes` each search reports, and
the instrumented pass's wall time. It moves with every change to the search;
on 2026-10-12 at `298788b` (S274) it read 21219197 nodes in 20 s. Two things
it is deliberately not:

- **not perft.** perft measures generate, make and unmake. It never evaluates,
  never orders a move and never probes the table, so a profile taken from it
  would tell the compiler that three quarters of the hot code is cold.
- **not one position.** The branch that matters in an endgame is not the branch
  that matters in a middlegame. Stratifying by phase is what stops the middlegame
  answering for the endgame, the same sampling `adocs/data/S021_aspiration_sweep.py`
  uses and for the same reason.

It runs serially through one process, which is a choice against DEC-050's
default: twelve concurrent instrumented processes would finish in a twelfth of
the time, but `.gcda` merge-on-exit would then depend on the scheduler and the
profile would stop being a function of the source tree. One process also leaves
the transposition table warm across positions, which is the regime a game's
later moves search in.

The driver waits for `bestmove` between positions and that is not optional — see
"Wait for `bestmove` when you script it" below. The first version of it did not,
and the 400-position workload finished in under a second having profiled a
depth-1 tree.

**What it bought, measured 2026-08-19 against `20d058a`.** One interleaved run,
10 rotating triples of base / arch-only / arch+PGO so a first-or-last bias
cancels, each run 400 positions at depth 10 **that the profile was not trained
on** — timing a profile-guided binary on its own workload is not a measurement of
it:

```
base (no arch flag, no PGO)   median 17.409s   spread 6.70 %
bmi2, no PGO                  median 15.432s   +12.62 %   CI +11.19 .. +14.06
bmi2 + PGO, what ships        median 14.722s   +18.22 %   CI +16.19 .. +20.28
```

Ratio 0.8459 geometric mean, paired **t −21.90** over 10 pairs. The arch flag is
+12.62 % and the profile the remaining **+4.98 %**. At the published 1.43 Elo per
percent that is **+26.1 Elo — a conversion, not a verdict**, and DEC-083 is why no
SPRT is owed: the node count is identical, so the two binaries play identical
games and a match between them measures nothing but the clock.

**The overfit is small and was checked rather than assumed.** The same run over
the 400 *training* positions reads +18.65 % (CI +18.47 .. +18.83) for the shipping
build against +18.22 % held out — 0.43 points. That run also shows what a quiet
machine looks like: spread 0.45 % against 6.70 % on the held-out run an hour
earlier. **The pairing is what carries the result, not the timer.**

Machine resolution beside it, same session: `bench_movegen` **814.3 ms** for 12 M
perft nodes, **resolution 0.2 %**, spread 0.5 %; `bench_eval` **53.90 ns a call,
resolution 0.2 %**, spread 3.9 %.

`build_release.sh` builds `--target chesso` and nothing else, so the release
directories carry no test binaries. To run the suite against the binary that
ships, build the rest of that directory first — the tests are not profile-guided,
only `chesso_engine` and `chesso` are, so this adds nothing to what ships:

```bash
cmake --build build-release-bmi2 -j12 && ctest --test-dir build-release-bmi2 -L fast
```

## The tune build

`-DCHESSO_TUNE=ON`. Every parameter in `src/search_params.hpp` stops being an
`inline constexpr int` the compiler folds and becomes a variable settable over
UCI. S073 built it so the hand-tunes then planned, S068 and S039, and the SPSA driver S084
need one build rather than one build per point measured. S068 is done and used it
for exactly one thing — node counts and suite runs, never a strength number,
which is the rule immediately below. The sweeps in `adocs/data/S033_rfp_*.sh`
recompiled per point with `-DRFP_MARGIN=$margin`, which
`2026-08-16_plan_review-F04` found no longer builds; `setoption` replaces it and
the scripts are historical evidence, not a method to re-run.

**It is not the release binary and no strength number is ever taken on it.** A
constant the compiler folds is not the same code as a variable it must load, and
the difference shows up in a timed match rather than in a node count. S085 is
where a tuned value comes back and is measured by an SPRT of the **shipping**
build carrying it.

```bash
cmake --build build-tune -j12
./build-tune/src/chesso
setoption name RfpMargin value 120
```

The parameters, their defaults and their ranges are the table in `MANUAL.md`. An
out-of-range value is refused rather than clamped
(`src/search_params.hpp`, `search_param_set`), and so is a name that is not in
the table.

**Both refusals are observable since S137, and this paragraph said otherwise
twice before that.** Each one prints a single `info string` line on stdout, in
the tune build only:

```
info string refused [<name>] value <value>, outside [<min>, <max>]
info string refused [<name>] value <value>, not an integer, range [<min>, <max>]
info string refused [<name>], unknown option
```

A legal value prints nothing, which is what makes a line evidence rather than
narration. The whole value has to be an integer: `0x50`, `120.9` and `12x` are
refused rather than read up to the first character that does not fit, which is
what `std::stoi` did until the review of S137's own diff. `Use Book`, `Hash` and
`Threads` are outside all of this — their handlers are the release build's, so a
bad value for one of them is still log-only, which under `NDEBUG` is nothing.
`Book File` is the one exception S172 added: a book it cannot load is reported
as `info string book [<path>] not loaded: <why>` in both builds, because the
value is a path a person typed and silence there reads as success.

Until S137 the refusal went to `LOG_W` — `if (false) std::clog` under `NDEBUG`
(`src/log.hpp`), and `build-tune` is a Release build — so a tuner that sent an
impossible value or misspelled a name played its games against a compiled
default and could not tell. DEC-093.

There is still **no readback**: `uci` re-prints each parameter's compiled
default, not its live value.

```
setoption name RfpMargin value 120
uci                     # still prints "default 75"
```

So the confirmation a value was taken is the absence of a refusal line plus the
node count below, not a query. `tools/spsa_driver.py` clamps every value itself
regardless — a driver that depends on the engine refusing correctly has moved
its own correctness into the thing it is measuring.

It works, and this is the measurement rather than the claim. The midgame
position of `tools/search_bench.py` at depth 9, driven over UCI on
`build-tune`, **re-measured at S137's commit**: **164302 nodes at `RfpMargin`
75, 223857 at 100, 474204 at 300, 742729 at 2000**, best move `c3d5`
throughout, and 164302 again with no `setoption` sent at all. 164302 is what
the release build reports, to the node — 75 is the shipping default since S068
(2026-08-17), and the 100 figure was the one that matched before that step.

**Those numbers move with the search and this paragraph has been stale once.**
It read 213509 / 292313 / 549374 / 917971 from S068's completing commit until
2026-08-19 — correct when written, and wrong by the time it was next read,
because every step that changes the tree changes it and none of them came here.
Which step first broke it is not recorded and was not dug out; S021 and S094
both moved the release count. A number in this file is a claim about the
current binary, so re-measure it rather than quote it, the same way
`search_bench.py`'s own figures below carry the commit they were taken at.

**Wait for `bestmove` when you script it.** `go` runs on its own thread, so
`printf 'go depth 9\nquit\n' | ./build-tune/src/chesso` sends `quit` into a
running search and reports the depth-1 count — 283 nodes on that position, from
a search that was cut off rather than finished. `tools/search_bench.py` reads
until `bestmove` and is the shape to copy.

Configure time says which one you have:

```
-- Tune build ON: the search parameters are UCI options. NOT the release binary
-- Tune build OFF
```

Two things about it are held by tests rather than by care:

- `tests/test_search_params.cpp` compiles into **both** builds and holds each
  one's live values against the rows `search_param_info()` returns from
  `src/search_params.cpp`, which sit outside every `#ifdef CHESSO_TUNE` and are
  therefore the same rows in both. A binary cannot be two builds at once, so
  the two are compared through that common anchor: `live == defaults` in each
  build gives `live == live` across them, member by member. It also pins each
  default to the value that ships, so a step that changes one says so in the
  same commit.
- Every `setoption` rebuilds whatever was derived from a parameter.
  `lmr_table` is built once from `LMR_BASE` and `LMR_DIVISOR`, so a setter that
  moved a coefficient and left the table alone would report success and change
  nothing; `search_lmr_reduction_probe()` exists in the tune build for the test
  that would catch it.

`test_uci_surface` grows one expected option line per parameter under
`CHESSO_TUNE` and requires `MANUAL.md` to document every name, so a parameter
added here cannot reach a tuner undocumented. The release build's three golden
option lines are asserted to still be exactly three.

Neutrality, measured at S073's commit against `e78faed`, all three positions at
depth 9 and both configurations: **292313 / 1026739 / 103001 nodes, best moves
`c3d5` / `e2a6` / `d7c8q`**, identical for `build` before the change, `build`
after it, and `build-tune` with no `setoption` sent. That is INV-6 discharged;
no SPRT is owed.

## Tune search parameters with SPSA

`tools/spsa_driver.py`, S084. Simultaneous perturbation stochastic
approximation over the tune build's UCI parameters: two objective evaluations
per iteration whatever the dimensionality, so twenty-two parameters cost what
one costs. The alternative is what S068 did — one step, one source
edit, one rebuild and one SPRT per number.

The installed fastchess -- `alpha 1.8.1 20260720-daa3ea2` on the workstation, the build every verdict since S105 was measured with, `alpha 1.8.2 20260729-74deac2` on the MacBook (S226, 2026-09-13) -- has no tuning mode of its
own, so the driver builds the match itself: one short `fastchess` run per
iteration, theta+ as the first `-engine` and theta- as the second, `-games 2
-repeat -rounds <pairs>`, no `-sprt`. `fastchess.sh` is untouched — that is the
SPRT harness and this is not an SPRT.

Validate a config before spending anything on it:

```bash
tools/spsa_driver.py check tools/spsa_dryrun.json --engine build-tune/src/chesso
```

That is not a formality. Every name is checked against the binary's own `uci`
listing and every bound against the binary's, before any option is sent — the
`info string` refusals S137 added are a backstop for a run already under way,
not a substitute for validating a config that has not started. Then it proves
`setoption` reaches the search, **for every parameter in the config and not for
one** (S214, `2026-09-10_adversarial-F29`): each axis is searched at both of its
own bounds and the two node counts have to differ, or the axis fails the check
by name. An option the binary accepts and no code reads is accepted in silence,
so such an axis would random-walk through a run and read exactly like a tuned
one. Bounds that round to the *same* UCI value — `uci_value` clamps and rounds,
so `min 1.2 / max 1.4` is 1 and 1 — are refused by name as a config fault
before any probe, because both probes would then be the same probe and the axis
would be blamed for the config. A config that will not load, or an engine that
fails under the check — will not start, closes its output before `bestmove`,
prints a node count that is no number — ends it in one `ERROR:` line and
`SPSA-FAILED`, exit 1, with that engine killed (S304). A bad command line is
argparse's exit 2, before any of this, and a signal prints nothing.

The probes are a ladder, cheapest first, stopping at the first one that
separates: depth 9 on the midgame position, depth 13 on it, depth 13 on the
tactical position, then a one-second clock with an increment
(`go wtime 1000 btime 1000 winc 200 binc 200`). The clock rung exists because
nothing under `go depth` consults a clock, so the twelve `Tm*` parameters are
invisible to a fixed-depth probe however deep it goes.

A clock probe's node count is not a function of the options alone, so a clock
rung that separates is confirmed: **five measurements at each bound, and every
one of the five has to give the same count**, or the rung's verdict is *not
repeatable* and never *reachable*. Both bounds, not one. Confirming the low
bound alone — which is what this did until the fast check over S214 caught it —
leaves the whole failure standing: a dead axis whose clock count is bimodal,
mode A with probability p, passes whenever the two low samples land on one mode
and the single unconfirmed high sample lands on the other, which is `p(1-p)`,
21 % at a 70/30 split, per axis, over the nine axes only this rung reaches.
Requiring n agreeing samples at each bound leaves `2(p(1-p))^n`: at the worst
case 12.5 % for n = 2, 0.78 % for n = 4 and 0.20 % for n = 5. Two is a halving
where two orders of magnitude were needed, which is why it is five. The cost is
paid only where it buys something — the 19 axes that separate at depth 9 never
reach this rung, an axis that agrees at both bounds is done after one pair, and
a jittery one bails at the first disagreeing sample.

Measured here 2026-09-12 on the tune build, 28 tunable axes (every spin option
but `Hash` and `Threads`): **15.4 s, 27 reachable**. The 19 search parameters
all separate at the first rung — `RfpMargin` 0 searched 54843 nodes and 2000
searched 569950 at depth 9 — and eight of the nine `Tm*` ones separate on the
clock. `tools/spsa_dryrun.json` costs 0.2 s and the 12-axis
`tools/spsa_s085.json` 0.7 s, both unchanged: neither reaches the clock rung.
`spsa_s085.json` is the record of what S085 ran and not a runnable config
(DEC-200): `check` refuses it by name, its `RfpMinPly` minimum of 0 against the
binary's 3, and the 0.7 s is the probe of its other eleven axes.

**Expect a `Tm*` axis to come back *not repeatable*, and how often depends on
what else the machine is doing.** Ten runs at load ~0.3: six named
`TmHardPercent` alone, four named one further `Tm*` axis. Ten runs at load 0.87
with a second agent session live: one clean, the rest naming one to three of
`TmSuddenDeathPercent`, `TmStabilityPercent`, `TmScaleMinPercent`. That is the
guard working — a clock count that moves on its own cannot decide anything, and
the check says so instead of reporting the axis as reached — but it means
**this check is not a gate you can clear while an agent session is running**.
Run it on an idle machine, as you would a match.

More samples of the same rung will not help, and it is worth knowing why: the
clock counts quantise to a handful of iteration boundaries, and where the
repetition fails the jitter is between *the same two values that also appear at
the other bound* — five samples each of all nine `Tm*` axes gave
`TmStabilityMax` `{638719, 949446}` low against `{638719}` high, and
`TmScaleMinPercent` the mirror. A looser criterion buys nothing there: asking
for disjoint sample bands rather than exact repetition separates the same 6 of
9. Deciding `Tm*` reachability on a busy machine needs a different instrument,
not a bigger sample.

The failure lists what every rung actually measured, so the two cases read
apart — *both searched N nodes* on every rung is a dead axis, *separated once
and did not repeat* is a busy machine.

**`TmHardPercent` is the one axis no probe here reaches, and that is a property
of the parameter.** At the shipped `TmSoftPercent` 60 the scaled soft limit is
at most `0.6 * 1.5 = 0.9` of the base allocation (`search_time_scale_percent`
tops out at 150 % with `TmStabilityPercent` 4 and `TmFallingPercent` 50), and the
hard limit at the probe's low value of 100 — the lowest that range allows, and
well below the 300 that ships — is a full `1.0` of it, so the clamp
`soft = min(soft, hard)` can never bind and the hard timer only fires when a
single iteration overruns its start-plus-11 %. Nothing observable moves.
Tuning that axis on its own is therefore tuning something the search almost
never consults — which is what the check is telling you, and not a false alarm
to be silenced.

Run it:

```bash
tools/spsa_driver.py run <config.json> --out .spsa/<name>
```

`--resume` continues from the checkpoint. `.spsa/` is gitignored.

**A run directory belongs to one run** (S364, `2026-12-01_tools_methods-F05`).
Without `--resume`, a `--out` that already holds `checkpoint.json`,
`trajectory.tsv` or `engine.snapshot` is refused, the files named, before
anything is written (`RUN_FILES` and the `used` check at the top of `run()`):
the run used to append its rows under the earlier run's header, rewrite
`run.json`, and play the earlier run's `engine.snapshot` whatever its own config
named. An empty directory, which the lane runners `mkdir` first, is accepted.
With `--resume`, a match run's checkpoint carries `engine_sha256`, the
snapshot's sha256, and the resume refuses a snapshot that no longer hashes to
it, a snapshot that is missing (copying the build in would continue the run on
another engine), and a checkpoint written before S364, which stores no
`engine_sha256` at all: refused rather than trusted, because nothing else tells
the run's engine from a build copied in since. Such a run cannot be continued,
and the refusal says so: start a fresh run with a new `--out`. A `--sim` run has
no snapshot and its checkpoint no such field.

### The config

`tools/spsa_dryrun.json` is the smoke config and the format, verbatim:

```json
{
  "iterations": 2,
  "pairs_per_iter": 2,
  "seed": 1,
  "r_end": 0.002,
  "match": {
    "engine": "build-tune/src/chesso",
    "tc": "1+0.01",
    "book": "books/8moves_v3.pgn",
    "book_format": "pgn",
    "book_size": 34700,
    "hash": 16,
    "threads": 1,
    "concurrency": 12
  },
  "params": [
    { "name": "RfpMargin",       "start": 75,  "min": 0, "max": 2000, "c_end": 4 },
    { "name": "LmrDivisor",      "start": 225, "min": 1, "max": 2000, "c_end": 8 },
    { "name": "MaxQsearchDepth", "start": 8,   "min": 1, "max": 64,   "c_end": 1 }
  ]
}
```

`alpha` 0.602, `gamma` 0.101, `a_ratio` 0.1 and `r_end` 0.002 are the defaults
and may be omitted. **`c_end` is the smallest change in that parameter that
could plausibly matter**, and it is per parameter: below 0.5 the config is
refused, because `round(x + c) == round(x - c)` and the axis would be perturbed
and never move. `book_size` is the opening count, used to wrap a run that
outlives the book — `grep -c '^\[Event' books/8moves_v3.pgn` is 34700 and
`books/UHO_Lichess_4852_v1.epd` is 2632036 lines.

`(wins - losses)` is summed over the iteration's pairs, so **doubling
`pairs_per_iter` doubles the step**. The two are chosen together and frozen
together.

### What a run leaves behind

`run.json` (the frozen config, written before the first game), `checkpoint.json`
(rewritten atomically every iteration: k, the float theta, the RNG state, the
pair count, the digest a resume must match, and in a match run `engine_sha256`),
`trajectory.tsv` (one row per iteration), `engine.snapshot` (the
binary copied once, so a rebuild mid-run cannot swap the engine under it, which
has already happened to the SPRT harness once), `games.pgn` and
`fastchess.log`.

The trajectory is what shows a run that is not working, and the two failure
shapes look nothing alike:

```
k	pairs	c_scale	r_k	y	wins	losses	draws	ptnml	RfpMargin	LmrDivisor	MaxQsearchDepth
0	2	1.072517	0.0025043399	2	3	1	0	0/0/1/0/1	75	225	8
1	4	1.000000	0.002	-3	0	3	1	1/1/0/0/0	75	225	8
```

That is the dry run above, and **nothing moved** — correct, and the reason the
smoke run cannot be read as a tuning result: two iterations at `r_end` 0.002
step `RfpMargin` by 0.02, which rounds back to 75. A real run whose parameters
are still barely moving after a few thousand games is not converging slowly, it
is useless; a parameter that walks its whole range and settles nowhere is
DEC-019's flatness, and its endpoint is noise.

Count forfeits from the PGN, never from `fastchess.log`, which is WARN-only and
comes back empty (S089):

```bash
tools/forfeit_report.py .spsa/<name>/games.pgn
```

**A crash voids the iteration** (S364, the 2026-12-01 audit's unconfirmed
point, settled by observation). Under `-recover` the installed fastchess scores
a game whose engine crashed, exited or closed its output as a loss for that
engine -- `{White disconnects}` on stdout, `[Termination "abandoned"]` in the
PGN, `Crashed: N` under the result block -- and an illegal move the same way as
`[Termination "illegal move"]`, and it exits 0, so before S364 each entered the
gradient as `y`. Now `MatchObjective.play()` reads the `[Termination]` tags of
the games the iteration appended to `games.pgn` (`void_unless_counted`) and
stops the run with `SPSA-FAILED` when any is outside `normal`, `adjudication`
and `time forfeit` -- the three endings `fastchess.sh` keeps, voiding a run on
any other (S212) -- so `abandoned`, `illegal move` and `unterminated` all void.
It stops the run too when the PGN holds fewer or more games than the iteration
played, a check that is the driver's own: `fastchess.sh` has no count void. It
happens before the trajectory row and the checkpoint, so `--resume` plays the
same iteration again; the void games stay in `games.pgn`, and a forfeit count
over it includes them. A void at the first iteration leaves no checkpoint, so
there is nothing for `--resume` to replay (it refuses: no checkpoint), and the
directory already holds `trajectory.tsv` and `engine.snapshot`, so a fresh run
there is refused too: relaunch with a new `--out`. A time forfeit is a result
and is kept. No recorded lane read one: S085's, S222's, S231's, S098 v1's and
S261's 60000 games each ended `normal` or `adjudication`, nothing else.

### Detach it and watch the marker

The last line is `SPSA-DONE` or `SPSA-FAILED`, both of them, so a watcher exits
on the run rather than on a turn boundary (DEC-061). For `run` (S364,
`2026-12-01_tools_methods-F06`) the marker is caught onto four kinds of stop.
Any exception -- a refusal, a void, a checkpoint or `--sim` file that will not
load, a disk that fills -- prints `ERROR: <type>: <message>`, then
`SPSA-FAILED`, exit 1. The message is one line except from a fastchess that
exited non-zero: that `RunError` carries up to 2000 characters of fastchess's
stderr on the lines after it, and the marker is still last. SIGTERM and SIGHUP
(`STOP_SIGNALS`) print `ERROR: Terminated: stopped by SIGTERM` or `SIGHUP` and
`SPSA-FAILED`, exit 143 or 129, with the match ended as below and the
checkpoint at the last whole iteration. A SIGHUP the
process inherited ignored, as under `nohup`, stays ignored. Ctrl-C prints `ERROR: KeyboardInterrupt` and the marker, exit
130. What cannot be caught prints nothing: SIGKILL, a power cut, the
`--crash-after` test hook (`_exit(9)` on purpose), and a bad command line, which
is argparse's exit 2 before any of this. Windows of microseconds also print no
marker or end in a traceback: a stop signal inside `failed()` after an
exception, a SIGHUP between the two restores in `main()`'s `finally`, and any
stop signal after the `finally` and before `SPSA-DONE`. A watcher still needs
its process-death exit for all of those (WATCHERS).

**No engine of an iteration outlives it (S378).** fastchess ends its engines
only when it finishes, fails or catches SIGINT (S371), so the driver starts it
as a session of its own, which its engines inherit, and ends that group by its
id, fastchess's PID, never by a name. On every way out of an iteration --
fastchess done, dead of a signal, over `timeout_s`, or the driver stopped by
Ctrl-C, TERM or HUP -- `end_match` sends the group SIGINT if fastchess still
runs, the one stop on which it ends its engines itself, and waits up to two
seconds; then TERM, two seconds, KILL, as `rating.sh`'s `end_group`. The marker
comes after the group is empty, so a stop can take up to six seconds. A second
Ctrl-C or TERM in that time is held and acted on after. A terminal's Ctrl-C
reaches the driver alone and the driver passes it on. What it cannot end: a KILL
to the driver, or to its group, leaves fastchess and its engines running in
their own session, where before S378 a KILL to the group took them with it; stop
a run with TERM or Ctrl-C, never KILL. `tests/test_spsa_driver.py`'s
`TestTheIterationEndsItsEngines` holds each way out, with a bystander of the
engines' name that must outlive the run.

```bash
nohup tools/spsa_driver.py run <config.json> --out .spsa/<name> > .spsa/<name>.log 2>&1 &
```

### Sizing a real run

S084 built the driver; **S085 measured what a real run costs and overturned four
of the constants the plan had seeded.** Read this before writing a config, and
re-measure rather than inherit -- these are figures for this machine at 12
concurrency (DEC-050).

**The budget floor is a resolution floor.** On a 12-axis synthetic objective at
2500 x 6 pairs, 30000 games resolves an objective about **36 Elo deep** and up.
At 15 Elo it recovers a sixth of what is available and goes backwards on an
unlucky seed; at 6 Elo it does nothing at any step size, and the signal run and
a zero-weight flat run drift by the same amount. Below that, a run cannot tell
you anything and the games are spent either way.

**`c_end` is the largest lever, and the obvious reading of it is wrong.** Sized
as "the smallest change that could matter" -- endpoint precision -- the seeds got
+2.3 Elo of an available 15. **Four times larger got +10.5**, which is where
`+/-c` costs about 1 Elo, and that is fishtest's own "`+/-c` should cost a few
Elo" rule reached from the other end. The best multiplier tracks a
distance-to-optimum nobody knows, but the loss is asymmetric and that is what
decides it: too small costs a couple of Elo, **too large costs tens** -- 8x
measured -39 and 16x measured -250 on an axis already near its optimum. 2x and
4x were both positive at every distance tested; 4x is the recommendation because
it stays within about 2.5 Elo of the best at every distance while 2x falls up to
10 Elo behind once the optimum is more than a few `c_end` away (+1.68 against
+11.65 at the widest tested). S085's own outcome is evidence for the wide case:
`MaxQsearchDepth` moved 2.75 `c_end` and `RfpMaxDepth` 2.25, so the real
distances were not small. Note that S085's step file states this as "4x is the
only multiplier positive at every width", which its own table contradicts --
`adocs/plan_done/` is never rewritten, so the correction lives here. Cap it per parameter
wherever a comment documents a behavioural cliff a quadratic objective cannot
express.

**Never scale a games-per-hour figure between time controls.** A game's duration
is set by its clock, not by how fast the engine searches: twelve games on twelve
SMT threads each still spend `(base + moves*inc)*2` seconds. S085's plan chained
two ratios off an older measurement and priced 5+0.05 at 7 h for 30000 games; it
is **17 h**. Measured, 12-game waves:

| tc | s per wave | median depth | p10 depth |
|---|---|---|---|
| 1+0.01 | 6.9 | 9 | 8 |
| 2+0.02 | 10.9 | 11 | 9 |
| 3+0.03 | 11.9 | 11 | 9 |
| 5+0.05 | 24.4 | 12 | 10 |

Depth is the thing to check, not the control: the depth-gated parameters have to
be exercised. 2+0.02 reaches median 11 against 5+0.05's 12 for 45 % of the cost.
0 forfeits in 120 games at 2+0.02 and at 3+0.03.

**Size the batch at fixed wall clock, not fixed games -- it inverts the answer.**
At a fixed game count the objective prefers small batches, 2 or 3 pairs over 6.
But the driver runs one `fastchess` per iteration and cannot finish until the
slowest of its games does, so a small batch pays that straggler every iteration.
Measured at 2+0.02, three reps each:

| pairs | s/iteration | s/pair |
|---|---|---|
| 3 | 7.60 | 2.53 |
| 6 | 9.14 | 1.52 |
| 12 | 15.14 | 1.26 |
| 24 | 23.47 | 0.98 |
| 48 | 40.97 | 0.85 |

More than half of a 6-pair iteration is waiting. Priced in 8 h of machine, **24
pairs at `r_end` 0.004 was the optimum** and 48 tied it with half the
iterations, so the turnover is findable rather than assumed. `r_end` scales with
*total pairs*, not with the split, because `(wins - losses)` is summed over the
iteration's pairs.

S085's frozen config is `tools/spsa_s085.json` and is the worked example: 12
parameters, 1250 x 24 pairs, 60000 games in 8 h 21 m, 0 forfeits, verified at
+21.02 +/- 9.86 Elo.

**S222's history lane is the second one, and it is narrow on purpose**:
`tools/spsa_s222.json`, eleven axes at exactly S085's regime, with
`adocs/data/S222_spsa.sh` as both the pre-registration and the runner —
`nohup adocs/data/S222_spsa.sh > .tuning/spsa_s222.log 2>&1 &`, `OUT` under
`.tuning/`, `SPSA-DONE`/`SPSA-FAILED` as the last line either way. The script
rebuilds `build-tune`, prints the binary's sha256 and runs `check` before it
plays a game, which is DEC-200's rule that a config passes `check` on the day.
`check`'s own output goes to `${OUT}.check.log` and only its non-marker lines
are echoed into the run log, because the driver ends that stage with
`SPSA-DONE` as well and a watcher must not have to count markers: the
2026-09-14 run predates the fix and its log carries two, which is why
`adocs/data/S222_spsa.log` ends the way it does.
The axes are S222's three continuation parameters, `QuietHistoryMax`, plain
history's six `HISTORY_BONUS_*`/`HISTORY_MALUS_*` coefficients — never fitted,
S085 predates S093 — and `HistPruneCoeff`, which reads the same scale
(DEC-205). No `Tm*` axis and no `TmHardPercent` (DEC-094, DEC-200). Estimated
at **8 h 30 m** from S085's own measured 24.05 s an iteration on this machine,
ceiling 17 h: a night run under DEC-155. **It ran on 2026-09-14/15 in 8 h 37 m**
— 1250 iterations, 60000 games, 24.84 s an iteration, 1.5 % over the estimate —
and every one of the eleven axes moved off its seed. The trajectory,
the frozen config and the run log are `adocs/data/S222_spsa_trajectory.tsv`,
`S222_spsa_run.json` and `S222_spsa.log`; the vector they end on is what
`src/search_params.hpp` ships and what `adocs/data/S222_sprt.sh` measures.

**S231's continuation lane is the third, and narrower still**:
`tools/spsa_s231.json`, **six axes** at exactly the same regime, with
`adocs/data/S231_spsa.sh` as the pre-registration and the runner —
`nohup adocs/data/S231_spsa.sh > .tuning/spsa_s231.log 2>&1 &`. The axes are
the two continuation tables' three each: `ContHistBonus`, `ContHistMalus`,
`ContHistWeight`, `ContHist2Bonus`, `ContHist2Malus`, `ContHist2Weight`, each
starting at its incumbent. Plain history's six coefficients, `QuietHistoryMax`
and `HistPruneCoeff` are **not** in it — S222's lane fitted them and S127
refits everything after the block — while the one-ply three **are**, because
the two tables share one quiet band and a lane that pinned one pair would be
fitting a ratio it had fixed by hand. Estimated at **8 h 45 m** from S222's own
**measured** 8 h 37 m 31 s for this exact shape on this machine, ceiling 18 h:
a night run under DEC-155, and the axis count does not enter because SPSA plays
two evaluations an iteration whatever the dimension. Seed 231. Its header
carries six pre-registered readings, and two of them differ from S222's on
purpose: a stuck lane still owes the SPRT, because the reference is the tree
before the step and what the run prices is the second table itself; and an H0
reverts cleanly, because no axis in this lane would be left without a verdict.
**It ran 2026-09-19 18:41:56 to 2026-09-20 03:22:41 — 8 h 40 m 45 s against
that 8 h 45 m estimate, 25.00 s an iteration**, 60000 games, W 20794 L 20774
D 18432, 0 time forfeits on either side. All six axes moved: 17 → 18, 18 → 17,
26 → 24, 17 → 18, 18 → 20, 26 → 24, and none touched a bound on any iteration.
The readings it landed in are "the vector moves" and "`ContHist2Weight` ends
near 26", so no pinned-zero attribution run is owed and
`adocs/data/S231_sprt_pinned.sh` does not exist.

**That lane's vector then lost its SPRT and the tree it fitted is gone.** The
gainer `{0, 5}` nElo run against `3a649c0` accepted **H0** on 2026-09-20 at
`nElo -3.40 +/- 6.20` over 12070 games (`adocs/data/S231_sprt.log`), so the
pre-registered reading applied and `src/` went back to `3a649c0` whole — the
second table, its three axes and the one-ply three with them, the last back to
S222's own fitted 17 / 18 / 26, which is what `3a649c0` carries. `tools/spsa_s231.json`
and the lane's evidence stay as the record of a night that was spent; the six
fitted values are not in the engine. **So `ContHistWeight` is declared 0 to
2000 again**: the halving to 1000 was arithmetic about a quiet band with two
weighted terms in it, and the band has one again. `tools/spsa_s222.json`
declares 0 to 2000 and `spsa_driver.py check` compares a config's bounds
against the binary's, so that config passes `check` once more; it was refused
by name for the two days S231's tree was in, which is worth knowing if a log
from those two days is ever read.

**S261's search-block lane is the fourth, and the widest** (DEC-222 (8)):
`tools/spsa_s261.json`, **thirty-one axes** at exactly S085's regime --
every parameter added or reseeded after S085 that no later lane fitted, less
the verdict switches, the `Tm*` family, `RazorDepth` and `LmrRoundBias`, plus
`LmrBase` and `LmrDivisor` (DEC-269); `SePlyFactor` left before launch because
`check` found it reaching nothing. `adocs/data/S261_spsa.sh` is the runner and
the step file the pre-registration; the split test
(`adocs/data/S261_split_sim.py`) read 0.984 against its 0.8 line, so one
lane. **It ran 2026-10-13 12:39 to 21:33 -- 8 h 54 m against the 8 h 45 m
estimate**, 60000 games, 0 forfeits, 0 crash terminations
(`adocs/data/S261_spsa_trajectory.tsv`, `S261_spsa_run.json`,
`S261_spsa.log`). `adocs/data/S261_apply_fit.py` wrote the vector from the
run's checkpoint: 21 defaults moved, four held at their incumbents --
`LmrCutNode` and `SeeLmrExtra` at their off values (R2), `LmrDeeperMinReduction`
(DEC-277 (1)) and `LmrDivisor` (DEC-278). The mate guards were judged as
families against the incumbent rather than cell by cell (DEC-277): carry 1485
mate lines and 16 short against 1303 and 24, mate in three 12 against 12,
breadth 160 against 150, every mined row's mate found. `bench` 3872032 ->
5636835. `adocs/data/S261_sprt.sh`, the gainer `{0, 5}` at 8+0.08 against the
untuned tree, decided it on 2026-10-14: **H1**, `1b84f4b` against its parent
`574480e`, LLR 2.96 over 986 games, `Elo 59.78 +/- 16.52`, `nElo 80.09 +/-
21.69`, 0 forfeits (`adocs/data/S261_sprt.log`). What may be written is that
the vector gains **at least 5 nElo** over the untuned tree at the harness
setting; the stopping run's Elo is upward-biased (DEC-063) and is not the
effect size.

**Item (6), the block-boundary readings**, estimates and never verdicts. The
drift point, `e9d91e3` against `1680439` at 8+0.08, Hash 16, 2000 games:
`Elo +147.40 +/- 12.91`, `nElo +195.67 +/- 15.23`, 0 forfeits, the reference
unpadded because it predates S273 -- the first row of
`adocs/data/S267_drift.tsv` (`adocs/data/S261_drift.log`). 32+0.32, Hash 64,
1000 pairs on the SPRT's pair: `Elo +33.46 +/- 10.89`, `nElo +47.10 +/-
15.23`, 0 forfeits, 3 h 42 m (`adocs/data/S261_ltc.log`).

Note which book each of the four plays. S085 tuned on `UHO_4060_v3.epd` and
verified on `UHO_Lichess_4852_v1.epd`; S222's, S231's and S261's lanes tune on
`UHO_4060_v3.epd` and their SPRTs verify on `noob_3moves.epd`, which is what
`fastchess.sh` has played since DEC-189. The rule is the same one in all of
them: never tune on the openings the verification plays.

**Tune and verify on different openings and a different control.**
`adocs/eval_tuning_strategy.md` par.7. `books/fetch_book.sh` pins a second
UHO-class book, `UHO_4060_v3.epd`, for exactly this: the run tunes on it and
`fastchess.sh` verifies on `noob_3moves.epd` (S219, DEC-189).

### What decides whether it worked

`tests/test_spsa_driver.py`, in the fast suite, 60 cases and about thirty
seconds. It plays no games: the objective is a noisy quadratic with a known
optimum, because a driver tested by playing games cannot tell a bug in itself
from noise in the objective at any budget this machine can afford — a sign error
and a parameter that does not matter produce the same flat trajectory. The
sign-flipped run is asserted to **fail** the criterion the honest one passes.
Since S364 it also holds the run directory's refusals, the marker on every exit
the process can catch, SIGTERM and SIGHUP included, and the crash void, against a fake `fastchess` first on `PATH` that either
computes a result block from the options it is handed or replays, verbatim, the
crash run S364 observed. `tests/test_audit_spsa_run_directory.py`, the audit's
five F05/F06 cases, is registered beside it, about 0.3 s.

`tests/test_spsa_probe.py` is the other half, also in the fast suite, 32 cases
and under twenty seconds: the reachability probe of "Tune search parameters with
SPSA" above, driven against an engine stub whose `info ... nodes N` is a formula
over the option, the `go` command and how many probes came before it. That last
term is what makes a jittery clock reproducible, so the guard that has to reject
it can be tested at all — and a live axis, a dead one and one only a clock rung
can see are each a line of formula. The probe shipped without a test and had
three defects when one was written: a one-sided jitter guard, a failure message
quoting a measurement that had not happened, and collapsed bounds blamed on the
axis. Its `/bin/sh` stubs cover what no formula reaches, an engine closing its
output or cutting a line, for `probe_nodes`, for `check`'s marker and, since it
has no test file of its own, for `tools/depth_vs_eval.py` (S304).

The constants are measured there, not inherited. On that objective, at 20000
pairs, with the axis starting 300 units from its optimum:

| `r_end` | max axis error | final strength |
|---|---|---|
| 0.002 | 293 of 300 | -21.8 Elo |
| 0.008 | 28 of 300 | -0.9 Elo |
| 0.050 | 221 of 300 | -6.2 Elo |

0.002 is the OpenBench and fishtest-era seed and it moves that objective 2 % of
the way. The bottom row is fishtest RFC #535's complaint measured here: an
oversized end value does not decay away, because the end-value parametrisation
shrinks the step by only about 1.6x across a whole run. **`r_end` is calibrated
against the budget and the objective's steepness, not inherited** (DEC-084).

Choosing which of the 22 parameters to tune, their bounds, their `c_end`s and
the budget is S085's, recorded there. And the returned vector is a hypothesis:
no strength number is taken on the tune build, so S085 SPRTs the **shipping**
build carrying it.

### An evaluation constant: a rebuild per point

An evaluation weight is a `constexpr` in `src/evaluation.cpp`, not a UCI
option, so this driver cannot reach it. S124's P1 tunes mop-up's six weights
with `adocs/data/S124_p1.py` instead, and that file is the form for the next
evaluation SPSA. It imports this file's `Config`, `schedule()` and
`Param.uci_value`. It writes each point into a scratch copy of HEAD's sources
(`git archive HEAD` under its `OUT/scratch/`, never the tree) and rebuilds
`chesso` there under ccache: one `evaluation.cpp` and the link, about 2 s a
point here (2026-11-06). Its objective is not a match: theta+ and theta- play
the same conversion starts, and the score is plies to mate. Before any game,
`setup` checks three things:

- the copy at the landed constants benches what `build/` benches;
- the stage-one bound's room is read by the compiler and held to its
  `static_assert`: a vector at the room compiles, and one unit past it fires
  the assert;
- `evaluate()`, through the scratch build's own `libchesso_engine.a`, moves by
  the written weights times its own Python count of the features on every
  training start.

`smoke` adds the clamp, the identity at the landed zeros, a synthetic
objective that the update must descend and that a negated update must not,
and a resumed run. The pre-registration is the script's header, and S124's
step file has the measurements.

## Test

```bash
ctest --test-dir build -L fast    # correctness, must stay green, about 80 s
ctest --test-dir build -L slow    # deep perft, minutes
```

**Four fast tests need python-chess**: `test_bare_fen_relay`, because the relay
it tests imports it, and `test_s379_oracle`, `test_s379_classify` and
`test_s348_san_oracle`, because their scripts import it. The interpreter is
the CMake cache variable `CHESSO_CHESS_PYTHON`, `~/.venv/chess/bin/python` by
default (TOOLCHAIN.md);
pass `-DCHESSO_CHESS_PYTHON=<python>` at configure on a machine that keeps it
elsewhere. The system `python3` starts each test and it re-runs itself under
that interpreter; when neither imports python-chess it prints why and exits
77, which ctest lists as **skipped** (`SKIP_RETURN_CODE`), not failed: the
machine lacks a tool, the code under test is not broken. A skip in the gate's output is
therefore something to read, not to ignore. The relay test's session, `tests/assets/bare_fen_relay_session.txt`, is rewritten by
`adocs/data/S272_relay_session.py` from a recorded fastchess log.

**One fast test is Linux only**: `test_hash_allocation` makes the table's
allocation fail by linking with `--wrap=mmap` and `--wrap=calloc`, which GNU ld
and lld have and Apple's linker does not. Off Linux the binary is not built and
its entry prints why and exits 77, so on the MacBook it is listed as skipped
(S393).

`test_perft`, one of the slow label's two entries with
`test_tuner_gradient_plants_king_curve`, **exits non-zero on a missing or an
unparseable asset** and on a mismatch in any of the **nine** columns it reads —
`nodes`, `captures`, `en_passant`, `castles`, `promotions`, `checks`,
`discovery_checks`, `double_checks`, `checkmates`. Both refusals used to be
`assert`, which the Release build the gate runs compiles out, so a missing asset
iterated zero cases and exited 0; and only `nodes` reached the pass flag, so the
other four printed red and the run passed anyway (S193). The last four were
parsed or ignored and never compared until S205, which is why the binary went
from about 53 s to about 67 s: a check test at every leaf and a move generation
at every check leaf. It reads its assets from the source tree
(`CHESSO_SOURCE_DIR`, S320), so it runs from any directory; until S320 it read
them relative to the working directory and exited 2 from any directory without
`assets/perft_json/` in it, the repository root among them.

**The four check columns are not four independent counts**, and reading them as
such puts the run red on Kiwipete at depth 5. `checks` is every check leaf,
mates included; `checkmates` is every mate; `double_checks` and
`discovery_checks` describe the **non-mating** checks only and are exclusive of
each other, a double check that is also discovered being counted once as
double; and the rook of a castle has moved, so the check it gives is not a
discovery. `adocs/data/S205_check_columns.py` re-derives both the census of
which asset layers carry which column and, with python-chess as an independent
board, the convention itself over every layer under a node budget.

Every doctest binary fills the attack tables through a **fixture**, not through
a first case that happens to run first. So `-tc=<glob>` over a single case and
`--order-by=name` are both safe ways to run this suite; before S193,
`./test_chesso -tc="Basic test"` answered 20 moves as 16 in Release and aborted
in Debug.

**The fast suite gives the same verdicts and leaves the same tree whoever
starts it** (S418), in three respects its caller's environment used to reach.

- **`TMPDIR` spelled through a symbolic link, ending in a slash, holding a
  doubled one, with `.` or `..` components, or starting with two slashes.**
  `mktemp` keeps the spelling, so a sandbox is `<TMPDIR>//chesso-...` under
  a trailing slash, and a test that compares a path a program prints expects
  the program's own spelling, derived apart from the program. `fastchess.sh`
  names the reference under `git rev-parse --show-toplevel`, the physical
  path with single slashes, and case 30 of `tests/test_fastchess_script.sh`
  (`BARE_FEN=1`) expects it under the sandbox as `pwd -P` prints it, less
  the second of two leading slashes, which `pwd -P` keeps. `tools/gate.sh`
  names its checkout as bash's `cd` and `pwd` spell it: a link kept, empty
  and `.` components dropped, each `..` taking the one before it, and two
  leading slashes kept. Cases 40, 43 and 60 of `tests/test_gate_script.sh`
  expect it through `lexical_path`, which applies that rule to the text.
  Each comparison is still the whole path. A relative `TMPDIR` is not
  supported, and neither is a `..` after a symbolic link: there the logical
  path can name no directory, and bash's `cd` falls back to the physical
  one, which `lexical_path` does not follow (S418's fast check read cases
  40, 43 and 60 red there, on the tree before S418 as after it).
- **Exported git variables**: git takes an exported `GIT_DIR` over the
  repository it would find from `-C`, so a sandbox's `git -C` reached the
  caller's repository: S416's first fast check had
  `tests/test_fastchess_script.sh` write worktrees and commits into one. A
  pre-commit hook in a linked worktree runs with `GIT_DIR` and
  `GIT_INDEX_FILE` exported, and one in the main worktree with
  `GIT_INDEX_FILE`, both with `GIT_PREFIX`; `git rebase --exec` and `git
  bisect run` export `GIT_PREFIX` alone of them (git 2.43, read at S418; other
  hooks were not read). Every fast test S418 found running git, but one, now
  unsets before it does every variable `git rev-parse --local-env-vars` lists:
  at the top of each test file under `tests/` that runs git, at the start of
  the self-test of `adocs/data/S379_census.py`, `S379_oracle.py`,
  `S379_classify.py` and `S380_causes.py`, and on the four registrations of
  `tools/plan_prose_check.py`, through `cmake -E env --unset=`, the list read
  at configure. The one, `adocs/data/S358_archive_table.py`, builds git's
  whole environment for its self-test. The programs under test still honour an
  exported `GIT_DIR`; the tests clear it before they start them.
- **Bytecode**: every `python3` in `tests/CMakeLists.txt` but two runs with
  `-B`, and `-I` does not imply it. The two, `test_s105_pairs` and
  `test_s198_pairs`, keep their lines, which S408's mutants I01 and I02 anchor
  on, and their scripts set `sys.dont_write_bytecode`; so do `S379_oracle.py`,
  `S379_classify.py` and `S380_causes.py`, whose self-tests re-run the file
  without `-B`. `-B` does not reach a child, so the two children that import a
  module from `tools/`, `test_spsa_driver.py`'s `-c` run of `spsa_driver` and
  `test_spsa_probe.py`'s run of `tools/depth_vs_eval.py`, carry their own. A
  first run of the suite in a fresh clone leaves no `__pycache__/` under
  `tools/`, `adocs/data/` or `tests/`, shown at S418 in both builds. **Nothing
  holds that**: a new `python3` line without `-B`, or a test starting Python
  without it on a module from the tree, brings the directories back and no
  test or gate notices. A test or tool run by hand without `-B` still writes
  them.

**Nor does the caller's git configuration reach a sandbox** (S420). Every fast
test that makes a sandbox repository, but the two named below, runs its git,
and the programs it starts, with **`GIT_CONFIG_GLOBAL=/dev/null` and
`GIT_CONFIG_NOSYSTEM=1`**, the form `tests/test_src_starts_no_process.py` has:
exported at the top of each shell test and set in `os.environ` at the top of
each Python test, beside S418's unset, and at the start of the self-test of the
four `adocs/data/` scripts above; `tests/test_src_starts_no_process.py` and
`tests/test_object_identity.py` pass it with each git call. On the tree before
it (`c1f26a2`, 103 fast tests), in a scratch clone, a global file holding an
identity and `core.hooksPath` at hooks that fail turned 32 of 103 fast tests
red, one with `commit.gpgSign=true` and no key 29, and one with a
`core.attributesFile` filter 24; on the tree after it, none, and no hook or
filter ran. Each sandbox sets the identity it commits under itself (on the tree
before it the suite was green with a global file holding only
`user.useConfigOnly=true`), and no verdict moved with `init.defaultBranch`.
`tests/test_build_info_freshness.sh` keeps its own form, `HOME` and
`XDG_CONFIG_HOME` in its sandbox and `git init --template=` an empty
directory, which also keeps the default attribute and ignore files and a
caller's template, listed below, out of its sandbox; `adocs/data/S358_archive_table.py` builds
git's whole environment, `GIT_ATTR_NOSYSTEM=1` among it. Five tests run git on
the source checkout only. Four of them (`test_s331_measure`,
`test_plan_touches`, `test_plan_citations`, `test_plan_citation_freshness`)
read the caller's configuration as before, and so do `tools/gate.sh`,
`fastchess.sh` and `rating.sh` when run by hand; the fifth,
`test_mutant_anchors`, is `tests/test_mutation_check.py`'s `MutantAnchorsTest`
and runs its `git rev-parse` calls under that file's form. **Not held**
(probed at S420, git 2.43), each with what would hold it: the default
attribute and ignore files, `$XDG_CONFIG_HOME/git/attributes` and `ignore`, or
`$HOME/.config/git/attributes` and `ignore` without `XDG_CONFIG_HOME`, still
read (held by `HOME` and `XDG_CONFIG_HOME` at a sandbox directory); the system
attributes file, which `git var GIT_ATTR_SYSTEM` still names under the form
(`/etc/gitattributes`, absent on the workstation; held by
`GIT_ATTR_NOSYSTEM=1`, which makes it print nothing); a caller's
`GIT_TEMPLATE_DIR`, which `git rev-parse --local-env-vars` does not list, so
`git init` still copies its template's hooks and `config` into a sandbox (a
template's failing `pre-commit` hook failed the sandbox's commit, and its
`user.name` was read from `.git/config`; held by unsetting the variable or by
`git init --template=`), while an `init.templateDir` in a global file is held,
the file not being read; and a wrapper named `git` earlier on `PATH`, which
still runs (held only by a `PATH` of the test's own). S420 does not extend the
form to these: its accepts name the form, and another form is a new design
that needs its own control. Not probed: `GIT_EXEC_PATH`, and a git older than
2.32: git's release notes for 2.32.0 introduce `GIT_CONFIG_GLOBAL`. On the MacBook, whose global
configuration sets `commit.gpgsign true`, every sandbox commit was signed,
about 0.19 s a commit (`adocs/data/S403_signing.txt`), and S440's times for the
parts of `tests/test_fastchess_script.sh` were taken so; the form keeps that
key out of the sandboxes as it kept `commit.gpgSign` out of the probe above,
which S403's item (13) reads on the MacBook.

### The gate, `tools/gate.sh`

One command runs the TESTS rule's whole chain and then checks the commit's
signature. Run it before committing, on the message you are about to use, and
again on the commit once it exists:

```bash
export CLANG_FORMAT_MAJOR=22          # this machine only, DEC-146
tools/gate.sh --message .git/COMMIT_MSG   # the staged tree, message not yet committed
tools/gate.sh                             # HEAD
tools/gate.sh <ref>                       # any other commit, from a checkout of it
tools/gate.sh --build-parent              # for 'No functional change' over an
                                          # ancestry that predates the rule
```

It prints `GATE-DONE <total>` or `GATE-FAILED: <reason>` as its last line,
success and failure both, so a detached run can be watched (WATCHERS rule).
What it does, in order: refuses a file over 20 MB that the commit adds
(DEC-235); reads the two caches; by ref, refuses a checkout that is not the
ref's tree (S350, below); in both modes, refuses a file under `src/` that git
does not track or that an index flag hides (S400, below), and the same among
the build's and the suite's inputs outside `src/` and inside `tests/doctest`
(S404, below); holds `plan.md`'s
standing, cost and ledger to the ledger at the parent (S359, below); `cmake
--build build` and the `fast` suite, the same two for `build-tune`,
`./clang-format.sh --check`; then the bench, within a deadline (S400, below),
the result block if there is one, and the signature. Any red in the chain is
`GATE-FAILED: TESTS rule command failed`, and the chain stops there: no bench is
read after it.

**What it reads before the suite, since S362.** Both are refusals that cost
nothing, so they come first:

- **The size of what the commit adds**, as added, modified or type-changed
  blobs, from the staged index with `--message` and from the commit otherwise.
  Both modes read with `--no-renames`, so a file renamed and grown past the
  line is an added blob and is refused in either. Until S362 `--message` read
  with `git diff`'s default rename detection, saw the file as a rename and
  passed it, and the same commit was refused by ref after it existed
  (2026-12-01_tools_methods-F07). A type change, a symlink replaced by a file,
  is sized as well, and a submodule pointer (mode 160000, as `tests/doctest`
  is) is skipped: it names a commit of another repository, and until S362 the
  gate died on it `GATE-FAILED: exited 128`, so a doctest bump could not pass.
- **What `build/` and `build-tune/` are.** `build/CMakeCache.txt` must say
  `CMAKE_BUILD_TYPE` `Release` and `CHESSO_TUNE` off, `build-tune/CMakeCache.txt`
  `Release` and `CHESSO_TUNE` on, with CHESSO_TUNE read as CMake reads a boolean
  (`ON`, `1`, `YES`, `TRUE`, `Y` and their opposites, any case; an empty value
  or `IGNORE` is refused, not guessed), and each must carry this checkout as its
  `CMAKE_HOME_DIRECTORY`, compared as physical paths so a symlinked path to the
  repository is the repository. A missing cache, another build type, the wrong
  tune setting or a directory configured from another checkout is refused
  naming the directory, with nothing built: a `build-tune` configured without
  the option is the shipping build tested twice, which is the divergence
  DEC-118 put the second directory in the gate to catch (F10), and a `build/`
  configured from another checkout would build, test and bench that
  checkout's sources. Reconfigure the directory as the Build section above
  gives.

**By ref it judges a commit only on a checkout of that commit, since S350**
(2026-12-01_adversarial-F04). The suite builds this checkout and the signature
is read off what it built, so `tools/gate.sh <ref>`, and `tools/gate.sh` for
HEAD, refuse before anything is built when the checkout is not `<ref>`'s tree:
a tracked file that differs from `<ref>`'s, staged or not, as `git diff <ref>`
reads it, or an untracked file under `src/`, which `src/CMakeLists.txt`'s glob
compiles into the binary -- asked in both modes since S400, ignored files
included (below). Until S350 neither was compared: `tools/gate.sh
<ref>` benched the working tree against `<ref>`'s `Bench:` line, so a commit
whose own tree benched otherwise passed when the working tree agreed with its
message, and HEAD with an uncommitted edit under `src/` was benched as HEAD.
To check an older commit, check it out where both directories can be
configured, for instance:

```bash
git worktree add --detach /tmp/chesso-<sha> <sha>
cd /tmp/chesso-<sha>        # tests/doctest first, as in any fresh worktree
cmake -S . -B build      -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
cmake -S . -B build-tune -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCHESSO_TUNE=ON
tools/gate.sh <sha>
```

The gate that runs is that commit's own `tools/gate.sh`, with the rules of its
day: a commit from before S350 is judged by a gate that does not ask what tree
it is on, so the checkout is what makes its answer that commit's. By ref the
result block's log, below, is read out of `<ref>`'s tree, never the
checkout's: the refusal makes the two one file except where git's index flags
hide a difference -- a log marked skip-worktree and missing from a sparse
checkout, or assume-unchanged and edited -- and the log is evidence the commit
carries. `--message` reads the working tree's file as before; the unstaged
refusal makes it the staged one.

**`--build-parent` identifies a cached parent before it benches it**, since
S350. `.ref-builds/<sha>` is `fastchess.sh`'s cache too, and the binary there
can be a build of another commit, of a dirty worktree, or the tune build, which
`fastchess.sh` makes of a reference when its candidate is one. The gate asks it
`uci` and reuses it only when it answers `id name Chesso <sha> <arch>` with
`<sha>` the parent's commit (any abbreviation of it), no `-dirty` and no
` tune`. Anything else, the bare `Chesso` of a build from before S212 among it,
is refused naming the answer, with the command that clears the cache:
`git worktree remove --force .ref-builds/<sha>`, after which the gate builds
the parent from a fresh detached worktree itself. Refused rather than rebuilt,
because rebuilding removes a worktree `fastchess.sh` may be playing from.
Until S350 any executable there was benched as the parent; `fastchess.sh` had
closed the same reuse for its own references (2026-09-10_adversarial-F06).

**What git does not see under `src/` is refused in both modes, since S400.**
`src/CMakeLists.txt` compiles `file(GLOB ... *.cpp)` and `src/` is every
target's include directory, so a file there that the commit does not hold can
be in the binary the signature is read from, and the commit as made may not
link. Before the suite, with `--message` and by ref alike:

- **No file under `src/` that git does not track, ignored or not**, asked
  with `git ls-files --others --directory --no-empty-directory -- src/`. A
  wholly untracked directory is named once by its name, and an empty one not
  at all, since it holds nothing to compile. Until S400 `--message` asked
  nothing of the kind -- its `git diff --quiet` lists no untracked file -- so
  a commit that forgot to `git add` a new source passed on a binary that held
  it; and by ref S350's question carried `--exclude-standard`, which drops
  what `.gitignore` matches, and `.gitignore`'s `build-*` matches at any depth,
  so `src/build-x.cpp` passed both modes. `GATE-FAILED: untracked under src/,
  ... : [<paths>]`; `git add` what the commit holds and remove the rest.
  Outside `src/`, S404's rule below.
- **No path under `src/` whose index flag hides its working file.** `git diff`
  takes a skip-worktree or assume-unchanged entry as matching its index blob
  without reading the file, so both modes' tree tests read clean over an edit,
  or over a file a sparse checkout left absent. Each flagged entry under
  `src/` (`git ls-files -s -v` tags `S`, `s` and `h`) is read, and refused
  when no regular file is there or when `git hash-object` of it, the blob
  `git add` would write, is not its index blob, naming the path, its flags and
  which of the two. A flagged file that is its blob passes; a flagged link is
  refused, since `hash-object` reads the file it names and never the link.
  Clear a flag with `git update-index --no-skip-worktree <path>` or
  `--no-assume-unchanged <path>`, one call for each flag: given both options in
  one call, git 2.43 applies the assume-unchanged one alone. Outside `src/`,
  S404's rule below, and under `adocs/` S408's; a flagged file elsewhere, a
  block's log among them, is read out of the commit by ref (S350).

Neither refuses an ordinary checkout: at S400's parent `git status --short
--ignored -- src/` prints nothing in the main tree and no `src/` entry carries
a flag. The by-ref sweep below read the same verdicts from both gates.

What meets the first rule in practice is mostly not a source. Finder's
`src/.DS_Store`, which the Mac writes into a folder it has shown: remove it, and
again whenever Finder has shown `src/`. An editor's swap file while a source
is open, vim's `src/.a.cpp.swp`: close the file before the gate, and recover
or remove a swap file a crash left. A tool's cache directory under `src/`:
remove it and point the tool's cache outside `src/`. The refusal
names each path, a directory once, and ends on the remedy: `git add what the
commit holds and remove the rest` under `--message`, `remove them or run the
gate from a checkout of <ref>` by ref. The rule keeps no suffix list on
purpose: the glob compiles any `*.cpp` and a source can include any name, so
every file git does not track is refused, ignored or not (S400's fast check,
its F6).

**What git does not see among the build's other inputs is refused in both
modes, since S404.** What the build, the suite and the format check read was
traced, not recalled: `strace` over a configure, a build, a preprocess of
every translation unit, the `fast` suite and `./clang-format.sh --check`
(S404's step file lists each class and the command that found it). Before the
suite, with `--message` and by ref alike, after S400's `src/` rule:

- **No file git does not track, ignored or not, under `tests/`, `tools/` or
  `cmake/`, nor at the root as `.clang-format-ignore`, `PreLoad.cmake` or
  `Platform/`**, asked with one `git ls-files --others --directory
  --no-empty-directory`. `tests/` and `tools/` are include directories of the
  test targets, searched before the system's, so an untracked `tests/vector`
  is the `<vector>` a test compiles; the suite runs and imports Python from
  both, so an untracked `tools/json.py` is the `json` a test imports; their
  `CMakeLists.txt` name sources there and the root's includes `cmake/`'s, so
  a file a commit forgot to add is built here and missing from the commit.
  At the root only the names a tool looks up there unasked: clang-format reads
  the nearest `.clang-format-ignore` above each file it checks (tracked at the
  root since S404, below, so an untracked one there is a commit older than
  that), and CMake reads `PreLoad.cmake` and probes twelve `Platform/` names
  (`Platform/Linux-GNU-CXX-x86_64` among them) under the source directory at
  configure. Two exclusions: a `.pyc` under
  `__pycache__/`, which Python leaves beside a module it imports without
  `-B` (a first suite run in a fresh clone left none at S418) and which
  Python reads only for its source as it stands; and
  `tools/gate.sh` itself, an untracked copy only where a test runs one.
  `GATE-FAILED: untracked among what the build and the suite read outside
  src/, which <the staged tree | HEAD | <ref>> does not hold, ignored or not:
  [<paths>]`, then S400's remedy in each mode's words: `git add what the
  commit holds and remove the rest`, or `remove them or run the gate from a
  checkout of <ref>`.
- **The same inside the submodule `tests/doctest`**, whose `doctest/` is every
  test target's system include directory. A submodule is a repository of its
  own: the superproject's `git ls-files` does not look inside it, and `git
  diff` takes an untracked file there as nothing and a flagged one as its
  blob, so both modes' tree checks passed over either. Each gitlink the flag
  reading below meets is asked in its own repository, whole, its untracked
  files and its flags, its own submodules after it, each path named from the
  root (`tests/doctest/doctest/vector`). One not checked out is an empty
  directory and passes, as `tests/doctest` is in the `.ref-builds` worktrees;
  files there are seen by no git command, `git status` included, and the
  directory is named whole. A refusal of its own, after the superproject's
  untracked one, since `git add` refuses a path inside a submodule, checked
  out or not (`fatal: Pathspec ... is in submodule`): `GATE-FAILED: untracked
  inside a submodule the build and the suite read, which <holder> does not
  hold, ignored or not: [<paths>]`, then by ref S400's remedy and under
  `--message` `remove them, since git add refuses a path inside a submodule`.
- **No path whose index flag hides its working file**, at the root and under
  `cmake/`, `tests/` and `tools/`, read as `src/`'s above: the root's files the
  build (`CMakeLists.txt`), the format check (`.clang-format`,
  `.clang-format-ignore`, `clang-format.sh`) and the suite (`fastchess.sh`,
  `rating.sh`, `.gitignore`, `AGENTS.md` and more) read by name. `GATE-FAILED:
  an index flag hides from git a file outside src/ that the build or the
  suite reads, so <HEAD | the staged tree> is not what the suite would run:
  [<path> (<flags>, <why>)]; clear each flag with its own call, 'git
  update-index --no-skip-worktree <path>' and 'git update-index
  --no-assume-unchanged <path>', and re-run`, the remedy under `src/`.

**A flag hiding an edit to what the suite reads under `adocs/` is refused in
both modes, since S408**, before the suite and after S404's rules, read as
`src/`'s above. The suite reads there: `tools/plan_prose_check.py` reads
`plan.md`, `specs.md` and the step files under `plan_todo/` and
`plan_current/`, the suite runs or imports `adocs/data/`'s scripts, and they
and the C++ tests read fixtures there. Asked over the classes S408's `strace`
of the `fast` suite found it reading (its step file lists the scripts and the
classes): `adocs/`'s own `.md` files, the step files under `plan_todo/` and
`plan_current/`, and under `adocs/data/` the `.py`, `.sh`, `.tsv`, `.txt`,
`.pgn`, `.json` and `.cpp` files and the one log the suite reads,
`S219_aa_calibration.log` (`S105_pairs.py --self-test`). Classes, not a list,
so a fixture a later test adds there is asked unnamed. `GATE-FAILED: an index
flag hides from git a file under adocs/ that the suite reads or imports, so
<ref | the staged tree> is not what the suite would run: [<path> (<flags>,
<why>)]`, then the remedy above. Not asked: the rest of `adocs/` -- a run's
log, which by ref is read out of the commit (cases 41 and 68 hold a flagged
one passing), a diff or patch, the done steps, the audits -- which nothing in
the suite reads; and any untracked file under `adocs/`, below.

**The root's `.clang-format-ignore` holds no pattern, on purpose, since
S404.** It is six comment lines and nothing else; do not delete it as empty.
clang-format 18 and later read only the nearest `.clang-format-ignore` above
each file they check, so this one, tracked at the root, keeps one in any
directory above the checkout -- `/home/max/ws/`, a shared `/tmp` -- from
taking a file out of `./clang-format.sh --check`, on every machine and for
every run, the gate's or not. A pattern line in it would take files out of
the check itself; what is never formatted is excluded by path in
`clang-format.sh`'s list. The gate does not look above the checkout (S404's
first draft did, and could refuse a file the person may not remove); the
suite holds the file instead, `test_gate_script.sh`'s case 70: in the index,
in the working tree, no line that, trimmed, is neither empty nor a `#`
comment; and with this repository's `clang-format.sh` in a sandbox, a
misformatted test that a pattern in the sandbox's parent takes out of the
check while the sandbox has no root file is refused once this repository's
file is there. So a gate by ref on a commit older than the file judges as
before, and a flagged edit to it is the flag rule's (case 68). Checked here
with clang-format 18 (18.1) and 22 (22.1.8): nearest wins, `#` lines and
blank lines are no pattern, an indented pattern is a pattern. 19 to 21 and 23,
the pin, were not checked; case 70 is the check on any machine that runs the
suite.

Not asked, and why. An untracked file under `adocs/`: a step in progress
holds its evidence there untracked in its own worktree, its tracked tree equal
to `HEAD`, until the coordinator stages it, so asking would refuse that
worktree's gate by ref, which passes. Ruled so at S404 (option 1 of its D-a).
The one way such a file reached the suite was Python's import order, and S408
closed it in the scripts instead (options 4 and 5): an untracked
`adocs/data/json.py` was the `json` of `S105_pairs.py` and `S198_pairs.py`,
which `tests/CMakeLists.txt` ran without `-I`, of `S122_screen.py`,
`S126_refit.py` and `S368_bounds.py` (and `S105_pairs.py` and `S198_pairs.py`
again), which put their own directory first on `sys.path`, of
`S331_measure.sh`'s two calls without `-I`, and of `S380_stage.sh`'s
`causes()`, which inserted `adocs/data/` first. Each now runs with `-I` or
appends the directory, after the standard library, and
`test_adocs_import_order` (`fast`, about 1 s) holds it: every `adocs/data/`
script `tests/CMakeLists.txt` runs has `-I`; every one the suite runs or
imports, its top level run under `-I` in a sandbox holding a planted
`json.py`, leaves `json` the standard library's; the four shell scripts the
suite runs there start `python3` with `-I`. The list came from S408's trace,
not from memory, and the test names it; a script the suite starts through
another interpreter variable (`S380_stage.sh`'s `"$venv_python" -I`) is
outside its reading. Flags under `adocs/` are asked over the classes the
suite reads, above; a flag on a run's log, a patch, a done step or an audit is
not, since the suite reads none of them (cases 41 and 68 hold a flagged log
passing). The root's other names: the build and the suite read root
files by tracked names, and the root is where machine-local files lie,
`.moltke.local.md` among them. `books/`, `.cursor/`, `.vscode/`, `.tuning/`:
the trace shows neither the build nor the suite reading them. The build
directories: they are the caches, of which the gate reads three entries
(above); what else they hold -- any other cache entry, or a `PreLoad.cmake`,
which `cmake --build` reads there when it regenerates (the build's trace shows
the probe) -- is the cache's question, not git's.

What it refuses that is no input, ruled at S404 on DEC-399 (1)'s terms: every
file, with no list of names beyond the two exclusions. Under `tests/`,
`tools/` and `cmake/`, a vim swap file (`tests/.test_search.cpp.swp`), a
Finder `.DS_Store` (`tools/.DS_Store`), an emacs backup (`tests/test_search.cpp~`)
or lock (`tests/.#test_search.cpp`, a link that points nowhere) is refused in
both modes until it is removed -- close the editor's buffer or delete the
file; `git add` is no remedy, as the commit must not hold it. Inside
`tests/doctest`, the same files, and a `.DS_Store` there above all on the Mac:
removal is the only remedy, since `git add` refuses a path in a submodule.

None of it refuses an ordinary checkout: at S404's parent the main tree and
every worktree, every `.ref-builds` worktree among them, which has no
submodule checkout, hold no untracked file where it asks, no flag, a clean
`tests/doctest` where it is checked out and an empty one where not. The by-ref sweep read the same verdicts from both gates
on 66 commits, with `tests/doctest` checked out and not. What meets it in
practice: `__pycache__/` under `tests/` and `tools/` after Python run there
by hand without `-B`, excluded (a first suite run in a fresh clone left
none at S418);
the editor's and Finder's files above; a new test, tool or CMake
module not yet added, which `git add` answers. Its cost to every gate run is
about 45 ms, on the workstation, 2026-12-06 13:43, `hyperfine -N`, the load
decaying from 10.2 to 3.9 with other agents' niced work alongside: the block
alone, copied behind the preamble it needs, 47.5 +/- 0.7 ms against 1.1 ms
for the preamble, in a checkout with 199 index entries where it asks and 264
in `tests/doctest`, its git calls 2 to 4 ms each and the rest bash's loop over
those entries; a whole gate run by ref with the suite and binary stubbed,
470.8 +/- 33.3 ms against 426.9 +/- 30.3 ms on `49af12c`'s gate.

**Every run of the binary ends within 60 s, since S400.** The bench of
`build/src/chesso`, the `uci` asked of a cached `--build-parent` binary and
the parent's bench waited on the binary with no limit, so one that never
answered held the gate, and whatever watched it, to the watcher's ceiling.
Each now runs under `probe_deadline`, 60 s, the `fast` label's per-test limit
in a Release build (`CHESSO_TEST_TIMEOUT`, `tests/CMakeLists.txt`), inside
which `test_uci_surface` already searches the bench set twice in the suite the
gate has just passed. Measured 2026-12-06 on the workstation at load 2 to 3,
hyperfine over 10 runs each: the bench 1.17 to 1.25 s in Release native,
portable -- the slowest arch `fastchess.sh` can cache a parent as -- and tune
alike, so 48 times over; a `uci` answer 8 ms. Every binary the gate runs is a
Release build. A binary that has not ended by then is killed with every
process it started, and the gate prints `GATE-FAILED: [<binary>] did not end
'<command>' within the gate's 60 s deadline, and was killed with every
process it started (S400)`; one whose output ends without the exit status the
gate's reader prints after it, `... stopped printing after <n> s of
'<command>' ...`. The deadline is to the second (bash 3.2's `SECONDS` and a
whole-second `read -t`), and written by hand: macOS has no `timeout`, and
case 9 bans the word. The binary runs as a job of its own process group, so a
Ctrl-C at the terminal reaches the gate and not the binary, and the gate's
exit trap kills the group on the way out. Stop a gate with INT, TERM or HUP:
bash runs that trap on each, and the binary goes with the gate -- observed on
bash 5.2, and on the MacBook's bash 3.2.57 by S403 (`adocs/data/S403_probe.txt`):
each of the three, sent to the gate's PID while a stub binary hung, ended the
gate in 0.04 to 0.05 s at 130, 143 and 129 with its `stopped by` marker, the
stub and its child gone, and the deadline's kill reached both; none of the
three risks S400's fast check read from 3.2's source was seen there -- the
terminal handed to the gate's group, a probe with no group of its own, a
`Killed: 9` notice. A KILL, to the
gate or to its process group, runs no trap and cannot reach the binary's own
group, so a hung binary keeps running until it ends by itself, where before
S400 a KILL to the gate's group took it; one still printing dies of SIGPIPE
once its reader is gone (S400's fast check, its F4). The binary's stdin is
`<command>` and `quit`, as before, and its stderr is the gate's.

**A gate stopped by a signal says which, since S405.** Until S405 none of INT,
TERM and HUP was trapped and bash ran the exit trap with `$?` read as 0, so a
stopped gate printed `GATE-FAILED: exited 0` while its status was 130, 143 or
129, and a watcher reading the marker reported a clean exit. Each is trapped
now: the last line is `GATE-FAILED: stopped by SIGINT, exit 130` (`SIGTERM,
exit 143`, `SIGHUP, exit 129`), the binary's group is killed as before, and
the gate then kills itself with the same signal, so whatever ran it sees it
die of that signal -- a script that runs the gate stops on a Ctrl-C, since
bash carries on after a command that exited 130 and stops after one that died
of SIGINT. When it acts depends on who gets the signal. A Ctrl-C at the
terminal, or a hangup, reaches the whole foreground process group, the suite
command the gate is waiting on with it, and the gate ends at once; so does
`kill -TERM -- -<pgid>`, the group being the gate's own PID when an
interactive shell or `setsid` started it -- the way to stop a detached gate
at once. Sent to the gate's PID alone, as a bare `kill <pid>` sends TERM, it
is acted on when the running suite command ends -- bash runs a trap only
between commands, so a build or a `ctest` run finishes first -- and nothing
after that command runs; at once again while the gate waits on a probed
binary, whose read the signal interrupts. Before S405 such a TERM or HUP
ended the gate at once and left the suite command running on its own, and an
INT sent to the PID alone was not acted on at all: bash took it for the
command's own and carried on. Case 72 holds the three by group, TERM by PID,
and the caller stopped by the INT; observed on bash 5.2, and on the MacBook's
bash 3.2.57, where the `stops` part, which runs case 72, read green (S403,
`adocs/data/S403_readings.txt`). With its stderr closed the gate still dies of
the signal,
since S408: until then the exit trap's `echo` failed under `set -e` and the
gate exited 1, where the gate before S405 died of it. Both of the trap's
markers carry `|| true`, and case 72 holds an INT with the gate's stderr
closed; no marker can be written then (S405's checks, S408's).

**A signal ignored when the gate started stays ignored (S405's checks).**
bash cannot trap a signal that was ignored when the shell started: the
`trap` is accepted in silence and does nothing. A command started as a
background job of a non-interactive shell (`./tools/gate.sh &` in a script or
a `bash -c`) starts with SIGINT and SIGQUIT ignored, `nohup` ignores SIGHUP,
and `nohup ... &` or `setsid nohup ... &` from a script leaves all three;
`set -m` in the script ignores none (`SigIgn` low bits 0x6, 0x1, 0x7 and 0x0,
read on the workstation). A gate started so keeps the old behaviour for that
signal: an INT, or under `nohup` a HUP, does not stop it, prints no "stopped
by" marker, and the suite runs on to the verdict; TERM, which none of these
launchers ignores, stops it as above. Case 72 run that way showed it: its INT
row, and under `nohup` its HUP row too, saw the gate run on to its bench and
exit 0, 20 s after the signal, while its TERM rows passed. `ctest` restores the
default for each test it starts (3.28.3 here: `test_gate_stops` and
`test_gate_tree` green under `bash -c 'ctest ... &'` and under `nohup`), so
the gate's own suite is not hit; a gate test script run directly and detached
is, and cases 64 and 72 then fail by name. To check a shell on bash 5.2,
`trap -p INT HUP` in it prints `trap -- '' SIG<name>` for each signal it
started with ignored and nothing otherwise. Bash 3.2 prints nothing for
either: the MacBook's 3.2.57, started by `nohup ... &` from a script with both
ignored, printed nothing at top level or in `$( )`, while a `python3` started
there read both `SIG_IGN` (S403, `adocs/data/S403_probe.txt`). There the check
cannot tell; ask a child, as that `python3` did. A detached gate is stopped by
TERM to its group, as above.

**What the deadline cannot reach, recorded, not handled (S405).** Two edges
of the binary's process group, each observed with a stub on the workstation
(S405's checks), neither reachable by chesso, whose `src/` starts no process
-- no `fork`, `exec`, `posix_spawn`, `popen`, `system` or `setsid` -- and
whose Release build writes nothing to stderr, the `LOG_*` macros compiling
out under `NDEBUG` (`src/log.hpp`). A child that leaves the group with
`setsid` is not killed at the deadline or by the trap and runs on, and one
that kept printing to the pipe it inherited held the gate's read after the
kill for as long as it printed, 8 s of a 3 s deadline in the experiment; and
a child left behind by a binary that ended normally is never killed. A binary
that starts processes would need its own answer, and **`test_src_starts_no_process`
holds the premise** (`fast`, about 1 s): it is red when a C or C++ source git
tracks under `src/` (suffixes `.c`, `.cc`, `.cpp`, `.cxx`, `.h`, `.hh`,
`.hpp`, `.hxx`, `.inl`, `.ipp`, `.S`) calls one of `fork`, `vfork`, `execl`,
`execlp`, `execle`, `execv`, `execvp`, `execvpe`, `execve`, `fexecve`,
`execveat`, `posix_spawn`, `posix_spawnp`, `popen`, `system`, `setsid`,
`daemon`, `clone` or `clone3` by name followed by `(`, comments and literals
blanked first and members (`obj.system(`) not counted, each name first shown
found when planted in a sandbox copy of `src/` -- in a `.cpp`, a `.hpp`, a
`.c` and a `.h`, since S408 -- and each non-call form shown passing;
`std::thread` is not a process. It does not see, each planted in a
tracked copy of `src/` and passed (S405's fast check, its F5): a call through
a macro or a function pointer, a name in parentheses (`(fork)()`), a
backslash-newline between the name and `(`, `syscall`, the calls that start a
process under other names -- `forkpty`, macOS's `execvP` (an exec on the Mac
the list misses), `pidfd_spawn`, `pidfd_spawnp`, `wordexp`, Windows'
`_popen` -- and a source with another suffix, such as `.inc`; nor an
assembler `call fork` in the `.S` file. Its two current word matches are prose in
comments, a chess fork (`src/evaluation.hpp`) and the memory system
(`src/transposition_table.hpp`). And **`stty tostop`**: the
binary runs in a background process group, so with `tostop` set on the
terminal the binary, or the `sh` that runs it printing a crash message,
stops on its first write to the terminal (SIGTTOU), and the gate reports
`did not end 'bench' within the gate's 60 s deadline`. Under a pty with
`tostop` the gate's own probe refused a stub writing one line to stderr and
one crashing, and read both normally without `tostop` or with the gate's
stderr in a file. The remedy: `stty -tostop`, or run the gate with its
stderr redirected, as a detached run already is (`> gate.log 2>&1`).

Both `ctest` calls in the gate carry `--no-tests=error`, so a `fast` label that
selects nothing in either directory is red; without it ctest prints `No tests
were found!!!` and exits 0 (F10). The TESTS rule's copy of the command in
`AGENTS.md`, and this file's under "Test" below, which `--gate` holds equal to
it, do not carry the flag yet; running the command by hand is the same suite.

What it enforces is DEC-140. A commit touching `src/` carries exactly one of
`Bench: <n>` or `No functional change`, and the gate refuses a message that
carries neither, both, a wrong `<n>`, or an unsupportable `No functional
change` — for which it reads the parent's total off the nearest ancestor
`Bench:` line, or builds the parent with `--build-parent`, a cached build of
it played only once its `id name` names it (above). A commit touching
nothing under `src/` owes neither line. In `--message` mode the tree under test
is the staged one, so the run is refused outright when the working tree has
unstaged edits: a signature taken from a tree the commit will not contain is
worse than no signature.

**The second thing it enforces is DEC-220's result block, from S233.** A
commit that closes an SPRT verdict -- H1, H0 or no verdict, every one --
carries the run's result after its body and before `Bench:`, in fastchess's
own line names:

```
SPRT | cand 8d60551 vs ref efdbc9b, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo
Elo | 5.75 +/- 4.37, nElo 7.44 +/- 5.65
LLR | 2.97 (-2.94, 2.94) -> H1
Games | N: 14510 W: 4559 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]
Wall | 6 h 49 m, 2129.6 games/h, forfeits 0
Log | adocs/data/S098_v3_leg1_sprt.log
```

Every number there is in fastchess's own final block except the wall time and
the rate: `Total Time: hh:mm:ss` is fastchess's own last line, and the rate is
the games divided by it. What `fastchess.sh` itself prints after that block is
the census -- its closing `awk` writes the `draws`, `decisive` and `forfeits`
lines, and `forfeits  0 of 14510, 0.00 %` is where the block's forfeit count
comes from. The two shas are the ones the banner pinned, as `cand-<sha>` and
`ref-<sha>` label them throughout the log.

**Every candidate is named so a block can carry it, since S256.** Until then
`fastchess.sh` named a working-tree candidate the bare word `candidate`, so a
run measured from the tree logged `Results of candidate vs ref-<sha>` and no
block could agree with it -- S055's H0 (DEC-253) is the verdict that hit it,
and it reaches the ledger as a seed row instead. The name now has three forms:

| candidate | name in the log and PGN | block's `cand` |
|---|---|---|
| `CAND=<ref>` | `cand-<sha>` | `<sha>` |
| the working tree, clean | `cand-<HEAD>` | `<HEAD>` |
| the working tree, dirty | `cand-<HEAD>+<hex>` | `<HEAD>+<hex>` |

`<hex>` is the first 12 hex digits of `git hash-object` of the diff the run
saved as `candidate.diff` in its output directory, which the banner names on a
`diff` line under the candidate's. Dirty means the tree `git add -A` would
commit differs from HEAD's, so an untracked file alone makes a tree dirty, and
the A/A guard reads it the same way. The diff is what `git add -A` would commit
on top of HEAD -- untracked files included, because `src/CMakeLists.txt` globs
`*.cpp`, ignored files not -- taken through a scratch index, so the real index
is untouched; `git apply --binary` of it onto a checkout of HEAD rebuilds the
tree that was played. It pins the tree at launch, not the build: the
binary's `id name` proves it was built on HEAD with something uncommitted,
not which something, so build, launch, and leave the tree alone until the
banner is printed.

**Closing a working-tree verdict: commit the diff beside the log.** Copy
`candidate.diff` under `adocs/data/` with the log -- any name, for instance
`S055_candidate.diff` -- and write the token into the block:

```
SPRT | cand 4a7e8ce+0123456789ab vs ref 4a7e8ce, 8+0.08, Hash=16, noob_3moves.epd, {-5, 0} nElo
```

The gate then also requires a file under `adocs/data/` in the tree under test
-- the staged tree with `--message`, the commit's otherwise -- whose blob id
starts with that hex, found by id and not by name, and `tools/ledger.py`
checks the same in the commit it reads. A copy that was edited, re-encoded or
re-generated by another `git diff` hashes differently and is refused. A run
from before S256 cannot be renamed after the fact: its log is evidence.

**Any line starting at column 0 with `SPRT |` is a block**, to the gate and to
`tools/ledger.py` both. A commit message that *quotes* the format -- a
documentation commit, for instance -- must indent the quoted lines, or the
gate will demand the other five and a log to check them against. The patterns
are anchored at both ends, so a trailing space on a block line is refused too;
that is reachable in `--message` mode, where nothing has stripped the file
yet, and the refusal echoes the offending line in brackets, which is where the
space becomes visible.

An `SPRT |` line is the trigger. With one in the message the gate requires all
six lines, one of each, each matching a tight pattern -- the six in `BLOCK_RE`
in `tools/ledger.py` are the same patterns -- and it then reads the `Log |`
path, which must exist and must be tracked: a tracked file of the working tree
with `--message`, a blob of `<ref>`'s tree by ref, read from there since S350
(above). **Since S400 it must be spelt as git names the file**: a `.` or `..`
component or an empty one inside it, `adocs/data/./x.log` or
`adocs/data//x.log`, is refused in both modes. Until S400 `--message` read
either as the tracked `adocs/data/x.log` while ref mode's `<ref>:<path>`
found no such entry, so one message was green staged and red by ref on the
commit it made. Every `Log |` line in `git log` at S400's parent, 48 over 47
paths, is spelt as git names the file. **Since S405 it must not be a
symbolic link** in the tree under test: the index's entry at that path with
`--message`, `<ref>`'s by ref, mode 120000, is refused in both modes in the
same words -- `the 'Log |' line names [<path>], which <the staged tree or
the ref> holds as a symbolic link, not a file` -- before either reads it.
Until S405 `--message` followed the link to the file it names and read that
log, and by ref `<ref>:<path>` is the link's own blob, the path it points at,
so a link to a log passed staged and was refused by ref as no run log, and a
link to a file outside the tree passed staged too. Commit the log itself. No
`Log |` line in `git log` at S405's parent, 48 in 48 commits, names a link,
and no tracked path is one. What the block is held to is the
log's **last result**: from its last `Results of` line to its end, the block
fastchess prints when the run ends, every earlier one being progress. Its
`Results of cand-<sha> vs ref-<sha>` line must carry the `SPRT |` line's two
shas (with a working-tree token, `cand-<HEAD>+<hex>`, and the diff it names in
the tree), and **since S362 every number of the block must be that result's**
(2026-12-01_tools_methods-F08): the Elo and the nElo with their errors against
its `Elo:` line, the LLR and its two bounds against its `LLR:` line, the
`SPRT |` line's `{e0, e1}` against the `[e0, e1]` that `LLR:` line ends on --
`tools/ledger.py` classes a row fast or slow by that pair -- N, W, L and D
against its `Games:` line, the pentanomial against its `Ptnml(0-2):` line, and
the verdict against the `SPRT (...) completed - H0|H1 was accepted` line below
that `Results of` line, `none` when there is none below it. A progress block
above it counts for nothing, its shas and a verdict line among it included.
Numbers compare as numbers, so `+5.75` and `5.750` are `5.75`. Not compared:
the control, hash and book of the `SPRT |` line, and the `Wall |` line, which
is built from the census and `Total Time` rather than read from the result. A missing line, a repeated line,
a line out of shape, an untracked or absent log, a sha disagreement, a number
or verdict that is not the log's and a missing diff are each a `GATE-FAILED`
naming what is wrong -- for a number, the field, the block's value and the
log's; a
message with no `SPRT |` line is not touched by any of it. Until S362 only the
two shas were held to the log, and `tools/ledger.py` prints `plan.md`'s ledger
from the block, so a turned sign or verdict would have become a ledger row.
`adocs/data/S362_block_replay.py` runs every block in `git log` through the
gate against its log as it is in that commit's own tree: 47 of 47 pass, and
each refuses its verdict turned, its Elo raised by 0.01 and its `e1` raised by
1 (`adocs/data/S362_block_replay.txt`). On success the gate
prints one extra line, `SPRT block checked: cand <sha> vs ref <sha> against
<log>` -- with `, diff <path>` after it for a working-tree token -- before it
reaches the signature. The check runs immediately after the
message is read, which is after the suite: a typo in a block is reported when
the build finishes, not before it starts.

Why the commit and not only the step file: `git log` becomes the measurement
ledger, and `tools/ledger.py` regenerates `plan.md`'s ledger table from it
(see "What a verdict costs, measured"). Cases 11 to 17, 21 to 24, 30 to 35,
41 and 42 of `tests/test_gate_script.sh`, and cases 3 and 4 of
`tests/test_audit_gate_script.sh`, are the gate half of that.

**The fourth thing it enforces is DEC-136's re-derivation, from S359**
(2026-12-01_plan_adversarial-F10). `adocs/plan.md`'s "Where chesso stands" and
"What this costs" are derived by hand from the ledger and re-derived at every
verdict, and the table and figures under "The ledger" are `tools/ledger.py`'s
output; until S359 nothing failed when the ledger moved and the prose did not,
and the cost section stood unmoved through 23 verdicts. Each of the two
sections carries one stamp, the one `python3 tools/ledger.py --stamp` prints --
the row count, the last row's run and the first seven hex digits of the commit
that closed it:

```
from the ledger at 68 rows, the last S369 (`b5948dd`)
```

The gate holds the commit under test to the ledger at its parent, `HEAD` with
`--message` and `<ref>^` by ref, through `tools/ledger.py --rev`, which reads
that commit's `git log`, seed and override file whatever the working tree
holds ("The ledger, `tools/ledger.py`", under "What a verdict costs, measured").
What it reads of
`plan.md` is the tree under test, as the other rules read it: the staged index
with `--message`, `<ref>`'s tree by ref.

- **Each section's stamp is the ledger's.** Exactly one stamp per section, read
  as markdown reads a paragraph, line breaks as spaces, so a stamp a re-wrap
  splits is still one; it must be what `--rev <parent> --stamp` prints. A stamp
  behind is refused as behind, with the stamp the section owes; one ahead, or
  naming another run or commit, is refused as not the ledger's, since a ledger
  the parent does not have is no derivation. A missing section, no stamp, two
  stamps and a malformed one (no backticks, a leading zero, a sha of other than
  seven hex digits) are each refused by name. A section ends at the next
  heading of any level, so "### Priced by class", which quotes the form, is no
  stamp.
- **The table and the figures paragraph are the ledger's output.** The lines
  under `### The ledger: `, from the table's `| run | what it measured |` header
  to the paragraph starting `**The ledger holds `, must be `--rev <parent>`'s
  output line for line: a row added, dropped or edited by hand, or a figure, is
  refused with the table's row count and the ledger's.

- **The ledger the commit itself leaves prints** (S359's fast check, F1).
  Held to its parent alone, a commit bringing an input no ledger prints -- an
  override row whose 40-hex sha closes no verdict, a verdict whose subject
  names no step -- passed its own gate, and every commit after it was refused,
  the one removing it among them, since each reads it back out of its parent.
  So the gate also runs `tools/ledger.py --pending <message file>` with
  `--message` -- `git log` from HEAD, the seed and the override file as
  staged, and the row the message's own block adds, nothing written into the
  repository -- and `--rev <ref>` by ref. A refusal is `GATE-FAILED: the ledger
  this commit leaves does not print, so it is refused before the suite, as
  every commit after it would be (S359): tools/ledger.py --pending <file> says
  [ledger.py: ...]`, ledger.py's own words in the brackets. Such an input
  committed with the gate bypassed is still refused by name by ref on its own
  commit (cases 51 and 52), and every commit after it stops at `tools/ledger.py
  --rev <parent> failed`, so getting out takes a change to `tools/ledger.py` or
  the gate, not another commit.

Every problem with `plan.md` goes in one line, `GATE-FAILED: plan.md is not at
the ledger at <parent>, "<stamp>" (DEC-136, S359); ...`, before the suite
runs; the table's names the command that prints what it is held to, `run
python3 tools/ledger.py --rev <parent> and replace both, whole`. On success
the gate prints `Standing checked: "Where chesso stands", "What this costs"
and "The ledger" are at the ledger at <parent>, "<stamp>"`. The three
`ledger.py` runs, the block and the stamp at the parent and the commit's own
ledger, cost about 0.26 s on this repository (`hyperfine -N`, 30 runs each,
2026-12-06 near idle: 86.7, 86.4 and 85.3 ms, against 82.0 ms for the plain
run).

**What it does to a verdict.** The commit that records an SPRT result passes
when its parent is at its own ledger: the parent's ledger does not yet hold
the row the recording commit's block adds. The commit after it is refused,
naming both sections and the table, until all three are at the ledger that
now holds the row:

```bash
python3 tools/ledger.py --rev HEAD           # replace the table and the figures paragraph with it, whole
python3 tools/ledger.py --rev HEAD --stamp   # re-derive both sections, then stamp each with this line
tools/gate.sh --message <file>               # then the gate, as for any commit
```

`--rev HEAD` is what the gate compares against, and it equals the plain run
whenever nothing in the seed or the override file is staged. Two recording
commits in a row: the second also carries the first's re-derivation, since its
parent's ledger holds the first's row (case 49).

**A verdict whose subject reads out garbled costs two commits after it.** The
rule reads the subject (`split_run_and_what`, below), and a subject outside
its form takes an override row keyed by the recording commit's full sha, which
the recording commit cannot carry. The gate holds `plan.md` to the ledger at
the parent, whose override file has no row yet, so:

1. V records the verdict, `plan.md` untouched: passes.
2. C adds the override row and re-derives `plan.md` at `python3
   tools/ledger.py --rev HEAD`, V's ledger, the row still garbled, with the
   stamps `--rev HEAD --stamp` prints. The plain run's table, which reads the
   staged row, is refused here.
3. C+1 regenerates the table at `--rev HEAD`, now C's ledger, the row
   corrected. The stamps do not move unless the row's `run` cell changes the
   run.

Case 53 of `tests/test_gate_script.sh` walks the three. One commit after V
is possible: hold `plan.md` to the parent's history read with the commit's own
seed and override file, which differs from the rule only when one of the two is
staged, and then toward the file the commit carries. It is not the rule S359
was accepted on, the ledger at the parent, so the two stand until that is
ruled.

**What it cannot hold.** A figure no ledger row moves -- the gauntlet, the
drift point, the 32+0.32 reading, an Open-order decision, a step file's price
-- and a stamp moved without its section re-derived: the gate sees the stamp,
never the derivation. Those stay with the step that takes the reading and with
the fast check over it (DEC-375).

**From `d6eaeb0` on, in DEC-140's form.** `d6eaeb0`, which restructured
`plan.md` for the close of phase one (DEC-394), is the first commit to carry
both stamps in this form at its parent's ledger; its parent, `162777c`, read
"the last S124's F1", which is not the form. The rule binds a commit that is
`d6eaeb0` or a descendant of it -- the staged commit when HEAD is, `<ref>` when
it is -- and passes any other with `Standing not checked: <ref> is not
d6eaeb0899236ecf1409e1d4caed2d7855b5a0fb or a descendant of it, where S359's
rule starts`, the value tested printed whole, so `tools/gate.sh <ref>` on an
older commit is not refused for want of a stamp. By ref, every commit from
`d6eaeb0` to `83d4637` passes, its own ledger printing, and `b5948dd`,
`631bd6a`, `19bc864`, `00433ae` and `162777c` are not bound; with the start
removed all five are refused (S359's step file).

The value is a golden (DEC-142): case 50 of `tests/test_gate_script.sh` reads
`standing_start` from the gate under test and holds it to this repository --
the full sha of one commit, an ancestor of HEAD, subjected "Restructure the
plan for the close of phase one (DEC-394)" -- since every sandbox replaces the
line and `git merge-base --is-ancestor` exits 128 on a name that is no commit,
which the gate reads as "not bound". So the test needs the git checkout. That
exit is not a refusal: a start no sandbox holds is what cases 1 to 43 and
`test_audit_gate_script` run on, and a gate refusing it fails 102 of their
assertions over 33 cases and two of the audit test's, whose six gate copies
would each need a start of their own.

A heading is looked up in `plan.md` with a here-string, never `printf ... |
grep -q`: under `pipefail` grep exits on its first match, printf takes SIGPIPE
on the rest of a file as large as `plan.md` (60605 bytes at `08afa89`), and the
pipeline reads as no match. That sweep found it, every section of the real file
reading as missing while the test's small one passed; the test's `plan.md` is
now padded past a pipe's size.

**The gate's own tests fail when the gate stops running the suite** (S362,
2026-12-01_tools_methods-F03). Until S362 `test_gate_script`'s stubs for
`cmake`, `ctest` and `clang-format.sh` were a bare `exit 0`, and it printed `ok`
over a `gate.sh` with the TESTS rule's whole command deleted. The stubs now
record every call in order and can each be turned red: case 25 requires both
directories built and tested under `-L fast --no-tests=error`, the format
check, then the bench, in that order; case 26 turns each of the five commands
red in turn and requires the suite's `GATE-FAILED` as the last line with no
bench read; case 27 is a label that selects nothing; case 28 the caches;
cases 36 and 37 a submodule pointer and a type change in the size loop.
`test_audit_gate_script`, which the audit wrote and S362 registered, holds a
red tune suite, the rename and a turned block. Both run in the `fast` label
over a scratch repository, nothing built: 17.0 s and 3.2 s by hand on
2026-12-01 under a tuner fit's load (12 on 12 threads), single readings, and
6.9 s and 2.0 s inside a gate run at load 5 before the fast check's cases 34
to 37 joined, against the 0.24 s `test_gate_script` cost at S189 -- the 21 MB
files of cases 18 to 20, 29 and 37 and the 51 gate runs S362 added. The cuts
they were observed red under are `adocs/data/S362_script_mutants.py`, 35 of
them, all killed
(`adocs/data/S362_script_mutants.txt`): a shell-script mutant is outside
`tools/mutation_check.py`'s registry, which refuses a file outside `src/`, so
they live beside S197's and S298's for `gate_extra.sh`.

**Since S350 the set is `adocs/data/S350_script_mutants.py`.** Cases 38 to 43
are S350's, over a binary that benches what the checkout holds: 38 and 39 the
tree a ref is judged on, 40 and 43 a cached `--build-parent` binary, 41 and 42
a block's log by ref. The gate before S350 reads 27 failures in them, every
case red but for two rows of 42 -- an edit staged and a conflicted cherry-pick,
the working tree put back to the ref's -- which that gate passes by reading the
working tree; they are there for the index, which S350's fast check found no
case told from the ref. Case 43 plants two commits whose shas share seven hex
digits, deterministic by fixed trees, identities and dates, their message
nonces goldens of `adocs/data/S350_prefix_pair.py` (below). By hand on
2026-12-05 at load 2.4, three interleaved readings each, `test_gate_script`
read 11.3 to 15.6 s with cases 38 to 41 and 10.8 to 13.2 s without: their cost
is inside the spread. `test_audit_gate_script` read 1.8 and 2.2 s. Inside
S350's two-build gate run the two read 10.3 and 2.0 s in `build`, 27.9 and
2.6 s in `build-tune`, single readings, against the 60 s limit. Under `ctest`
the same evening at load 2 to 4, three interleaved readings each,
`test_gate_script` read 13.2 to 15.0 s with cases 42 and 43 and 10.3 to 14.3 s
without, 2.5 s apart on the means. The set is
S362's 35, read from its file, with G13 at the line S350 moved it to -- S362's
script alone now stops there, its anchor gone -- and S350's G36 to G57 over
what S350 added, G52 to G57 the fast check's; 57 of 57 killed
(`adocs/data/S350_script_mutants.txt`). S359's set, below, holds all 57.

**Since S359 the set is `adocs/data/S359_script_mutants.py`.** Cases 44 to 56
are S359's, in a sixth scratch repository holding copies of `tools/ledger.py`
and its seed and the override file's header, with `python3` linked into the
stub `PATH`, and the sandbox gate's `standing_start` replaced by the sandbox's
own start commit (asserted). 44 is the commit after a verdict, `plan.md`
untouched, refused naming both sections and the table, then twelve stamps bent
one way each and refused naming their section alone, `plan.md` gone from the
index and a ledger that does not print; 45 the recording commit, staged and by
ref; 46 a re-derived commit through the whole chain, and the staged `plan.md`
the one read; 47 a ledger row, a figure, a dropped and a doubled row each
edited by hand, and the section gone; 48 a commit before the start passes and
the start is judged at its parent; 49 `<ref>` against a HEAD two rows past it,
judged at `<ref>^`. After S359's fast check: 50 the production start, a golden
held to the real history (above); 51 an override row closing no verdict and 52
a verdict whose subject names no step, each refused staged and by ref, before
the suite and in ledger.py's words, and 52's block under a subject naming its
step passing both ways; 53 the garbled verdict's three commits (above); 54 and
55 by ref with HEAD on another commit and the checkout the ref's tree, so
`plan.md` and the binding are the ref's and not HEAD's; 56 the table's header
line bent past its first two cells, refused naming `--rev HEAD`, and by ref
`--rev <ref>^`. The sandbox's `plan.md` is padded past a pipe's size so a
heading looked up through `printf ... | grep -q` fails there as on the real
file (above). The gate at `08afa89` reads 48 failures in them, every case 44
to 56 among them, and none in cases 1 to 43; S359's first gate reads 10, in 48
and 55 (the start printed by seven digits), 51, 52, 53 and 56.

**Two `ctest` entries ran the file until S400**, both `fast` with the 60 s
limit: `test_gate_script` passes `base`, cases 1 to 43 as before S359, and
`test_gate_standing` passes `standing`, the shared sandbox and cases 44 to 56,
with the three helpers they borrow -- `write_log`, `called`, `whole_chain` --
defined in both; no argument, `all`, runs every case, as the mutant sets did
until S415's, which runs each part.
S400 added a third, below.
In one entry the file read 34.5 to 36.5 s by hand at load 1.0 to 1.4 and 35.8
and 34.2 s under `ctest` in S359's first gate run, more than half the limit
before cases 50 to 56. Split, near idle on the workstation (2026-12-06, load
0.7 to 1.5), `test_gate_script` reads 20.2 to 29.3 s under `ctest` over four
runs in the two builds and `test_gate_standing` 13.1 to 15.1 s; the file
before S359, by hand, 25.1 and 29.1 s. Under another step's niced load the same
entries read 13.4 to 16.0 s and 10.7 to 10.9 s; near idle is the larger here,
so it is the figure to hold against the limit.

The set is S350's 57, read from its file with every anchor where S350 left
it; S359's G58 to G90 over the fourth rule and G91 to G102 over what the fast
check added, the reviewer's surviving cuts among them (the start one digit
off, another commit, plan.md read from HEAD by ref, the binding asked of HEAD,
the header line uncompared); and 30 over `tools/ledger.py`'s `--rev`,
`--stamp` and `--pending`, L01 to L32 without the reviewer's two equivalent
cuts, L10 and L12 -- L28 to L32 from the second fast check, the line of
blanks and the `#` line -- which run in clones of this repository, since both
tests read the script beside them. All 132 are killed, in 12 minutes at six
jobs; each of S350's 57 is still red on every case S350's table names, and
each of G91 to G102 and L28 to L32 on the case written for it
(`adocs/data/S359_script_mutants.txt`, which the script writes whole). The guard on `--stamp`'s output in the gate
has no cut: it is reached only by a ledger whose last row has no commit.
S400's set, below, holds all 132; S359's script alone now stops at G38, whose
anchor S400 moved.

**Since S400 the set is `adocs/data/S400_script_mutants.py`.** Cases 57 to 64
are S400's, in a seventh scratch repository carrying this repository's own
`.gitignore` and a gate whose `probe_deadline` line is replaced by 3 s
(asserted): 57 a staged change that left a new source unadded, under
`--message`; 58 an ignored `src/build-x.cpp`, by ref and under `--message`, an
ignored directory named once, an empty one passing, and an ignored
`src/tmp.hpp` refused both ways in each mode's words; 59 a `src/` path
assume-unchanged and edited, skip-worktree and absent, skip-worktree and
edited, both flags and edited, a flagged link and a flagged, edited header,
each refused both ways naming `HEAD` or the staged tree as what the suite
would not build, a flagged file that is its blob passing both ways and a
flagged file outside `src/` passing; 60 a binary that never answers --
`build/src/chesso` on `bench`, the same printing a line every 0.5 s for 20 s,
a cached parent on `uci`, a parent answering `uci` and hanging on `bench` --
refused naming it in under 10 s with the stub and its child gone from the
process table by PID, a binary silent for 1 s read whole, and an ordinary
bench read after a suite that ran 4 s, past the deadline, which counts from
the binary's start; 61 output cut short before the exit status refused at
once, and a signature on an unterminated last line read; 62 a `Log |` path
spelt `./`, `//` or `../data/`, and the same inside a subdirectory of
`adocs/data/`, refused both ways in the same words, the canonical ones passing
both; 63 the production `probe_deadline`, a golden; 64 the gate sent SIGINT
while a binary hangs, red within 5 s of the signal with the stub and its
child gone. The gate at `83ed040` reads 54 failures in them, every case among
them, and holds each hanging stub its full 20 s; the slow suite passes there,
as it must, since that gate has no deadline to count.

**A third `ctest` entry, `test_gate_tree`**, passes `tree`, cases 57 to 64,
`fast` with the 60 s limit, beside `test_gate_script` (cases 1 to 43) and
`test_gate_standing` (44 to 56); the helpers the part borrows, `block` among
them, are defined for every part. Four 3 s deadlines, a 1 s wait and a 4 s
suite of it are sleeping. On the workstation, 2026-12-06, one-minute load
beside each: by hand 20.7 to 21.1 s near idle (1.2 to 1.3, one core busy
elsewhere) and 28.9 to 29.6 s under 12 busy loops (5.4 rising to 10.8); under
`ctest` alone 26.8 and 28.2 s near idle (0.7) and 28.8 to 29.5 s under 12 busy
loops (0.6 rising to 9.5). It read 12.5 to 16.5 s by hand before the fast
check's rows. Under `ctest` in S400's second gate run (about 0.9 and 0.8 just
after each) `test_gate_tree` read 27.4 and 24.6 s in the two builds,
`test_gate_standing` 14.5 and 14.0 s and `test_gate_script` 29.3 and 31.6 s.
Since S405 the entry runs cases 57 to 59, 62 to 64 and 71, and cases 60 and
61 are `test_gate_probe`'s (below); since S408 it runs 57 to 59, 63 and 64,
and 62 and 71 are `test_gate_links`'s (below).
That last is S400's cost to every gate
run, about 25 ms -- the two `git ls-files` calls, 4 ms, and the job control
`set -m` starts in the probe, 5 ms, among it -- over the base part's 108 runs:
by hand, three interleaved readings each, the base part read 27.3 to 27.8 s on
`83ed040`'s gate and 29.6 to 31.3 s on S400's, about half its limit.

The set is S359's 132, read from its file with every anchor where S359 left it
but G38 and G39, re-cut under the same names where S400 moved the untracked
check; and S400's G103 to G142: G103 to G119 the `src/` rule (`--exclude-standard`
put back and the check narrowed to `*.cpp`, the two cuts S350's table names as
surviving it, among them), G120 to G132 the deadline (G123, the probe reading a
literal 60, against G124, the production line moved, which only case 63
kills), G133 to G136 the log's spelling, and G137 to G142 the six cuts S400's
fast check found surviving its first round (a header passed by either `src/`
rule, the ref named as the staged tree, the deadline restarted after every
line or counted from the gate's start, the spelling checked only after
`adocs/data/`). All 172 are killed, in 24 minutes at six jobs, each S400 cut
by the case written for it, and every row of S359's table still red on the
cases and tests it names (`adocs/data/S400_script_mutants.txt`, which the
script writes whole). Not cut, as the docstring says why: the guard on the
group id `sh` prints, the probe's first read, the id cleared after a run that
ended and the drain after a kill, none of which a case can reach or see; nor
the fast check's four equivalent cuts, each agreed with its reason in the
table's header. Run them after any edit to `gate.sh` or `ledger.py`:

```bash
python3 adocs/data/S400_script_mutants.py .tuning/gate_mutants --run 6 \
    > adocs/data/S400_script_mutants.txt
```

That command is S400's and stays its evidence; since S404 the set to run is
the next one.

**Cases 65 to 70 are S404's**, in an eighth scratch repository carrying this
repository's `.gitignore`, a root `CMakeLists.txt` a real configure runs,
`cmake/`, `tests/` with a vendored include directory and a doctest submodule
(itself holding a submodule), `tools/`, and a misformatted test source. Each
planted file is first shown read by the tool that reads it -- the C++
preprocessor, python3, clang-format (18 or later, from `clang-format.sh`'s
candidates), cmake -- or named by a staged file, and each flagged one shown
edited and hidden from `git status`: 65 untracked `tests/vector`,
`tests/third_party/nlohmann/vector`, `tools/json.py`, a sourceless
`tests/json.pyc`, an ignored `tests/build-x.cpp`, `cmake/version.h.in` and
`cmake/sub/x.cmake` each named by a staged file, a directory under `tools/`, a
second copy of the gate, two at once; 66 an untracked root
`.clang-format-ignore`, as on a commit older than the tracked one,
`PreLoad.cmake` and the platform file the sandbox's configure prints it
probes for, each refused, and the clang-format.sh stub, ignored
`.moltke.local.md` and `tmp.txt` and an untracked `docs/scratch.md` passing;
67 the gate twice in a row after a suite that leaves `__pycache__/*.pyc` under
`tests/` and `tools/`, and with an empty directory, passing, and a file under
`tests/__pycache__/` that is not a `.pyc` refused; 68 root, `cmake/`, `tests/`
and `tools/` paths, the root's tracked `.clang-format-ignore` among them,
assume-unchanged or skip-worktree and edited or absent, and a flagged link,
refused naming path, flag, why and the remedy, a flagged file that is its blob
and flagged, edited files under `docs/` and `adocs/data/` passing; 69 inside
the submodule an untracked header, an ignored swap file, a file in its own
submodule, two at once, and with that submodule deinitialised a file in its
directory beside one in the first, each first shown unseen by the
superproject's `ls-files` and `git diff` and `git add` shown to refuse such a
path, refused by the submodule's own rule with removal the remedy under
`--message`; a flagged, edited header refused with the remedy and passing as
its blob; an empty directory there passing; the submodule a clone whose
`.git` is a directory, passing clean and refusing an untracked header; the
submodule deinitialised passing, and with a copied `doctest/`, a dotfile, a
name led by two dots or a dangling link in it refused, and beside an
untracked `tests/vector` the superproject's rule first; 70 this repository's
root `.clang-format-ignore` tracked, present and free of patterns, and with
this repository's `clang-format.sh` in the sandbox a misformatted test passed
by `repo8/tests/*` in the sandbox's parent while the sandbox has no root file,
refused once this repository's file is at its root (above). Every refusal is
asked by ref and under `--message`, in each mode's words, with nothing called.
The gate at `49af12c` reads 72 failures in them, every refused row among them
(case 70 asks no gate), and no precondition failure; S404's first-round gate,
22, the submodule's rows in its old words. Case 70 is red on this tree before
its root file is added (`not in its index`).

**A fourth `ctest` entry, `test_gate_inputs`**, passes `inputs`, `fast` with
the 60 s limit; `test_gate_script` and `test_gate_tree` already read about 30
and 27 s of theirs. On the workstation, 2026-12-06 13:38 to 13:42, by hand,
the one-minute load beside each: with nothing of S404's running but other
agents' nice-19 compiles alongside (load 3.0 to 4.7) `base` 17.5 and 12.5 s,
`standing` 10.9 and 11.5 s, `tree` 21.3 and 24.3 s, `inputs` 7.9 and 8.4 s;
under 12 busy loops (5.9 rising to 13.0) 35.8, 30.4, 30.2 and 20.3 s. The
first round read `inputs` at 6.4 to 16.6 s near idle, the spread the disk's
(16 % waiting on I/O, `/proc/pressure/io` full near 90 % at the time); its
sandbox writes its index at every staged row. Under `ctest` in S404's green
TESTS run (2026-12-06 13:45 to 13:58, at nice 10, load 1.5 rising to 9.2 with
other agents' niced work) `test_gate_inputs` read 7.3 and 9.9 s in the two
builds, `test_gate_script` 12.0 and 12.2 s, `test_gate_standing` 11.3 and
10.9 s and `test_gate_tree` 21.2 and 22.2 s. Since S408 `inputs` runs cases 68
and 70; 65 is `test_gate_untracked`'s, 66 and 67 `test_gate_strays`', 69
`test_gate_doctest`'s and S408's 74 `test_gate_adocs`'s (below).

**Since S404 the set is `adocs/data/S404_script_mutants.py`**: S400's 172, read
from its file with every anchor where S400 left it -- S404's block repeats the
flag reading in a function under names of its own, so each anchor is still
found once -- S404's G143 to G234: G143 to G170 the untracked rule, G171 to
G196 the flags outside `src/`, G197 to G219 and G225 to G234 the submodule and
its own refusal, G224 every check moved after the suite (G220 to G223, the
walk above the checkout, retired with it); its fast check's 24 under their
ids (R01 to R06, F01 to F09, W01, W03, W05, W09, M01 to M04, M07); and C01 to
C04 over the root's `.clang-format-ignore`, each in a clone against the
`inputs` part: removed, a pattern added, untracked, an indented pattern
added. All 288 are killed, in 74 minutes at four jobs (load 2 rising to 7.7, other
agents' niced work alongside), each S404 cut by the case written for it, C01
to C04 by case 70, and every row of S400's table still red on the cases and
tests it names (`adocs/data/S404_script_mutants.txt`, which the script writes
whole); every row the first round's table shares with it is red on the same
cases but 70, which no longer runs a gate. A first-round run at six jobs, at a load near 7,
killed all but S400's G128, the trap's kill gone, which case 64 then killed
in three runs by hand, and S404's fast check in 11 of 11 under 12 busy loops;
its second fast check saw it survive once more (four jobs, nice 10, load 4.4
to 5.0), then die in 7 of 7. G128's kill depends on load, so "all killed"
holds that row only at the run's load; S405 is to reproduce or record it. Not cut, as the docstring says why:
S400's two agreed equivalences in S404's flag reading, the two exclusions'
pathspec magic, the submodule list's split by its other forms, the fast
check's W02, W04 (the same paths in other words) and W07 (one submodule); and
two cuts that hang the gate rather than redden it, observed by hand to still
run after 60 s. Run them after any edit to `gate.sh`, `ledger.py` or the
root's `.clang-format-ignore`, with `CLANG_FORMAT_MAJOR` set as for the gate:

```bash
python3 adocs/data/S404_script_mutants.py .tuning/gate_mutants --run 4 \
    > adocs/data/S404_script_mutants.txt
```

That command is S404's and stays its evidence; since S405 the set to run is
the next one.

**Cases 71 to 73 are S405's**, in the seventh sandbox after case 64: 71 a
`Log |` path the tree holds as a symbolic link -- to S999's log, and to no
file -- staged under `--message` and committed by ref, each refused in its
mode's words after the whole suite, and a tracked directory named by the line
whose first entry is a link refused as before S405, as no file under
`--message` and as not tracked by ref; 72 the gate sent INT, TERM or HUP
while the suite's last command, the sandbox's `clang-format.sh`, sleeps, to
the gate's process group, and TERM to the gate alone: each ends 128 + n
within 5 s of the signal (the stub's 2 s more for the PID alone), with one
marker naming the signal and the status and nothing called after the format
check, and the INT row's caller, a `bash -c` printing a line after the gate,
stopped by it; 73 `--build-parent` by ref with no cached parent, the cmake
stub's parent build taking 4 s, past the 3 s deadline, between the bench and
the parent's bench, passing `GATE-DONE 12345 (no functional change)`, and a
binary answering 5 s into its bench refused naming the deadline in under
10 s. **Case 64's gate waits 30 s since S405**, not the sandbox's 3, and the
case fails by name when a deadline and not the INT ended the run: the INT is
sent once a 0.1 s poll has seen the stub's two PIDs, and when that took past
3 s under load the deadline killed the group first and the trap's kill went
untested, which is how S400's G128 survived S404's runs. The gate at
`86098fd` reads 8 failures in them: 71's four link rows (the link to the log
passing `--message` to `GATE-DONE` and refused by ref as no run log, the
dangling link no file under `--message` and no run log by ref) and 72's four,
each `GATE-FAILED: exited 0` at the right status. 73 and 71's directory row
pass there, as they must: `86098fd` counts the clock right and refused the
directory already, and those rows are held red by the cuts written for them
(G252, G253, G240). Cases 64 and 72 also ask first whether the signals they
send can reach the gate, and fail by name when not: a shell started under
`nohup` inherits SIGHUP ignored, one started as a background command of a
script without job control SIGINT, bash cannot trap a signal ignored at its
entry, and `trap -p INT` then reads `trap -- '' SIGINT` on bash 5.2; bash 3.2
prints nothing there, so on the MacBook those preconditions are silent, never
wrong (S403). `ctest` restores both
for each test (3.28 here, `bash -c 'ctest ... &'` and under `nohup` both
green), so this bites only a test script run directly, detached.

**Two more `ctest` entries since S405, `test_gate_probe` and
`test_gate_stops`**, each `fast` with the 60 s limit, and the `tree` part
split. Measured on the workstation 2026-12-06 by `ctest -R`, five runs each,
the one-minute load beside each in S405's checks: S400's `tree` part, cases
57 to 64, read 21.6 to 22.8 s with other agents' work alongside (load 7.4 to
9.1), 28.7 to 30.2 s under 12 busy loops at nice 0 with `ctest` at nice 0,
45.0 to 53.7 s with `ctest` at nice 10 (load 20 to 21), and timed out five
times in five at nice 19 -- within 15 s of its limit. Since S405 `tree` runs
cases 57 to 59, 62 to 64 and 71, `probe` cases 60 and 61, `stops` S405's 72
and 73, each part building the seventh sandbox for itself and keeping its
cases' order, and `all` runs every case in the order it did. Read the same
way after the split (load 2.3 to 3.0 near idle, 5.5 to 19.6 under the
loops):

| part | near idle | loops, nice 0 | loops, nice 10 | loops, nice 19 |
|---|---|---|---|---|
| `tree` | 4.5 to 4.9 s | 12.7 to 13.3 s | 32.6 to 34.1 s | timed out, 5 of 5 |
| `probe` | 17.4 to 18.0 s | 19.1 to 19.6 s | 23.8 to 24.7 s | timed out, 5 of 5 |
| `stops` | 12.1 to 12.2 s | 14.0 to 14.4 s | 19.3 to 19.5 s | 57.1 to 57.9 s |

S405's fast check read `tree` at 10.7 to 12.0 s near idle in its own shell,
against 4.5 to 4.9 s here, in a shell it measured at 2.4 ms of mostly system
time per fork-exec, with the part fork-bound; its `probe` and `stops`
readings, 18.0 to 18.6 and 12.8 s, were within a second of these. Every part holds under half its limit near idle, and the worst at nice 10
beside a nice-0 load that fills the machine is 34.1 s, against 53.7 s before
the split; a TESTS run at nice 19 beside such a load does not hold the
limits -- `tree`, under 5 s near idle, still timed out, so it is the
scheduler's weight and not a part's size -- and the gate is not run that way.
A gate test part killed at its limit leaves its `/tmp/chesso-gate-smoke.*`
directory behind, since the kill skips the script's exit trap: remove it by
hand.

**Since S405 the set is `adocs/data/S405_script_mutants.py`**: S404's 288, read
from its file with every anchor where S404 left it -- S405's lines sit beside
S400's and S404's without moving any -- S405's G235 to G257 over every line
S405 added to the gate (G235 to G243 and G257 the link, G244 to G251 and G254
to G256 the signals, G252 and G253 the probe's clock), and P01 to P33 over
`tests/test_src_starts_no_process.py`, each run against this tree: each of its
19 names dropped, and its reading -- the word, member and arrow guards, the
blank before `(`, each kind of comment and literal read as code, the digit
separator read as a quote, headers unread, untracked files read, the line
number, the blanking dropped. All 344 are killed, in 91 minutes at four jobs (load 0.3 rising to 5.5, nothing else of S405's alongside), each S405 gate cut by the case written for it -- G235 to G243 and G257 by 71, G244 to G251, G255 and G256 by 72, G252 and G253 by 73, G254 by most cases -- each P cut by the guard's test written for it, S400's G128 by case 64 alone, and every row of S404's table still red on the cases and tests it names (`adocs/data/S405_script_mutants.txt`, which the script writes whole). A run started with SIGINT or SIGHUP
ignored passes it to every test, for the reason above, and cases 64 and 72
then read red on every cut: S405's first table, its runner a background
command of a script, read 64 and 72 on all 277 gate rows and was discarded,
and a second, under `nohup`, was stopped once its tests showed SIGHUP ignored;
the script restores both since. Not cut, as the docstring says why: the
signal marker's `marked == 0`, the status after the shell's kill of itself,
the probe's first read doubled, and the guard's assertion on this tree, its
count of sources and its sandbox's index; and every cut S404's table names as
not cut. S405's fast check made fifteen cuts of its own, eleven to the gate
and four to the guard, and nine were killed; six survive. K01, the by-ref
link check reading HEAD's tree instead of `<ref>`'s, matters only by ref with
HEAD elsewhere, where the link is still refused by the existence checks and
only the words differ; K06, the signal marker on stdout, passes because case
72 reads stdout and stderr together, and a watcher of a merged log is not
affected; K08, the deadline taken at one and a half times, passes because
case 73's answer at 5 s against the 3 s deadline bounds it only below 5/3,
while accept (6) asked for the doubled cut, G253, which dies; K24, the guard
reading only `.cpp` and `.hpp`, passes because test 1 plants only those two,
and `src/` holds only those and one `.S` today. K05, the exit trap left set
when the gate re-raises, is equivalent on bash 5.2, which does not re-run an
exit trap already running, and K10, the mode read by prefix, is equivalent by
construction. S408 holds K01, K06, K08 and K24, with the next table run.
Run them after any edit to `gate.sh`, `ledger.py`, the root's
`.clang-format-ignore` or the guard, with `CLANG_FORMAT_MAJOR` set as for the
gate:

```bash
CLANG_FORMAT_MAJOR=22 python3 adocs/data/S405_script_mutants.py .tuning/gate_mutants --run 4 \
    > adocs/data/S405_script_mutants.txt
```

That command is S405's and stays its evidence; since S408 the set to run is
the next one.

**S408 added rows to cases 71 and 72 and states 73's bound**, each seen red
first. 71 by ref with HEAD on another commit than `<ref>`, in case 54's form:
a link committed at `<ref>` and HEAD on its parent, the tree read in from
`<ref>`, refused naming the link as `<ref>` holds it; red on K01, which reads
the entry from HEAD and found no link there. 72 TERM to the group with the
gate's stderr in a file of its own: the marker once there and not on stdout;
red on K06, the marker on stdout, which the merged rows passed. 72 INT to the
group with the gate's stderr closed (`2>&-`) under a `bash -c` caller: the
caller stopped by the INT, status 130, no line after the gate; red on
`352292f`'s gate, whose trap's `echo` failed under `set -e` and exited 1, the
caller going on (S405-e). 73's row answering at 5 s holds the deadline at 5 s
or less, 5/3 of the sandbox's 3, and its comment says so: G253's doubled
deadline, 6 s, dies there, and K08's, half as long again, 4 s in bash's
integer arithmetic, refuses the answer as 3 s does and passes. No row in whole
seconds holds it tighter: the probe reads on only while `probe_deadline -
(SECONDS - started)` is above 0, and `SECONDS` counts whole seconds, so an
answer T s in reads as T rounded down or up by the phase of the second the
probe started in; an answer between 3 and 4 s is read by a 4 s deadline in
some phases and refused in others, and a row there would kill K08 by chance.

**Case 74 is S408's**, in the eighth sandbox after case 70: a file of each
class the suite reads under `adocs/` -- `adocs/plan.md`, a step file under
`plan_todo/` and `plan_current/`, under `adocs/data/` a `.py`, `.sh`, `.tsv`,
`.txt`, `.pgn`, `.json` and `.cpp` and `S219_aa_calibration.log` --
assume-unchanged and skip-worktree in turn, each edited, all at once, and the
`plan_todo/` file skip-worktree and absent: each refused by ref and under
`--message` before the suite, naming every path with its flag and why in
git's order, in each mode's words, and the remedy. Then green each way: each
class's file flagged and its index blob; and flagged and edited outside the
classes -- a `.md` under `plan_done/`, a `.md` and a `.patch` under
`adocs/data/`, a `.py` below it -- beside an untracked `adocs/data/json.py`.
Each row first shows `git status` naming nothing and no file its index blob.
`352292f`'s gate reads 4 failures in it, the two refused rows passing both
ways to `GATE-DONE`, and its green rows pass there, as they must.

**Since S415 case 74 asks each glob class by a second name** (S408's fast
check, F1). With one file in a class, a gate whose class was narrowed to that
file's name passed the whole gate test: `adocs/plan.md` for every `.md`
directly under `adocs/` (K09) left `adocs/specs.md` unasked, which
`test_plan_params` reads. So, committed after S408's rows, a second file in
each of the ten glob classes, its name sharing with the first only the
directory and the suffix -- `adocs/specs.md`, `plan_todo/later.md`,
`plan_current/open.md`, and under `adocs/data/` `pairs.py`, `measure.sh`,
`table.tsv`, `positions.txt`, `match.pgn`, `oracle.json` and `probe.cpp` --
all ten flagged and edited, from assume-unchanged and then from
skip-worktree: each time refused by ref and under `--message` before the
suite, naming all ten with their flags in git's order, in each mode's words,
with the remedy. Each row first shows `git status` naming nothing, no file its
index blob and each carrying its flag. Seen red first on ten cuts of the gate,
each narrowing one class to the first file case 74 planted in it: the fast
check's K09, K11 (`*_reading.txt` for every `.txt`) and K17 (`S*.sh` for every
`.sh`), and the step's own seven, each other class as its first file's literal
name; each fails the `adocs` part on the four new rows alone, its refusals
naming every second file but its own class's, and passed it before them. The
shipped gate passes them, as it must:
S415 does not edit it. The S219 log is a literal of one file, with no second
name to give.

**Since S417 case 74 asks each class by every name the tree holds** (S415's
fast check, N1). With two files in a class, a gate whose class listed both,
or one pattern covering just those two (`[ps]*.md`, `*[gs].txt`,
`[St]*.tsv`), passed the `adocs` part at `0bb210f`: thirteen such cuts. S415's
fast check ran six of them through every part and the audit gate test, all
six passing; four of those left files the suite reads unasked,
`S122_goldens.txt` and `ledger_seed.tsv` among them, and two left nothing the
suite reads today (that check's evidence, its reading). So four more rows take
their names from the checkout the test file sits in: `git ls-files` over
`adocs/`, which reads the index, so tracked files only, kept when they fall in
a class as the test writes the classes in its own words -- by directory and by
the name's end, apart from the gate's call, so that a cut of the call is not
followed. At `0bb210f` that selects 1027 names, the same list the gate's
eleven pathspecs select there. Each is planted in the eighth sandbox as one
line naming it, not its bytes (125 MB at `0bb210f`), and committed; then all
are flagged with one flag and edited, one row for each mode and flag: by ref
with assume-unchanged (`names`), under `--message` with skip-worktree
(`names2`), by ref with skip-worktree (`names3`) and under `--message` with
assume-unchanged (`names4`). Each row first shows `git status` naming
nothing, the flagged entries exactly the tree's names with the flag, and no
file its index blob (`git hash-object --stdin-paths` against `git ls-files
-s`); then one refusal before the suite, in the mode's words, naming every
name with its flag and why, and the remedy. Seen red first: the thirteen
cuts, written again by S417's mutant script from case 74's planted files,
each passed the `adocs` part at `0bb210f` and passes it now, and each fails
the rows by the tree's names, naming the first tree name its refusal leaves
out. S417's first form had two rows, the flags alternating along the index,
so each file met each flag in one mode only, and S417's fast check found
three cuts that leave one real file unasked in one mode with one flag passing
every part (its B1): `S219_aa_calibration.log` and `S122_goldens.txt` under
`--message` with skip-worktree, `ledger_seed.tsv` by ref with skip-worktree.
Written again as S417's G302 to G304, each passed every part on that form and
fails the row of its pair now (S417's step file). The shipped gate passes
every row.

What the rows do not hold: any cut that still asks every name the tree holds
today. Such a cut asks every file the rows plant, so it passes them, whatever
its form. At S417's commit `c1f26a22`, read by the command in S455's step
file: a list -- `adocs/plan_current/*.md` as the literal names of the two
step files there, S126's and S385's, and the two planted ones; a pattern that
happens to cover them -- `adocs/data/[Sp]*.txt`, since every tracked `.txt`
there starts with `S` and the planted one with `p`; a bound above their count
-- the gate naming at most 1100 flagged entries under `adocs/`, where the rows
flag 1030. Each of the three passed every part and the audit gate test (S417's
step file). At `c1f26a22` each left nothing unasked. The list starts to when
a step file it does not name lands in `plan_current/`, the pattern when a
tracked `.txt` there starts with another letter, the bound when the classes
hold more than 1100 names. At `b6db09e4` the list's and the bound's
conditions hold, with S403's step file beside S385's and 1145 names; the
pattern's does not. No test
here holds that kind. A test comparing the gate's source text with a list
kept in the test would, and it is excluded: it would be red on every edit of
those lines, right or wrong, and say nothing about what the gate refuses. The
names are read when the test runs, so a name the tree gains is planted from
then on and such a cut must ask it too. Nor do the rows hold a cut that tells
a planted file from the tree's by its bytes, since they plant names and not
contents. And a class the tree empties gets no name from these rows, so only
S415's two planted names hold it then; at the tree that completes S417 the
classes holding fewest names are the S219 log's (1, a class of one),
`plan_current/` (2), `.json` (8) and `adocs/*.md` (10). Two more kinds pass
every part, found by S417's second fast check and older than the step: a gate
that skips a file under `adocs/` with both flags set (no row sets both on one
file there), and one that skips a flagged file absent under `adocs/data/`
(S408's one absent row is a `plan_todo/` file); each passed every part at
`0bb210f` and on S417's tree, by that check's runs. The gate test leaves
both: the owner ended the series on this rule's test on 2026-12-10, and S421,
filed for them, is retired with nothing built (DEC-410). A later fast check
that finds a cut of the rule the test does not see adds it to this list; a
defect in the rule itself is still a step.

**Five more `ctest` entries since S408, `test_gate_links`,
`test_gate_untracked`, `test_gate_strays`, `test_gate_doctest` and
`test_gate_adocs`**, each `fast` with the 60 s limit. `links` runs cases 62
and 71, 71 reading the log 62 commits, and `tree` keeps 57 to 59, 63 and 64;
the eighth sandbox's cases are five parts, `untracked` 65, `strays` 66 and
67, `inputs` 68 and 70, 70 reading the file 68 commits, `doctest` 69 and
`adocs` 74. Each part builds its sandbox for itself and keeps its cases'
order, and `all` runs every case in the order it did. Before the split, by
hand at nice 10 beside 12 busy loops at nice 0 (S408's checks, load 13.3 to
13.6), `inputs` read 59.2 and 60.0 s at `352292f` and 68.3 and 69.1 s with
case 74, and `tree` 33.5 to 35.1 s with S408's row of 71. After it, by
`ctest -R` at nice 10, three runs each, near idle (load 0.4 to 0.6) and
beside 12 busy loops at nice 0 (load 3.8 rising to 13.4), 2026-12-07 01:23 to
01:44, and `untracked` and `strays` 02:25 to 02:28 (load 0.5 to 0.6, then 3.8
rising to 11.8), after 65 to 67 as one part had read 25.8 to 26.5 s there in
five runs of six, three by `ctest` and three by hand, and 49.1 s in the
sixth:

| entry | near idle | loops, `ctest` at nice 10 |
|---|---|---|
| `test_gate_script` (`base`) | 19.9 to 20.4 s | timed out, 3 of 3 |
| `test_gate_standing` | 11.7 to 12.2 s | timed out, 3 of 3 |
| `test_gate_tree` | 1.5 to 1.7 s | 12.0 to 12.1 s |
| `test_gate_links` | 3.8 to 4.5 s | 23.3 to 24.8 s |
| `test_gate_probe` | 17.9 to 18.2 s | 24.3 to 24.9 s |
| `test_gate_stops` | 15.0 to 15.4 s | 24.4 to 24.5 s |
| `test_gate_untracked` | 1.8 s | 14.1 to 14.4 s |
| `test_gate_strays` | 2.1 to 2.3 s | 15.0 to 16.3 s |
| `test_gate_inputs` | 2.6 to 2.9 s | 19.8 to 20.3 s |
| `test_gate_doctest` | 2.7 to 2.9 s | 20.9 to 21.5 s |
| `test_gate_adocs` | 1.9 s | 12.3 to 13.0 s |
| `test_src_starts_no_process` | 0.9 to 1.4 s | 10.0 to 10.9 s |
| `test_adocs_import_order` | 1.1 to 1.2 s | 18.0 to 18.8 s |

`base` and `standing`, which S408 did not split, time out at nice 10 beside
that load at `352292f` too: by hand, 2026-12-07 01:54 to 02:21, `352292f`'s
gate test and parts, three runs each against each gate, interleaved (load
12.0 to 13.7), `base` read
102.5 to 105.0 s against `352292f`'s gate and 105.3 to 106.7 s against
S408's, `standing` 125.5 to 128.6 and 129.8 to 130.7 s; near idle, twice
each, 19.1 and 20.3 s against 19.6 and 21.1 s, and 11.7 and 12.1 s against
11.6 and 12.1 s. S408's rule costs each gate run one `git ls-files` over its
classes. A nice-10 process beside a nice-0 loop on every core gets a small
share of one, so a part that mostly computes reads five to eleven times its
time near idle there (`base` 5, `untracked` before its split 8, `standing`
11), while `probe` and `stops`, which mostly wait out deadlines, lose 6 to
9 s; `base` and `standing` do not hold the limit under that load.

**Since S408 the set is `adocs/data/S408_script_mutants.py`**: S405's 344, read
from its file with every anchor where S405 left it but G249's, re-anchored on
the signal marker's line as S408 left it, the cut the same; every earlier gate
cut is applied with S408's rule set aside and put back after, since the rule
repeats the `[[ -z "$inputs_hidden" ]]` test and the remedy that S404's cuts
anchor on. S408's own: G258 to G275 over the flag rule under `adocs/` (the
call dropped, each of its eleven classes dropped, `adocs/` asked whole, the
top level's `.md` asked at any depth, a warning, S404's words, message mode's
holder by ref, the rule moved after the suite), G276 and G277 S405's fast
check's K01 and K06, G278 S405-e's defect put back; P34, its K24; and I01 to
I10, each of S408's import-order edits undone in a copy of what
`test_adocs_import_order` reads, that test run against it. All 376 are
killed, in 104 minutes at four jobs from a clone of the staged tree (load
0.5 rising to 5.8, nothing else of S408's alongside), each S408 cut by the
case written for it -- G258 to G269 and G271 to G275 by 74 alone, G270 by 41,
68 and 74, G276 by 71, G277 and G278 by 72 -- P34 by the guard's test 1, I01
to I10 by the import test's test written for each, S400's G128 by case 64
alone, and every row of S405's table, 344, still red on the cases and tests
it names (`adocs/data/S408_script_mutants.txt`, which the script writes
whole but for one header count re-rendered after a fix to its reading of
S405's table; the README says which).
Not cut, as the docstring says why: K08, which no whole-second row kills
every run (case 73 states its bound); the "exited" marker's `|| true` alone;
the S219 log's `:(literal)` magic; and every cut S405's table names as not
cut. Run them after any edit to `gate.sh`, `ledger.py`, the root's
`.clang-format-ignore`, the guard or the import order, from the root of a
clone of the tree, as S408's ran, with `CLANG_FORMAT_MAJOR` set as for the
gate:

```bash
CLANG_FORMAT_MAJOR=22 python3 -I -B adocs/data/S408_script_mutants.py .tuning/gate_mutants --run 4 \
    > adocs/data/S408_script_mutants.txt
```

That command is S408's and stays its evidence; since S415 the set to run is
the next one.

**Six more `ctest` entries since S415, `test_gate_sizes`,
`test_gate_numbers`, `test_gate_refs`, `test_gate_stamps`, `test_gate_table`
and `test_gate_overrides`**, each `fast` with the 60 s limit, since `base`
and `standing` did not end inside theirs at nice 10 beside 12 busy loops at
nice 0 (above). Cases 1 to 43 are four parts: `base` (`test_gate_script`) 1
to 8, 10 to 17, 21 to 28 and 9, `sizes` 18 to 20, 29, 36 and 37, `numbers` 30
to 35, `refs` 38 to 43. Cases 44 to 56 are four: `standing` 48, 45, 46, 49
and 50, `stamps` 44, `table` 47, 52, 54 and 55, `overrides` 51, 53 and 56.
Each keeps its cases' text and order, and `all` runs every case in the order
it did. Cases share what the cases before them leave, so the cuts follow what
each reads: 28 reads the second repository 10 makes, both `base`; 32 to 35
the lines 31 saves and 31 the commit 30 makes, all `numbers`; 49 the side
branch it makes itself. Only the sixth sandbox's history could not be cut that
way: every case after 45 reads V2, the commit 45 makes, and 47 and 51 to 56
read C1, the one 46 makes. So `stamps`, `table` and `overrides` first make V2,
and `table` and `overrides` C1, by 45's and 46's own commands without their
gate runs, each then checking the state it leaves (V2's ledger stamp; C1 at
HEAD, the checkout clean, the ledger at C1 V2's); `all` never runs them. A
guard outside every case holds each replay to its case by text, in every part
that runs the sixth sandbox -- the three that replay, and `standing` and
`all`, which run 45 and 46 -- so a drift is red whichever part runs, alone as
`ctest` runs it or under `all` (S415's fast check, F1). It reads the test file
itself: a case's lines from its header to the `fi` that closes its part, a
replay's between its two marker comments, in both leading blanks dropped,
blank and comment lines skipped, and a line starting `fail ` read as `fail`
alone, whatever follows on it. From a case's lines each gate run is dropped: a
line starting `status="$(run_gate_in `, whole, anything after it on the line
included, and, when the next line starts `if `, that `if` to its `fi`,
condition and body. From a replay's lines nothing more is dropped, and a
replay with a line, read so, naming `run_gate_in` fails `the V2 replay runs
the gate ...` (or C1's): a replay holds no gate run (the second fast check,
F1). Then the two must be the same lines in the same order, or it fails `the
V2 replay is not case 45's commands ...` (or C1's, 46's) naming the first line
apart. What it holds: any command line of 45 or 46 outside its gate runs, or
any command line of a replay, edited, added or dropped on one side only -- the
fast check's six drifts (45's notes text, its verdict id, its candidate sha, a
file added; 46's message, one more change committed), a replay edited alone,
and a gate run or a command on a `status=` line added to a replay -- each red
in every part that runs it, where without the guard the six were green in the
four standing parts, and without the replay's side kept whole the last two
green in all five. What it does not hold: a command put on a case's `status=`
line, or in the condition or body of the `if` that checks it, is not compared,
though it can change the history under `standing` and `all` and not in the
parts that replay (the second check's `r6 commit --allow-empty` on 46's last
gate run: HEAD past C1 under `standing` and `all`, every case green); what
follows `fail "...";` on a line starting `fail `, which runs only on a
failure; and what a line calls -- `write_log`, `block6`, `stage6`, `plan6`,
`ledger6`, any helper, any variable -- which is not compared and reaches both
alike only while it is set by the code every part of the sixth sandbox runs,
before case 48's block, and changed by no case: 48 runs before 45 only in
`standing` and `all`, and 44 between 45 and 46 only under `all`, so a helper
redefined or a variable set there reaches a case and not its replay. Nothing
holds the guard itself: deleting it is green. Its FAIL labels start with no
digit, so a mutant table reading
`^FAIL: (\d+)` credits them to no case. Checked two
ways: each variable and sandbox path a case reads traced to the case, or the
code every part runs, that last wrote it, under `all` and under its part, the
two rebuilt commits the only difference; and the state at the start of each
of cases 1 to 56 -- the block lines the cases borrow, and the sixth sandbox's
subjects, status, flags, files, `plan.md` and variables -- dumped under `all`
and under its part, the same but for what no case of that part reads: the
second repository outside `base`, the side branch where 49 does not run, and
the first sandbox's HEAD subject, on which 18 and 30 commit and which no other
case of theirs reads. By hand at nice 10, each part and the whole file, three
runs each, S408's tree and S415's, interleaved: near idle, 2026-12-07 07:34 to
07:58 (load 0.4 to 1.3, the disk's I/O pressure 53 to 92 %, cause not found:
it read 85 to 96 % at 13:12 with nothing of the gate test running, the one
visible writer then `jbd2/dm-1-8`, and an earlier 10 s sample found no
process writing over 1 MB; these near-idle times are about a third longer than an
hour before), and beside 12 busy loops at nice 0, 07:58 to
09:17 (load 12.8 to 14.4):

| part | cases | near idle, S408 | near idle, S415 | loops, S408 | loops, S415 |
|---|---|---|---|---|---|
| `all` | every case | 112.1 to 112.9 s | 112.9 to 117.8 s | 374.2 to 376.5 s | 381.6 to 383.3 s |
| `base` | 1 to 8, 10 to 17, 21 to 28, 9 | 27.2 to 29.9 s | 9.4 to 10.0 s | 105.1 to 106.7 s | 28.9 to 29.8 s |
| `sizes` | 18 to 20, 29, 36, 37 | -- | 2.6 to 2.8 s | -- | 20.9 to 22.4 s |
| `numbers` | 30 to 35 | -- | 9.9 to 11.8 s | -- | 32.9 to 33.6 s |
| `refs` | 38 to 43 | -- | 7.0 to 8.0 s | -- | 21.7 to 22.2 s |
| `standing` | 48, 45, 46, 49, 50 | 15.9 to 16.0 s | 4.4 to 4.6 s | 122.7 to 125.8 s | 31.7 to 35.2 s |
| `stamps` | 44 | -- | 4.4 to 4.7 s | -- | 39.0 to 41.4 s |
| `table` | 47, 52, 54, 55 | -- | 4.5 to 5.1 s | -- | 32.8 to 33.9 s |
| `overrides` | 51, 53, 56 | -- | 4.2 to 4.3 s | -- | 34.1 to 36.2 s |
| `tree` | 57 to 59, 63, 64 | 4.0 to 4.3 s | 3.6 to 4.7 s | 12.0 to 12.2 s | 11.9 to 12.4 s |
| `links` | 62, 71 | 8.3 to 9.5 s | 8.3 to 9.0 s | 23.6 to 25.3 s | 24.6 to 24.9 s |
| `probe` | 60, 61 | 18.4 to 18.7 s | 18.2 to 18.9 s | 24.4 to 24.9 s | 24.4 to 25.0 s |
| `stops` | 72, 73 | 15.4 to 15.9 s | 15.2 to 15.7 s | 24.0 to 24.5 s | 24.1 to 24.2 s |
| `untracked` | 65 | 4.1 to 5.0 s | 4.7 to 4.9 s | 14.3 to 14.5 s | 14.3 to 14.7 s |
| `strays` | 66, 67 | 4.1 to 4.4 s | 4.0 to 4.8 s | 14.2 to 16.2 s | 15.9 to 16.4 s |
| `inputs` | 68, 70 | 6.9 to 7.7 s | 7.2 to 7.5 s | 20.7 to 20.9 s | 20.5 to 20.8 s |
| `doctest` | 69 | 7.5 to 7.8 s | 7.5 to 8.0 s | 21.5 to 21.8 s | 21.4 to 21.8 s |
| `adocs` | 74 | 4.4 to 5.2 s | 6.3 to 6.7 s | 13.1 to 13.5 s | 18.5 to 19.0 s |

Every part ends inside its limit beside the loops, the slowest `stamps` at
41.4 s, where S408's `base` read 105.1 to 106.7 s and `standing` 122.7 to
125.8 s; every exit 0. The S415 columns are S415's first tree, interleaved
with S408's, but for the four parts of the sixth sandbox, whose rows are the
file as shipped, the replay guard in it, timed alone at nice 10, three runs
each, 2026-12-09 00:40 to 00:49: near idle (load 1.0 to 1.2, I/O pressure 72
to 93 %), then beside the same 12 loops after a 60 s warm-up (load 8.0 to
13.6, I/O pressure 22 to 31 %). Interleaved with S408's, the first tree beside
the loops read `standing` 32.3 to 34.0 s, `stamps` 38.6 to 40.4, `table` 32.5
to 33.6 and `overrides` 33.7 to 34.3; the shipped file's are not interleaved
with those, so the difference is not read as the guard's cost. The `all` row
is the first tree, before the guard, which runs there too. Interleaved, the
eight parts that were two cost about a tenth more together near idle, each
building its sandbox for itself: by the means, 30.7 s against `base`'s 28.8,
and 18.4 s against `standing`'s 15.9, the two replays among them. `adocs`
reads 5 s more beside the loops for S415's rows.

**Since S415 the set is `adocs/data/S415_script_mutants.py`**: S408's 376,
read from its file, each cut as S408's script writes it (the files byte for
byte), and S415's G279 to G288, each glob class of S408's rule narrowed so
that the first file case 74 plants in it is still asked and a second name is
not -- G279 to G281 S408's fast check's K09, K11 and K17, G282 to G288 the
other seven classes each as its first file's literal name -- the classes read
from the gate's own call and the first files from case 74, a class or a file
not found once a hard error. Each gate cut runs against every part
`tests/CMakeLists.txt` registers, each alone as `ctest` runs it, where S408's
ran `all`, and against the audit gate test; each ledger cut against
`tests/test_ledger.py` and the four parts cases 44 to 56 run in, their union
one column; the root, guard and import cuts each prepared as S404's, S405's
and S408's scripts prepare them, and run by S415's own runner, so that every
run of every row is read as one of three ends (S415's fast check, F2): an
assertion (a FAIL or ERROR line, its case or test in the column, a kill); a
crash (non-zero or a signal with no such line, `exit<n>@<where>`, <where> the
part, `audit`, `ledger`, `guard` or `imports`, a kill counted apart, as every
earlier table counted a non-zero exit); a timeout (still running after 600 s,
its process tree killed, `timeout@<where>`, never a kill, and the run exits
1). The tree is found through `/proc`, so the timeout path is Linux-only. A
gate-test FAIL line is read by `^FAIL: (\d+)`, as every table since S359 has
read it: a label that starts with digits is credited to the first case number
it names, in a part where that case does not run as well (`44-56 V2
precondition` credits 44 in `table` and `overrides`); the replay guard's
label starts with none and credits no case.
`--table` reads every row of S408's table, prints each, and refuses unless
the rows read are every row the file holds, id by id, and its header's count.
All 386 are killed, every one by an assertion, no crash and no timeout, in 124
minutes at four jobs at nice 10 from a clone of the staged tree, the final
test file and script in it, every row run by S415's runner (2026-12-09 00:50
to 02:55, load 1.92 to 4.93, nothing else of S415's alongside): G279 to G288
each by case 74 alone, and every row of S408's table, 376, red on exactly the
cases and tests it names there, no column gaining or losing one, S400's G128
by 64 alone; and every row's columns as in S415's second run (2026-12-07 14:15
to 16:22, the guard in round two's form) and its first (09:39 to 11:45, before
the guard, the C, P and I rows then run by the earlier scripts' runner), none
moved (`adocs/data/S415_script_mutants.txt`, which the script writes whole).
Not cut, as the docstring says why: the S219 log's `:(literal)` magic, a class
of one file; and every cut S408's table names as not cut. Run them after any
edit to `gate.sh`, `ledger.py`, the root's `.clang-format-ignore`, the process
guard (`tests/test_src_starts_no_process.py`, not the replay guard above), the
import order or the gate test's parts, from the root of a clone whose HEAD is
the tree, with `CLANG_FORMAT_MAJOR` set as for the gate:

```bash
CLANG_FORMAT_MAJOR=22 python3 -I -B adocs/data/S415_script_mutants.py .tuning/gate_mutants --run 4 \
    > adocs/data/S415_script_mutants.txt
```

That command is S415's and stays its evidence; since S417 the set to run is
the next one.

**Four more `ctest` entries since S417, `test_gate_names`, `test_gate_names2`,
`test_gate_names3` and `test_gate_names4`**, each `fast` with the 60 s limit,
running case 74's four rows by the tree's names (above), one each, the eighth
sandbox built for each. The gate reads each flagged file with a git call of
its own, so each row's gate run is about a thousand git processes, and their
share of the part grows with the names the tree holds. With both flag orders
in both modes, four gate runs, in one part, an earlier form of the test read
19.8 s near idle and 148.4 s at nice 10 beside 12 busy loops at nice 0; with
one row a part, 53.0 and 53.4 s there, and a run timed at each step put 19.5 s
of one such part in the test's own strings, grown a name at a time (S417's
checks). So one row, one gate run, a part, the strings written to files. By
hand, every registered part, three runs each, from a clone holding the test
file as shipped, the launcher at nice 0 and each part at nice 10 (before the
first run `ps` read the launcher at nice 0 and, at nice 10, a process started
the way each part is started, `nice -n 10 sleep`), 2026-12-10 14:21 to 14:58,
near idle (load 0.04 to 1.39) and then beside 12 busy loops that `ps` read at
nice 0, after a 60 s warm-up (load 7.93 to 13.97), every exit 0, the loops' 12
PIDs gone after:

| part | near idle | loops |
|---|---|---|
| `base` | 8.6 to 9.5 s | 29.6 to 30.2 s |
| `sizes` | 2.4 to 2.8 s | 22.8 to 23.0 s |
| `numbers` | 9.8 to 11.4 s | 32.9 to 34.0 s |
| `refs` | 7.4 to 7.8 s | 21.9 to 22.8 s |
| `standing` | 4.5 to 4.9 s | 33.4 to 35.4 s |
| `stamps` | 4.4 to 4.7 s | 42.0 to 42.6 s |
| `table` | 4.9 to 5.1 s | 30.8 to 37.2 s |
| `overrides` | 4.3 to 4.5 s | 36.7 to 38.3 s |
| `tree` | 4.0 to 4.2 s | 12.0 to 12.2 s |
| `links` | 7.4 to 8.7 s | 24.6 to 25.3 s |
| `probe` | 18.2 to 18.5 s | 24.3 to 24.8 s |
| `stops` | 15.5 to 15.7 s | 24.1 to 24.2 s |
| `untracked` | 4.3 to 5.3 s | 14.3 to 14.8 s |
| `strays` | 3.7 to 4.1 s | 16.2 to 16.5 s |
| `inputs` | 6.6 to 7.2 s | 19.8 to 21.1 s |
| `doctest` | 7.7 to 7.7 s | 21.3 to 21.8 s |
| `adocs` | 6.6 to 6.9 s | 18.2 to 19.3 s |
| `names` | 4.8 to 7.2 s | 32.3 to 34.3 s |
| `names2` | 4.6 to 6.1 s | 24.3 to 33.7 s |
| `names3` | 4.9 to 5.3 s | 30.5 to 33.9 s |
| `names4` | 5.0 to 6.7 s | 29.8 to 34.3 s |

Every part ends inside its limit beside the loops. The thinnest margin is
`stamps`, S415's part, at 42.6 s, 17.4 s inside its 60; the four rows by the
tree's names read 34.3 s at most (`names` and `names4`), 25.7 s inside. S417's
first form, timed the same way in the morning, read `stamps` 40.0 to 42.8 s;
S417's second fast check, beside loops at nice 0, read `stamps` 42.1 to 43.5 s
and the four `names` parts 22.4 to 34.6 s (that reviewer's run, round two).
`tests/CMakeLists.txt` gives these times for the four `names` parts and keeps
S415's for the others.

**Since S417 the set is `adocs/data/S417_script_mutants.py`**: S415's 386,
read from its file, each cut as S415's script writes it (the files byte for
byte), and S417's G289 to G308. G289 to G301 are the thirteen cuts S415's fast
check left alive, each glob class of S408's rule cut down to the two files
case 74 plants in it: G289 to G298 each of the ten classes as the literal
names of its two planted files, G299 to G301 one pattern covering both
(`[ps]*.md` directly under `adocs/`, `*[gs].txt` and `[St]*.tsv` under
`adocs/data/`). G302 to G308 are each a line before `inputs_flagged`'s switch
on the entry's tag that skips what it names in one mode with one flag: G302 to
G304 one real file the suite reads, S417's fast check's B1 cuts (its K01, K07,
K08: the S219 log and `S122_goldens.txt` under `--message` with skip-worktree,
`ledger_seed.tsv` by ref with skip-worktree); G305 and G306 the step's own,
one real file in each of the two pairs that check did not cut
(`S124_aa_20261112.txt` under `--message` with assume-unchanged,
`S240_rating_report.txt` by ref with assume-unchanged); G307 and G308 that
check's K02 and K03, the `.cpp` class cut down to its two planted files in one
pair, already killed on S417's first form. The classes are read from the
gate's own call; a class, a planted or named file or an anchor not found once,
or a pattern not covering both, is a hard error. Every row runs by S415's
runner against every part `tests/CMakeLists.txt` registers, twenty-one since
S417, and is read as S415's script reads it. `--table` reads every row of
S415's table, prints each, and refuses unless the rows read are every row the
file holds, id by id, and its header's count. All 406 are killed, every one by
an assertion, no crash and no timeout, in 155 minutes at four jobs at nice 10
from a clone of the staged tree (2026-12-10 10:36 to 13:11, one-minute load
2.15 to 8.48, nothing else of S417's alongside): G289 to G308 each by case 74
alone, and every row of S415's table, 386, red on exactly the cases and tests
it names there, no column gaining or losing one, and no row of S417's first
run, 399, moved (`adocs/data/S417_script_mutants.txt`, which the script writes
whole, header included). Not cut, as the docstring says why: a cut that still
asks every name the tree holds today, as a list, a pattern or a bound, which
case 74's rows by the tree's names pass (above); the S219 log's `:(literal)`
magic; and every cut the earlier tables name as not cut.
Run them after any edit to `gate.sh`, `ledger.py`, the root's
`.clang-format-ignore`, the process guard, the import order or the gate
test's parts, from the root of a clone whose HEAD is the tree, with
`CLANG_FORMAT_MAJOR` set as for the gate:

```bash
CLANG_FORMAT_MAJOR=22 python3 -I -B adocs/data/S417_script_mutants.py .tuning/gate_mutants --run 4 \
    > adocs/data/S417_script_mutants.txt
```

`tools/search_bench.py` keeps its own role, which is timing and per-position
counts. The gate is one number for the whole tree; `search_bench.py` is three
numbers you can attribute.

Those 60 s -- 28 tests, measured 2026-09-08, against 27 tests and 52 s at
`6688a01`, 48 s over 23 before S170 added `test_mate_carry` at 6.6 s and 42 s
over 22 before S147 added `test_mate_pv` at 3.1 s. S189 accounts for the last
7 s: `test_uci_surface` went from 0.03 s to 6.8 s, because its new case
searches the whole bench set twice at `BENCH_DEPTH`, and the one test it added,
`test_gate_script`, costs 0.24 s. The label total moves a second or two between
runs, so read it as a size and not as a stopwatch -- assume `build/` was
configured `Release`. Configured `Debug`, or with an empty `CMAKE_BUILD_TYPE`,
the same suite takes about two minutes — the assertions are on and the
optimiser is off — and `test_movegen` and `test_search` take 165 s and 216 s on
their own. **Since S189 `test_uci_surface` joins them at 157 s in `Debug`**,
measured 2026-09-08 against 6.8 s in `Release`: its bench case searches the
eight-position set twice at `BENCH_DEPTH`, and that is a search, so it pays the
Debug factor like the other two. It is the shipping depth on purpose — a case
that benched shallower would not be testing the number that ships — and the
cost lands on the Debug gate, not on the per-commit one. Until
S067 every `fast` target carried a flat 60 s timeout, so a debug directory
reported those two as `Timeout`, which reads as two test failures rather than
as a wrongly configured build directory. It happened twice on 2026-08-13, the
second time because an editor rewrote the directory mid-session (DEC-052).

The timeout is now the build's: 60 s for `Release` and `MinSizeRel`, 600 s
otherwise, printed at configure time as `-- Test timeout 60s (build type
Release)`. A debug directory finishes rather than timing out, so the two
invariants that live in its assertions have a working `ctest` invocation.
One entry takes longer than its build's figure: since S126's landing
`test_tuner_gradient_plants_threats` carries 240 s wherever the build's timeout
is shorter (DEC-393 (3)), because its threat_king plant runs 96000 epochs, 66 s
standalone in Release on a loaded machine; it keeps the `fast` label, and a
build whose own figure is longer keeps that.
Check the build type anyway before believing a timing:

```bash
grep -E 'CMAKE_BUILD_TYPE|CMAKE_C_COMPILER:' build/CMakeCache.txt
```

Piping `ctest` into `tail` or `head` hides its exit status behind the pipe, so a
gate written that way reports success on a failed suite. Redirect to a file and
read `$?`, or let `ctest` print in full.

The step-completion gate is the TESTS rule in `AGENTS.md`, and it covers
**both** builds:

```bash
cmake --build build -j8 && ctest --test-dir build -L fast --output-on-failure && cmake --build build-tune -j8 && ctest --test-dir build-tune -L fast --output-on-failure && ./clang-format.sh --check
```

It lived in `.moltke.json` and ran automatically until 2026-08-29; moltke v1
has no hooks and no marker file, so it is a rule an agent follows and nothing
runs it for you (DEC-109). `-j8` is this machine's core count -- the gate read
`-j12` while the Linux machine DEC-049 names was the one in use. It is `&&`
throughout on purpose: every stage's exit status reaches the shell, and the
first failure stops the chain. `tools/gate.sh` runs the same chain with
`--no-tests=error` on both `ctest` calls since S362, after refusing a
`build/` or `build-tune/` whose cache is not the configuration above ("The
gate" above).

**Why `build-tune` is in it, S143 and DEC-118.** `src/search_params.hpp` is
deliberately different code in the two builds -- `inline constexpr int` in the
shipping one, a plain `int` settable over UCI in the tune one (S073) -- so they
can diverge, and for the whole of the project's history only the shipping one
was built here. A `static_assert(ASPIRATION_MIN_DEPTH >= 2)` added to
`tests/test_engine.cpp` while fixing an S085 review finding compiled in `build`
and did not compile in `build-tune`:

```
tests/test_engine.cpp:1628:19: error: static assertion expression is not an
  integral constant expression
  note: read of non-const variable 'ASPIRATION_MIN_DEPTH' is not allowed in a
  constant expression
```

The line and column are that working tree's and were never committed:
`04bcc43` landed the guard as a `REQUIRE` instead, so they are part of the
observation and not a pointer into this tree.

The old gate went green on that tree. `build-tune` is not a convenience: it is
the binary every tuning run plays -- S085's SPSA drove it for 60000 games, S127
will drive it again -- so a break in it surfaces whenever someone next tries to
tune, which can be months after the commit that caused it.

**What it costs, measured 2026-09-01 on the DEC-109 MacBook, 8 cores, on
mains.** The tune build's `fast` label is **45.9 s over 22 tests**, against the
shipping build's 42.4 s over the same 22 — 48.8 s and 48.3 s over 23 since
S147 added `test_mate_pv`, and **51.6 s and 51.5 s over 24** since S170 added
`test_mate_carry`, both on 2026-09-02; building `build-tune` adds **0.5 s**
when nothing changed, **1.4 s** for a full rebuild with its ccache warm, and
**18.0 s** for a full rebuild with `CCACHE_DISABLE=1`. So the gate roughly
doubles: **107.9 s** end to end on a warm tree measured 2026-09-02 with S170's
test in it, 93.6 s when S143 first measured it, against about 45 s before.
`build/` is configured without a compiler launcher and `build-tune/` with
`ccache`, which is why only the second figure has a warm-cache case.

`build-tune/` is gitignored like every `build*` directory, so a fresh clone
configures it once from the Build section above before the gate can run.

That gate is necessary and not sufficient. Deep perft, the debug-build
assertions and any SPRT are named in each step's `accepts:` field and run by
hand. DEC-025.

**Test binaries run from any directory.** Every one that reads a fixture -- the
JSON suites, the perft assets, a set under `adocs/data/`, `MANUAL.md` -- reads it
out of the source tree through the `CHESSO_SOURCE_DIR` compile definition, so a
binary run by hand reads the tally ctest does. `add_doctest_target_linking` in
`tests/CMakeLists.txt` gives the definition to every doctest binary, so a new
one has it without a line of its own (S322); `test_perft`, not a doctest binary,
takes its own. Until S320 eight of them read `tests/assets/` relative to the
working directory, and from the repository root seven failed 1 to 20 cases each
and `test_perft` exited 2, while all eight passed in `build/tests`, which held a
copy then; their entries and `test_tuner_gradient`'s main one now run from the
root, where a relative read fails, so the suite holds it:

```bash
./build-debug/tests/test_movegen
```

Or through ctest, which since S067 no longer times the debug build out:

```bash
cmake --build build-debug -j12 && ctest --test-dir build-debug -L fast
```

Until S324 configure copied `tests/assets/` into `build/tests`, and nothing
reads such a copy now: no ctest entry since S320, by construction since S322,
and since S324 not the six programs under `adocs/data/` that re-derive
`tests/test_eval_positions.hpp`'s rows, goldens by DEC-142 (`S101_coverage_rows`,
`S101_gradient_rows`, `S121_coverage_rows`, `S123_coverage_rows`,
`S125_coverage_rows` and `S135_gradient_rows`), nor S124's seventh,
`S124_coverage_rows`, which reads them from `CHESSO_SOURCE_DIR` as they do. `S135_gradient_rows` re-derives
its pair at S135's landing tree, `18c2d9a`: since S121 the pair is a coverage
row, and at a later layout the program picks nothing, says why and exits 1
(DEC-347). The six headers' build lines pass
`CHESSO_SOURCE_DIR`, as `adocs/data/S122_curve_probe.cpp`'s does, and each
refuses to compile without it, so each runs from any directory. A build
directory configured before S324 keeps its old copy until it is deleted
(`rm -r build*/tests/assets`); a relative read that passes there fails in a
fresh one.

`test_invariants` is INV-2 and INV-4 in the gate, since S190. It walks every
test FEN two plies deep plus the five positions `test_engine`'s hash oracle
uses at their own depths -- 2197562 `make_move` calls by python-chess's count
since S427, 2132167 before -- and after every make
and unmake rebuilds the four evaluation accumulators with `eval_refresh()`,
rebuilds `squares[]` from the bitboards, and compares the whole `board_t`
against its pre-make copy. Since S099 it also rebuilds the pawn key after every
make with `compute_full_pawn_hash()` and requires it to have moved on exactly
the moves that move or take a pawn. 1.816 s +/- 0.018 s over ten hyperfine runs in
Release and 12.7 s in Debug, on the machine `.moltke.local.md` describes,
before S099's two comparisons were added. The five census floors it asserts are
goldens: re-derive them with `adocs/data/S190_walk_census.py`, which counts the
same tree with python-chess, whenever the corpus or either depth moves
(DEC-142). The two S099 floors, pawn events and moves touching no pawn, are
`> 0` and not goldens.

The debug build asserts the same two things inside `make_move` and
`unmake_move` themselves, which is a stricter place to catch them: the assert
fires at the entry and exit of the call rather than after it returns. That half
is **not** in the automatic gate — both gated build directories are Release,
where every `assert` is dead. It is stage 3 of `tools/gate_extra.sh` below,
over the tests labelled `debug`; by hand it is:

```bash
cmake --build build-debug -j12 && ctest --test-dir build-debug -L '^debug$'
```

### The extra gate, `tools/gate_extra.sh`

Everything the `fast` label cannot hold, in one script with one terminal marker.
S197. It is **not** automatic and never becomes automatic — DEC-025 keeps the
per-commit gate at `tools/gate.sh` — and **DEC-141 clause 3 says when it runs**:
before a step that touched `make_move`, `unmake_move`, the generator or the
search completes, and otherwise weekly. The date and sha of the last
`GATE-EXTRA-DONE` are a bullet of their own in `adocs/status.md`, so a missed
week is visible.

```bash
tools/gate_extra.sh                             # all seven stages
STAGES="sanitize perft" tools/gate_extra.sh     # a subset, after a fix
JOBS=6 OUT=/tmp/run tools/gate_extra.sh         # override cores and outdir
```

`JOBS` defaults to `nproc`, then `sysctl -n hw.logicalcpu`; `OUT` defaults to
`/tmp/chesso_gate_extra_<stamp>` and holds one log per stage,
`NN_<stage>.log`. The seven stages run in the order below, and **every stage runs
even after one fails** — the weekly run's value is the whole picture in one
pass, so the marker names every stage that failed rather than the first. The
wall times are one full run on the workstation, 2026-10-30, on `f91d60b` with
S298's changes uncommitted on top: `GATE-EXTRA-DONE 6 stages 1322 s`. The
`clang` row is warm. Both of its directories were left built by the runs
before it, so its 274 s is the two fast suites, 137 s each. Building both
directories from nothing took about 80 s (S298's planted run, which stopped
five units short in each):

| # | stage | what it catches that the automatic gate cannot | wall |
|---|---|---|---|
| 1 | `prose` | stale tense in `adocs/plan.md`, `tools/plan_prose_check.py --prose` — the one mode of that tool the fast label does not run | 0 s |
| 2 | `citations` | nothing the automatic gate cannot — `--citations` is in the fast label as `test_plan_citation_freshness` since S187 (DEC-159). It costs a second and re-asserts it outside the sanitizer build; the `accepts:` named both modes and it is kept for that | 0 s |
| 3 | `debug` | INV-2 and INV-4 and every other `assert(` in `src/`, over the tests `tests/CMakeLists.txt` labels `debug` beside their registrations, selected by `ctest -L '^debug$'` (DEC-416 (c), DEC-406). Both gated builds are Release, where those asserts are dead. Sixteen: DEC-167 (2)'s six (`test_chesso`, `test_openings`, `test_movegen`, `test_evaluation`, `test_search`, `test_engine`); the seven cheap fast binaries S362 found making moves (`test_datagen`, `test_audit_datagen_mate_on_hundredth`, `test_audit_fen_semantics`, `test_en_passant_key`, `test_audit_go_infinite`, `test_invariants`, `test_uci_surface`); the two script tests that run `tools/datagen` (`test_datagen_exit`, `test_datagen_repetition`); and `test_tuner_gradient`'s main entry at its 1e-6, which S407 read red in GCC Debug on a tree the Release gate read green. Out on cost: `test_leaf_walk`, 297 s in Debug under load (`adocs/data/S362_debug_times.txt`), and the three mate binaries. A new test joins by taking the label where it is registered | 455 s, the sixteen, 2026-12-17 (S430; the six read 364 s on 2026-10-30) |
| 4 | `sanitize` | out-of-bounds reads, use-after-free, signed overflow, bad shifts, misaligned loads, and leaks on Linux — ASan and UBSan over the `fast` label, plus `bench` | 632 s |
| 5 | `perft` | INV-1 at the depths the fast label does not reach, `ctest -L slow` | 52 s |
| 6 | `clang` | a compile break only clang reports — the whole tree under clang and libc++, Release and tune, then both `fast` labels (S297, S298). Both gated builds are GCC, and the owner's Mac builds with Apple clang | 274 s |
| 7 | `portable` | a red only the shipped fallback arch reads — the `fast` label in Release with `CHESSO_ARCH=portable` (x86-64-v2, no FMA), in `<OUT>/build-portable`, red when a test fails, is skipped, disabled or does not run (S409). Both gated builds are native; S407 read `test_tuner_gradient` red in this arch on `49af12c` | 538 s, 2026-12-17, one-minute load 0.75 to 8.46 (S409): the 121 fast entries 470.47 s, the rest the configure and the build of every target in an empty directory |

**Stage 4 also asserts INV-6 across builds** (DEC-167): the sanitizer build's
`bench` total must equal `build/src/chesso`'s. The two directories differ only
in instrumentation, so a difference is a read of uninitialised or out-of-bounds
memory that moved the search tree and that neither sanitizer reported — the
class they are blind to. It is the third reading of INV-6, and the only one that
compares two *builds* of one commit rather than two commits.

The sanitizer directory is `RelWithDebInfo`, not `Release` and not `Debug`:
`-O2 -g` is the "-O1 or higher" ASan's documentation asks for plus symbolised
reports, and it falls on the 600 s side of `CHESSO_TEST_TIMEOUT`, so a 2x
slowdown cannot hit the 60 s Release ceiling and read as a failure that is
really the clock. The `SANITIZER` option carries
`-fno-sanitize-recover=undefined` since S197, and that flag is load-bearing:
**UBSan recovers by default**, so without it a run prints
`runtime error: signed integer overflow: 2147483647 + 1`, carries on to the end
and exits **0**. Measured with a planted overflow on 2026-09-10: exit 0 without
the flag, exit 1 with it. `-fno-omit-frame-pointer` is there for the same
reason ASan's documentation asks for it — with `UBSAN_OPTIONS=print_stacktrace=1`
the same report came back with six named frames instead of a bare line.

**Stage 6, `clang`, is the Mac's compiler on the workstation** (S298). It
configures `build-clang` (Release) and `build-clang-tune` (the same with
`CHESSO_TUNE=ON`), both with `-stdlib=libc++` and Ninja, builds every target
with `-k 0` and runs the `fast` label in each. `ninja` is required, as it is
for the owner's Mac build, and a machine without it is refused by name. The second directory is built
and tested even when the first fails, for the reason the driver runs every
stage. It came after the others so that no stage was renumbered, and stage 7
came after it the same way: stages 3 and 4 are cited by number above, in
`adocs/specs.md` and in finished step files. It is a compile check, never a measured binary, and no bench total is read from it.

**It asks a compiler what it is rather than trusting its name.** It takes the
first of three pairs whose C++ and C drivers are both on `PATH` and both answer
`--version` with `clang version`: `c++` and `cc`, the machine's default, when
that is clang; then `clang++-22` and `clang-22`; then `clang++` and `clang`.
On the Mac the first pair is Apple clang, the compiler the owner's own `build/`
uses and the one S297's break came from, on a machine with no `clang++-22`;
TOOLCHAIN.md appends Homebrew LLVM to `PATH` there so that `c++` stays
`/usr/bin/c++`. On the workstation `c++` is g++ 13.3 (DEC-049) and the stage
passes it over for `clang++-22`. C as well as C++, because the project enables
C and ASM and ASM takes the C compiler. With no clang on `PATH` the stage is
red and names the six names it tried — not skipped, because a green that
compiled nothing under clang is the class this script exists to remove.

**A clang directory whose cache is not the Mac's build is refused**, as a
`build-sanitize` without `SANITIZER=ON` is. The cache must carry Ninja,
Release, the directory's `CHESSO_TUNE` and both libc++ flags strings, and after
the configure the C++ and C compilers it records are asked the same question;
anything else stops that directory before it builds. Built, a `build-clang`
holding g++ would pass both `fast` labels and report `clang ok` with no clang
having run. For this stage the compiler check is a backstop: the configure
always passes both compilers as `-D`, so a cache holding anything else means
CMake did not do what it was told. The hazards that make such a directory — a
`CXX` in the environment, which a directory that already exists ignores, and
DEC-052's VS Code writing a compiler into one uninvited — belong to S297's
hand recipe, which passed the compiler that way.

**Stage 7, `portable`, runs the tests of the arch the release falls back to**
(S409). `build_release.sh portable` ships a binary built with
`CHESSO_ARCH=portable`, `-march=x86-64-v2`, which has no FMA, and both gated
builds are native. S407 read `test_tuner_gradient` red in that arch on
`49af12c`, 6.53854e-6 at parameter 484 against its 1e-6, while the gated
builds read it green, and no script would have found it. The stage configures
`<OUT>/build-portable` as that script does, Release and `CHESSO_ARCH=portable`
with `CHESSO_TUNE` left at `OFF`, and passes `CHESSO_PGO=off`; it refuses a
cache that carries anything else, builds every target and runs the `fast`
label. The directory is under `OUT` and not in the tree, so a run starts from
nothing unless `OUT` names an old one, and ccache makes the rebuild cheap. By
hand:

```bash
export CLANG_FORMAT_MAJOR=22             # this machine only, DEC-146
STAGES=portable tools/gate_extra.sh      # configures, builds and tests <OUT>/build-portable
ctest --test-dir <OUT>/build-portable -L fast --output-on-failure
```

It differs from the shipped binary in three ways. No PGO: the script builds
`chesso` twice, `generate` then `use`, so the engine's layout and inlining
differ, though not its arithmetic, since x86-64-v2 has no FMA to contract
into. Every target, not `chesso` alone. And ccache as the launcher. On an arm64
Mac the stage is red at its configure, because `cmake/arch.cmake` refuses
`-march=x86-64-v2` there; the release is not built there either.

**A skipped test is red in this stage.** ctest exits 0 when a test exits its
`SKIP_RETURN_CODE` or is `DISABLED`, and lists it under "The following tests
did not run:". The stage writes ctest's output to
`build-portable/ctest_fast.log`, copies it into its log and reads that line. A
test whose executable is missing ctest already counts as failed. Some `fast`
tests skip on purpose: `test_s380_stage` and `test_s380_stage_run` exit 77
while a process their orphan check matches is alive (a real engine,
Stockfish, fastchess, or any program whose name ends in `chesso`), and the
four tests that need python-chess exit 77 where `CHESSO_CHESS_PYTHON` names no
python that has it; on the workstation its default, the venv, does. So the
stage wants a quiet machine, as every stage does.

A red `citations` stage means fix the citation in the step file, by symbol
(DEC-135) — never relax the check. A red anything else is a bug and the BUGS
rule applies: fix it before anything else starts.

**A red `sanitize` stage can be a *compile* failure the automatic gate cannot
see.** Stage 4 is the only build of `tests/` at `-O2` with the sanitizer flags,
and gcc 13.3 reports `-Wmaybe-uninitialized` inside libstdc++'s own `<regex>`
there — a known false positive in a `std::function` move, fatal under `-Werror`.
`tests/test_uci_surface.cpp` included `<regex>` from `f9d705c` (S212's `id name`
pattern check) until `1952c56`, so `build-sanitize` could not be built at all
while both gated builds stayed green, and the first `gate_extra` run after S212
is what found it. The fix was to drop the header for a token matcher of the same
acceptance, not to suppress the warning: a pragma leaves the header included and
the next test to reach for it in the same trap. (2026-09-13.)

**A red `sanitize` stage can be a false UBSan report.** `test_eval_trace` and
`test_tuner_gradient` stopped at "store to null pointer of type 'struct
record_t *'" on `eval_trace::sink = &record;` from S262 to S278, at an address
that was not null. A plain `extern thread_local` read from another translation
unit goes through GCC's TLS wrapper, the sanitizer null-checks the address it
returns, and gcc 13.3 read that check off the flags of `add
sink@gottpoff(%rip), %reg`. ld rewrites that add into a flagless `lea` when it
links an executable (`-Wl,--no-relax` does not stop it), so the jump read the
zero of the wrapper's weak init-function test. The plain builds have no check
and stored correctly throughout. The fix is `constinit` on the declaration and
the definition, which removes the wrapper: a constant-initialised `extern
thread_local` written from outside its own file is declared `constinit`
(`constinit` on a dynamically initialised one does not compile).
`test_trace_sink_tls` holds it in every build: it fails when any object
refers to the sink's TLS init function, `_ZTHN10eval_trace4sinkE`.
(2026-10-13.)

**`STAGES` as a command prefix is supported, because the script unsets it.**
It is read once into the stage list and then `unset`, so no stage inherits it.
That matters because the `fast` label that stages 4 and 6 run holds
`test_gate_extra_script`, which drives a nested `gate_extra.sh` over a fake
tree and expects the default stages: while the variable leaked,
`STAGES="sanitize" tools/gate_extra.sh` gave that nested run one stage, nine of
its checks over two cases went red, and the sanitize stage failed with a green
C++ build (measured 2026-09-13). Case 11
of that test is the guard — it runs the script with `STAGES` exported and
asserts the stages' environment carries none. S225.

**`OUT` as a command prefix is supported for the same reason.** It is read once
into the outdir and then `unset`, so the logs still land where it names and no
stage inherits it. The same `fast` label holds tests that drive a booked run's
script, which refuses a caller's `OUT` because a booked run takes no output
path from its caller: `test_s152_void_anchor` drives
`adocs/data/S152_reading.sh`, and `test_s380_stage` and `test_s380_stage_run`
drive `adocs/data/S380_stage.sh`. While the variable leaked,
`OUT=<dir> tools/gate_extra.sh` failed the sanitize stage on a green C++ build,
`test_s152_void_anchor` red with 12 failures, and `build-clang`'s half the same
(S368's landing, 2026-12-04). Case 18 of that test is the guard — every case
runs the script with `OUT` exported, and case 18 asserts the logs land in the
directory it names and the stages' environment carries none. S381.

**It presumes the automatic gate is green.** Stage 4 runs the whole `fast`
label under the sanitizer, so any red in that label fails the sanitize stage —
and the marker then names the sanitizers for something that is not theirs, after
the build has been paid for. The first real run failed exactly that way:
`test_clang_format_script` could not resolve its pinned major, and 514 s of
Debug and sanitizer building went by before it said so. Stage 6 runs the same
label twice under clang and is read the same way. On the machine
`.moltke.local.md` describes that means exporting DEC-146's override **in the
launching shell**, because a detached run inherits no interactive environment:

```bash
export CLANG_FORMAT_MAJOR=22
```

**The stages load every core, so never run this beside a match or an SPSA**
(PLAN and MACHINE rules). A run is longer than one tool call, so detach it and
poll the whole log — never `tail -f | grep`, which cannot exit on a log that has
stopped being written (WATCHERS rule, DEC-061):

```bash
nohup tools/gate_extra.sh > .tuning/gate_extra_$(date +%F).log 2>&1 &
pid=$!
bash -c '
  end=$(($(date +%s)+3600))
  until grep -qE "GATE-EXTRA-(DONE|FAILED)" "$1"; do
    kill -0 "$2" 2>/dev/null || exit 3
    [ "$(date +%s)" -ge "$end" ] && exit 124
    sleep 20
  done' _ .tuning/gate_extra_$(date +%F).log $pid
```

`pid=$!` is load-bearing and `pgrep -f gate_extra.sh` is not a substitute: the
pattern also matches the wrapper shell whose command line contains the launch
string, and that shell exits seconds later. Arming the watcher on it reports
"died with no marker" while the run is still in stage 3 — observed 2026-09-10,
and a watcher that cries wolf is worth as little as one that never fires.

The marker is one line on every exit path, including the refusals that come
before any stage — no `cmake`, no `ctest`, no `python3`, no way to count cores,
or a root that is not the chesso tree:

```
GATE-EXTRA-DONE <n> stages <total> s <outdir>
GATE-EXTRA-FAILED: <stage> <stage>... <outdir>
```

`tests/test_gate_extra_script.sh` is the guard on all of that, in the `fast`
label at 2 to 7 s on the workstation (7.08 s inside the portable stage's label and 1.76 s alone
under ctest in the same build, 2026-12-17, S409, the load 1.20 at the sample nearest the first: the logs do not
say what the 5 s between them is; 7.17 s under ctest in a Debug build before case 20, 2026-12-17,
S430; 4.50 and 4.66 s in the two gated builds before case 19,
2026-12-05; the seventeen-case version
read 4.98 to 6.01 s and the eleven-case one 1.01 to 1.80 s there,
2026-10-30): twenty cases over a sandbox whose `PATH` holds stubs for
`cmake`, `ctest`, `python3`, `nproc`, `ninja` and the compilers the clang
stage asks for, so no stage does any real work. Case 19 hands the Debug
stage's call to the real `ctest`, over four shell tests labelled `debug`,
`fast`, `debug_slow` and `nodebug`: only the first may run, so the label is
anchored at both ends, and that test red turns the stage red (S430). Case 20
does the same for the portable stage, in its directory under `OUT`: two `fast`
tests run and a `slow` one does not, and a fourth `fast` test red, exiting its
`SKIP_RETURN_CODE`, `DISABLED` or with no executable each turns the stage red;
a cache without `CHESSO_ARCH=portable` is refused and not built (S409, whose
six cuts of the stage are in its step file). Both
`fastchess.sh` and `rating.sh` shipped with a path that printed no marker at
all and both were found after the fact (S167, S177); this one is checked from
the day the script exists. The sixteen cuts the first ten cases were observed
red under are `adocs/data/S197_script_mutants.py`, all sixteen still killed at
S225; M4's anchor, the six-name regex, went with S430, whose three cuts of the
label and the stage's return are in its step file. Case 11 was observed red
against the script as it stood before its fix, and case 18 the same way (S381).
The clang stage's cuts are `adocs/data/S298_script_mutants.py`, one per thing
the stage claims, each naming the case meant to kill it: all 16 killed, each by
the case it names, and S197's sixteen still killed, on 2026-10-29
(`adocs/data/S298_mutants.txt`).

Four of those cases guard against a stage returning a green that means nothing.
**A build directory is configured and then verified, never trusted because it
has a `CMakeCache.txt`**: a `build-sanitize` left without `-DSANITIZER=ON`
would otherwise build an uninstrumented tree, run the whole `fast` label with no
sanitizer, match the Release bench total trivially and report `sanitize ok`.
DEC-052 records VS Code's CMake Tools writing into a directory of this tree
uninvited, so it is a live hazard and not a hypothetical. And **both bench lines
are checked against the signature pattern**, not only the sanitizer's: an
unvalidated Release line from a stale `build/` made the "total" the word
`bestmove`, and the stage then accused the tree of a memory bug and escalated it
to the BUGS rule. The other two are cases 12 and 15, the clang directories'
compilers and cache strings, under stage 6 above.

#### Coverage, on demand and never a stage

`adocs/testing_strategy.md` R13: coverage is a periodic report, not a gate. The
recipe is clang's, because the gcc route produces gcov output rather than the
format the 2026-09-04 test review recorded. On macOS prefix each `llvm-*` with
`xcrun`; on this workstation the tools are suffixed (`clang++-22`,
`llvm-cov-22`, `llvm-profdata-22`) — `.moltke.local.md` has the paths.

```bash
cmake -S . -B build-coverage -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=clang++ \
  -DCMAKE_CXX_FLAGS="-fprofile-instr-generate -fcoverage-mapping" \
  -DCMAKE_EXE_LINKER_FLAGS="-fprofile-instr-generate"
cmake --build build-coverage -j12
LLVM_PROFILE_FILE="$PWD/build-coverage/prof/%m-%p.profraw" ctest --test-dir build-coverage -L fast
llvm-profdata merge -sparse build-coverage/prof/*.profraw -o build-coverage/chesso.profdata
objs=$(for b in build-coverage/tests/test_* build-coverage/tools/*; do [ -x "$b" ] && [ ! -d "$b" ] && printf -- '-object %s ' "$b"; done)
llvm-cov report -instr-profile=build-coverage/chesso.profdata build-coverage/src/chesso $objs \
  -ignore-filename-regex='tests/|tools/|doctest|json' > build-coverage/summary.txt
llvm-cov show -instr-profile=build-coverage/chesso.profdata build-coverage/src/chesso $objs \
  -show-branches=count -show-line-counts-or-regions -sources src/ > build-coverage/show.txt
```

`summary.txt` compares with
`adocs/data/2026-09-04_test_review/coverage_summary.txt`, whose
"89 functions have mismatched data" warning is expected across 25 binaries.
Lines whose count column is `0` in `show.txt` compare with
`coverage_unexecuted.txt` **by region and by eye**, not by diff: every commit
since `5cffb70` has shifted its line numbers, and the review took it with Apple
clang and `-march=native`. Coverage is reach, not speed, so it transfers across
the two compilers. `.gitignore` already covers `build-*`, so keep the
`.profraw` and `.profdata` files inside `build-coverage/` and nothing new needs
ignoring.

One region on that list has moved since: the UCI book path —
`command_go`'s consult, `search_book_move`'s weighted draw and its `Best Book
Move` branch — is executed by the fast label since S194, and what shows it is
an observable rather than a second coverage run, the `bestmove`-only reply
described under "The engine's own opening book" below.

### The Debug self-play habit

DEC-141. A step that touches `make_move`, `unmake_move`, the generator or the
search self-plays the Debug binary before it completes, and its `done:` stamp
says so. Four rounds at 4+0.04 is minutes and it puts the asserts above under a
real clock, on positions no test FEN reaches:

```bash
cmake --build build-debug -j8
fastchess -engine cmd=build-debug/src/chesso name=debug-a \
          -engine cmd=build-debug/src/chesso name=debug-b \
          -openings file=books/noob_3moves.epd format=epd order=random \
          -each tc=4+0.04 option.Hash=16 option.Threads=1 \
          -rounds 4 -repeat -concurrency 8 -recover -check-mate-pvs \
          -pgnout file=/tmp/debug_selfplay.pgn \
          -log file=/tmp/debug_selfplay.log level=trace engine=true \
          2>&1 | tee /tmp/debug_selfplay.out
grep -c Assertion /tmp/debug_selfplay.log /tmp/debug_selfplay.out
grep -c disconnect /tmp/debug_selfplay.out
```

`level=trace engine=true` is load-bearing and was traced to observed output,
not assumed. `-log` defaults to WARN and does not capture engine stderr, which
is where an `assert` writes: a Debug binary carrying a planted accumulator
mutant aborted in every game, and `grep -c Assertion` on a default `-log` file
read **0** while the same run logged at `level=trace engine=true` read **2**.
`fastchess.sh` uses the default form, so this line is deliberately not that
one. `disconnect` is the cheaper signal and reaches the tee'd stdout either
way, but it names a dead engine and not the assertion that killed it.

Measured with a clean Debug build, 2026-09-09: 8 games in 19 s, 0 `Assertion`,
0 `disconnect`, 0 crashes.

Time forfeits are not the failure condition — a Debug binary is tens of times
slower and will forfeit at this control. `Assertion` and `disconnect` are.

`test_uci_surface` is the golden surface guard. It reads the command set out of
`uci_command_names()` and the option lines out of the `uci` reply, then holds
both against a golden list and against `MANUAL.md`. **A failure there is not a
broken test.** It means the protocol surface moved: update `MANUAL.md` and the
golden lists in `tests/test_uci_surface.cpp` in the same commit as the change.
It reads `MANUAL.md` through the `CHESSO_SOURCE_DIR` compile definition, so it
does not need to run from `tests/`. The `go` and
`position` argument lists in it are maintained by hand and a newly added
argument will not fail it — DEC-028 says why.

`test_fastchess_script` is the smoke run over `fastchess.sh`, the only shell
script any test touches. It plays no games: `fastchess` is a stub on `PATH`, the
candidate and reference are one-line shell scripts, and the whole run happens
inside a throwaway git repository, so `.ref-builds/` and `build/` are never
read. It asserts eleven things: the script reaches the `fastchess` invocation; a
script that aborts before that point exits non-zero; with `REF` unset the banner
names `HEAD`; each side's date comes from its own commit — the expected date is
read with `git show -s --date=short --format=%cd`, the form `commit_date()` uses,
so the case does not depend on the wall clock and does not fail across midnight
(S193); a clean-tree A/A is
refused however the ref is spelled, and leaves no output directory behind;
`AA=1` reaches the match and says so; a run outside a git checkout still
prints a terminal marker; the seed the banner prints is the seed `fastchess` is
handed, and `SRAND` overrides it; the PGN is asked for node counts and time
left; and `ROUNDS` reaches `fastchess` as a round count with no `-sprt` beside
it. The last three read the stub's recorded argument vector rather than the
banner alone, because what a banner says and what the process was given are two
different claims (S198). The first two exist because `44877c4` left a renamed
variable behind and the harness stopped running for a commit without anything
noticing (S035, `2026-08-13_adversarial-F01`). The rest keep the default
reference from silently freezing to a sha again (S160,
`2026-08-22_adversarial-F02`) and pin the four defects S160's own first attempt
shipped, each reproduced before it was fixed — the date case is mutation-checked
rather than merely green, because every case before it ran with the reference at
`HEAD`, where printing `HEAD`'s date on the reference line is invisible.
Cases 27 and 28 (S256) pin the working-tree candidate's name: on a dirty tree
fastchess is handed `cand-<HEAD>+<hex>`, the saved `candidate.diff` hashes to
the hex, applies to a checkout of `HEAD` and rebuilds the tree an untracked
source file included, and the real index is left as it was; on a clean tree the
name is `cand-<HEAD>` and no diff is saved.
Cases 42 and 43 (S356) refuse a side whose stamp is under 7 characters, empty
included, and a `-dirty`, or its absence, that `git diff --quiet HEAD` in that
side's tree does not bear out; each states its precondition first. Case 44
(S361) refuses `HEAD` against a tree whose change reaches no binary and plays
one new file under each of `src/`, `cmake/` and `CMakeLists.txt`; case 45
refuses a `build/` that is not a plain Release build, setting by setting, and
leaves no output directory; case 46 rebuilds a cached reference that is not
one, names another compiler or release flags, or whose compiler's version line
is absent or changed; case 47 refuses commits that differ only outside
`build_inputs` for `REF=HEAD~1` and `CAND=HEAD`; case 48 refuses a binary older
than a source its stamp cannot see, `src/` or `cmake/`, naming `--clean-first`.
`test_audit_fastchess_candidate`, the audit's own test of F01 and F02, runs
beside the four parts as it was written.
Case 8's sandbox and the extract case 27 applies its diff in have no `.git` of
their own, so each is used under `GIT_CEILING_DIRECTORIES` set to its parent's
physical path, any inherited list kept after it, and is first shown, under
that, to be outside every checkout: the case fails by name when git finds a
repository from it, and case 8 then does not start the script (S416). Case 8
exports the ceiling once and asks git in the subshell the script then runs in,
so deleting, emptying or replacing that export reaches the question as it
reaches the run; a change to the environment after the question, later in the
subshell, in `run_sandbox` or in `fastchess.sh`, is not seen by it. The case's
last assertion reads how the run ended instead: `SPRT-RUN-FAILED: exited 128`,
which the script's trap prints when its first git call finds no repository and
git exits 128. That catches after the fact a run that saw a repository, with
what it did there already done. A run that ends with status 128 outside the
script's own `fail` passes it, as one whose first or second git call dies in
what it found does; in the cases S416 ran, a repository with no commit yet, a
`.git` file naming a missing directory, a repository git refuses for its owner
and a `REF` git cannot resolve, it had written nothing there. Under a `TMPDIR`
inside a checkout, as steps' briefs set it under `.tuning/`, git otherwise
climbs out of the directory and answers for that checkout: on a dirty tree case
8 built its reference under the checkout's `.ref-builds/` and registered a
worktree there, and case 27's `git apply` skipped every path of the diff and
exited 0.

Since S440 the file runs as four fast entries, one a part, as S415 split the
gate test: its second argument, after the path of the script under test, is
the part, `refs` (cases 1 to 11, 44 and 47, the entry `test_fastchess_script`),
`builds` (12 to 21, 45, 46 and 48, `test_fastchess_builds`), `sides` (22 to 31, 42
and 43, `test_fastchess_sides`) or `bounds` (32 to 41, `test_fastchess_bounds`), and
`all`, the default, runs every case, which is the form to run by hand
against a past revision. The whole file took 85 to 89 s on the MacBook with
its sandbox commits signed, against the entry's 60; in S440's final suite
there (`adocs/data/S440_suite.txt`, `build` and `build-tune`) the four parts
read 22.8 to 29.5 s under ctest: `refs` 23.5 and 23.2, `builds` 25.2 and 24.7,
`sides` 29.5 and 29.1, `bounds` 22.8 and 22.8. On the workstation, unsigned,
the same four read 2.3 to 8.2 s under ctest and the whole file 23.5 s run
directly (`adocs/data/S403_workstation.txt`, S403). Case 1's run is read by cases
12, 13, 18, 23, 30 and 32 as well, so a part that runs one of them and not
case 1 makes that run first, by case 1's own two lines, and holds as a
precondition the evidence case 1 asserts, the stub's record that fastchess
was invoked and an exit of 0 (the S440 fast check). A guard every
part runs fails when a case is in no part or in two, when a case's `if
in_part <n>; then` line is not once in the file under its own header, and
when a part is not registered once in `tests/CMakeLists.txt`; it does not see
code put between a case's `fi` and the next header, which runs in every
part. `adocs/data/S440_parts.sh` shows the guard red on each of those plants
and times the parts.

`test_tuner_gradient` is the fit's own guard and covers two things nothing in
`tests/` could reach before S100: that the rows `load()` stores are the rows the
model reads, and that `gradient()` is the derivative of the error it descends.
S100 wrote it over the tuner's mirror model, `tools/tuner_model.hpp`; since S262
the tuner fits the engine's own trace (`tools/tuner_trace.hpp`, "What the tuner
fits" below) and the file follows it, linking the trace build. Its corpus is a
fixture it writes into the temp directory from the same curated FEN list
`test_eval_model` runs over, so it needs no dataset. ctest runs its planted
recoveries apart, one entry per family, `test_tuner_gradient_plants_<word>`,
each on its own clock, since they are nearly all of its time and every family
adds to them. Every entry of the binary declares `PROCESSORS 4`, the threads
`fit()` runs, so `ctest -j` counts them; serially it changes nothing.
`tests/CMakeLists.txt` holds the words, and a new family is a case named `a
planted vector comes back: <word>` and its word there; the binary run by hand
still runs every case, and reads the same tally from any directory, which the
main entry keeps true by running from the repository root while the plant
entries run from `build/tests`. The mirror's own loader
kept its five cases in `test_eval_model` until S276 deleted the mirror, and
them with it. `test_eval_trace` is the trace's contract with the engine: the
identity, what every coefficient means, and since S276 the four positions
pinned for the truncation bound. `test_eval_model` holds what S276 left of
it: the engine's king safety, passed pawn, pawn structure and piece placement
counts, per colour, against the hand walk in `tests/test_walked_counts.hpp` --
the mirror's own extractors, kept as the one implementation of each count that
shares no code with the engine -- and the last three against placements worked
out by hand. The walk's mobility is checked in `test_eval_trace`, against the
trace's coefficients. Since S124 the walk also holds the endgame family's two
candidate cells and mop-up's counts per side, over S101's population and
S124's own, `tests/test_endgame_positions.hpp` -- seeded placements of the
signatures the cells and mop-up's domain are defined over, which a random
middlegame placement almost never reaches -- which `test_eval_trace` and
`test_tuner_gradient` read as well. Since S102 it holds the outposts' nine cells
and space's count and two products per side, over S101's population and fourteen
placements worked out by hand, each also mirrored; the walk asks each square of
the pawns that could attack or defend it and walks reach knight by knight, where
the engine's reach is set-wise, so the two forms are held equal on every position.

The gradient check is Jon Dart's prescription: central differences against
`gradient()` for every parameter, 823 since S134, 831 since S135, 955 since S121, 1013 since S123, 1073 since S125, 1121 since S101, 1171 since S122, 1190 since S124 and 1214 since S102, tolerance 1e-6 relative. `h = 0.01` is
measured and a comment in the file carries the sweep — the error follows the
O(h²) truncation law down to a cancellation floor near 0.005, and h = 0.5 fails
at 5.7e-4 on a mobility weight because mobility counts reach the tens. Worst
4.9e-8 on the mirror at S100 and 4.87e-8 on the trace at S262, the latter on the
bishop's middlegame mobility weight, which is still the worst at S083's constants
(5.87e-8) and with S135's six fixture rows (3.99e-7, inside the 1e-6 by 2.5). S135's piece placement fit then left the fixture's error all but stationary in that weight (gradient -1.3e-6 against 6e-5 to 5e-4 for the other mobility weights), and the relative check read 2.91e-6, an O(h²) truncation term over almost nothing; the owner ruled for fixture rows (DEC-316), so `tests/test_eval_positions.hpp` gained one pair picked by `adocs/data/S135_gradient_rows.cpp`'s stated rule, and with it the worst is 2.00e-7, still that weight, h and the bound unchanged. S121's table at identity read 5.46e-8, at `psqt_mg[bishop][a7]`; its candidate, the fitted table at mask 5 (P1 and P3, folded unchanged) with its coverage block re-derived, reads **9.50e-7 at parameter 849, `mobility_eg[bishop][1]`**, inside the 1e-6 by a factor of 1.05 in both builds (`adocs/data/S121_goldens.txt`): green, and DEC-316's class if a refit tips it. S123's family at zero with its eight coverage rows (88) reads **6.94e-7 at parameter 869, `mobility_eg[rook][7]`**, a factor of 1.44 (`adocs/data/S123_preconditions.txt`); its candidate, the screen's ABC fit on the same 88 rows, reads **2.79e-7 at parameter 985, `passed_king_own_eg[0]`**, a factor of 3.6 in both builds (`adocs/data/S123_goldens.txt`). S125's family at zero with its four coverage rows (92) reads **3.45e-7 at parameter 857, `mobility_eg[bishop][9]`**, a factor of 2.9 (`adocs/data/S125_preconditions.txt`); its candidate, the screen's 02567 fit with S121's block re-derived, reads **9.22e-7 at parameter 800, `mobility_mg[rook][4]`**, a factor of 1.08 in both builds (`adocs/data/S125_goldens.txt`): green, and DEC-316's class if a refit tips it. S125's close reads the same, the same scores with only backward's and `isolated_backward`'s columns moved (`adocs/data/S125_close_inv6.txt`). S101's family at zero with its twelve coverage rows (104) reads **4.98e-7 at parameter 990, `passed_king_own_eg[5]`**, a factor of 2.0 (`adocs/data/S101_preconditions.txt`). Its candidate, the screen's 1234567 fit, read **2.07e-6 at parameter 984, `passed_king_own_mg[5]`** on those rows, red, the gradient +7.5e-5 standing among its siblings' and the error O(h²) over it; DEC-316's answer, on a weight its text does not name (DEC-343), is one pair, `adocs/data/S101_gradient_rows.cpp`'s rule tripling that gradient, and with it the worst is **2.68e-7 at parameter 985, `passed_king_own_eg[0]`**, a factor of 3.7 in both builds, and 984 reads 1.11e-7 (`adocs/data/S101_goldens.txt`). S122's family, DEC-353's 1245 fit, read 3.53e-7 at 985 with S101's pair and 2.95e-6 at 984 on the 104 rows; the same rule re-picked the pair at that candidate (DEC-354), and with it the case reads **8.61e-7 at parameter 984**, a factor of 1.16 (`adocs/data/S122_goldens.txt`, `adocs/data/S122_gradient_options.txt`). S124's family at its identity with its nine coverage pairs (124 rows), rebased onto that landing, reads **8.61e-7 at parameter 984** (8.60521e-7 against the 106 rows' 8.60564e-7), a factor of 1.16 (`adocs/data/S124_rebase_goldens.txt`); built on `d83d6c0`, before S122 landed, it had read 4.63e-7 at 992. S102's outposts and space at their identity with their four coverage pairs (132 rows) read **8.59e-7 at parameter 984** (8.58509e-7), a factor of 1.16; over S102's 24 the worst is 3.84e-7 at 1211, `space_eg[0]`, and the smallest gradient 1.79e-7 at 1193, `outpost_mg[3]` (`adocs/data/S102_preconditions.txt`). **Since option B1** (DEC-361, landed with S102's phase 1; the S102 step file) every finite-difference case takes each column at h over its scale, the largest |d score / d p| over the fixture's rows at the case's parameters, each the central difference of a row's score at 2^-10, floored at 1, so that a column whose coefficients run to the hundreds -- S102's space products -- carries no O(h^2) term larger than a plain weight's; h, the metric and every bound unchanged. The case then read **1.44054e-7 at parameter 992**, `passed_king_enemy_mg[1]`, scale 1.75, a factor of 6.94, and S102's 24 at most 1.22e-8; a case of its own, "a planted error in the gradient reads red under the scaled step", plants a 1e-5 relative error in the analytic gradient of the largest-scale column (1213, scale 64) and of the smallest-gradient one (141) and reads each red (`adocs/data/S102_b1_reading.txt`). **Since S422 (DEC-406) every finite-difference case takes each column's difference row by row**, `central_difference()`: the sum over rows of (u - d)(u + d), u and d a row's residual at each side of the step, over n and twice the step, where it differenced `error_range()`'s two double means. On a column with a tiny gradient one rounding of a side's mean was a large relative error: on `49af12c` GCC Debug and portable read the factor case 6.54e-6 at 484 that way (S407). h, the metric, B1 and every bound are unchanged. The difference no longer calls `error_range()`, so each case also holds the mean of its squared residuals at its weights within `MEAN_ULPS`, 64 ulps, of `error_range()`'s. On S422's tree, in GCC Release, Debug and portable and clang Release and Debug, the case reads **1.15992e-7 at parameter 992** (1.15997e-7 in GCC Debug and portable), the factor case 8.56078e-8 at 484, the clamp case 1.03332e-8 at 913 (1.03333e-8 in clang, 1.13106e-8 at 641 in GCC Debug and portable), the group case 2.00678e-9 at 1222 (2.01502e-9 in GCC Debug and portable), every column within 5.9e-14 of the `__float128` difference, and the two means at most 1 ulp apart (`adocs/data/S422_tables.txt`). **At S126's landing** (DEC-406), on its 134 rows -- S126's coverage pair for 1163 and DEC-316's pair for 1132, `adocs/data/S126_gradient_rows.cpp`'s -- the case reads **4.0576e-8 at parameter 774** in GCC Release, Debug and portable and clang Release and Debug, the factor case 1.07075e-8 at 484 (1.07076e-8 in GCC Debug and portable), the clamp case at `CLAMP_PUSH` +80 8.45654e-8 at 1163 (3.8874e-8 at 840 in GCC Debug and portable), the group case 2.1026e-9 at 1222 (2.09369e-9 in GCC Debug and portable), as S407 read the same rows (`adocs/data/S126_goldens.txt` section 15). In the form before S422 the landing's 132 rows, without the pair for 1132, had read 1.18548e-5 at 1132 and the clamp case 6.37971e-6 at 1163, red (section 14): the reds DEC-406 answered. Two things it deliberately establishes rather than assumes:
that no fixture row sits within a centipawn of the lazy clamp at the shipped
constants, since a finite difference straddling the clamp's kink agrees with
neither side's derivative, and that **every one of the term parameters -- 300
since S125, 240 since S123, 182 since S121, 58 since S135, 50 from S134, 54
before -- has a gradient to check** at all. The second is what
found a real gap — three passed pawn middlegame weights had none, because every
position reaching their buckets was a phase-0 endgame, and a feature-count test
cannot see that. Where the clamp does bind, a case of its own checks the trace
path's treatment: the gradient still matches finite differences on all 1214
(1190 before S102, 1171 before S124), and the binding rows give the mobility and king safety
weights exactly nothing;
since S122 the curve, which sits inside the clamp, is moved off its seed and each
row it reads is bound in turn, where its whole gradient is exactly zero and no
weight of it moves the score. At the seed its constant's gradient is zero but for
rounding, both kings' x being the constant, and the non-vacuity check asserts that
instead of a gradient. **Since S124 a case of its own checks the factor's
product** ("the endgame factor's gradient is the derivative, chain rule in"): over
S124's endgame population (`tests/test_endgame_positions.hpp`, the rows whose E1
is not zero, where the pick switches and the slope with it) at every scale factor
forced off F and mop-up's six off zero, central differences against `gradient()`
on the 494 parameters the product reaches -- the piece values, every positional
endgame weight (S102's twelve among them since S102; 482 before), the thirteen
cells and mop-up's middlegame half -- so the cells'
derivative E1 w_eg / F and the chain rule into the piece values and the positional
endgame weights are read where they are not zero; at F, the main case's point, the
chain rule's terms are zero. Not all 1190: a middlegame or stage-two weight is
untouched by the factor, and over these endgame rows its gradient can cancel to
1e-11, where a central difference reads the summation's rounding (2.4e-5 at
`backward_rank_mg[0]` over all 1190, an analytic 8.39669e-11 against 8.39689e-11);
the main case reads those weights on the fixture. Read so it was 3.02e-7 at 726,
`psqt_eg[king][b6]`, built on `d83d6c0`, and 3.4757e-6 there at S122's constants,
the same rounding over a weight nearly stationary on the population's rows; the
owner ruled DEC-316's answer (DEC-356), one pair appended to `population()` by a
stated rule, `adocs/data/S124_factor_gradient_rows.cpp`, and with it the case
read 6.27485e-7 at 739, `psqt_eg[king][g5]`, a factor of 1.59, on the rows
libstdc++'s `std::shuffle` drew. **Since S341 (2026-11-13, DEC-359)** the
population is drawn with the tree's own shuffle, one population under GCC and
clang; on it that pair read 8.99624e-6 at 646, the same rule picked two pairs, and
the case read **8.30801e-7 at 435**, `psqt_eg[pawn][g3]`, over 5721 rows, a
factor of 1.20, under both compilers. **Since
S102 its two loops over S124's own block end at that block's end,
`ENDGAME_SCALE_END`, and not at `PARAM_COUNT`** (a test correction, the S102 step
file): they ran to the vector's end because S124's block was last, and with S102's
block after it they read S102's middlegame halves, which the product does not
reach, and its non-vacuity found S102's own-rank-4 knight cell flat in both halves
over these endgame rows. S102's 24 are the main case's to hold, non-vacuity and
finite differences both. At S102's landing (2026-11-13), its family at its
identity and the case's step option B1's (DEC-361), on S341's population the
case read **8.30801e-7 at 435** over the same 5721 rows and 494 parameters, a
factor of 1.20, 636 next at 3.76149e-7, and
`adocs/data/S124_factor_gradient_rows.cpp`, its reached set ended where the
case's now ends and its step the case's, picks S341's two pairs again, under GCC
and clang alike (`adocs/data/S102_rebase_goldens.txt`). Built on libstdc++'s draw
with DEC-356's pair, before S341, the same S102 tree had read 7.23043e-7 at 1202,
`outpost_eg[3]`, a factor of 1.38, with B1 and without (the S102 step file).
**At S126's refit** the case read 8.87261e-6 at 531 on S341's pairs; the same
rule picks two new pairs in its rounds, and with them the case reads
**8.82996e-7 at 655** over 5719 rows and 494 parameters, a factor of 1.13, the
program reproducing its pairs (`adocs/data/S126_goldens.txt`), both in the
difference before S422; in S422's row-by-row form, at S126's landing, the case
reads 1.07075e-8 at 484 (`adocs/data/S126_goldens.txt` section 15).

`tools/doc_statement_check.py` holds four forms of statement in this file,
`MANUAL.md`, `TOOLCHAIN.md` and `adocs/specs.md` (not its "Open items")
against the tree: a flag in a fenced command against the tool's source, a
backticked path against the tracked files, a script variable's stated default
against the script's `${VAR:-default}`, a UCI option's stated default against
the option lines `tests/test_uci_surface.cpp` holds. It is
`test_doc_statements` in the fast suite. A statement of those forms that is not
about the tree -- a planted example, a path narrated as gone -- goes into its
`NOT_ABOUT_THE_TREE` with the reason; an entry that stops matching, or a form
that matches nothing, is red too. Its docstring lists what it skips by rule and
what it does not check. A default stated apart from its variable's name is one:
"The defaults — `8+0.08` and `16` MB —" below, for `TC` and `HASH`, is not read.
A path is the machine's only by a tracked `.gitignore`: the caller's git
configuration and excludes file are not read, but `.git/info/exclude` is and
cannot be turned off, so a directory pattern there (`books/`) shadows the
tracked one and a path under it reads false. The check needs a git checkout,
exiting 2 in an export.

```bash
python3 -B tools/doc_statement_check.py          # the four documents, counts per form
python3 -B tools/doc_statement_check.py --list   # every statement and its verdict
```

`tools/plan_prose_check.py` carries five plan-hygiene checks. Four of the
five -- `--touches`, `--params`, `--citations` and `--gate` -- are in the fast
suite as `test_plan_touches`, `test_plan_params`,
`test_plan_citation_freshness` and `test_plan_gate`; `--prose` is not, and the
paragraph after them says why:

```bash
tools/plan_prose_check.py             # all five, exits non-zero on any
tools/plan_prose_check.py --prose     # plan.md's tense only
tools/plan_prose_check.py --citations # pending step files' citations only
tools/plan_prose_check.py --touches   # pending step files' touches only
tools/plan_prose_check.py --params    # doc numbers against the compiled params
tools/plan_prose_check.py --gate      # the two copies of the completion command
```

**`--prose`.** `plan.md`'s ordered list is maintained by the workflow checker
and the prose around it is not, so every completion can leave a sentence saying
a finished step is next. It resolves every id in the prose against `plan_done/`,
`plan_current/` and `plan_todo/`, then flags any **sentence** that names a
completed step alongside a pending claim. Sentence-wise because the prose is
hard-wrapped and an id and the claim about it usually sit on different lines. Run
it when a step completes: this has now gone stale three times
(`2026-08-13_plan_review-F05`, `2026-08-13_plan_review.2-F07`, and again the
moment S033 finished), and S062 is the third repair.

**`--citations`.** Every citation in `plan_todo/` and `plan_current/`,
resolved against the working tree. A citation is a path followed by a
backticked symbol or a double-quoted phrase -- `src/search.cpp` `negamax`,
`tests/test_search.cpp` "pruning does not hide a forced mate" -- and a path
followed by an ordinary word is prose and is not one. Three failure classes,
none a judgement:

* `LINE`, a `path:line` or `path:line-line` in a pending step file. The
  retired form (DEC-135). Found by a scan over the file's text rather than
  through the path token, because a path preceded by a slash -- S020 and S117
  each write `path:line/path:line` -- is invisible to the token and is exactly
  what the rule forbids.
* `MISSING`, the named file carries no such symbol or holds no such phrase. A
  symbol is searched word-bounded with the file's comments blanked, so a name
  that survives only in a comment does not answer; a phrase is matched against
  the doctest titles first and then, case-folded, as text anywhere in the file,
  which is how a citation into a comment lands.
* `BARE`, a `:line` continuation with no path of its own.

`LINE` gates a citation into `adocs/` too -- those rot fastest of all -- but a
phrase missing from a document is a note and does not fail the run, because
those documents are rewritten at every completion by design. Fenced code blocks
are not scanned: a fence holds a command, and the quote closing a string
literal in one reads as a phrase opening.

S138 is why the check exists: `2026-08-20_plan_review-F01` measured 70 of 147
citations stale, and eight pending steps that each add pruning or a reduction
told their implementer to extend the mate-safety gate at a line that had come
to rest inside an unrelated test. The symptom of extending the wrong mate test
is a strength regression, not a red test. **`BOUNDS`, `ANCHOR` and `DRIFT` are
retired** -- all three needed a line number, and DRIFT needed a git baseline
per file besides, which is what made this mode cost 6.3 s. Their evidence is in
`adocs/plan_done/S138_*`, `S144_*` and `S169_*`; the last run of them is banked
at `adocs/data/S187_citations_before.txt`, 52 DRIFT over 66 files.

**`BARE`, and why the check refuses to resolve one.** `(src/evaluation.cpp:951
mobility, :953 king safety)` — the second citation inherits its path from the
first, and nothing mechanical can tell which sentence it inherits from. S138
measured the attempt: guessing produced sixty impossible line numbers, because
S095 wrote `(transposition_table.cpp:96-103), and :449 already computes` where
`:449` means `src/search.cpp`. So the check states the path is missing and stops
there. **The rule is that a citation repeats its path** — `plan.md`'s "How this
file works" carries it — and this flag is its enforcement. S144 converted the
383 that existed across 19 pending files, reading each citing sentence and then
relocating the text the citation was written against to prove the path;
`adocs/data/S144_pathings.tsv` is that mapping and `adocs/data/S144_paths.py`
the generator. DEC-120. The path is still repeated per symbol in the form that
replaced it: `src/search_params.hpp` `LMR_BASE` and `src/search_params.hpp`
`LMR_DIVISOR`, because the checker reads only the first token after each path.

**What a citation is worth, and what proves it.** The check is existence, not
relevance: `src/search.cpp` `state` passes because `state` occurs in the file.
What proves a citation means what it says is the mapping the conversion was
made through, and never a green run — `adocs/data/S144_pathings.tsv`,
`adocs/data/S169_recitations.tsv`, `adocs/data/S187_symbols.tsv`, each with its
generator beside it. S187's records six citations as wrong at the moment
they were written, a class no checker could see because its baseline was the
commit that wrote them: `src/chesso.cpp:674` was cited by three steps for where
the per-`go` `search_state_t` is built and had fallen into the book-move helper
at all three baselines. By S187's own mapping the helper held it at two of the
three baselines, S132's at `7504c3d` and S159's at `192a5a3`, each a later edit
of its step file. None of the three was wrong when written: S169 wrote S132's
and S159's at `fe25f46` (`adocs/data/S169_recitations.tsv`) and S144 wrote
S099's at `7862f41`, where the cited line was that construction in both trees,
and all three had drifted into the helper by `124e557`. **Six is S187's count;
read in the trees that wrote them, two of the citations it names were wrong.**
S187's stamp, left as written, says six and lists eight citations: the three
above, S132's node counter and per-iteration reset, S115's two for the
test-only aspiration counter and S024's countermove write. Its generator,
`adocs/data/S187_symbolise.py`, gives that class as the first six entries of
`HAND_CHOICES`, seven citations: S024's two, S091's two and S109's one for
`see_value`, and S115's two. Of the twelve the two lists name, S024's two were
wrong when written. They were first written right at `c167d05`, and S138
re-anchored them at `7b54f18` to a line holding `bool mate_found;` in
`search_t` and to one in a comment in `negamax`, the `counter_moves` array and
its write lying further down. The other ten held what they name in the tree
that wrote them, S132's two at `fe25f46` (S169), S115's two at `7862f41`
(S144) and the three for `see_value` at `c0954ec`, two of them given their
path by S144 at `7862f41` on the same line, and all ten had drifted by
`124e557`. DEC-119.

**`--touches`.** A step whose `goal:` names a code symbol that no file its
`touches:` allows it to edit carries in code. `touches:` is the scope contract a
diff is checked against, so a step whose goal is to change a symbol and whose
`touches:` omits the file holding it cannot be completed without violating its
own scope. S039 is the measured case and `2026-08-20_plan_review-F06` is the
finding: its whole goal was then to re-decide `LAZY_EVAL_MARGIN`, its `touches:` named
`src/evaluation.hpp`, and the value moved to `src/search_params.hpp` at S073 —
`src/evaluation.hpp` keeps only the comment saying what the number means. **A
mention inside a comment is not a landing site**, which is the whole of that
case, so files are comment-stripped before the match: C and C++ comments, and
`#` comments in `.py` and `.sh`. Four symbol classes and no more — an ALL_CAPS
name with an underscore, a call written with its parentheses, a `_t` type, and a
UCI option name matched against the names `src/search_params.hpp` declares
rather than against a CamelCase pattern. Two ungated note classes: a symbol that
is in code nowhere, and a `touches:` naming a directory that already holds files
of the symbol's kind, which cannot be resolved against the tree as it stands
because a directory may grow a file. The script's own file is excluded from the
corpus it searches, since its documentation names the symbols it is about.

**`--params`.** A document sentence that states a different number for a search
parameter than the engine compiles. `2026-08-21_adversarial-F02` found three:
`specs.md` gave the aspiration triple as 5 / 50 / 400 where the engine runs
2 / 21 / 437, and `MANUAL.md` said aspiration windows start at depth 5 eleven
lines below its own option table saying 2 — S085 retuned them and the prose did
not follow, in the document the reading order puts first. Running the check
found a fourth the audit had missed, `plan.md` saying `MaxQsearchDepth` **is**
8. Nothing else in the tree can see this class: `--prose` and `--citations`
compare prose to prose, `tests/test_uci_surface.cpp` builds its expected option
lines *from* `search_param_info()` and requires MANUAL.md only to **name** each
option, and `tests/test_search_params.cpp` holds the code against itself.

The values come from `src/search_params.hpp`'s `X(symbol, name, default, min,
max)` list, which is the single source `search_param_info()` is generated from
in both builds — `tests/test_search_params.cpp` is what keeps those two equal,
so reading the list is reading the function. A list that parses to nothing fails
the check rather than passing it vacuously.

Three rules, and **the third has a maintenance cost that is deliberately
visible**:

- `TABLE` — MANUAL.md's option table, `` | `Name` | default | min to max | `` .
  All three numbers compared.
- `NEAR` — a sentence that names the parameter and then gives a number in one of
  a few tight forms: `` `Name` `` is N, ships at N, = N, default N, N as
  shipped. Tight on purpose — "`LazyEvalMargin` at 0, 150 and 2000" is a sweep,
  not a claim about the default, and a looser rule flags it. **The same three
  forms run against the C++ symbol too** (S184), which is how a step file names
  a parameter: `` `ASPIRATION_DELTA` `` is 21, not `` `AspirationDelta` ``.
  There **both** backticks are mandatory, and that is measured rather than
  stylistic — optional, the first form reads S114's formula line
  `` `NULL_MOVE_BASE + depth / NULL_MOVE_DIVISOR` = 3 + depth/6 `` as a claim
  that the divisor is 3, taking the formula's own closing backtick as the
  symbol's.
- `PHRASE` — a sentence that never names its parameter. **Two of F02's three
  were of this kind**, so a name-adjacency scan alone would have missed them.
  These are keyed on the wording, in `PARAM_PHRASES`, and a rule matching
  nothing anywhere reports `STALE` instead of passing quietly.

**What it does not cover, stated rather than implied.** The check is a net with
a declared mesh, not a proof. A number stated about a parameter in prose that
neither names the parameter nor matches a phrase rule is not checked and cannot
be. Tense is not understood either, and that is load-bearing: `NEAR` keys on
"is", "ships at", "=", "default", so `MaxQsearchDepth` **was** 8 reads as
history and is left alone, which is how `plan.md`'s sentence was repaired
without deleting what it records. Rewriting a keyed sentence retires its rule —
`("MaxQsearchDepth", "quiescence is capped at (\d+) plies")` was F02's third
case and is retired in the source with the reason, because `eaad88b` rewrote
that sentence to name the parameter and `NEAR` covers it now.

**Default file set:** `adocs/specs.md`, `MANUAL.md`, `DEV_MANUAL.md`,
`adocs/plan.md`, **and every file in `adocs/plan_todo/` and
`adocs/plan_current/`** — S184 added the pending step files, because the class
lived there too and the four-document set could not see it: S082 and S115 stated
pre-S085 values, S127 stated one, and S184's own text stated a fourth. A step
file is covered the day it is written, since the set comes from the same
`pending_step_files()` `--citations` and `--touches` use. `adocs/plan_done/` is
excluded because it is history and records what was true when it was written.
Cost on the workstation with 68 pending files: **0.37 s** over the four
documents, **1.27 s** over the whole set.

**`--gate`.** The step-completion command is written out twice — `AGENTS.md`'s
TESTS rule, which an agent obeys, and this file's test section, which a human
reads — and nothing held the two equal. S143 added `build-tune` to the gate
(DEC-118) by editing both by hand, and the next such edit has no reason to find
the second copy; a gate two documents disagree about is one that gets run in
whichever form the reader happened to open. DEC-184 item 1, S214 the step.

Both copies are located by **content, not position**: a command containing both
`ctest --test-dir build -L fast` and `clang-format.sh --check`, backticked
inside the `- TESTS:` bullet in one document and inside a fence in the other.
Two anchors rather than one, because this file also prints `ctest --test-dir
build -L fast` on its own as the everyday invocation and that line is not the
gate. Exactly one copy each, byte-equal after stripping, or the run fails —
and a copy wrapped over two lines is reported missing rather than rejoined,
since a shell would read the wrap differently than a reader would.

It holds no line numbers and reads two files, so no source commit can move it;
what turns it red is one document edited without the other, one line to fix in
the commit that made the difference. **0.01 s.**

`--prose` is **not** registered with ctest, and that is deliberate rather than
an omission: which tense a sentence should take is a judgement, and a rewrite
of `plan.md`'s prose would redden the suite for a step that had nothing to do
with it. Run it at step completion.

The other three are registered, and the reason each one is safe there is the
same: none of them reads a line number. `--touches` moves only when a step file
is written or a symbol changes file, so S141 put it in the fast suite where a
broken scope contract fails at once instead of waiting for someone to run the
tool. `--params` compares a number to a number and no source commit can shift
it; S150 registered it as `test_plan_params` and S184 widened its file set and
its cost to 1.27 s. `--citations` was the exception until S187: the reason it
was kept out was that "any source commit shifts lines under fifty step files at
once, so gating the suite on citation freshness would make a red suite the
normal state". In the symbol form a source commit shifts nothing it reads, and
what does turn it red is a renamed or deleted symbol with a pending step still
citing it -- the event the plan wants to hear about, one line to fix, in the
same commit as the rename. S187 registered it as
`test_plan_citation_freshness`, 0.45 s over the 66 pending files, median of
five on the workstation. DEC-159.

`test_clang_format_script` is the same shape over `clang-format.sh`, and it
exists because that script is the third command in the gate above. It asserts
five things in a throwaway git repository: a clean tree passes, a misformatted
tracked file is caught, a misformatted **untracked** file is caught, a
misformatted file under a gitignored path is skipped, and a file the index still
names but the worktree no longer has is not opened. The first two are
preconditions — without them a script that always fails, or a fixture that is
not actually misformatted, would satisfy the rest by accident. See the `Format`
section below for what the selection is (S054).

**`test_document_size`**, `tests/test_document_size.py` (S434), holds
`status.md`'s close section and the new decisions to the size and form the
owner ruled. It reads the tree and fails when:

* `adocs/status.md` holds more than one dated section, or none that reads
  `## Last close: <date> ...`. A dated section is a heading carrying a
  `YYYY-MM-DD` date; Parked's heading is not one, its date being its last
  pruning. A close heading that loses its date or its words fails as "no close
  section".
* that close section runs past ten lines (DEC-409 (1)). A line is a line of
  the file as wrapped, from the heading to the line before the next heading of
  its level or higher, the heading and blank lines counted: the measure S419
  gave the owner when he ruled the ten.
* a decision from DEC-406 on is not in the short form (DEC-409 (4)): the
  heading `## DEC-nnn  YYYY-MM-DD  title`, then `Tags:`, `Decision:` and
  `Why:`, once each, in that order and no other field, and a `Why:` of one
  sentence. Only a `**VOID` banner may stand before `Tags:`. An entry runs to
  the next heading of level one or two, so a deeper heading or a `---` inside
  it hides no field. A line opening with `#` that names a decision from
  DEC-406 on in any other spelling fails, and after DEC-406's entry every
  level one or two heading is an exact entry heading whose id, from DEC-406
  on, no earlier entry holds: unused, not ascending, since a merge from the
  second machine may append a lower free id. DEC-440 to DEC-445 are the only
  exceptions to the short form (DEC-446 (4)).

A sentence ends at `.`, `!` or `?` followed by white space and a character
that is not a lower-case letter. Each code span reads as one capitalised word,
and `e.g.`, `i.e.`, `cf.`, `vs.` and `viz.` end no sentence; so a decimal, a
file name or an id such as `DEC-409 (4)` ends none. Each rule is first shown
red on planted text beside its green twin.

It does not hold the `Decision:` field's "by whom" or its length, the length
of the one sentence, anything in `status.md` beyond the close section, any
decision before DEC-406 (an id used twice there among them), or a second
sentence that starts with a lower-case word. Nor does it hold how a manual
paragraph changes: S434 proposes that a paragraph a change makes stale is
rewritten in place, never followed by a "since S<nnn>" paragraph. That is a
proposal, put to the owner in S437's second group; no decision rules it, and
the test checks nothing of it.

**`test_register`**, `tests/test_register.py` (S438), holds
`adocs/register.md`, the register of the decisions and the step ids (DEC-409
(4)), byte for byte to what `tools/register.py` writes from the tree's
`adocs/decisions.md` and step files. Per decision it lists the id, date,
title, tags and a state read only from explicit marks outside a `Rejected:`
field: a row of the VOID table, a `**VOID` banner, a `Supersedes:` field,
"superseded by DEC-n", "amends DEC-n", and, read as amended, "supersedes
DEC-n", "DEC-n as amended by DEC-m" and "DEC-n is amended". Per step id it
lists the directory or `no file`, the goal and the date the `done:` stamp
opens with. The widths and anomalies are in the script's docstring, the 25 ids
with no file at `2f87467` in its `RETIRED`. The register is regenerated by
hand in every commit that changes `adocs/decisions.md` or adds, moves or edits
a step file; the test's red prints the command. It reads the working tree,
not git, so it runs before staging, from the repository root:

```bash
python3 -B tools/register.py           # writes adocs/register.md, says what it wrote
python3 -B tools/register.py --check   # writes nothing; exit 1 if the copy is stale
```

When a merge of the two machines' work conflicts in `adocs/register.md`, take
either side and regenerate it; never merge it by hand.

### Mate safety: five instruments, and none of them substitutes for another

Pruning that hides a mate is this engine's recurring bug — null move pruning hid
a mate in 2 by reducing to depth 0, late move reduction reduced the mating move
at the root, and reverse futility can return a static score at a node whose true
value is "mated". All three were caught by a mate test and none by a benchmark
or an SPRT. S145 rebuilt what that test is.

**1. The constructed set.** `adocs/data/S145_mate_set.tsv`, asserted by
`tests/test_engine.cpp`'s `engine: mate safety` suite in the fast suite.

```bash
~/.venv/chess/bin/python adocs/data/S145_mate_set.py verify    # both oracles, from scratch
~/.venv/chess/bin/python adocs/data/S145_mate_set.py generate  # rebuild the whole file
~/.venv/chess/bin/python adocs/data/S145_mate_set.py generate --only knight,backrank
~/.venv/chess/bin/python adocs/data/S145_mate_set.py emit-cpp  # the table the test holds
```

```bash
python3 adocs/data/S155_motif_census.py                        # what varies across the 48, and what does not
python3 adocs/data/S155_motif_census.py --moves                # and what the generator says can move there
```

Every row is a forced mate proved twice and by neither chesso: an exhaustive
AND/OR enumeration over `python-chess`, iterative-deepening in the *distance* so
the answer is exact and not an upper bound, and `stockfish` at a node limit.
Stockfish only ever proposes — a candidate it calls a mate in four and the
enumeration calls a mate in three is reported and the enumeration wins.

**Which is why a plain `generate` is not how a motif is added, and `--only` is.**
The proposer is version-bound and the proof is not. Re-running family `shift0`
here against stockfish `dev-20260803-762dd1da` returned 6 of its 8 tracked rows
and two different ones — same seed, same placements, same enumeration, a
different verdict at 150000 nodes, so a different slice of placements ever
reached the proof. Both slices are sound and the difference is not a defect;
what it means is that a full regeneration on a machine whose stockfish differs
silently *replaces* positions rather than adding to them. `--only` regenerates
the families it names and carries every other row through unchanged, and
`verify` is what re-proves the file end to end — it needs no agreement from
stockfish to do it (S168, 2026-09-01).

**Broad in mate distance, narrower in shape, and the shape is counted.** The
census above reported one motif over S145's 48 — two material signatures, each
the colour mirror of the other, and a lone queen as the mating force in 48 of
48. Over the 82 rows the file carries since 2026-09-01 it reports **five
material signatures and three mating forces: a queen in 48, a lone rook in 32,
two knights in 2**, with leads 760, 1160 and 1020. S168 added families and
replaced none.

**Two of S168's findings are worth more than its rows.** A king and two knights
does not give a knight mate by construction — a knight standing beside a wall
pawn unfreezes it and the freed pawn queens with check, which is how twelve of
the first fourteen knight positions came out as pawn mates. The generator
enforces the mating piece now (`mates_with`), and refuses any candidate whose
line offers a promotion; under that rule three of the four knight families
accept nothing and the fourth accepts two, so an all-quiet knight mate is rare
and the count says so. And the rook families are named for their force, not for
a geometry: the mate lands on the mated side's own back rank in 13 of 32.

What the gate still cannot catch is explicit: **no knight mate deeper than a
mate in two, no smothered mate, no king hunt, no open-line mate or line-opening
sacrifice, no promotion mate, and no position with a realistic material
balance.** The promotion clause is the generator's count and not an eyeball:
over the 82 roots and the 186 guarded defender nodes it emits 1981 legal moves,
of which **2 are pawn moves and 0 are promotions**. A pruning rule that hides a
mate in one of those shapes passes the suite (S155, S168, 2026-09-01).

Two properties make each row bite, and the test asserts both before searching
anything. The defender is **materially ahead**, so its static score is high
where its true value is lost — the shape no game position offers, which is why
the set is built. And the mating side's moves are **quiet** everywhere except
the mate itself, so the defender nodes are not in check and reverse futility is
actually allowed to fire at them. Mate distances two to five put those nodes at
plies 1, 3, 5 and 7.

Asserted through the engine's own `iterative_deepening_search`, not through
`search()` at one depth. That is the part the old three-position gate got wrong:
a cold-table call at exactly `2m - 1` cannot tell a mate that is *gone* from a
mate that is one iteration *late*, and postponement is what a removed guard
actually causes.

**What it asserts is not "every mate is found", because that is not true.** The
82 positions on the shipping build at depth `2m - 1 + 8`:

| distance | exact at the final iteration | delay |
|---|---|---|
| mate in 2 | 26 of 26 | 0 |
| mate in 3 | 12 of 24 | up to 7 |
| mate in 4 | 2 of 16 | up to 7 |
| mate in 5 | 0 of 16 | — |

Re-taken 2026-10-01 by S250 at `3f7acd3`,
`python3 adocs/data/S154_floor_margin_sweep.py floor`, the `RfpMinPly=3` row.
S148 took it 2026-09-08 over the whole set --
`adocs/data/S148_rfp_ceiling_sweep.log`, the `RfpMaxDepth=15` row, which read
mates in three up to delay 8 and 1 of 16 mates in four at up to 4 -- where the
figures before it were S154's over the 48 rows the set held before S168. With
reverse futility switched off entirely it is 70 of 82, not 82, so no setting
makes the strong claim true. **The gap between those two numbers has a price
now**: S148 swept the ceiling over all sixteen values and ran the elbow, 4,
against the shipping 15 at 8+0.08 -- 52 of 82 against 39, deep classes 7 and 1
against 1 and 0 -- and 4 lost at nElo -7.31 +/- 5.60 over 14808 games, H0
accepted against `{-5, 0}`. So the missing mates are what the pruning costs and
the trade was declined on the games, DEC-158. What is asserted is three things
instead: **no mate score for the side being mated and none closer than the
proved minimum** — both provably false claims, measured 0 and 0 over twelve
reverse-futility settings; **every mate in two at the first iteration that can
hold it**, which is the assertion that fences the tuner and goes red the moment
the ply floor drops below 3 (below 2 before razoring read it, S251); and **a
floor of 11 on the mate in three count**, placed strictly between the shipping 12 and the 7 the removed guard produces
(10 when S168 placed it; S250 re-read 7 on 2026-10-01).
The mate in four and five counts are printed by the test as a `MESSAGE` rather
than asserted, because a floor of zero asserts nothing. Observed red under a
stated mutation: `RFP_MIN_PLY` 3 → 1 fails the mate-in-two timing at iteration 5
against 3, and the floor at `REQUIRE( 7 >= 11 )` (`REQUIRE( 10 >= 11 )` when
first observed; S250 re-observed it with
`python3 adocs/data/S154_floor_margin_sweep.py red`).

The floor was 8 over S145's 48 positions and this paragraph said so until S192.
S168 enlarged the set to 82 the same day S154 re-derived the 8, which moved both
ends -- 12 shipping against 10 weakened -- so the number in `tests/test_engine.cpp`
has been 11 since 2026-09-01 and the prose was a month stale
(`adocs/data/S168_floor_sweep.log`).

**The mate-in-two clause is stronger than a count and the difference is seven
positions.** It asks that the mate be found *and* that `first_exact` be
`2m - 1`. At `RfpMinPly` 1 the set reads 13 of 16 found but only **9 of 16 on
time**, so the sweep logs' "13 of 16" understates what goes red. S145's log
carries a header saying so; `adocs/data/S154_floor_margin_sweep.log` has the
measurement and the gate's own seven failures by name.

**The floor is re-derived whenever either end of it moves, never re-read**
(DEC-116). 7 was placed between 8 and 6 by S145 and stopped separating on
2026-08-23 when S165 lifted both ends to 9 and 7 — `7 >= 7` is green, so for
nine days the line could not fail for the reason it exists. What the claim
beside it asserts is now measured: over the seventeen commits that touched
`src/` since the floor was placed, and over nine table sizes from 1 MB to
256 MB, **0 positions change verdict**; one ply of the guard itself moves five.

```bash
python3 adocs/data/S154_floor_margin_sweep.py hash   # the noise floor: resize the table, change nothing else
python3 adocs/data/S154_floor_margin_sweep.py refs   # the realised drift, one build per commit
python3 adocs/data/S154_floor_margin_sweep.py floor  # the RfpMinPly table, bound relaxed in a worktree
python3 adocs/data/S154_floor_margin_sweep.py slack  # what the depth window costs and what it buys
python3 adocs/data/S154_floor_margin_sweep.py red    # rebuild the gate with the guard weakened; it must fail
```

`MATE_DEPTH_SLACK` is a cost budget and not a margin: at slack 12 the shipping
guard and the removed one both find 10 of 16, so the separation is gone
entirely, and the pass costs 4.1 s against 0.7 s. The mate-in-three count reads
lateness under a fixed window; the mate-in-two clause is the one that does not
depend on the window at all.

**2. The mined breadth set.** `adocs/data/S145_mined_set.tsv`, one position per
game from `.spsa/S085/games.pgn`, labelled by stockfish, **scored as a count
with a floor and never per position**. In the fast suite as `test_mate_breadth`
since S156; before that it was data nothing read
(`2026-08-21_adversarial-F08`).

```bash
./build/tests/test_mate_breadth                                  # the gate
~/.venv/chess/bin/python adocs/data/S145_mined_set.py mine  --games 6000
~/.venv/chess/bin/python adocs/data/S145_mined_set.py score --depth 10
```

The scoring rule is the whole point. A search is allowed to miss any particular
deep mate, so a suite that forbids it is a suite that gets switched off — two of
the seventeen engines S145 surveyed wrote exact mate-distance tests, watched
their own pruning break them, and disabled the tests rather than the pruning. A
count with a floor is a claim a search can keep.

318 positions, mate in 1 to 10. The gate reads the tracked TSV, drives every
position through the engine's own iterative deepening at depth 10, and asserts
two things: **at least 145 at the exact distance stockfish labelled, and zero
mate scores with the wrong sign**. The wrong-sign count is not a floor — a mate
claimed for the side being mated is a defect at any total.

Where 145 comes from, re-measured by S250 at `3f7acd3` on the machine
`.moltke.local.md` describes, depth 10, `Hash` at its default 16:

| `RfpMinPly` | exact | right sign | wrong sign |
|---|---|---|---|
| 3, ships | 146 | 149 | 0 |
| 2 | 146 | 150 | 0 |
| 1 | 143 | 145 | 0 |
| 0 | 143 | 145 | 0 |

145 sits strictly between what ships and what the weakened guard gives, which
is the property that matters: it goes red when the guard goes and not when the
tree shifts under it. S145 placed 143 on 146 against 139 and S156 kept it on
145 against 141; by S249 the weakened end had risen to 143, the floor itself,
and the gate built at the weakened default went green. S250 raised the floor to
145 on the same rule: a gap of 3 cannot be split evenly, and the spare point
went above the weakened end because that is the end that has been moving. Note
what this set can and cannot separate: it sees the difference
between a floor of 1 and a floor of 2, and it cannot tell 2 from 3.

**Reproducing that table needs a patched tree, and the reason is S142.** It
narrowed `RfpMinPly`'s minimum to 2, and S251 to 3, so `setoption name
RfpMinPly value 1` (or 2) is out of range, is ignored, and leaves the engine at its default — a sweep that
does not notice reads a flat null and is wrong. `adocs/data/S156_mined_floor_sweep.py`
builds a throwaway git worktree, relaxes the bound there, sweeps, then rebuilds
the gate with the weakened value as its compiled-in *default* and runs it to
observe the red. The tracked tree is never edited.

```bash
python3 adocs/data/S156_mined_floor_sweep.py --floor 158  # sweep and observe red
python3 adocs/data/S156_mined_floor_sweep.py --depth 8  # the cheaper reading
```

**It costs 18.28 s in Release**, measured directly on that machine, against
28.50 s for the whole fast label before it — the largest single test in the
gate, and its own binary for that reason, so the ctest output says where the
time went. Depth is what it buys: the same 318 positions cost about 3 s at
depth 8 and separate *wider* there, 113 against 101. Depth 10 is what the floor
was placed at and what the owner chose to assert (2026-09-01), so that is what
ships. Debug is another matter entirely — see the timeout note in
`tests/CMakeLists.txt`.

**3. `-check-mate-pvs`, on every SPRT since S145.** `fastchess.sh` passes it. It
verifies that every `info` line carrying a mate score has a principal variation
of the right length ending in checkmate, over every position both engines
actually meet — tens of thousands a night against the couple of dozen a
constructed set can hold. It costs nothing and needs no position file.

It is a **consistency** check and not a mate-finding one: it is silent about a
mate the engine never reported, which is precisely the failure reverse futility
causes, and that is what instrument 1 is for. Two steps have driven its count
down and neither reached silence, so **read a count and not a silent log**:

| build | `Incomplete mating PV` lines | distinct searches | over |
|---|---|---|---|
| before S147 | 138 | -- | 3000 games |
| S147 | 10, later measured 12 | 3 | 3000 games each |
| S170 | **5** | **1** | 3000 games |
| S171 | **8** | **1** | 3000 games, workstation; `457e355` **0** from **0** beside it |

S147 (2026-09-02) removed the truncation of a line the search had just proved.
S170 the same day removed three more ways a **true** mate score lost its line --
a score inherited across searches, a proof this search made and overwrote, and
a score printed beside a line from another iteration. The five that were left
were read at the time as a wrong mate distance; **S171 measured that reading and
it is wrong (DEC-127)**. The distance is deliverable -- the 18-ply line exists
and the same replay at `Hash=256` prints it -- and what failed was the walk,
stalled five plies from the mate on one missing slot. `certified_mate_move()`
now fills such a hole from the children of the position whose entry is gone.

**The standing figure is 8 lines from 1 search in 3000 games**, taken on the
Linux workstation on 2026-09-07 -- `REF=457e355 ./fastchess.sh --fast`, 1 h 17 m
49 s, 0 time forfeits, Elo +3.24 +/- 8.91 between two INV-6 identical builds.
`457e355` produced **0** in the same match. Read a count against 8, and anything
materially above it has found something new.

The 8-against-0 split is which side met the position, not a difference between
the builds: the same case replayed against both binaries produces three
byte-identical short lines. **What the 8 are, and why they are not closed.**
One search whose `mate 6` is the position's true distance -- `stockfish` gives
`#+6` at depth 20 and 30 -- read off the table at depth 3 on 1224 nodes, too
shallow to build the 11 plies it owes, whose line continues in the table into a
chain proving `mate 8`; both lookups in `complete_mate_pv()` are keyed on the
distance still owed and both refuse. No completion walk can close it, S171's
`excludes` forbade every other route, and **S202** owns the class. DEC-150.

**S202 corrected that reading from the code and closed part of the class
(DEC-251).** Only two of the walk's lookups are keyed on distance. The table's
own `best_move` is not, and the walk took it from any entry, bounds included. On
`fe5d3b3`, over the S170 grid, 30 of 33 short lines were walks that followed
bound entries' moves either to a checkmate two to four plies early or to the claimed
length without a mate, and DEC-122's gate refused each one. Two fixes followed,
both reporting only and both INV-6 identical:

- `complete_mate_pv()` now takes a move certified at the distance still owed
  before a bound entry's move: the entry's own move when the entry is exact at
  that distance, otherwise a certified child.
- An aborted iteration's line that cannot be completed against the last
  completed score gives way to the last completed line when both start with
  the move played. That is S170's third cause, and it is what
  `F_mate6_inherited_no_line` showed at its own cell on `fe5d3b3`; since S294
  it is guarded by `test_mate_pv`'s cold-table cell, F's cell no longer
  reaching it. Since S295 the same holds for a line the walk leaves at or past
  the distance without a checkmate there, which until then was printed as it
  was (`adocs/data/S294_aborted_long_line.txt`), and such a line with no
  completed line to give way to -- another first move, or a completed line
  that does not reach its own mate -- is cut to one ply under the distance.

Over the same grid the two fixes take 33 short lines to 19, with the mate-line
count unmoved at 873. The census that replaces the standing 8 is
`adocs/data/S202_census.sh`. Until it runs, 8 stays the figure a count is read
against.

The census carries across machines where a timing does not: both engines play
in the same run, so the reference's count is measured beside the candidate's
and nothing is read from a figure taken elsewhere (DEC-049 untouched). The
earlier 5 is the MacBook's and stays attributed to it.

The reproducible half of the same property is `test_mate_pv`, in the fast label
since S147: every `info` line carrying a mate score over both S145 sets, 707 of
them at depth 8 at S296 (705 on its parent; `adocs/data/S296_goldens.txt`
section 8), 699 at S101's candidate (`adocs/data/S101_goldens.txt`) and 699 at S122's, 177 and 522 (`adocs/data/S122_goldens.txt`), asserted for length and for ending on checkmate -- and since
S294 one node-limited cell that ends inside an iteration, the guard of S202's
aborted-line fallback (a golden in "Goldens: named, scripted, re-derived"
below; S295 added a second, for an aborted line already past its distance and
not mate there, and S296 retired it with the short mate it rested on), and
two cases on
constructed lines for the branches no search measured reaches: the aborted
path's line choice, and the cut `search()` makes on a completed line at or
past its distance that is not mate there. The two are complementary and
neither replaces the other — this one names the FEN and the depth and runs in
the completion gate,
`-check-mate-pvs` sees the positions two engines actually meet.

**When a count comes back above the standing figure**, the question is which
table entry produced the score, and no cold search can answer it — a mate
reported in a game comes out of entries earlier searches of that game wrote.
`build/tools/mate_trace` is what asks:

```
build/tools/mate_trace --fen '<root fen>' --moves '<the game, uci>' \
    --start 40 --stride 2 --warm 'nodes 1500000' --final 'depth 11' \
    --line '<the pv it reported>' --needed 18
```

**`--stride 2`, and it is not optional. DEC-151.** A game gives one engine only
the positions *it* moves from — it never searches the ones its opponent moved
from — so searching every ply builds a table no game produces. S171's case was
read back from its census log three times at stride 1 and came up clean each
time; it reproduces at stride 2 on the first attempt. `adocs/data/S170_replay.py`
takes the same stride, from the `stride` column of `adocs/data/S170_cases.tsv`
or from `--stride-override`. Rows A to E of that file are stride 1, the shape
they were found in.

It replays the game through the real UCI layer — one process, one table, the
shape `adocs/data/S170_replay.py` uses — and then walks the reported line over a
board of its own, printing for each position the entry behind it: the score as
stored, the score a reader at that distance from the root sees, the mate
distance, the depth, the node type and the generation that wrote it. Past the
line it follows the table's own best move, which is the walk
`complete_mate_pv()` makes, so it stops where that walk stops; at a stall it
prints every legal move and what the table holds one ply on, which is what says
whether the hole is one a lookahead can fill. Nothing it does searches a node or
writes an entry. `fastchess` prints the `Position;` and `Moves;` lines beside
each warning, which is where its `--fen` and `--moves` come from. S171.

**4. The defender-side set.** `adocs/data/S165_defender_set.tsv`, swept by
`adocs/data/S165_nmp_defender_sweep.py`. Instruments 1 and 2 both ask "does the
engine find this mate", with the engine as the attacker. A guard on a mate
*bound* is not reachable from there: `beta <= -MATE_MIN` happens where the
engine is the side **being** mated, and that is what S165 needed and could not
get from either set.

```bash
cmake --build build-tune -j12
~/.venv/chess/bin/python adocs/data/S165_nmp_defender_sweep.py generate   # re-prove the set
~/.venv/chess/bin/python adocs/data/S165_nmp_defender_sweep.py sweep build-tune/src/chesso
```

The positions are not new — they are instrument 1's own `defender_nodes`
column, the mating line at plies 1, 3, 5, 7. What is new is that each one's
distance is **proved here rather than computed from the root's**, and the reason
is a trap worth naming: `representative_line()` walks the attacker's first quiet
mating move and the defender's **first legal reply**, not the reply that holds
out longest, so `root_distance - (ply + 1) / 2` is wrong on **3 of the 104
nodes**. Each distance is the smallest k with instrument 1's own
`_and_mate(node, 2k)` true, iterative in k so every shorter distance is refuted,
and stockfish at 4000000 nodes agrees on **104 of 104**.

**A mate in k against the side to move is 2k plies, not `2k - 1`** — k defender
moves and k attacker moves. `2k - 1` is the attacker-side formula, and using it
here reads every node as one mate further away than it is; the first version of
this sweep did, and reported 28 spurious `short` results before the arithmetic
was checked against the enumeration.

Reported per proved distance in instrument 1's sweep's shape. **Since S292**,
104 nodes at depth `2k + 8`: **82 of 104 exact**, m1 50/50 at delay 0, m2
31/31, m3 1/15, m4 0/8, `short 0` and `sign 0`; on the tree before it,
`4a3a0e5`'s engine, 77, m2 25/31 and m3 2/15 -- the narrowed null-move guard
gains six mates in two and loses one mate in three here, as S289's did
(`adocs/data/S292_goldens.txt`, `adocs/data/S289_defender_sweep.txt`). S165's
own figures, at `aa8c077`: 82 of 104, m2 29/31, m3 3/15, m4 0/8, and without
its guard 80, m2 28/31 and m3 2/15 — so it separated two mates, which is what
a 104-node set at that strength could resolve and not more.

**Read twice more since S292**, for the null move's table guard: no pass at a
node whose table entry is an upper bound (or exact) inside the mated band
written by a node that searched every legal move (the entry's
`no_move_skipped`), because that search found the side to move mated by every
move it has, and a pass that fails high there is the comparison verified
null-move pruning reads as a zugzwang. S289's guard read every such bound,
including those of nodes where a shallow-depth rule had skipped moves, and read
H0 (DEC-309); 98 to 99 % of its firings were on those, and the hidden mates on
none (`adocs/data/S292_cost.txt`). `tests/test_search.cpp`'s `a node a whole
search found mated makes no null move` drives all 104 rows seven times -- no
entry, a whole search's mated upper bound and exact score at depth 1, the same
upper bound from a search that skipped a move, the score as a lower bound, an
upper bound and an exact score outside the band -- and only the second and
third may stop the pass; `a node that skips a move says so in its entry` holds
the byte's write. `tests/test_engine.cpp`'s `a root mated in two reports the
mate even where its node could pass` is the half the paragraph above says this
one cannot see, mate *finding*: through `[go]` at `4 + MATE_DEPTH_SLACK`
iterations, from the file's 31 rows mated in two, every one reporting `mate -2`
at the last iteration. Without the guard six of the 31 never do -- the reduced
search found the node mated, the re-search passed and the pass failed high
(`adocs/data/S289_trace.txt`, `adocs/data/S292_red.log`). The 31 is a golden,
re-derived with `awk -F'\t' '!/^#/ && $2 == 2' adocs/data/S165_defender_set.tsv
| wc -l`; `adocs/data/S289_oracle.py` re-proves those rows and has stockfish
corroborate them.

**Read once more since S293**, for reverse futility's own table guard: no
reverse futility at a node whose entry is that same whole search's mated upper
bound or exact score. The rule is the null move's observation without the null
move ("a special case of null move pruning without explicitly making one", the
Chess Programming Wiki's "Reverse Futility Pruning"), and the search behind the
entry is the best move's value that observation presumes (David-Tabibi and
Netanyahu 2002). `tests/test_search.cpp`'s `reverse futility does not fire at a
node a whole search found mated` drives all 104 rows seven times, at the row's
own ply or `RfpMinPly` where the row's is shallower, at depth 3 against seeds at
depth 2 and a beta the static score less the margin clears by equality -- the
same seven seeds, the two outside the band at the static score so S234's
estimate leaves the margin's number where it is -- and only the second and
third may stop the cut; without the guard both are red on every row
(`adocs/data/S293_red.log`). S291 counted the shape 90 times over the four mate
sets and never over 11503 ordinary-play positions at depth 10. The guard costs
mined row 171's mate in 5 at depth 10, traced to reverse futility at another
node of the changed tree, one with no table entry: DEC-158's price, not the
guard (`adocs/data/S293_row171.txt`).

**And a rule beside them since S296**, on the store those guards read: a node
at which a shallow-depth rule skipped a move and every move it searched came
back mated stores and returns its own alpha, not that mated best -- the
skipped moves were skipped on the premise that each scores no better than
alpha, which bounds the node by alpha and by nothing lower (DEC-318's form
(a)). Before it such a node's bound reached the root through the table as a
mate one move shorter than the position's (S145 mined line 168, `mate 4` at
depth 8 against mate in 5; `adocs/data/S295_trace.txt`). `tests/test_search.cpp`'s
`a node that skipped moves claims no mate it did not search` drives that
node, ply 5 of the traced line on a wiped table: it first establishes through
the engine's generator that exactly two replies, g2g3 and g2g4, escape mate in
one, then requires that the probed node skipped both and that its loop's best
is mated (the probe's `loop_best`), and asserts the return and the stored
bound are the window's alpha, not mated (`adocs/data/S296_red.log`). This
section's sweep reads 85 of 104 on S296's tree and on its parent alike (m1
50/50, m2 31/31, m3 3/15, m4 1/8; the mates in two at delay 6 against 4), so
the 82 quoted above is S292's and no longer the parent's either
(`adocs/data/S296_goldens.txt`). The rule costs S145 root 76's mate in 5
through depth 21, to the null move and reverse futility where the rule does
not fire (`adocs/data/S296_root76.txt`).

**Measuring the guard itself.** `adocs/data/S145_rfp_sweep.py` sweeps
`RfpMinPly` and `RfpMaxDepth` against both sets on the tune build, one axis at a
time with the other held at its shipping value, because S145 measured that the
two substitute for each other and a sweep that moves both attributes nothing.

```bash
cmake --build build-tune -j12
~/.venv/chess/bin/python adocs/data/S145_rfp_sweep.py both --mined
```

It reports `exact`, `delay`, `short` and `sign` per setting **and per mate
distance**, because the answer turned out to be almost entirely a function of
the distance. `delay` — iterations between `2m - 1` and the first iteration that
reports the mate — is the reading a fixed-depth call cannot produce. `short` and
`sign` are the two columns that are defects at any count rather than strength
readings, and both are 0 everywhere so far. The output is kept at
`adocs/data/S145_rfp_sweep.log`.

**The floor sweep now stops at 3**, because S142 made 2 `RfpMinPly`'s declared
minimum on this sweep's own evidence, S251 raised it to 3 once razoring read the
same floor, and the tune build refuses anything below it — `info string refused
[RfpMinPly] value 2, outside [3, 63]`. The script
prints the settings it dropped and why rather than ending in the python-chess
`EngineError` that a refused option raises; `adocs/data/S145_rfp_sweep.log` is
the last reading that covered 0 and 1, and getting below 3 again means relaxing
the bound in `src/search_params.hpp` and rebuilding.
`adocs/data/S156_mined_floor_sweep.py` is that relaxation automated for the
mined set — a throwaway git worktree, patched and built there, so the tracked
tree is never edited.

Two traps in running it, both hit once. **A fresh engine process per setting**,
never `configure` on a live one: python-chess sends `setoption` for what it is
given and leaves the rest alone, so a loop that reconfigures one option at a
time measures the union of every setting it has been through — that produced a
table where turning null move pruning off appeared to fix a missed mate and it
was reverse futility from the previous row. And **a node-limited stockfish is
reproducible only inside one identical call sequence**, which is why the
constructed set's `verify` mode runs one stockfish process per position at ten
times the filter's budget, and why stockfish there corroborates rather than
decides: it reports no mate on 1 of the 48 and a longer mate on another, both
re-proved by enumeration, because a frozen defending army is a position class
its network scores badly wrong.

**5. The defender fixture, in the fast suite.** The same 104 nodes as
instrument 4, read by `tests/test_search.cpp`'s
`search: pruning and reduction guards` suite through `CHESSO_SOURCE_DIR`, and
that is the whole of the difference: instrument 4 is a sweep you run, this one
is a gate that runs itself. Until S191 the file was read by nothing in `tests/`
at all.

```bash
cd tests && ../build/tests/test_search -tc='*defender*'      # the one case
cd tests && ../build/tests/test_search -ts='search: pruning and reduction guards'
```

**What it asserts.** Every row is loaded, its ply and proved distance turned
into the mated score `s = -(MATE_MAX - ply - 2 * mated_in)` and beta into
`s + 1`, which is inside the mate band by construction and asserted to be; the
node is then driven at depth 5 through `negamax_probed()` and the probe read.
**No row may make a null move, zero tolerance**, and the failure message names
the FENs that did. Each row also asserts the three conditions that would
otherwise stop the block on the wrong guard -- the node is not in check, its
`game_phase` is above zero, its ply is above zero -- so a row that stops passing
for the right reason cannot go on passing for a wrong one.

**What it cannot see.** It drives one node with a cold table and says nothing
whatever about mate *finding*: whether the engine ever reaches these positions,
whether it reports the mate, and how late. That is instrument 1's question and
instruments 2 and 4 read it at breadth. This one holds a single guard --
`beta > -MATE_MIN` on the null-move block, S165's -- against removal, which is
the thing all four of the others together caught only through
`test_mate_carry`'s per-game floor (2026-09-04_test_review-F02).

**The row count 104 is a golden** (DEC-142), named as one at its assertion and
re-derived with `grep -vc '^#' adocs/data/S165_defender_set.tsv` -- which counts
the header row too -- or by regenerating the file with the sweep script's
`generate` mode.

The suite around it holds the other twelve guards the same way, one case each
and none of them reading the defender set: the null-move block's `!is_in_check`,
`game_phase > 0`, `prev_move != 0` and both band edges, the artefact rule that
returns beta rather than a mate a pass produced, reverse futility's
`!is_in_check`, `!is_pv`, `depth <= RfpMaxDepth` and negative band edge, and the
reduction block's `!is_capture` and `!is_check_move` plus the re-search a
reduced move that beat alpha is owed. Each was observed red under a guard-removal
mutant before it was called done; the mutants are
`adocs/data/2026-09-04_test_review/mutants.py` and `adocs/data/S191_mutants.py`.

### Stress the stale-timer disarm

`stop_search_after_ms()` arms a detached thread that raises the global stop flag
when its sleep ends, unless the search session has moved on. A move normally
ends at its soft limit, so the hard timer is still sleeping when the next `go`
arrives: stale timers are one per move of every game, not an edge case. If the
timer's session check and its store are not one decision, a timer preempted
between them kills a search it was never armed for.

```bash
taskset -c 0 tools/timer_race_stress.py ./build/src/chesso --seconds 900
```

Each iteration sends `position fen`, then `go movetime 1` — which arms a timer
and abandons it within a millisecond — then `go depth 6`, which carries no timer
of its own and must reach depth 6. A `go depth` search that reports less was
stopped by the previous iteration's timer, and the two commands land about a
millisecond apart, which is where that timer expires. `taskset -c 0` is the
point: affinity is inherited by the engine, so the timer thread and the UCI
thread share one core. 571 to 589 iterations a second measured over two
15-minute runs. Last line is `TIMER-RACE-CLEAN`, `TIMER-RACE-HIT` or
`TIMER-RACE-FAILED`, exit 0, 1 or 2. All three are terminal, so a watcher armed
on the alternation exits on a dead engine instead of waiting out its ceiling
(§12).

**The unwidened race did not fire in 513787 iterations of it against the
pre-fix build, and that is S163's recorded outcome rather than a claim about the
harness** — 15 minutes on one pinned core, 0 hits, against 530104 iterations and
0 hits on the fixed build in the same 15 minutes. At 500 µs the hit rate was
0.37 % of iterations and the real window is roughly four orders of magnitude
narrower, so 0 over half a million iterations is the expected reading on both
builds and separates nothing.

What the harness does catch is the window made observable: a scratch 500 µs
`sleep_for` between the session check and the store — widening a window that already existed, not inventing one
— produced **46 hits in 12328 iterations** before the fix and **0 in 23651**
after it, same harness, same widening. That pair is the evidence the fix rests
on; the harness is kept as the net for the narrow case. The widening is four
lines in `stop_search_after_ms()`, at the same source position on both builds,
and it is not committed:

```cpp
    if (session_id == session) {
      std::this_thread::sleep_for(std::chrono::microseconds(500));
      stop_search_signal = true;
    }
```

The widened hits report depth 5 and depth 4 rather than depth 1, because a store
500 µs late lands inside the following search instead of before its first poll.
In production the store lands at the session bump, which is where the audit's
depth-1 instant reply comes from. The widening moves *when* the store lands, not
whether.

### Goldens: named, scripted, re-derived

DEC-142, applied over `tests/` by S192. **Every golden value or floor in
`tests/` is named as a golden at its site with the command that re-derives it; a
golden is re-derived by its script whenever either end of it moves, with the
margin stated, and never re-read from a run; a golden that cannot be scripted is
a finding. Where a golden stands in for a property, the property gets its own
case so coverage survives a re-derivation.**

A golden is a number the suite asserts that was read from a measurement rather
than derived from a rule — a static score of 563, a floor of 145 mates, a node
budget of 65024. They are the suite's best detectors: the 2026-09-04
fault-injection pass killed 31 of 32 mutants and the goldens did much of the
killing. Their cost is that every legitimate change to the same code moves them
too, so each search step and each refit reddens several and someone re-derives a
number under time pressure. S145 surveyed two engines that met that by disabling
their mate tests rather than their pruning.

The chesso rule is stricter than approval testing on one point: a golden is
re-derived from a **specification or a rule**, never re-approved from a run.
`S192_anchors.py` is a second implementation of `evaluate()` written from
`src/evaluation.cpp`'s prose; a floor sits strictly between two measured ends
(DEC-116). S028 is why: an anchor copied from the thing it anchors asserts
nothing.

List every site:

```bash
grep -rn 'GOLDEN (DEC-142)' tests/
```

| site | what it pins | re-derive with |
|---|---|---|
| `test_evaluation.cpp` "each piece is worth what the tables say" | **Moved at S126**, the refit at T0's fit: pawn 107 -> 106, knight 283 -> 254, bishop 353 -> 314, rook 820 -> 777, queen 1358 -> 1347, bare kings 0 (`adocs/data/S126_goldens.txt`); **Moved at S369**, S124's mop-up shipped at P1's weights: the rook on d1 585 -> 820 and the queen on d1 1023 -> 1358, Black's king alone on e8 against two and four phase units, centre count 3 and the kings' 7; the other four unmoved. The script carries S124's model since S369, taken from part A's diff, and reproduced all ten at 97d86ff's weights first (`adocs/data/S369_goldens.txt`). **Moved at S122's candidate**, DEC-353's 1245 fit: the rook on d1 590 -> 585 and the queen on d1 1021 -> 1023, each piece bearing on e8's zone; the script models S122's family since, 10 of 10 (`adocs/data/S122_goldens.txt`). **Unmoved at S101's candidate**, the screen's 1234567 fit: no anchor holds a man any cell counts, 10 of 10 (`adocs/data/S101_goldens.txt`). 107, 283, 353, 590, 1021, 0 since S125's pawn structure family, its candidate the screen's 02567 fit, the pawn on e2 the one case with a pawn (`adocs/data/S125_goldens.txt`); 109, 283, 353, 590, 1021, 0 since S123's passed pawn family, its candidate the screen's ABC fit, the pawn on e2 the one case with a passer (`adocs/data/S123_goldens.txt`); 99, 283, 353, 590, 1021, 0 since S121's mobility table, its candidate at mask 5 (P1 and P3, folded unchanged at S121's close), each piece through its own cell (`adocs/data/S121_goldens.txt`); 99, 276, 355, 583, 984, 0 since S135's piece placement fit, the rook through the rook on an open file alone (585 at S083's weights; `adocs/data/S135_goldens.txt`); 99, 276, 355, 585, 984, 0 since S083's refit (135, 244, 325, 563, 787, 0 at S076's weights), the queen re-anchored before the paste, DEC-059's form (`.tuning/reanchor.py <fit> <out> queen -273`, DEC-307; `adocs/data/S083s_eval_only.txt`) | `python3 adocs/data/S192_anchors.py` |
| `test_search.cpp` `QUIET_ROOK_EVAL`, `QUIET_ROOK_EVAL_CHEAP` | **777 and 814 since S126** (`adocs/data/S126_goldens.txt`); **820 and 813 since S369**, mop-up being stage one (`adocs/data/S369_goldens.txt`); "quiescence stands pat on the stored score where the bound allows it" and "a substituted stand pat is stored as the bound it is" plant their bounds from it since S369, 15 above and 85 below (600 and 500 when it read 585); **585 and 578 since S122**, the cheap score unmoved, king safety being stage two (`adocs/data/S122_goldens.txt`); 590 and 578 since S121, the cheap score unmoved because mobility is stage two, both unmoved at S123, S125 and S101's candidate (no pawn, no man the threat family counts) (583 and 578 since S135, 585 and 580 since S083, 563 and 567 before), over nine cases | the same script, case "rook on d1" |
| `test_search.cpp` "a stand pat that is itself a bound is still capped" | **514 since S126**, 814 - 300, the margin moved with the refit (`adocs/data/S126_goldens.txt`); **538 since S369**, 813 - 275 (`adocs/data/S369_goldens.txt`); **303 since S122**, 578 - 275, the margin moved with the family (`adocs/data/S122_goldens.txt`); 394 since S135, unmoved at S121, S123, S125 and S101's candidate (its cheap 578 holds; 396 since S083, 383 before), the pair's cheap score less `LAZY_EVAL_MARGIN` | the same script and `src/search_params.hpp` |
| `test_search.cpp` "a side in check may not stand pat" | **271 since S126** (`adocs/data/S126_goldens.txt`); **247 since S122**, White's king facing three safe queen checks and Black's two weak squares (`adocs/data/S122_goldens.txt`); 199 since S125, unmoved at S101's candidate, Black's three phalanx pawns on its own second rank (`adocs/data/S125_goldens.txt`); 196 since S123, Black's three passers on its own second rank (`adocs/data/S123_goldens.txt`; 181 since S121, 199 since S135, 209 since S083, 198 before) | the same script, case "black in check, Re8" |
| `test_search.cpp` "a quiet evasion is a legal answer to a check" | **-679 since S126**, the leaves -699, -679, -800 and -763, Ke1-d2 the best by 20 (`adocs/data/S126_goldens.txt`); **-710 since S369**, the leaves -739, -710, -842 and -805, Ke1-d2 the best by 29, White's king alone against the rook in each (`adocs/data/S369_goldens.txt`); **-521 since S122**, the leaves -552, -521, -585 and -545, Ke1-d2 the best by 24 (`adocs/data/S122_goldens.txt`); -541 since S121, unmoved at S123, S125 and S101's candidate (the four leaves hold no pawn and no man the threat family counts), the four leaves still the four king moves standing pat (-533 since S135, -534 since S083, -505 before); the four leaves still the four king moves standing pat | the same script, `LEAVES` and `QUIESCE_IN_CHECK` |
| `test_search.cpp` "the losing side takes an available repetition" | **-628 since S126** (`adocs/data/S126_goldens.txt`); **-706 since S369**, Black's king alone on h7, centre count 5 and the kings' 1 (`adocs/data/S369_goldens.txt`); **-573 since S122**, a2's two safe rook checks on h7 (`adocs/data/S122_goldens.txt`); -603 since S121, unmoved at S123, S125 and S101's candidate (no pawn, no man the threat family counts) (-597 since S135, -599 since S083, -569 before) | the same script, case "black a rook down, Kh7" |
| `test_search.cpp` "ordering keeps the tree small" | **S126's paste reads 10287, 0.63 of c, inside the middle half, so the pair stays** (`adocs/data/S126_goldens.txt`); **S122's candidate reads 11588, 0.71 of c, inside the middle half [7270, 32512], so the pair stays** (`adocs/data/S122_goldens.txt`); 65024 and 3251, derived from 16256 -- S101's candidate reads 10467, 0.64 of it and inside the middle half, so the pair stays (`adocs/data/S101_goldens.txt`); S125's candidate reads 10306, 0.63 of it and inside the middle half, so the pair stays (`adocs/data/S125_goldens.txt`); S123's candidate reads 12104, 0.74 of it and inside the middle half, so the pair stays (`adocs/data/S123_goldens.txt`); S121's candidate reads 8367, 0.51 of it and inside the middle half, so the pair stays (`adocs/data/S121_goldens.txt`); S296's rule reads 7366 again, unmoved, so the pair stays (`adocs/data/S296_goldens.txt`); the script reads 13446 on S261's engine, `7e36271`, 0.83 of it and inside the middle half [7270, 32512], so the pair stays (S282); S083's refit reads 7783, 0.48 of it and still inside the middle half, so the pair stays (`adocs/data/S083s_first_mate.txt`); S135's piece placement fit reads 7366, 0.45 of it and 96 nodes inside the middle half's lower end, so the pair stays (`adocs/data/S135_goldens.txt`); S292 re-read it with its narrowed null-move guard and it did not move, 13446 (`adocs/data/S292_goldens.txt`); S286 re-read it with S099's correction relanded and it did not move, 13446, the case attaching no correction table (`adocs/data/S286_rows.log`); S023 verdict 1's candidate read the same 13446 and kept the pair against the old reading of it as outside, and was reverted on its H0 | `python3 adocs/data/S192_node_budget.py`; re-derive when the count leaves the middle half of the band, `[c / sqrt 5, c x sqrt 4]` around the count `c` the pair was derived from, half of the factor from `c` to either end -- [7270, 32512] for this pair; a pair not `[c // 5, 4c]` of one count was not derived by the script and reads OUTSIDE, so re-derive it by the two ratios (S282; until then the script read the band's own quartiles, which start above the count a band is derived from). Re-derived 2026-09-20 on S231's reverted tree, the first time the script was run rather than the band read by eye. It fired on the old quartiles: every count read against the pair it replaces, 69804 and 3490 from 17451 at S091 -- 17451 at S091 itself, 17332 and 17321 at S222, 16256 and 16246 at S231 -- sat below its quartiles, [20068, 53226], and inside its middle half, [7805, 34902], where the two step files that recorded the trigger as not fired had it. The re-derivation was done correctly, 65024 and 3251 from 16256 by the two ratios, which is what DEC-142 asks when either end moves; but by the middle half, the trigger that governs since S282, it would not have fired. S022's first verdict re-derived it on its candidate to 509368 and 25468, from a count of 127342 with S015's exchange gate deleted, and its H0 put this pair back with the gate, a revert and not a re-derivation: the count was 20427 again, inside the pair's middle half by both readings, [18694, 49581] and [7270, 32512] |
| `test_search.cpp` "a search fills the ordering tables", its depth | **8 since S126**: depth 8 fills 4 second slots and duplicates 1, S149's guard none at 6 to 12 (`adocs/data/S126_goldens.txt`); **9 since S122**, a golden from then: the lowest depth from 8 at which the shipped library duplicates a second killer slot and S149's guard on the shift none; at S122's candidate depth 8 filled 4 slots and duplicated none, depth 9 fills 6 and duplicates 4 (3 of 6 at the parent), the guard none at 6 to 12 (`adocs/data/S122_goldens.txt`) | `adocs/data/S122_killer_slots.cpp`, built per its header, against the shipped library and the guard's |
| `test_mate_carry.cpp` `short_line_ceiling` | **S126 added its grid to the command and moved none** (`adocs/data/S126_sweep_s170.txt`, 108 cells, 1552 mate lines, 11 short; it alone 0, 3, 0, 0, 0, 0); its budgets, A 500000, C 500000, D 2000000, in `adocs/data/S170_cases.tsv`; **S122 added its grid to the command and moved none** (`adocs/data/S122_sweep_s170.txt`, 108 cells, 1504 mate lines, 14 short; it alone 1, 3, 1, 0, 3, 1); its budgets, A 300000, C 100000, F 300000, applied by DEC-299, D silent at stride 1 in every cell (`adocs/data/S122_goldens.txt`); 2, **13**, 4, 1, **3**, 3 — **S101 added its grid to the command** (`adocs/data/S101_sweep_s170.txt`, its candidate the screen's 1234567 fit, uncommitted on `c2f2025`) and re-derived the budgets by the tracked picker, A 1000000 → 100000, D 1500000 → 1000000 and F 500000 → 100000, B, C and E unmoved; over the twelve grids the script answers 2, 13, 4, 1, 3, 3, E's one rise, 2 → 3, inside DEC-299's +2. `EXACT_FLOOR` fell on that candidate, so both were read and held for the owner's ruling (DEC-334 (3)), and they land with 157 on S101's H1 (DEC-343), standing only with S101's family (`adocs/data/S101_goldens.txt`). Before S101 the same six with E 2 — **S125 added its grid to the command** (`adocs/data/S125_sweep_s170.txt`, its candidate the screen's 02567 fit, uncommitted on `f08d9db`) and re-derived the budgets by the tracked picker, A 1200000 → 1000000, C 1200000 → 1000000 and F 100000 → 500000, B, D and E unmoved; over the eleven grids the script answers 2, 13, 4, 1, 2, 3, none moving, both mate floors holding, so DEC-299's guard is met and the budgets stand only with S125's family (`adocs/data/S125_goldens.txt`). Before S125 the same six — **S123 added its grid to the command** (`adocs/data/S123_sweep_s170.txt`, its candidate the screen's ABC fit, uncommitted on `1a231dd`) and re-derived the budgets by the tracked picker, A 1000000 → 1200000, C 500000 → 1200000, E 100000 → 300000 and F 300000 → 100000, B and D unmoved; over the ten grids the script answers 2, 13, 4, 1, 2, 3, none moving, both mate floors holding, so DEC-299's guard is met and the budgets stand only with S123's family (`adocs/data/S123_goldens.txt`). Before S123 the same six — **S121 added its grid to the command** (`adocs/data/S121_sweep_s170.txt`, its candidate at mask 5, P1 and P3, uncommitted on `12cab3c` and folded unchanged at S121's close) and re-derived the budgets by the tracked picker, A 500000 → 1000000, C 1500000 → 500000, D 4000000 → 1500000 and E 300000 → 100000, B and F unmoved; over the nine grids the script answers 2, 13, 4, 1, 2, 3, **B 6 → 13, a rise of 7 past DEC-299's guard**, both mate floors holding, so B's ceiling and the budgets are carried by **DEC-327 and accepted by the owner on S121's H1, DEC-328**; B's one cell (stride 1, 1200000 nodes, 13 short of 64) is attributed by tool in `adocs/data/S121_case_b.txt` (`adocs/data/S121_goldens.txt`). Before S121 2, 6, 4, **1**, **2**, 3 — **S296 added its grid to the command** (`adocs/data/S296_sweep_s170.txt`, its rule at a mated fail-low after a skipped move, on fixture `c3ed9cd`, `b477459` plus the rule) and re-derived the budgets by the tracked picker, A 300000 → 500000 and C 500000 → 1500000, B, D, E and F unmoved; over the eight grids the script answers 2, 6, 4, 1, 2, 3, none moving, both mate floors holding or rising (`adocs/data/S296_goldens.txt`), so the budgets stand only with S296's rule. Before S296 the same six — **S135 added its grid to the command** (`adocs/data/S135_sweep_s170.txt`, its piece placement fit on `62aa1b9`) and re-derived the budgets by the tracked picker, A 1000000 → 300000, C 1000000 → 500000, E 500000 → 300000 and F 100000 → 300000, B and D unmoved; over the seven grids the script answers 2, 6, 4, 1, 2, 3, D 0 → 1 and E 1 → 2, a rise of 1 each inside DEC-299's guard, both mate floors holding (`adocs/data/S135_goldens.txt`), so they stand only with S135's fit. Before S135 2, 6, 4, 0, 1, 3 — **S083 added its grid to the command** (`adocs/data/S083s_sweep_s170.txt`, its refit with the queen re-anchored, on `e972bd4`) and re-derived the budgets by the rule, C 1500000 → 1000000, D 500000 → 4000000, E 300000 → 500000 and F 300000 → 100000, A and B unmoved; over the six grids the script answers 2, 6, 4, 0, 1, 3, B 5 → 6 and F 2 → 3, a rise of 1 each inside DEC-299's +2, applied by DEC-307 (3) with `EXACT_FLOOR` fallen and left red, so they stand only with S083's refit (`adocs/data/S083s_ceilings.txt`; its first re-landing, on `cd50178`'s reverted tree, read F 2 → 3 alone, `adocs/data/S083r_ceilings.txt`). Before S083 2, 5, 4, 0, 1, 2 — **S293 added its grid to the command** (`adocs/data/S293_sweep_s170.txt`, reverse futility's table guard) and re-derived the budgets by the rule, C 500000 → 1500000 and the rest unmoved, the parent's grid being S292's cell for cell; over the five grids the script answers 2, 5, 4, 0, 1, 2, no ceiling moving, both mate floors held (`adocs/data/S293_goldens.txt`). **S292 added its grid to the command** (`adocs/data/S292_sweep_s170.txt`, the null move's table guard narrowed to a whole search's bound) and re-derived the budgets by the rule, C 1200000 → 500000 and the rest unmoved, the parent's grid being S286's cell for cell; over the four grids the script answers 2, 5, 4, 0, 1, 2, no ceiling moving, both mate floors held (`adocs/data/S292_goldens.txt`). **S286 added its grid to the command** (`adocs/data/S286_sweep_s170.txt`, S099's pawn correction relanded) and re-derived the budgets by the rule (C 1200000, D 500000, F 300000, the rest unmoved); over the three grids the script answers 2, 5, 4, 0, 1, 2: A 0 → 2, E 0 → 1 and F 1 → 2 by DEC-295, in S286's commit only, both mate floors having held or risen. Before S286 0, 5, 4, 0, 0, **1** — **S261 added its grid to the command** (`adocs/data/S261_sweep_s170.txt`, the lane's vector) and re-derived the budgets in `adocs/data/S170_cases.tsv` (A 1000000, C 2000000, E 300000); over both grids the script answers 0, 5, 4, 0, 0, **1**, and F's ceiling is 1 by DEC-282, standing only on S261's H1. **Lowered by S202 (DEC-251)** from 6, 15, 5, 2, 11, 5: the walk's certified-first move and the aborted-line fallback close 14 of the grid's 33 short lines without moving a node, and the command now holds the one grid taken with that walk, `adocs/data/S202_sweep_s170.txt`, the five older grids having been taken with the old walk (the S116 one on this very search tree, the other four on older ones), so it was superseded rather than added to; F's ceiling 0 holds the guard S202 turned on. Before S202 the row read 6, 15, 5, 2, 11, 5 and its history was: the cell was 5, 11, 0, 1, 8, 2 and had been stale since S109 moved three of them; **S095 moved two more, E 9 → 11 and B 11 → 15 (DEC-225)**, read off the grid that step recorded and never off the run that went red; S022's first verdict moved C 0 → 6 off its own grid (DEC-241) and its H0 put C back to 0 by dropping that grid, `adocs/data/S022_v1_sweep.txt`, from the command; **S116's H1 moved A 5 → 6 and C 0 → 5 (DEC-250)** off the grid its landing recorded, `adocs/data/S116_sweep_s170.txt` | `adocs/data/S203_case_sweep.sh --ceilings adocs/data/S202_sweep_s170.txt adocs/data/S261_sweep_s170.txt adocs/data/S286_sweep_s170.txt adocs/data/S292_sweep_s170.txt adocs/data/S293_sweep_s170.txt adocs/data/S083s_sweep_s170.txt adocs/data/S135_sweep_s170.txt adocs/data/S296_sweep_s170.txt adocs/data/S121_sweep_s170.txt adocs/data/S123_sweep_s170.txt adocs/data/S125_sweep_s170.txt adocs/data/S101_sweep_s170.txt`; a tree-moving step that re-sweeps appends its grid (this command lacked S296's grid from S296 to S121; `tests/test_mate_carry.cpp`'s had it) |
| `test_engine.cpp` "OwnBook draws a book move for the start key, and the seed replays it" | 13 entries, total weight 34700, `e2e4` heaviest at 12956 for the start key | `~/.venv/chess/bin/python adocs/data/S194_book_start_key.py src/openings.bin` |
| `test_engine.cpp` "Best Book Move plays the heaviest entry, and the S175 position d2f3" | `bestmove e2e4` as the heaviest start-key entry; one entry, `d2f3`, for the S175 key | the same script |
| `test_mate_breadth.cpp` `EXACT_FLOOR` | **157 held at S126**: the paste reads 162 shipping and 156 weakened, the gate at `RfpMinPly` 1 red (`adocs/data/S126_goldens.txt`); **157 held at S122**: its candidate reads 166 shipping and 156 weakened, the floor inside the band and separating (`adocs/data/S122_goldens.txt`); **157 since S101, by the owner (DEC-343)**: its candidate reads 158 shipping and 154 weakened, red at 159 (`adocs/data/S101_goldens.txt`); a falling floor is outside DEC-299's guard, so it waited on S101's H1 (DEC-334). 157 is one below the shipping count, DEC-313 (1)'s rule, and 3 above the weakened one, the script's band 155 to 158, so it separates: the gate at `RfpMinPly` 1 with 157 compiled in is red at 154 (`adocs/data/S101_mined_floor_157.log`). The candidate reads 191 at depth 11 and 206 at 12 against the parent's 187 and 199 (`adocs/data/S101_lost_mates.txt`). **159, held at S125**: its candidate reads 168 shipping and 158 weakened, the gate at `RfpMinPly` 1 with 159 compiled in red at 158, so it separates, 9 below the shipping count and 1 above the weakened one (`adocs/data/S125_goldens.txt`). **159, held at S123**: its candidate reads 160 shipping and 153 weakened, the gate at `RfpMinPly` 1 with 159 compiled in red at 153, so it separates, one below the shipping count (`adocs/data/S123_goldens.txt`). **159, held at S121**: its candidate reads 165 shipping and 154 weakened, the gate at `RfpMinPly` 1 with 159 compiled in red at 154, so it separates `RfpMinPly` 1 again; a floor that holds is not moved (`adocs/data/S121_goldens.txt`). **159 since S296, the coordinator's ruling (DEC-319 (5))**: S296's rule reads 160 shipping and **159** weakened, so 158 no longer separated; the floor rose to one below the shipping count, DEC-313 (1)'s rule, not to 160, a floor with no margin (DEC-116, DEC-313 (2)), a rise inside DEC-299's guard. **It no longer separates `RfpMinPly` 1**: the gate built there with 159 compiled in is green at 159 on this count and red on `MATE_IN_THREE_FLOOR` at 8, which carries the separation (`adocs/data/S296_goldens.txt`). Before S296: **158 since S083, by the owner (DEC-313 (1))**; held at S135, whose piece placement fit raises both ends to 160 shipping and 156 weakened, the gate at `RfpMinPly` 1 with 158 compiled in red at 156, 158 inside the band 157 to 160 (`adocs/data/S135_goldens.txt`) — S083's refit, re-landed on S292's and S293's guards, reads 159 shipping and 154 weakened (`adocs/data/S083s_mined_floor.log`; 159 and 154 on `cd50178`'s reverted tree too), so the shipping count fell under 163; the owner lowered the floor on S083's H1 to 158, 1 below the shipping count and 4 above the weakened one, and the gate built at `RfpMinPly` 1 with 158 compiled in is red at 154 (`adocs/data/S083s_mined_floor_158.log`). Since S083 it carries the `RfpMinPly` 1 separation `MATE_IN_THREE_FLOOR` no longer does. 163 from S286 to S083: S293's reverse futility table guard moved the shipping end 164 → 163 (mined row 171 at depth 10, DEC-158's price at another node, `adocs/data/S293_row171.txt`) and left the weakened one at 160; 163 holds, inside the script's band 161 to 163 and the gate at `RfpMinPly` 1 red, but now at the shipping count with no spare point, since 162 would be a falling floor DEC-299 refuses (`adocs/data/S293_goldens.txt`). S292's narrowed null-move guard left both ends, 164 shipping and 160 weakened, the gate at `RfpMinPly` 1 red (`adocs/data/S292_goldens.txt`). S099's pawn correction, relanded, raised both ends to 164 shipping and 160 weakened, so 159 stopped separating (the weakened build's 160 passes it); 163 sits 1 below the shipping count and the gate at `RfpMinPly` 1 is red there (`adocs/data/S286_mined_floor.log`; S099 read the same on its own landing, `adocs/data/S099_mined_floor.log`, and its H0 put 159 back). 159 from S261 — the lane's vector reads 160 shipping and 156 weakened, the gate at `RfpMinPly` 1 red; the same sweep at `870d210` read 150 and 145, so 145 had stopped separating on achesso's head, closed by that re-derivation (DEC-278). 145 until S261, 143 until S250, when the weakened end rose to meet it and the gate built at `RfpMinPly` 1 went green (DEC-247). S116 re-read it on razoring's candidate: 149 shipping, 143 weakened, the gate at `RfpMinPly` 1 red, so it still separates and did not move | `python3 adocs/data/S156_mined_floor_sweep.py --floor 157` (the command read `--floor 158` from S296 to S121) |
| `test_engine.cpp` `MATE_IN_THREE_FLOOR` | **11 held at S126**: 12 of 24 shipping and 12 weakened, the gate at `RfpMinPly` 1 red on mate-in-two exactness (`adocs/data/S126_goldens.txt`); **11 held at S122, S083's shape**: 12 of 24 shipping and 11 weakened, the gate at `RfpMinPly` 1 red on mate-in-two exactness alone and `EXACT_FLOOR` carrying the separation (`adocs/data/S122_goldens.txt`); 11, **held by the owner at S083 (DEC-313 (2)), separating again since S135, and from S296 to S121's candidate the floor that carried the `RfpMinPly` 1 separation alone** (`EXACT_FLOOR` 159 did not there, DEC-319 (5); both separate at S101's 157): **S101's candidate reads 12 of 24 shipping and 10 weakened**, the gate at `RfpMinPly` 1 red at 10 >= 11 and on mate-in-two exactness, one below the shipping count (`adocs/data/S101_goldens.txt`); **S125's candidate reads 12 of 24 shipping and 10 weakened**, the gate at `RfpMinPly` 1 red at 10 >= 11 and on mate-in-two exactness, one below the shipping count again (`adocs/data/S125_goldens.txt`); **S123's candidate reads 11 of 24 shipping and 10 weakened**, the gate at `RfpMinPly` 1 red at 10 >= 11 and on mate-in-two exactness -- held, and now **at the shipping count with no spare point** (DEC-330: it holds at zero margin under DEC-299's guard, and a further lost mate in three is a stop for the owner, DEC-303), the one integer between the two ends being none (`adocs/data/S123_goldens.txt`); S121's candidate reads 12 of 24 shipping and 10 weakened, the gate at `RfpMinPly` 1 red at 10 >= 11 and on mate-in-two exactness, unmoved (`adocs/data/S121_goldens.txt`); S296's rule reads 13 of 24 shipping and 8 weakened again, the gate at `RfpMinPly` 1 with 159 compiled in red at 8 >= 11, unmoved (`adocs/data/S296_goldens.txt`); S135's piece placement fit reads 13 of 24 shipping and 8 weakened, the gate at `RfpMinPly` 1 red at 8 >= 11 and on mate-in-two exactness (`adocs/data/S135_goldens.txt`). S083's refit reads 12 of 24 shipping and 11 weakened, the gate at `RfpMinPly` 1 red on mate-in-two exactness alone (`adocs/data/S083s_floor_sweep.log`); 12 was rejected as a floor with no margin (DEC-116), and `EXACT_FLOOR` carries the separation, 158 against 159 and 154. S292 re-read it with the narrowed null-move guard: 12 of 24 shipping, 7 weakened, the gate at `RfpMinPly` 1 red, unmoved (`adocs/data/S292_goldens.txt`). S286 re-read it with S099's correction relanded: 12 of 24 shipping, 7 weakened, the gate at `RfpMinPly` 1 red, so it still separates and did not move (`adocs/data/S286_floor_sweep.log`; S099 read the same on its own landing). S261 re-read it on the lane's vector: 12 of 24 shipping, 6 weakened, the gate at `RfpMinPly` 1 red, so it still separates and did not move. S116 re-read it on razoring's candidate: 12 of 24 shipping, 7 weakened, so it still separates | `python3 adocs/data/S154_floor_margin_sweep.py floor` and `red` |
| `test_engine.cpp` "reverse futility at ply 2 does not hide a mate from the side to move", `first_exact` | **4 since S126, on a re-picked root (DEC-393 (5))**: on S252's row the refit reported `mate -2` from iteration 4 under M06a as well, so the case stopped killing it; `S126_rfp_ply2.py profile` over the 186 defender nodes of `S145_mate_set.tsv` picked row 79's third defender node, `7K/5r2/5k2/8/8/p2p1p1p/P2P1P1P/4BRBR w`, where the shipped build reports `mate -2` from iteration 4 and M06a at none, so M06a dies in this case again (`REQUIRE( first_exact == 4 )`, `0 == 4`; `adocs/data/S126_goldens.txt` sections 8 and 13); **6, unmoved at S122** (`adocs/data/S122_goldens.txt`); **6 since S083, by the owner (DEC-313 (3))**: the first iteration at which the root reports `mate -2`, held to the eighth; the rest of the case unchanged; S101's candidate reads 6 (`adocs/data/S101_goldens.txt`); S125's candidate reads 6 (`adocs/data/S125_goldens.txt`); S123's candidate reads 6 (`adocs/data/S123_goldens.txt`); S121's candidate reads 6 (`adocs/data/S121_goldens.txt`); S135's piece placement fit reads 6 as well (`adocs/data/S135_goldens.txt`), and S296's rule 6, node for node the parent's (`adocs/data/S296_goldens.txt`). 4 on S083's parent, where the clause was the oracle's Mate(-2) at twice its distance and no golden (`adocs/data/S083s_rfp_ply2.txt`) | `python3 adocs/data/S126_rfp_ply2.py first build/src/chesso ROOT` with the case's root since S126 (`adocs/data/S083s_rfp_ply2.py` holds S252's root) |
| `test_eval_trace.cpp` `truncation_positions`, "the pinned positions reach the truncation bound" | **Re-picked at S126**: 102 rows past 2.8, 24 distinct at 2.875, four new rows at phases 5, 11, 19 and 19 (`adocs/data/S126_goldens.txt`); **Re-picked 2026-11-06, DEC-355 and the fast check's finding 2**, on S124's rebased tree at S122's constants: the scan reads each row as its taperings' loss, |smooth - exact - C| with the curve's signed residual C (`tuner_trace::taperings_loss()`), on the 1/24 lattice wherever stage two's clamp does not bind, and `S083_truncation_pick.py`'s dated amendments, each written before it ran, keep the hits at the maximum as S083's rule wrote it; 105 past 2.8, 28 distinct at 2.875, phases 5 to 23, none past its own bound; four rows at phases 5, 11, 17 and 23, each at 2.875, asserted past 2.0 each and the worst past 2.8 on that reading. The same day's first pick, on `raw - |C|`, a lower bound only, took phases 5, 11, 13 and 23; S122's four read 2.667, 2.625, 2.625 and 2.750 either way (`adocs/data/S124_rebase_goldens.txt`). **Re-picked at S122**: its curve's four truncations add under 1 off the 1/24 lattice, so the bound is 3.875 while the curve is live, and `S083_truncation_pick.py`'s amendment picks past 3.0; four rows at phases 1, 9, 15, 23, 3.006 to 3.672, each asserted past 3.0 and the worst past 3.6 (`adocs/data/S122_goldens.txt`); the four positions, each past 2.0 and the worst past 2.8 -- in `test_eval_model.cpp` against the mirror's score until S276 moved them. **Re-picked at S101** on the same corpus at its threat family's fit (99 past 2.8, 27 at 2.875, 26 distinct, phases 5 to 23; the worst still 2.875, so three divisions round and N stays 3): phases 5, 11, 17 and 17, none of S125's four kept, three of them still at 2.875 and phase 23's at 1.958, the rule taking the scan's first hit per target (`adocs/data/S101_goldens.txt`). **Re-picked at S125** on the same corpus at its pawn structure family's fit (111 past 2.8, 35 at 2.875, 31 distinct, phases 5 to 23; the worst still 2.875, so three divisions round and N stays 3): phases 5, 11, 17 and 23, none of S123's four kept, two of them reading 1.917 and 1.958 and the worst 2.75 there (`adocs/data/S125_goldens.txt`). **Re-picked at S123** on the same corpus at its passed pawn family's fit (89 past 2.8, 18 at 2.875, 16 distinct, phases 5 to 17; the worst still 2.875, so three divisions round and N stays 3): phases 5, 7, 13 and 17, S121's phase 17 row kept, its other three reading 2.333, 2.625 and 2.792 there, green but off the maximum (`adocs/data/S123_goldens.txt`). **Re-picked at S121** on the same corpus at its mobility table (77 past 2.8, 18 at 2.875, 16 distinct, phases 5 to 23; the worst still 2.875, so three divisions round and N stays 3): phases 5, 11, 19 and 17, none of S135's four kept, all of which read under 2.8 there (`adocs/data/S121_goldens.txt`). **Re-picked at S135** on the same corpus at its piece placement fit (65 past 2.8, 13 distinct at 2.875), phases 5, 11, 17 and 19, S083's phase 11 row kept and its other three fallen under 2.8 (`adocs/data/S135_goldens.txt`); **re-picked at S083** over its corpus at its weights (64 past 2.8, 15 at 2.875), phases 5, 11, 17 and 23; since S083 they live in this file alone, and S076's four stay in `test_eval_positions.hpp` as coverage rows, because that list is `test_tuner_gradient`'s fixture too and moving them there moved what it measured (`adocs/data/S083s_eval_only.txt`; `S083r_truncation_scan.txt`, `S083r_tuner_preconditions.txt`) | `build/tools/truncation_scan --data <corpus> --min 2.8`, reading the trace since S276, then `python3 adocs/data/S083_truncation_pick.py <its stdout>` since S083 |
| `test_eval_positions.hpp` S121's, S123's, S125's, S101's, S124's, S102's and S126's coverage blocks | **S126's block since S126's landing (2026-12-11)**: one pair for parameter 1163, `ks_curve_eg[KSC_QUEEN_ATTACKERS]`, flat on the 130 rows above it, `S126_coverage_rows.cpp`'s pick from S083's corpus, appended after S102's block (DEC-393 (2)), then DEC-316's pair for parameter 1132, the fixture's last two rows, `S126_gradient_rows.cpp`'s pick from `all_test_fens()` (DEC-406); on the landing's 134 rows all seven programs, `S101_gradient_rows` and `S126_gradient_rows` reproduce and exit 0, S124's and S102's FLAT clause scoped to their own family since the landing (DEC-406), each printing 1163 as flat before its family and not asserting it there (`adocs/data/S126_goldens.txt` section 15); on 2026-12-05's 132 rows the two had exited 1 on that clause (section 14); **Re-run at S126, in order, each after the block before it**: S121's and S125's reproduce; S123's first pair, S101's threat_king[1] pair and its order, S124's corner pair re-picked; S102's first pair leaves, its needs closed by the rows above (`adocs/data/S126_goldens.txt`); **Re-run at S369 over S083's corpus, all six programs**: S121's, S123's, S125's, S101's and S102's reproduce; S124's corner pair `8/8/8/2N1K3/2B5/4k3/8/8 b` is ineligible with mop-up live and the rule takes `K7/8/8/1N2k3/8/7B/8/8 w` and its mirror from the corpus, after which S124's and S102's both reproduce; DEC-316's pair and DEC-356's pair reproduce (`adocs/data/S369_goldens.txt`). **Re-run at S102's landing on S341's tree with B1 (2026-11-13): all six programs and DEC-316's pair reproduce, each output line for line the run before** (`adocs/data/S102_rebase_goldens.txt`); **S102's 4 pairs after the first 124 rows since its landing (2026-11-11), and the five blocks before it and DEC-316's pair each reproduce there, S124's program scoped to its own block since then** (`adocs/data/S102_preconditions.txt`); under option B1 DEC-316's pair reproduces again, `S101_gradient_rows.cpp`'s rule reading the analytic gradient alone (`adocs/data/S102_b1_reading.txt`); **All four reproduce at S122's candidate** (`adocs/data/S122_goldens.txt`), and DEC-316's pair after them is re-derived there, candidate 5 for S101's (DEC-354), every tool's eligibility stage two given the curve; the pairs each rule picks, in order: S121's 19 after the first 42 rows, S123's 4 after the first 80 (`adocs/data/S123_preconditions.txt`), S125's 2 after the first 88 (`adocs/data/S125_preconditions.txt`), S101's 6 after the first 92 (`adocs/data/S101_preconditions.txt`), S124's 9 after the first 106, DEC-316's pair the last of those, a cell's need a row whose E1 picks it, each stage stopping once its open needs have their 64 candidates (`adocs/data/S124_preconditions.txt`; **reproduced unchanged on S122's landing**, its eligibility's stage two given the curve, `adocs/data/S124_rebase_goldens.txt`); each tool starts from the rows before its block, re-checks its block's eligibility and exits 1 unless it reproduces it, S121's bounded since S123 by S123's marker, S123's since S125 by S125's and S125's since S101 by S101's, each one's checks scoped to its own span and terms; S121's and S123's reproduce at S123's candidate, the ABC fit, eligibility re-checked there (`adocs/data/S123_goldens.txt`), and all three at S125's landing; at S125's candidate, the 02567 fit, S123's and S125's reproduce with eligibility re-checked, and S121's block was replaced by the rule's picks, its queen 3 pair past 800 cp and the rule's pick for that cell moving up the list, 19 pairs still, S123's and S125's reproducing on the new base (`adocs/data/S125_goldens.txt`); at S101's candidate, the 1234567 fit, all four reproduce with eligibility re-checked, S101's tool scoped to end at DEC-316's pair, which stands after its block and is `adocs/data/S101_gradient_rows.cpp`'s (`adocs/data/S101_goldens.txt`) | `adocs/data/S121_coverage_rows.cpp`, `adocs/data/S123_coverage_rows.cpp`, `adocs/data/S125_coverage_rows.cpp`, `adocs/data/S101_coverage_rows.cpp`, `adocs/data/S124_coverage_rows.cpp`, `adocs/data/S102_coverage_rows.cpp`, `adocs/data/S126_coverage_rows.cpp` and `adocs/data/S126_gradient_rows.cpp`, built and run as their headers say, `S121_COVERAGE_DATA` / `S123_COVERAGE_DATA` / `S125_COVERAGE_DATA` / `S101_COVERAGE_DATA` / `S124_COVERAGE_DATA` / `S102_COVERAGE_DATA` / `S126_COVERAGE_DATA` naming S083's corpus |
| `test_eval_trace.cpp` "the smooth score is within the truncation bound of the exact one", `worst > 2.8` | **`worst > 2.8` again since DEC-355 (2026-11-06)**, each row read as its taperings' loss against its own bound, `tuner_trace::truncation_bound()`; the worst 2.875, the four re-picked rows (`adocs/data/S124_rebase_goldens.txt`); `worst > 3.6` against a flat 3.875 while S122's curve was live, from its landing to then (`adocs/data/S122_goldens.txt`); the same four positions, carried in `test_eval_positions.hpp` until S083 and since added with their mirrors to this case's loop and to "the trace reconstructs evaluate() exactly" from `truncation_positions` | the same command; S262 |
| `test_eval_trace.cpp` `cell_truncation_positions`, "the factor's integer arithmetic is reconstructed at cells that move it", `worst_scaled > plain_bound` | **Re-derived at S126**: the forced build's one hit, `8/8/7k/1r5P/6K1/1P1R2N1/8/8 b` at 2.882812 (`adocs/data/S126_goldens.txt`); **Re-derived 2026-11-06, DEC-355 and the fast check's findings 1 and 2**: every row read as its taperings' loss, |smooth - exact - C| with the curve's signed residual, in place of a flat 1 on the bound; the precondition reads each cell row so against 2.875 + 1e-6 (`tuner_trace::LATTICE_MARGIN`), so a cell row passes it where it passes the bound a row at F would have in its place and a row exactly at 69/24 does not. The pick rule's dated amendments, each written before the scan ran: the scan prints a row only past `--min` by more than 1e-6, and the golden is the hit with the largest reading. One hit on S083's corpus at the forced cells, `1k2r3/1pp5/p7/5q2/3Q4/2N3P1/5P2/3R2K1 w`, 2.906576, 0.0316 past 2.875 and 0.0098 under its own bound, and its mirror; no row past its own bound. The same row the first amendment's scan picked, there at 2.882772 among four rows at 69/24 by an ulp (`adocs/data/S124_rebase_goldens.txt`). Before it, no re-derivation on S122's landing: with the curve live a row at F was bounded by 3.875, and over S083's corpus at the case's forced cells no row in a cell passes that (the worst 3.544, 2.864 with the curve at its seed), so the precondition read 3.019 against 3.875, red (`adocs/data/S124_rebase_goldens.txt`); S124's phase 1 on `d83d6c0`: `8/5k2/8/5K2/5NRP/8/8/5r2 b`, 2.891927 past 3 x 23/24 = 2.875 and under DEC-350 (1)'s 2.9163, and its mirror, the row that shows a cell off F needs the per-row bound (`adocs/data/S124_phase1_guards.txt`) | `truncation_scan --data <corpus> --min 2.875` on a build whose cells are the case's forced values (`-DS124_FORCED`, `adocs/data/S124_phase1_plants.sh`), the largest hit, when they or the weights move |
| `test_search.cpp` `capture_mates` depths and mutant labels | **Re-derived at S126**: the seven sweeps put the rows at 9, 8, 10 and 10, labels R02, none, R02 and C02 C05 C07, no mate distance moved (`adocs/data/S126_goldens.txt`); **Re-derived at S122**: the seven sweeps put the rows at 8, 8, 10 and 12, labels C02 C05 C07, none, R02 and R02, no mate distance moved (`adocs/data/S122_goldens.txt`); **Read at S101**, its threat family: S230's depths give each of the four rows its mate at its depth, the third's from 10 and the fourth's at 9, 11 and 12 (`adocs/data/S101_goldens.txt`); mutant separation not re-read. **Read at S125**, its pawn structure family: S230's depths give each of the four rows its mate at its depth, the fourth's at 9 and 12 (`adocs/data/S125_goldens.txt`); mutant separation not re-read. **Read at S123**, its passed pawn family: S230's depths give each of the four rows its mate at its depth, the fourth's at 8, 9 and 12 (`adocs/data/S123_goldens.txt`); mutant separation not re-read. **Read at S121**, its mobility table: S230's depths give each of the four rows its mate at its depth, the fourth's only at 12 (`adocs/data/S121_goldens.txt`); mutant separation not re-read. **Read at S296**: S230's depths give each of the four rows its mate at its depth; the fourth row's depth-10 mate, which the parent reports, is gone (mate at 9 and 12, the asserted 12 holding) (`adocs/data/S296_goldens.txt`); mutant separation not re-read. **Read at S135**, the piece placement fit: S230's depths give each of the four rows its mate at its depth, the first row's from depth 8 where the parent's starts at 9 (`adocs/data/S135_goldens.txt`); mutant separation not re-read. **Read at S083**, the refit on `e972bd4`: S230's depths give each of the four rows its mate at its depth (`adocs/data/S083s_rows.txt`); which mutant each separates was not re-read, `tools/mutation_check.py` refusing a baseline the fallen floors left red; the pass on the ruled tree (DEC-313) reads C02, C05 and R02 killed, per binary and not per row (`adocs/data/S083s_mutation.tsv`). **Unmoved at S292**: its script on the candidate's library against the parent's reads the parent's output at every depth, the milliseconds column apart (`adocs/data/S292_goldens.txt`). **Unmoved at S286**, by construction -- the case attaches no correction table and drives no UCI path -- and confirmed: S230's depths over the table's FENs give the parent's mate distances on S286's library, distance for distance, and R02 still fails row 3 (C02 and C05 stop the case earlier, at the multicut row; `adocs/data/S286_rows.log`). 9, 8, **11, 12** and the mutants beside them — `no S091 mutant, since S116`, `no S091 mutant, since S095`, `C02, C05, R02, since S116`, `no S091 mutant, since S116`. **Re-derived at S261 (DEC-277)**, the seven sweeps on the lane's vector (the S261 worktree's `.tuning/coord/S261/capmates/`): rows 3 and 4 go 10 -> 11 and 10 -> 12, labels unchanged. **Re-derived at S116 (DEC-142, DEC-233, DEC-248)**, the seven sweeps on the razoring candidate (the S116 worktree's `.tuning/coord/S116/capmates/`): row 1 had gone red at 7, its shipped profile now `d9 d10 d11 d12` with no S091 mutant separating it; row 2 to 8, separated by none; row 3 at 10 now lost by C02, C05 and R02; row 4 at 10 (`d10 d12`) reported by every mutant, so its label moves to none. The rows before, which an H0 or a zero restores byte for byte: 7, 7, 10, 10 and `C02, C05, R02, since S112`, `no S091 mutant, since S095`, `C02, R02, since S248`, `R02, since S248`. **S114's second verdict re-derived them (DEC-142, DEC-233)**, the seven sweeps on the entry gate's candidate (`.tuning/coord/S114_v2/capmates/`): every shipped profile was S248's and the four depths stayed, and row 4's label moved from `R02, since S248` to `no S091 mutant, since S114`, R02 reading that mate at 10 as well there; its reading, a zero, took the gate out and put the label back byte for byte, the reverted tree being `465b43b`'s engine to the node. **Re-derived at S248 (DEC-142, DEC-233)**, the seven sweeps on the tree S114's removal leaves, whose engine is `d946b6f`'s node for node on the bench positions: S113's rows, back with the removal, had not gone red -- each still read its mate at its own depth -- but were not the rule's answer, and the pass re-taken whole moved two depths with no mate distance moving -- row 2 to 7, where no S091 mutant separates it, row 3 to 10, where C02 and R02 lose it -- and row 4's label to R02, the one mutant that loses it at 10 (`.tuning/coord/S114_rm/capmates/`, every sweep byte for byte the one S114's rebase took on its parent, `.tuning/coord/S114b_logs/capmates/parent_*`). **S114 re-derived them on its first verdict's candidate (DEC-233)**, the null move's static-score term at cap 8 with the gate at 0, to 7, 7, 10, 9 with row 3 at `C05, R02, since S114` and row 4 at `C02, C05, C07, since S114` (`.tuning/coord/S114b_logs/capmates/`; the first build, on S022 verdict 2's tree `6e8bc63`, read the same depths with row 3 at R02 and row 4 at C02 alone, `.tuning/coord/S114_remine/capmates/`), and its H0 put S113's rows back byte for byte, a revert and not a re-mine, which S248 then replaced: 7, 9, 11, 10 and `C02, C05, R02, since S112`, `no S091 mutant, since S095`, `R02`, `no S091 mutant, since S113`. **Re-derived at S112 and again at S113 (DEC-233)**, the seven sweeps each time: S112's per-move futility in quiescence put the depths at 7, 9, 11, 9, and S113's ProbCut, rebased onto it, moved row 4 alone, to 10, where no S091 mutant separates it -- C05 and C07 had lost it at 9 -- with no mate distance moving; this row read 9, 9, 10, 10 between S112's landing and S113, stale. S022's first verdict re-derived them on its candidate (DEC-233) to 9, 7, 10, 12 and its H0 restored these rows byte for byte, a revert and not a re-mine. The rows before S112 were these: 9, 9, 10, 10 and the mutants beside them — `no S091 mutant, since S095` twice, then `R02` and `R02`. S238 re-derived them on its candidate (DEC-233) to 7, 7, 11, 9 and its H0 restored these rows byte for byte, a revert and not a re-mine: the same sweep at `1680439` had returned them. **Re-derived at S095**, which adds a ply of reduction at every node whose table entry carries no move and so moves the same rule again: the seven sweeps were re-taken and three of the four depths moved with no mate distance moving. Row 2 loses the depth 8 reading it had and now separates nothing; row 3 comes back from 11 to 10 with R02 alone; row 4 stays at 10 with R02. R01 is separated by no row at any depth, the fifth consecutive pass reading that way. The history of the earlier passes is in the GOLDEN block at the table itself | `~/.venv/chess/bin/python adocs/data/S230_mine_r01_row.py depths --fens adocs/data/S230_table_fens.txt --out .tuning/coord/S230_table_shipped.txt --lo 3 --hi 12`, once on the shipped build and once per mutant of `tools/mutants/S091_capture_see.py` applied to the tree |
| `test_search.cpp` `LATE_CAPTURE_POS`, `LATE_CAPTURE_SKIP_DEPTH`, `LATE_CAPTURE_REDUCE_DEPTH` | **Unmoved at S126**: LQ02 at 7 and LQ03 at 3 (`adocs/data/S126_goldens.txt`); **Unmoved at S122**: LQ02 at 7 and LQ03 at 3 (`adocs/data/S122_goldens.txt`); **Unmoved at S101**: `sweep` and `pick` read LQ02 at 7 and LQ03 at 3 on the candidate's library, node counts apart (`adocs/data/S101_goldens.txt`). **Unmoved at S125**: `sweep` and `pick` read LQ02 at 7 and LQ03 at 3 on the candidate's library, node counts apart (`adocs/data/S125_goldens.txt`). **Unmoved at S123**: `sweep` and `pick` read LQ02 at 7 and LQ03 at 3 on the candidate's library, node counts apart (`adocs/data/S123_goldens.txt`). **Unmoved at S121**: `sweep` and `pick` read LQ02 at 7 and LQ03 at 3 on the candidate's library, node counts apart (`adocs/data/S121_goldens.txt`). **Unmoved at S296**: `sweep` and `pick` read LQ02 at 7 and LQ03 at 3 on the candidate's library as on the parent's, node counts included (`adocs/data/S296_goldens.txt`). **Unmoved at S135**: the script's `sweep` and `pick` over the position read LQ02 at 7 (Rxe4, loss 100, index 9, reduced depth 2) and LQ03 at 3 (Rxa4, nine ahead) on the candidate's library as on the parent's, only the node counts apart (`adocs/data/S135_goldens.txt`). **Unmoved at S286**, by construction -- the cases attach no correction table and drive no UCI path -- and confirmed: LQ02 and LQ03 still killed by them (`adocs/data/S286_mutation_pass.tsv`). `4k2r/1p3pb1/B6B/2p1pn1p/Pr2PP2/1PN3P1/n1b3N1/R5K1 b - - 0 35`, 3 and **7** since S261 -- Rxa4 skipped by the capture rule past late move pruning's count with nine captures searched ahead (LQ03), Rxe4 losing exactly 100 searched past the count at reduced depth 2 with its extra ply (LQ02). castling.json's position and 3 and 10 until S261, whose vector put the count at move 10 and the flag below reduced depth 3 (DEC-281) | `python3 adocs/data/S261_mine_late_capture.py` `fens`, `walk --walks 10 --seed 261`, `sweep --lo 3 --hi 9`, `pick`, as the case's site names them |
| `test_search.cpp` `mate_the_extra_ply_hides` and its depth | **Read at S126**: its mate in 4 reported from 7 to 12 (`adocs/data/S126_goldens.txt`); **Read at S122**: its mate in 4 reported from 7 to 12 (`adocs/data/S122_goldens.txt`); **Read at S101**: its mate in 4 at 8 still reported (`d7-d12`, `adocs/data/S101_goldens.txt`); J01 and J02 not re-read. **Read at S125**: its mate in 4 at 8 still reported (`d7-d12`, `adocs/data/S125_goldens.txt`); J01 and J02 not re-read. **Read at S123**: its mate in 4 at 8 still reported (`d7 d8 d10-d12`, `adocs/data/S123_goldens.txt`); J01 and J02 not re-read. **Read at S121**: its mate in 4 at 8 still reported (`d7-d12`, `adocs/data/S121_goldens.txt`); J01 and J02 not re-read. **Unmoved at S296**: S230's depths give the parent's mate distances at every depth 3 to 12 (`adocs/data/S296_goldens.txt`). **Read at S135**: its mate in 4 at 8 still reported (`d7-d12`, `adocs/data/S135_goldens.txt`); J01 and J02 not re-read. **Read at S083**: its mate in 4 at 8 still reported (`d7-d12`, `adocs/data/S083s_rows.txt`); J01 and J02 not re-read. **Unmoved at S292**: its script on the candidate's library against the parent's reads the parent's output at every depth, the milliseconds column apart (`adocs/data/S292_goldens.txt`). **Unmoved at S286**, by construction -- the case attaches no correction table and drives no UCI path -- and confirmed: S230's depths give the parent's mate distances on S286's library, distance for distance, and J01 and J02 still fail it (`adocs/data/S286_rows.log`). **Re-mined at S285** (DEC-142, DEC-288): `k7/6Q1/3K4/pp6/1P6/r2p4/8/8 w - - 2 80` at **8**, mate in 4, shipped `d7-d12` against the guard-opened build's `d7 d9-d12`, the script's pick over the 141 candidates at 3..12 on `fd33954` (22 separate), observed red with the guard opened and green shipped (`adocs/data/S285_remine_extra_ply.log`); S023 had taken the same position on its candidate and the revert removed it. The row before it, `4brbr/p2p1p1p/P2P1P1P/6R1/8/K7/8/1k6 w - - 0 1` at 8, had stopped separating already on S261's engine, the guard-opened build reporting its mate at 8 too. Before S285: the position and **8** (11 when mined at S095; re-derived to 8 at S234 when the table-tightened estimate moved the tree, `.tuning/coord/S234_observe_red.log`), the lowest depth the shipped build reports its mate at and the tree with S095's guard opened does not. Mined at S095 over this project's own positions: 297 labelled mates, 141 whose oracle line carries a quiet move of the class late move reduction touches, 28 separating the two builds, and the rule in the script's header returns this one. The row's own comment records what the tie-break cost — its shipped profile is every depth from 3 to 12 and the unguarded build loses exactly one of them | `~/.venv/chess/bin/python adocs/data/S095_mine_mate_row.py candidates`, then `adocs/data/S230_mine_r01_row.py depths --fens .tuning/coord/S095_candidates.fen --lo 3 --hi 12` once on the shipped tree and once with `const bool no_tt_move = tt_move == 0;` made `= true`, then `S095_mine_mate_row.py pick` |
| `test_search.cpp` `mate_the_multicut_hides` and its depth, **retired** | **Retired at S083 by the owner (DEC-313 (4)), S291's option (b)**; the case keeps the row's history in comments where it stood. The refit reports the row's mate at 9, 11 and 12 and not at 10, on `e972bd4` (`adocs/data/S083s_rows.txt`) as on `cd50178`'s tree, where the re-mine by its six commands in guard mode over 7..10 found **no** separating candidate of the 269 (`adocs/data/S083r_remine_multicut.log`). S291 attributed the loss to reverse futility at the mated side's node, DEC-158's price (`adocs/data/S291_trace.txt`), not to the multicut; E21 stays killed by S243's direct case (`adocs/data/S291_e21_direct.log`; this tree's pass, `adocs/data/S083s_mutation.tsv`). A revert of S083 brings the row back. **Unmoved at S292**: its script on the candidate's library against the parent's reads the parent's output at every depth, the milliseconds column apart (`adocs/data/S292_goldens.txt`). **Unmoved at S286**, by construction -- the case attaches no correction table and drives no UCI path -- and confirmed: its script's sweep on S286's library gives the parent's distances and node counts at every depth, and its mutant still fails it (`adocs/data/S286_rows.log`). the position and **10** since S261 -- `6k1/5pp1/6np/1PP1p3/1Q2P1P1/3r1q1P/1B1R4/6K1 b - - 0 42`, **mate in 5**, shipped `d8 d9 d10` against E21's `d8 d9`, re-mined in guard mode into the vector's own range 7..10 (DEC-278), S259's row being found only at 11, 12 and 14 there -- the lowest depth the shipped build reports its mate at and the tree with the multicut's mate-range guard dropped does not. **Since S243 the property this row stands in for has its own case**, "the multicut never ends a node on a mate from its verification", which drives a verification that comes back at mate in one and asserts that the node does not return it and the rule does not fire, so `E21_multicut_mate_band_gate_dropped`'s kill no longer rests on this row. That changes how this row going stale shows: it can stop separating at a rebase while the fast suite and `tools/mutation_check.py` both stay green, and the only sign is E21's kill list in the mutation run shrinking from two cases to one -- this row's `REQUIRE( result.mate_found )` gone, the direct case's lines left. The row is re-derived by its script when that sign appears. **S259 re-mined it on that sign**, on `338705e`, the tree S119's H1 left, where no verdict had moved the row and the tree had: S120's finding 9 read S131's row silent on `1eaa776`, and on `338705e` both builds report its mate in 6 at 11, 13 and 14 while `--only E21` lists S243's case alone. In guard mode (DEC-238) two of the 269 candidates separate and both modes take S114 verdict 2's row again, `4Q3/p7/2p2p2/P3n2k/7P/2P3P1/5q2/7K b - - 4 42` at depth **14**, **mate in 6**, shipped `d12 d13 d14` against the guard-dropped build's `d12 d13`, 2191754 nodes and about 0.31 s, red under E21 and green shipped (`adocs/data/S259_remine.log`; the targeted runs before and after are `adocs/data/S259_mutation_targeted.tsv`). **S114's second verdict re-mined it**, the null move's entry gate at `NullMoveEvalGate` 1 on the tree S115 leaves, where S131's row stayed green under E21 (`.tuning/coord/S114_v2/e21_multicut_row.log`): in guard mode two of the 269 candidates separate and both modes take `4Q3/p7/2p2p2/P3n2k/7P/2P3P1/5q2/7K b - - 4 42` at depth **14**, **mate in 6**, shipped `d13 d14` against the guard-dropped build's `d13`, 1242164 nodes and about 0.22 s, red under E21 and green shipped (`adocs/data/S114_v2_remine_s097.log`), and its reading, a zero, put S131's row back byte for byte with the gate's code, the reverted tree being `465b43b`'s engine to the node; on it E21 applied by hand turns the row red again (`.tuning/coord/S114_v2rm/e21_case.log`). S114's first verdict re-mined it on that sign, in guard mode on its candidate -- the null move's static-score term at cap 8 with the gate at 0, on the tree S022 verdict 2's removal leaves, where under E21 the case stayed green, both builds reading its mate in 6 at 13 and 14 (`.tuning/coord/S114b_logs/e21_case.log`) -- to `R2Q1bk1/5q2/4bP1p/2p1P3/3pB3/7P/2P3PK/8 w - - 3 50` at depth 13, mate in 5 (`adocs/data/S114_rb_remine_s097.log`; the first build's pick on `6e8bc63`, S188's row, is `adocs/data/S114_remine_s097.log`), and its H0 put S131's row back byte for byte with the term's code, depth 14 and mate in 6 with it; on the tree it came back to, E21 applied by hand turns it red again (`.tuning/coord/S114_rm/hand_checks.log`). S022's second verdict re-mined it on that sign, in guard mode on its candidate -- the node-level delta early-out on `58585f8`, where `--only E21` listed S243's case alone -- to S097's own row, `4N3/8/3P1ppk/4p2p/4P2P/1n1P2P1/Q4PK1/3q4 w - - 5 46` at depth 14, mate in 5 (`adocs/data/S022_v2_remine_s097.log`), and its reading put S131's row back byte for byte with the early-out's code. S022's first verdict re-mined it on its candidate in guard mode, to `2r4r/kq3pb1/N3p1p1/QPp1Pn1p/2PPRP2/7P/5BP1/R5K1 w - - 1 31` at depth 14, mate in 6 (`adocs/data/S022_remine_s097.log`), and its H0 put S131's row back byte for byte; S243's case kills E21 on either tree. **Re-mined at S131, in the script's guard mode (DEC-238)**: with quiet queen promotions in quiescence, on S113's tree `3c7cf84`, S113's row -- `1r2r2k/8/p2pp1Q1/8/1PppP3/P2q3P/6P1/1R3RK1 w - - 0 35`, mate in 4 -- stayed green and stopped separating, the shipped build and E21's both reporting its mate at 12, 13 and 14, and `E21_multicut_mate_band_gate_dropped` survived the fast suite. The script's default mode found one separator and refused it, the shipped multicut never changing the tree there because the guard is what stops it; DEC-238 takes a guard row's firing witness on the mutant's build, and `--mode guard` takes `7k/5p1p/p2p1N2/2p2P2/4P3/1r3n1P/3K2R1/6R1 w - - 2 42`, **mate in 6**, shipped `d11 d12 d13 d14` against the guard-dropped build's `d11 d12 d13`, the mutant's multicut changing the tree at 14 alone; the cell costs 1688502 nodes and about 0.26 s. S113's row comes back on an H0 for S131, `QsQueenPromotions` 0 being `3c7cf84`'s engine. **Re-mined at S113**: on ProbCut's tree, rebased onto S112's, the row S097 mined -- `4N3/8/3P1ppk/4p2p/4P2P/1n1P2P1/Q4PK1/3q4 w - - 5 46`, mate in 5, the row the test carried again after S188's H0 and S236 v2's zero -- reported no mate at 14; three of the 269 candidates separate E21 there, and the rule takes `1r2r2k/8/p2pp1Q1/8/1PppP3/P2q3P/6P1/1R3RK1 w - - 0 35`, mate in 4, shipped `d13 d14` against the guard-dropped build's `d13`, 16599756 nodes and about 2.4 s against S097's row's 1434773 and 0.2 s on the same tree; S097's row comes back on an H0, `ProbCut` 0 being `308b388`'s engine. What follows is the S188 re-mine, whose row left with S188's H0, and this row read it until S113. **Re-mined at S188 and this is the second row the clause has carried**: S188's check extension made the search reach further and the row S097 mined stopped separating -- its shipped profile stayed `d12 d14` while the guard-dropped build's went from `d12` to `d12 d14` -- which the mutation pass caught as `E21_multicut_mate_band_gate_dropped` surviving a green suite, the only way a row going quiet can be caught. The row now is `1R6/8/2p3p1/P5P1/1p2b2P/4k3/6pK/8 b - - 1 54`, shipped profile **`d11 d12 d13 d14`** against the guard-dropped build's **`d11 d12 d13`** -- the whole swept range against one depth short of it -- and the cell costs 4227541 nodes and about 0.56 s, where the row it replaces cost 4206525 and 0.65 s. Two of the 269 candidates separate the two builds on this tree; the other was skipped by the script's own rule because the firing witness shows the multicut never reaching it, and its depth-14 cell costs 43758845 nodes | the commands in `adocs/data/S097_mine_mate_row.py`'s own header, in that order and with every input named. The S188 re-mine skipped stage 1 -- `adocs/data/S097_candidates.tsv` is committed and the pool is not what moved -- and ran `sweep` shipped, `sweep` against a library built out of tree with E21 applied, `separators`, `fires` on the tune library and `pick`, 73 minutes a sweep; the evidence is `adocs/data/S188_remine.log`. S113's re-mine did the same on its rebased tree, about 12 minutes a sweep, evidence `adocs/data/S113_remine_s097.log`. S114's ran stages 2 to 6 with `--mode guard` and in the default mode, the two sweeps in parallel beside S022's second SPRT in about 34 minutes, evidence `adocs/data/S114_rb_remine_s097.log`. S131's ran stages 5 and 6 with `--mode guard` (DEC-238) -- the witness on a tune library built with E21 applied, and `pick --mode guard` reading only a witness written in that mode -- about 12 minutes a sweep, evidence `adocs/data/S131_remine_s097.log`, where the default mode's refusal on the same tree is kept. S259's ran stages 2 to 6 in both modes, its two sweeps in parallel with S113's two in about 10 minutes, evidence `adocs/data/S259_remine.log` |
| `test_search.cpp` `mate_probcut_hides` and its depth | **Re-mined at S126** (guard mode): `2r5/1p3R2/p5pk/3PQ3/1P5K/P7/6q1/8 b` at depth 9, mate in 5, 6 of 269 separating (`adocs/data/S126_goldens.txt`); **Unmoved at S122**: the six stages pick the site's row at depth 10, mate in 6 (`adocs/data/S122_goldens.txt`); **Re-mined at S101** (DEC-142, DEC-238): its threat family left S125's row separating, shipped `d9` against B04's `d10`, and moved the script's pick: the six commands, guard mode, on the candidate's libraries and B04's built from its tree: 3 of 269 separate and the pick takes `7k/5p1p/p2p1N2/2p2P2/4P3/1r3n1P/3K2R1/6R1 w - - 2 42` at **10, mate in 6**, the cheaper cell of two runs of one, shipped `d10` against B04's none in the range 7 to 10 (`d10 d11` shipped and `d11` under B04 over 3 to 12), the witness firing at 7 to 10, Stockfish at 5000000 nodes `#+6`; observed red under B04, green shipped (`adocs/data/S101_goldens.txt`). **Re-mined at S125** (DEC-142, DEC-238): its pawn structure family left S121's row with no mate at any depth from 3 to 12, red; the six commands, guard mode, on the candidate's libraries and B04's built from its tree: 3 of 269 separate and the pick takes `1r3k2/3Q4/p2N1p2/2pqp3/2P4P/1P4PK/8/1R6 w - - 0 52` at **9, mate in 5**, shipped `d9` against B04's `d10` in the range 7 to 10 (`d9 d11 d12` over 3 to 12), the witness firing at 7 to 10, Stockfish at 5000000 nodes `#+5`; observed red under B04, green shipped (`adocs/data/S125_goldens.txt`). **Read at S123**: its mate in 4 at 10 still reported (`d6 d7 d9-d11`, `adocs/data/S123_goldens.txt`); B04 not re-read. **Re-mined at S121** (DEC-142, DEC-238): its mobility table moved S261's row to mate at 9, 11 and 12 and not at 10, red; the six commands, guard mode, on the candidate's libraries and B04's built from its tree: 5 of 269 separate and the pick takes `8/8/1P6/P7/5k2/4p2P/2r5/6K1 b - - 0 60` at **10, mate in 4**, shipped `d9 d10` against B04's `d9`, the witness firing at 8 to 10, Stockfish at 5000000 nodes `#+4`; observed red under B04, green shipped (`adocs/data/S121_goldens.txt`). **Unmoved at S296**: S230's depths give the parent's distances at every depth 3 to 12 (`adocs/data/S296_goldens.txt`). **Read at S135**: its mate in 5 at 10 still reported (5 at `d9-d11`, 6 at `d12`, `adocs/data/S135_goldens.txt`); B04 not re-read. **Read at S083**: its mate in 5 at 10 still reported (`d9-d12`, `adocs/data/S083s_rows.txt`); B04 not re-read. **Unmoved at S292**: its script on the candidate's library against the parent's reads the parent's output at every depth, the milliseconds column apart (`adocs/data/S292_goldens.txt`). **Unmoved at S286**, by construction -- the case attaches no correction table and drives no UCI path -- and confirmed: its script's sweep on S286's library gives the parent's distances and node counts at every depth, and its mutant still fails it (`adocs/data/S286_rows.log`). the position and **10** since S261 -- `8/5Qk1/p2p4/2pP2q1/2P5/p4p2/6N1/1r2R1K1 b - - 0 61`, **mate in 5**, shipped `d9 d10` against B04's `d9`, re-mined in guard mode into the vector's own range 7..10 (DEC-278), the row before it found only at 11 and 13 there -- the lowest depth the shipped build reports its mate at and the tree with ProbCut's defender mate-band guard dropped (`B04_probcut_defender_gate_dropped`) does not: `4rk2/1R6/6PP/2pR4/3n4/1p4K1/8/8 w - - 3 73`, **mate in 6**, shipped `d11 d12` against `d12`, 768752 nodes. **Re-mined at S259**, on `338705e`, the tree S119's H1 left: S113's row, `5r2/2Q3k1/3p2p1/7p/p6P/P1P2q1b/5B1K/8 b - - 0 44`, mate in 5 at depth 11, had stopped separating with no verdict behind it -- S120's finding 9 read it silent on `1eaa776`, and on `338705e` both builds report its mate at 9, 11 and 12 while `--only B04` lists "probcut does not run with beta in the mate band" alone. Four of the 269 separate; the rule takes this row on the cheaper of two shipped runs of two. The script's default-mode witness moves the tree at 9, 10 and 12 and not at 11, the row's depth; a guard-mode witness (DEC-238) taken for the record on B04's tune library moves it at 9 to 12. Red under B04 and green shipped. Mined at S113 over S097's 269 candidates at depths 9 to 12 and re-mined twice inside the step -- at the fast check, when `ProbCutDepthOffset` went from 4 to 5, and at the rebase onto S112's tree -- each earlier row kept in the GOLDEN block at the row | the six commands in `adocs/data/S277_mine_mate_row.py`'s own header, stages 5 and 6 in guard mode (`--mode guard`, DEC-238) since S277, stage 1 its `fens` over `adocs/data/S097_candidates.tsv`. That script is `adocs/data/S113_mine_mate_row.py` with S097's `--mode` passed through; S113's script, which has no mode, derived every row so far in what is now the default one. Evidence: `adocs/data/S113_mine.log` (the earlier trees' picks beside it, `S113_mine_1e9827d.log` and `S113_mine_offset4.log`); S259's re-mine ran S113's six on `338705e`, `adocs/data/S259_remine.log`; S277's guard mode on that tree's libraries reproduces S259's guard witness cell for cell and takes the same row, `adocs/data/S277_repro.log` |
| `test_search_params.cpp` `golden_defaults` | **`LazyEvalMargin` 275 -> 300 and `CorrHistMax`'s top 84 -> 99 at S126** (DEC-371 (6), DEC-307 (2)); **`LazyEvalMargin` 184 -> 275 at S122** (DEC-353); **75** defaults and their ranges since S286, `CorrHistMax`'s top 84 since S083 (moved with `PAWN` as "the correction's ranges are the ones their purpose declares" requires, DEC-307 (2)); S286 relanded S099's two rows, the pawn correction's `CorrHistMax` and `CorrHistWeightCap`, on the reverted tree's 73; S099 had first made them 75 and its H0 took them out. The history: 50 until S095 added `LmrNoTtMove`, then S097's **six** singular-extension rows (four settings and the two switches `SeExtend` and `SeMultiCut`) and S132's three node-fraction rows (`TmNodeScalePct`, `TmNodeBasePct`, `TmNodeMinDepth`). S188 added three and its H0 took them out again; S236 added three and its two verdicts took **two** of them out again — `LmrHistDiv` and `LmrHistClamp` left with the history term (DEC-231) and `LmrRoundBias` stayed with the accumulator, which is why the count went to 61 and not 60. Then S234's `RfpTtEstimate` and S235's `RfpReturnWeight`, one each, which was 63; this row read 61 against a table of 62 between S234's landing and S235, and the two moves were stated together here rather than the second one silently repairing the first. **S235's row then left on its H0** and the count is 62 again. S237's four hindsight rows came to 66 and left on its H0, back to 62; this row read 62 throughout, stale while they were in — a row leaving is the same kind of commit as a row arriving, which is what this table is for. S238's two, `CutoffCountThreshold` and `CutoffCountReduction`, came to 64 and left on its H0, back to 62. S112's two, `QsFutility` and `QsFutilityMargin`, came to 64 and stay with its zero (DEC-236) -- this row read 62 between S112's landing and S113, stale -- and S113's four, `ProbCut`, `ProbCutMargin`, `ProbCutDepthOffset` and `ProbCutMinDepth`, make 68, and S131's `QsQueenPromotions` makes 69 (this row read 68 through S131's rebase until its landing's fast check caught it); S022 verdict 1's `QsSeeGate`, the exchange gate's switch, came to 70 and left on its H0, back to 69; S022 verdict 2's two, `QsDeltaEarlyOut` and `QsDeltaPhaseMin`, the early-out's switch and its late-endgame threshold, came to 71 and left on its reading, back to 69; and S114's three, `NullMoveEvalMargin` and `NullMoveEvalCap`, the static-score term's margin and cap, and `NullMoveEvalGate`, the entry gate's switch at 0 (DEC-243), came to 72, and its first verdict's H0 took the margin and the cap out with the term, back to 70, the gate staying for the second verdict. S114 was first built on S022 verdict 2's tree, where the test read 74 and this row still 71, stale; the rebase onto the removal's tree stated both here. S115's two, `AspirationWidenPct`, the widening ratio S021 shipped as a doubling, and `AspirationFailLowPull`, the fail-low pull whose 0 is the parent's tree, make 72; a third, `AspirationFailHighReduce`, was built beside them and left with its rule before landing (DEC-245). S115 was first built on S114 verdict 1's tree, where the two rows took the test from 72 to 74; the rebase onto the tree that verdict's removal leaves takes it from 70 to 72. S114's second verdict moved `NullMoveEvalGate`'s row from 0 to 1, the count staying 72, and its reading, a zero, took the switch out with its clause, 72 to 71. S116's two, `RazorMargin` and `RazorDepth`, make 73 -- this row read 71 from S116's landing, stale: S023 corrected it and its revert put the 71 back, and S039 corrected it again and its revert (H0) keeps the correction | no script: `src/search_params.hpp` is the derivation |
| `test_search.cpp` "search() hands the rule the root's own index" `DRIVE_DEPTH` | **4 at S126** (`adocs/data/S126_goldens.txt`); **4 at S122's candidate** (`adocs/data/S122_goldens.txt`); **4** (S101's candidate reads 4, `adocs/data/S101_goldens.txt`; S125's candidate reads 4, `adocs/data/S125_goldens.txt`; S123's candidate reads 4, `adocs/data/S123_goldens.txt`; S121's candidate reads 4, `adocs/data/S121_goldens.txt`) — the depth at which the cycle's return to the root's own entry is inside the tree and its return to the ply-1 position is not. Written out with no re-derivation until S188 gave it one: that step's extension made a search reach further and moved the separating depth to 3, its H0 moved it back, and the script answered both times; S135's piece placement fit reads 4 (`adocs/data/S135_goldens.txt`), and S296's rule 4 (`adocs/data/S296_goldens.txt`) | `adocs/data/S188_repair_goldens.py s207`, and `--lib` at another tree's engine library to compare two trees |
| `test_engine.cpp` `first_mate_depth` and `mate_in` | **9 and 9, the second row re-picked at S126**: `3rk2r/2P3P1/8/8/8/4K3/8/8 w k` takes the shape earlier in the rule's order, mate 4 (`adocs/data/S126_goldens.txt`); **9 and 9, the second row re-picked at S369** (DEC-142, the coordinator's ruling): with mop-up live `r4k2/R7/8/8/8/8/4K3/1R6 w` reads cp through depth 11 and first reports its mate, 5, at 12, past the case's ten iterations; `adocs/data/S369_first_mate_mine.py` became the golden's script and its rule picks `1r2k2r/R3P2R/8/8/8/8/8/4K3 w k - 1 2`, first mate at 9, mate 5, the engine's line at 10 checkmate by python-chess and Stockfish #+5 at 5000000 nodes; the first row reproduces, 9 and 5 (`adocs/data/S369_first_mate.txt`). **9 and 9, unmoved at S122** (`adocs/data/S122_goldens.txt`); **9 and 9** since S261 (10 and 9 since S116), and 5 on both positions; S101's threat family left both (`adocs/data/S101_goldens.txt`); S125's pawn structure family left both (`adocs/data/S125_goldens.txt`); S123's passed pawn family left both (`adocs/data/S123_goldens.txt`); S121's mobility table left both (`adocs/data/S121_goldens.txt`); S083's refit left both (`adocs/data/S083s_first_mate.txt`); S135's piece placement fit left both (`adocs/data/S135_goldens.txt`); S296's rule left both (`adocs/data/S296_goldens.txt`); S292's narrowed null-move guard left both (`adocs/data/S292_goldens.txt`); S099's pawn correction, relanded by S286, left both, re-read by the script (`adocs/data/S286_first_mate.txt`) — the iteration a mate score first appears at, and the distance every iteration from there on reports. A bare measurement with no re-derivation until S188, whose extension found both an iteration earlier (8) and whose H0 put them back at 9; the absence of a script was itself a DEC-142 finding and it is closed. S115 re-read it with the script on the pull-only Release build of the tree it lands on -- the tree S114 verdict 1's removal leaves, `build/src/chesso` copied aside as `.ref-builds/bin/cand_release` -- and it did not move under the fail-low pull (9 and 9, the parent's); the root fail-high reduction built beside the pull on the step's first tree moved the first position's to 12, past the case's ten iterations, which is one of the three reds that refused it (DEC-245). S116's razoring moved the first position's to 10 (`d9:cp1135 d10:mate5`) and left the second at 9, re-derived by the script (DEC-248) | since S369 `~/.venv/chess/bin/python adocs/data/S369_first_mate_mine.py --engine build/src/chesso --jobs 10`, both rows: the first re-derived, the second picked by the rule in its header (every FEN of `tests/assets/test_jsons/` in order, the first whose mate first appears at 9 under the case's preconditions), each with its iterations, the engine's line and Stockfish's reading; before S369 `adocs/data/S188_repair_goldens.py first-mate`, which prints every iteration's kind and value, the first mate's depth, the precondition below it and the set of distances for the rows it is given |
| `test_engine.cpp` "a stop inside the first iteration cuts it and the hard timer ends the search within its bound", `depth_1_floor_ms` | 3 since S210, the fewest milliseconds the eight-queens board's depth-1 `time` may read, and, halved, `prompt_stop_us`, the clock the stop half reads its send against. A choice made off a reading and no rule's answer: S210 set it under the 13.8 ms of its day for a four times faster machine. Since S321 a script reads both its ends. It stands while the lowest `time` is at or above it, and one under it takes a heavier board, not a smaller floor; and, since S321, while the 99th-percentile send is under `prompt_stop_us`, the quantile chosen at S321 because S242 read 299 of 300 sends under it beside a match. The whole floors both ends admit are the band. For a floor, DEC-142's re-derivation is the band's, with the chosen value and its margin stated, DEC-116's form: the script re-derives the band and not 3, which stays S210's choice inside it. **Idle, the band read 1 to 9** on the i7-8700K at S321 on `d0220d1`: the lowest `time` 9 against 3, three times, 164 of 200 runs at 9 and none lower, and the p99 send 93 us against 1500, 16 times. S319 read 9 there too, on `046c3dd`, 158 of 200 runs at 9; 4 on the MacBook Air M5 at `1c86c1a` (`adocs/plan_done/S308_false_comment_siblings.md`), not re-taken. Beside a 12-thread corpus run at S321 the band read 1 to 17: load lengthens the `time` in the floor's favour, so the idle band is the one that binds. Both readings are in `adocs/data/S321_depth1_floor.txt`. **DEC-142's finding here, open from S319 and closed at S321, both parts:** the floor was not re-derived as that rule asks, S319's shell command, this row's last column until S321, only re-reading one end of a run; and its other end had no script, the send having been read at S242, a 63 us median and 299 of 300 under 1500 us beside a match, from a temporary MESSAGE in a diagnostic build (`adocs/plan_done/S242_test_engine_capture_flake.md`). The script reads both ends and re-derives the band; 3 is the choice inside it | `python3 adocs/data/S321_depth1_floor.py`, on each machine the suite runs on: 200 fresh `chesso` processes for the `time`, each sent `quit` only after `bestmove`, and 300 runs of the case for the send, which doctest's `--success` prints |
| `test_uci_surface.cpp` option-line count | 5 | `printf 'uci\nquit\n' | ./build/src/chesso | grep -c '^option name'` |
| `test_invariants.cpp` the five census floors | **1000000, 8000, 90, 100000, 100000 since S427**: upstream's current rampart files, 2741 FENs, count 2197562, 16105, 181, 227000 and 210768, and the castling floor moves 7000 -> 8000 by the script's rule (`adocs/data/S427_goldens.txt`); 1000000, 7000, 90, 100000, 100000 before | `python3 adocs/data/S190_walk_census.py` |
| `test_mate_pv.cpp` "an aborted iteration's line printed beside a completed mate reaches it", its cell | **Re-derived at S126**: line 162 (game 4593) at `go nodes 220000`, run 180000..260000, 5 of 318 separating (`adocs/data/S126_goldens.txt`); **Re-derived at S369**: line 101 (game 3499) of `S145_mined_set.tsv` at `go nodes 40000`, run 30000..60000, margin 10000 below and 20000 above, 2 of 318 positions separating; line 244's cell, rook and king against a bare king, no longer completes an iteration scoring a mate at 150000 with mop-up live; the oracle reads the new cell `#+4` (`adocs/data/S369_goldens.txt`). **Re-derived at S122**: line 244 (game 4411) of `S145_mined_set.tsv` at `go nodes 150000`, run 130000 to 170000, margin 20000 each way; line 162's cell ended in an iteration with no line (`adocs/data/S122_goldens.txt`); **re-derived at S101**: line 162 (game 4593) of `S145_mined_set.tsv` at `go nodes 190000`, the lower middle of its run 140000..240000 (margin 50000 below, 50000 above), 4 of 318 positions separating and the rule taking the longest run, line 114's cell now ending in an iteration with no line; observed red under MW02 and green shipped (`adocs/data/S101_goldens.txt`). **re-derived at S125**: line 114 (game 4543) of `S145_mined_set.tsv` at `go nodes 250000`, the lower middle of its run 150000..360000 (margin 100000 below, 110000 above), 4 of 318 positions separating and the rule taking the longest run, line 101's staying 30000..60000; observed red under MW02 and green shipped (`adocs/data/S125_goldens.txt`). **re-derived at S123**: the same line 101 at `go nodes 40000`, the lower middle of its run 30000..60000 (margin 10000 below, 20000 above), 3 of 318 positions separating, observed red under MW02 and green shipped (`adocs/data/S123_goldens.txt`). **Re-derived at S121**: the same line 101 at `go nodes 50000`, the lower middle of its run 40000..70000 (margin 10000 below, 20000 above), 2 of 318 positions separating, observed red under MW02 and green shipped (`adocs/data/S121_goldens.txt`). **Re-picked at S296**: line 101 (game 3499) of `S145_mined_set.tsv` at `go nodes 40000`, cold table, Hash 16 -- the lower middle of the run 30000..60000 (margin 10000 below, 20000 above) where the shipped build's last line reaches its mate and `MW02_aborted_line_no_fallback`'s is short; 4 of 318 positions separate (`adocs/data/S296_goldens.txt`). S296's rule shortened S294's run at line 162 (`go nodes 150000`, 100000..200000) to 180000..200000. MW02's kill rested on it alone: no cell of the S170 grid reaches the fallback on `dcb3d83` (`adocs/data/S294_mw02_reach.txt`); since S295's run 2 the constructed-lines case kills MW02 too (`adocs/data/S295_mutation.tsv`) | the four stages in `adocs/data/S294_fallback_cell.py`'s header: `apply` MW02 to a throwaway worktree and build it, `sweep` both builds, `pick` |
| `test_conversion.cpp` the two starts, KRvK and KBBvK | **Picked at S369**: `5K2/8/4r3/8/3k4/8/8/8 w - - 0 91` (KRvK:136496) and `8/8/5K2/8/2k5/3b4/8/2b5 b - - 0 59` (KBBvK:4267), of S124's P1 starts, won for the side with men at a zeroed clock by the Syzygy tables; the rule: of the starts 97d86ff draws and the S369 tree mates under the case's protocol (one process both sides, Hash 16, `go nodes 100000`, datagen's laws), the one the S369 tree mates in the fewest plies; 44 of 200 KRvK and 26 of 126 KBBvK qualify; 97d86ff runs both to the fifty-move rule, the S369 tree mates in 14 and 21 plies; the margin, deciding nothing, is the S369 tree mating at 80000 to 120000 (`adocs/data/S369_guard.txt`). `MU01_mopup_weights_zero` plays 97d86ff's games and turns both red | `adocs/data/S369_conversion_guard.py scan`, `pick` and `verify` (its header), with 97d86ff's engine, or the tree with MU01 applied, as `--head` |
| `test_mate_pv.cpp` "an aborted iteration's line longer than the mate beside it gives way to the completed line", its cell, **retired** | **Retired at S296**: S295 picked line 168 (game 5850) at `go nodes 140000`, a cell that existed only because the completed depth 8 read `mate 4`, one move short of the position's mate in 5; S296's rule removes that short mate, and the script's pick over the mined grid on S296's tree finds 0 of 318 positions that separate (`adocs/data/S296_goldens.txt`). The case is gone and its history stays in the file's comment where it stood; MW03 is killed by the constructed-lines case (`adocs/data/S296_mutation.tsv`) | a re-pick needs the four stages in `adocs/data/S295_long_line.py`'s header on a tree that separates again |
| `test_tuner_gradient.cpp` "the clamp's derivative is exact where it binds", `CLAMP_PUSH` | **+80 since S126's landing (DEC-406)**: on its 134 rows, clause (3) in S422's form, the rule picks +80, 19 rows bound, the farthest at 592.9, the nearest other at 256.8, every row 28.74 from the kink, finite differences 8.46e-8, and the case reads 8.45654e-8 at 1163 (`adocs/data/S126_goldens.txt` section 15); **+40 at S126's candidate**: the rule picks +40 on the 130 rows, every row 9.92 from the kink (`adocs/data/S126_goldens.txt`), and on the 132 rows, in the form before S422, no push met it (section 14); **+50 since S422's row-by-row difference (DEC-406)**: the script's clause (3) takes the case's form, and the rule picks +50, six rows bound, the farthest at 360.4, the nearest other at 225.4, every row 49.64 from the kink, finite differences 1.03e-8 (`adocs/data/S422_tables.txt` section 6); **+50, re-run at S369**: the rule picks +50, every row 49.64 from the kink (`adocs/data/S369_goldens.txt`); **+50, re-run at S102's landing on S341's tree (2026-11-13), the sweep line for line the same** (`adocs/data/S102_rebase_goldens.txt`); **+50 since option B1 (DEC-361, landed with S102's phase 1; the S102 step file)**: the case and the script's clause (3) take each column at h over its scale, and on S102's 132 rows the rule picks +50, six rows bound, the farthest at 360.4, the nearest other at 225.4, every row 38.29 from the kink, finite differences 1.72e-7; the case there reads 1.72353e-7 at 141, `psqt_mg[bishop][a7]`, a factor of 5.80 (`adocs/data/S102_b1_reading.txt`). Before it, **no re-derivation on S102's landing (2026-11-11), the coordinator's**: +40 kept, the case red at 1.29e-6 at 1211, `space_eg[0]`, and the script answering no push from +10 to +200; S102's own columns cause it, the pieces product's O(h^2) term and the count's small gradient at the push, the derivatives right by Richardson's difference (`adocs/data/S102_preconditions.txt`, the S102 step file); **+40 since S124's rebase onto S122**: with S124's coverage rows (124) four rows bound, the farthest at 280.4, the nearest other at 253.3, every row 2.18 from the kink, finite differences 1.12e-7; +50 reads 2.05e-7 there, past the rule's 2e-7 (`adocs/data/S124_rebase_goldens.txt`). Built on `d83d6c0` the same rows had left no push meeting the rule, DEC-354 withdrawing that question; **+50 since S122 (DEC-354)**: with DEC-316's pair re-derived at its candidate (candidate 5), four rows of 106 bound, the farthest at 360.4, every row 49.64 from the kink, finite differences 1.03e-7 (`adocs/data/S122_goldens.txt` section 17). First not re-derived, +30 kept pending the owner's ruling (DEC-344 (9), put 2026-11-05), with DEC-316's pair, which `S101_gradient_rows.cpp` no longer reproduces (its pick candidate 5, 8.6e-7), as one recurrence on DEC-343's parameter: at margin 275 +30 binds no row and the script's rule answers no push from +10 to +200, the binding pushes' finite differences 3.68e-07 and up, the O(h^2) term on passed-king weights; the tool's stage two now includes the curve (`adocs/data/S122_goldens.txt`, `adocs/data/S122_clamp_reading.txt`); +30 since S101's candidate: two rows of 106 bound, every row 14.67 from the kink; an input the case re-establishes as a precondition, and every family's step has re-derived it | `build/S083_tuner_preconditions clamp SCRATCH_DIR` from the repository root, built by `adocs/data/S083_tuner_preconditions.cpp`'s header; exits 2 until the case carries what its rule picks |
| `test_tuner_gradient.cpp` "the fit holds every gauge still and no score sees the hold", `ADAGRAD_HOLD_STEP` | **2 since S126's landing (DEC-406)**: on the 134 rows with DEC-316's pair for 1132 the onset is 4 and the rule answers 2, `apart` 2.05e-12 at epoch 300 and at most 9.14e-11 through 1200, every read of the 98 starts at most 5.65e-10, the smallest plain walk 0.2148 (`adocs/data/S126_goldens.txt` section 15); **1 at S126's 132 rows (2026-12-05)**: onset 3, the rule answers 1 (`adocs/data/S126_goldens.txt` section 14); **1 since S369**: mop-up at P1's weights with S124's re-picked corner pair keeps the onset at 5 and the rule answers 1; at 1 `apart` 6.25e-13 at epoch 300 and at most 2.27e-12 through 1200, every read of the 98 starts at most 1.85e-10, the smallest plain walk 0.4626 (`adocs/data/S369_goldens.txt`); **2, re-run at S102's landing on S341's tree (2026-11-13), line for line the same** (`adocs/data/S102_rebase_goldens.txt`); **2 since S102's coverage rows** (2026-11-11): the onset 6 -> 5, at 2 `apart` 9.09e-13 at epoch 300, every read of the 98 starts at most 1.09e-11, the smallest plain walk 0.1133 (`adocs/data/S102_preconditions.txt`); **3 since S124's rebase onto S122**: its coverage rows move the onset 5 -> 6, the script's second member found by identity since S124, the fixture less DEC-316's pair; at 3 `apart` 5.68e-13 at epoch 300 (`adocs/data/S124_rebase_goldens.txt`); **2, unmoved at S122**: on the re-derived fixture (DEC-354) the onset is 5 and the rule answers 2; on S101's pair the candidate had moved the onset 5 -> 7 and the rule to 3, carried until the re-pick (`adocs/data/S122_goldens.txt`); 2 since S310, over an onset of 5: the largest step on the ladder at most half the smallest at which any of 98 starts passes 1e-9 (`adocs/data/S310_adagrad_step.txt`) | `build/S310_adagrad_step SCRATCH_DIR` from the repository root, built by `adocs/data/S310_adagrad_step.cpp`'s header; exits 2 until the case carries what its rule picks |
| `test_endgame_positions.hpp` `factor_gradient_rows`, `test_tuner_gradient.cpp` "the endgame factor's gradient is the derivative, chain rule in" | **Two new pairs at S126**: in the form before S422 the case read 8.87e-6 at 531 on S341's pairs, and the rule's two pairs bring it to 8.83e-7 at 655 over 5719 rows (`adocs/data/S126_goldens.txt`); at S126's landing the program, kept on that form, reproduces them, and the case, in S422's form, reads 1.07075e-8 at 484 (1.07076e-8 in GCC Debug and portable; `adocs/data/S126_goldens.txt` section 15); **The same two pairs at S422, the program kept on the difference that picked them** (DEC-406): its TARGET and its rounds read `error_range()`'s two means differenced, the case's form before S422, and on S422's tree it prints S341's lines, base 8.52919e-6 at 646, `reproduces the landed pair: yes`; a scratch copy on the row-by-row difference reads the base 8.56078e-8 at 484, runs no round and exits 1, and the case reads 8.56078e-8 at 484 (`adocs/data/S422_tables.txt` section 6); **The same two pairs at S369**, `reproduces the landed pair: yes` (`adocs/data/S369_goldens.txt`); **The same two pairs, re-derived at S102's landing (2026-11-13)**, at its identity, the case's loops and the script's reached set ending at `ENDGAME_SCALE_END` and both taking option B1's step (DEC-361): the script picks them after the same 303 and 4 eligible pairs, its output under clang++-22 with libc++ GCC's line for line, and the case reads **8.30801e-7 at parameter 435**, 636 next at 3.76149e-7 (`adocs/data/S102_rebase_goldens.txt`); on libstdc++'s draw with DEC-356's pair the same S102 tree had read 7.23043e-7 at 1202, `outpost_eg[3]`, with B1 and without (the S102 step file). **Two pairs since S341 (2026-11-13, DEC-359)**: `placements()` draws with the tree's own `shuffle_squares()`, one population under libstdc++ and libc++ (5719 rows at 40, 11436 at 80), where `std::shuffle` had drawn libstdc++ 5719 and libc++ 5696, at 40; on it DEC-356's pair read 8.99624e-6 at 646, `psqt_eg[queen][b8]`, red under both compilers, and the same rule, unchanged, picks `1Q6/7k/7b/8/8/8/K7/8 w` and its mirror for 646 (candidate 452 of 11436), then `8/6k1/8/1b3K2/2Q5/8/8/8 w` and its mirror for 679, where the case stood at 1.3848e-6 (candidate 464); the case reads **8.30801e-7 at parameter 435**, `psqt_eg[pawn][g3]`, over 5721 rows, a factor of 1.20, the script's output the same line for line under g++ 13.3 and clang++-22 with libc++ (S341's step file). Before it, **one pair since DEC-356 (2026-11-06)**, DEC-316's answer, appended to `population()` after the generator's rows (`placements()`): `8/8/8/3r4/8/1k6/8/K3R3 w` and its mirror, the first eligible pair of `placements(80)` putting 726's |g| at three times the base's, by the rule written before it first ran (`adocs/data/S124_factor_gradient_options.txt`, option A); it took 726's |g| x65, and the case read 6.27485e-7 at parameter 739, `psqt_eg[king][g5]`, over 5717 rows, a factor of 1.59, where at S122's constants it read 3.4757e-6 at 726, red. The walk's two S124 cases read 179059 -> 179079 assertions; the forced-cell case's worsts are unmoved (`adocs/data/S124_rebase_goldens.txt`) | `g++ -O2 -std=gnu++20 -march=native -DCHESSO_TRACE -I src -I tools -I tests -isystem tests/doctest/doctest -isystem tests/third_party/nlohmann adocs/data/S124_factor_gradient_rows.cpp build/src/libchesso_engine_trace.a -lpthread -o build/S124_factor_gradient_rows && build/S124_factor_gradient_rows`, which exits 1 unless its pick is `factor_gradient_rows`, row for row, when the weights, the generator or the case's setting move; since S341 also under clang, the same line with `clang++-22 -stdlib=libc++` and `build-clang` for `build`, whose output must be GCC's line for line |
| `test_search.cpp` "a node that skipped moves claims no mate it did not search", `ALPHA` | **-2108, kept at S126**: inside the run -2183 to -2022, 75 below and 86 above (`adocs/data/S126_goldens.txt`); **-2108, kept at S122**: inside the candidate's run -2182 to -2001, 74 below and 107 above (`adocs/data/S122_goldens.txt`); **-2108, kept at S101**: the shape holds on the candidate for every alpha from -2165 to -1935 (57 below, 173 above) and -1840 to -1802, by `adocs/data/S121_alpha_window.cpp`, the parent's band unmoved; the trace by `adocs/data/S136_trace_patch.py` meets the node at -2055, -2171 and -2350 (`adocs/data/S101_goldens.txt`). **-2108, kept at S125**: the shape holds on the candidate for every alpha from -2165 to -1935 (57 below, 173 above) and -1840 to -1802, by `adocs/data/S121_alpha_window.cpp`, which reproduces S123's band on the parent; the trace by `adocs/data/S136_trace_patch.py` meets the node at -2013, -2088, -2204 and -2383 (`adocs/data/S125_goldens.txt`). **-2108, kept at S123**: the shape holds on the candidate for every alpha from -2153 to -1923 (45 below, 185 above) and -1828 to -1790, by `adocs/data/S121_alpha_window.cpp`, which reproduces S121's band on the parent; the trace by `adocs/data/S136_trace_patch.py` meets the node at -2039, -2155 and -2334 (`adocs/data/S123_goldens.txt`). **-2108, kept at S121**: the case's shape holds on the candidate for every alpha from -2163 to -1932 (55 below, 176 above) and -1838 to -1788, by `adocs/data/S121_alpha_window.cpp`, the sweep written down (it reproduces S296's band on the parent); the trace, by `adocs/data/S136_trace_patch.py` since S295's patch no longer applies, now meets the node at -2011, -2086, -2202 and -2381 (`adocs/data/S121_goldens.txt`). **-2108 since S296**, at depth 3 and ply 5 on S295's traced node (S145 mined line 168 after `h3f2 h1g1 f2e4 d1d2 e4d2`): the window the node had in the trace. Margin 21 below and 203 above: the shipped tree, the probe's loop fields added, returns the mated best at every alpha from -2129 to -1905 (and -1804 to -1761) on a wiped table (`adocs/data/S296_forms.txt` section 6) | `adocs/data/S136_trace_patch.py` on the tree (S295's patch at S296's loop return; `adocs/data/S295_trace_patch.py` itself no longer applies since S296), `go depth 8` on line 168 as `adocs/data/S295_trace.txt` gives it, the ply-5 node on h3f2 h1g1 f2e4 d1d2 e4d2 at depth 3; the window band by `adocs/data/S121_alpha_window.cpp`, built and run as its header says (`S296_forms.txt` section 6's sweep, which had no tracked script until S121) |
| `test_gate_script.sh` case 43, `nonce_p6` and `nonce_x7` | **36716 and 1210, picked at S350**: the message nonces that make P6, the parent, and X7, another root commit, share their first seven hex digits (`72a23fa`) over fixed trees, identities and dates; the case asserts that property itself, the two commits different, alike in seven digits and those seven ambiguous to git, so a git that writes either commit otherwise fails its precondition rather than planting a pair that does not collide | `python3 adocs/data/S350_prefix_pair.py`, a birthday search over 2^16 nonces of each, 0.14 s; re-derive whenever either commit's template in the case or the script moves |
| `test_gate_script.sh` case 63, `golden_probe_deadline` | **60, set at S400**: the seconds `tools/gate.sh` gives every run of a binary, its bench and a cached parent's `uci` (`probe_deadline`), which every other case replaces by 3 in its sandbox; the case reads the one `probe_deadline=` line of the gate under test | `sed -n 's/^ *set(CHESSO_TEST_TIMEOUT \([0-9]*\))$/\1/p' tests/CMakeLists.txt \| head -n 1`, the Release per-test limit of the `fast` label, the rule `gate.sh` states beside the constant; re-derive whenever that limit or the rule moves |

`test_engine.cpp`'s `MATE_DEPTH_SLACK` is marked **NOT A GOLDEN** at its site
for the same reason the others are marked: it is a depth budget the mate reading
is taken under, priced by `S154_floor_margin_sweep.py slack`, and widening it
changes what the floor means rather than re-deriving it.

The `go` budgets `test_mate_carry.cpp` replays its six cases at are goldens of
the same kind, but they live in `adocs/data/S170_cases.tsv` rather than in
`tests/`, so the grep above does not list them; the TSV's header records every
re-sweep. Re-derive them on the tree that moved them, in two steps -- the sweep
with no argument prints the 108-cell grid to stdout (a built engine at
`build/src/chesso`, from the repository root), and the picker reads it:

```bash
adocs/data/S203_case_sweep.sh > GRID
adocs/data/S170_pick_budgets.sh adocs/data/S170_cases.tsv GRID > NEW.tsv
```

The second applies DEC-156's rule as DEC-162 left it -- the cheapest budget at
the row's own stride whose cell reports a mate line -- to that grid, rewriting
the `go` column and nothing else, with the picks on stderr and exit 1 naming
any row that has no such cell. From S099 until S290 that script was
`.tuning/coord/S099/p2/pick_budgets.sh`, outside the tree; S290 committed it,
and `adocs/data/S290_picker_check.txt` re-runs it on S083's grid.

Two traps live in this list. `S192_anchors.py` parses the weight header by
regex, so a refit that emits another layout breaks the parse silently — run it
with no argument first and require `10 of 10 reproduced` before feeding it a
fitted header. It clamps stage two at `LAZY_EVAL_MARGIN`, read from
`src/search_params.hpp` on every run, fitted header or not, and stops if that row
is not found exactly once (S255). Its hand-derived feature tuples carry the
layout as well, so a term deleted from the engine is deleted there too: S134
narrowed every `placement` tuple from four entries to three, all the dropped
ones zero. And the `-505` of the quiescence case has two
ends: it moves with the weights *and* with how quiescence treats a checked side,
so before re-deriving it after a search change, confirm the four leaves are
still the four king moves each standing pat. If they are not, the case has
caught something.

### Mutation check, `tools/mutation_check.py`

What the fast suite is worth is not how much of the engine it executes but how
much of it breaking the engine gets caught. This tool measures that: it applies
one hand-written bug at a time to a linked worktree, rebuilds, runs the fast
label and the bench, records what went red, and reverts. The mutants live in
`tools/mutants/`, one file per area, and are data — `m(...)` calls that the tool
`exec`s with `m` bound, so a mutant file carries no driver of its own.

```bash
git worktree add --detach .ref-builds/mut HEAD
git -c protocol.file.allow=always \
    -C .ref-builds/mut submodule update --init tests/doctest
cmake -S .ref-builds/mut -B .ref-builds/mut/build \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache

export CLANG_FORMAT_MAJOR=22                       # this machine, DEC-146
python3 tools/mutation_check.py tools/mutants .ref-builds/mut            # all
python3 tools/mutation_check.py tools/mutants .ref-builds/mut --only M26 # one

git worktree remove --force .ref-builds/mut                     # teardown
```

**The submodule line is not optional and `fastchess.sh`'s recipe omits it**,
because that script builds `src/chesso` and nothing else. This tool builds the
tests, and `tests/doctest` is a submodule -- the only one left, since S229
carried nlohmann/json as a committed single header instead: a fresh worktree
without it fails at `fatal error: doctest.h: No such file or directory` and the
tool refuses the run with "the unmutated worktree does not build". The
line's `-c protocol.file.allow=always` is there because this clone's
`.git/config` points `submodule.tests/doctest.url` at the main tree's own
`tests/doctest`, a local path -- S254 pointed it there, because the
`.gitmodules` URL of the day, `git@github.com:`, had no ssh key here to answer
it -- and git refuses a submodule clone over that `file` transport by default
since the CVE-2022-39253 fix (2.30.6, and every maintenance release that merged
it, 2.38.1 among them), so without it the line fails at "transport 'file' not
allowed". Given on the command and not in any config file, it lifts the
refusal for this one command and nothing else; on a clone whose configured URL
is a network one, or that has none yet, it changes nothing, and the line goes
to GitHub instead (S280): to the https URL `.gitmodules` names since S413, which
lists its tags to a client with no key, or, on a clone that initialised the
submodule before S413 and has not run `git submodule sync`, to the SSH one,
which needs an ssh key ("Build" above). The teardown takes `--force` because a
plain `git worktree remove` refuses a worktree containing a submodule. The
`CLANG_FORMAT_MAJOR` export is the same override the gate needs here: without
it `test_clang_format_script` is red on the unmutated tree and the run refuses
before the first mutant, which is the guard working — a suite already red
cannot say whether it saw the mutant.

**The fixture has to be the tree its header names, and the baseline has to
have run something.** Two refusals, S239, both from what S097 verdict 2 walked
into on 2026-09-21. `require_clean_fixture` checks the whole worktree, not
`src/` alone: that step measured one clean in `src/` whose
`tests/test_search.cpp` and `adocs/specs.md` were edited in place, so its
header named a commit whose tests did not hold the mined row the run's kill
depended on. No pathspec, because a healthy fixture is clean everywhere — the
build directories and `.ref-builds/` are gitignored — and an allowlist would
leave the root `CMakeLists.txt`, `cmake/` and `clang-format.sh` outside it. The
header is printed before the guard refuses, so even a refused run records what
the fixture was:

```
worktree /home/max/ws/chesso/.ref-builds/mut at 0a9eddb clean
worktree /home/max/ws/chesso/.ref-builds/mut at 0a9eddb dirty: tests/test_search.cpp adocs/specs.md
list     /home/max/ws/chesso/tools/mutants   clean
```

**The mutant list is the exception, and the `list` line is why it is printed.**
`load_mutants` resolves the first argument against the shell's working
directory, not against the worktree, so the invocation above reads the **main
tree's** `tools/mutants/` while the fixture's own copy of it is never opened.
The fixture's sha therefore says nothing about the mutants a run applied: the
header names the path that was read and, when that path is inside a git tree,
whether that tree has it clean (`outside any git tree` when it is not).

And `require_baseline_tests` reads the test count out of ctest's own summary —
its last one in the log, since `--output-on-failure` prints a failing binary's
own output first and a binary that drives ctest, this suite included, has
summary-shaped lines in it — and refuses at zero. `--label S097_v2` is a label
no test carries: ctest selected nothing, exited 0, printed no summary line, and
the run read `baseline green, ? tests` and scored twenty mutants as survivors
over an empty suite in 154 s. A count missing because ctest hit its ceiling or
would not start is a different fault and says so with its exit code, rather
than blaming the label. Both refusals name the label or the paths, end at
`MUTATION-RUN-FAILED`, and print no score.

**Release only.** The root `CMakeLists.txt` adds `-Wall -Wextra -Werror`
everywhere and turns the unused-* warnings off in `Debug` alone, so a mutant
that deletes the last use of a local does not compile in the build the gate
runs. That is a fact about the mutant, and a Debug build would hide it. The mutants
in that class consume the symbol they orphan — `M12` inserts `(void)depth;`,
and every `(void)` in `tools/mutants/` is one of these — and any new mutant
that orphans a symbol needs the same. `M08` carried `(void)is_check_move;`
until S091 gave that symbol a second reader; it needs none now (S254).

**Verdicts.** The suite is the first oracle and the bench signature is the
second: OpenBench requires a `bench` node count that is the same every time and
Stockfish defines a functional change as one that leads to a different search
tree, so a signature that moves is a changed tree.

| suite | bench signature | `expected` | verdict |
|---|---|---|---|
| red | either | either | `killed` |
| green | moved | either | `survived` — a proved gap, no declaration can rescue it |
| green | same | `equivalent` | `equivalent` — not scored |
| green | same | `killed` | `survived` — the bench-blind class |

A mutant that does not compile is `stillborn`. A build that hits its ceiling, or
a run whose only failing rows are `(Timeout)`, is `unmeasured` -- not a kill,
and re-run with `--only` when the machine is quiet. **A `(Timeout)` beside a
`(Failed)` is a kill**, because the ceiling is then not the whole evidence and
the hang may be the mutant's own: `M22` leaves `test_uci_surface`, 9.26 s
unmutated, still running at 60 s while four other binaries fail on assertions,
`M31` does the same beside two, and a quiet machine reproduces both exactly.
Those are the only two ceilings in a 40-mutant pass and the rule that called
them unmeasured cost both (DEC-165). The score is killed over total less
equivalent, stillborn and unmeasured. The run exits 0 only when every verdict
equals its `expected`, which is what a completing step reads.

**A test that did not run is no kill (S339).** ctest lists three rows in the
shape of a failure for a test that ran nothing: `(Skipped)`, a test that exited
with its `SKIP_RETURN_CODE`, and `(Disabled)`, both under "The following tests
did not run:" with ctest exiting 0, and `(Not Run)`, an executable ctest could
not find, under "FAILED" with ctest exiting 8 (ctest 3.28.3, read on a scratch
project). None is a kill. Such a row is left out of the failing tests, out of
what caught the mutant and out of the TSV's `failing_tests`, and a run whose
only listed row is `(Not Run)` is `unmeasured`, as a ctest that failed to run
is. Before S339 the tool read each of them as an assertion: on a fixture where
one test skips, a mutant that changed nothing scored `killed`.
`test_bare_fen_relay` skips that way when no python imports python-chess, so on
such a machine every mutant would have read killed by it. A row left
`unmeasured` by its suite says why in its note, in the table's "not what the
list expects" lines and the TSV, since S342: `[no test asserted: test_x
(Timeout)]` or `[... (Not Run)]` for its only listed rows, `[ctest exited 1 and
listed no test]`, or the tool's own ceiling. A baseline with a `(Skipped)` or
`(Disabled)` test says so on the line after its green one, naming it; the
driver's gate prints this for its skipped test:

```
baseline did not run: test_skips (Skipped) -- a test that did not run kills no mutant
```

The count on the green line is ctest's own: it includes a skipped test and
leaves out a disabled one. A baseline with a `(Not Run)` row is never green:
ctest exits 8 for it, so the run is refused as red, naming the test --
`the unmutated worktree is red: 1 of 2 failed (test_gone)`.

**`expected="equivalent"` is a declaration, never an inference.** Equivalent
mutants are undecidable in general, so a person argues it in the mutant file and
the tool believes them. A still bench never argues equivalence on its own: 12 of
the 33 mutants of the 2026-09-04 review left the depth-9 counts and best moves
unchanged, and the suite caught ten of those anyway. Of the remaining two, one
is the declared equivalent and the other is the survivor S193 was written to
kill -- neither was ever equivalent because its bench held still.

**A new search rule ships with a mutant its test kills.** DEC-141 clause 2: add
the mutant to the matching `tools/mutants/*.py` with the next free id and
`origin="S<id>"`, commit the rule and its test, refresh the worktree to that
commit, run `--only M<nn>`, and paste the row — id, verdict, the killing binary
and its first assertion — into the step stamp. A `survived` row means the guard
test does not bite: fix the test, not the mutant. The tool prints every failing
binary rather than a count, because a kill by one golden alone is a weak one
(DEC-142) and only the list shows it.

**Cost, and it is in no gate.** **40 mutants in 3948 s — 66 minutes — on the
workstation, 2026-09-10** (41 since S192's fast check added `M34`, whose row is
92 s, and 47 since S207 added `M35` and `M36`, S208 `M37` and `M38`, and S215
`M39` and `M40`): about 85 s a row, being a ccache rebuild, the bench
and one serial run of the fast label, less the `mutant_list` label (below). Three rows run long because the mutant
makes the engine search more, `M22` worst at 442 s. One row on its own is
**168 s** measured, the baseline included — `--only M26` — which is what a
completing step pays under DEC-141 clause 2. Nothing runs it automatically; run
it after a change to `tests/` that adds or removes coverage, and not beside a
match — the coordinator holds the machine, and a busy one turns a passing test
into an `unmeasured` row. Detach it and watch the marker, which is
`MUTATION-RUN-DONE` or `MUTATION-RUN-FAILED` on every exit path:

```bash
nohup python3 tools/mutation_check.py tools/mutants .ref-builds/mut \
      > /tmp/mutation.log 2>&1 &
```

Per-mutant build and ctest logs, and a `results.tsv` of the whole table, land in
`.ref-builds/mut/build/mutation/`, which `.gitignore` covers.

`tests/test_mutation_check.py` is the tool's own gate, in the fast suite: a
throwaway git repository, a four-line `src/x.cpp` beside a committed `tests/`,
`adocs/`, root `CMakeLists.txt` and `.gitignore` to dirty, and `cmake`, `ctest`
and the engine as stubs on PATH. Forty cases, its class
`MutationCheckTest` — 1.6 s when S196 wrote the first twenty-four on an idle
machine, 6.9 s at thirty-one on 2026-09-22 with a match on every core, 8.6 s at
thirty-two and 5.5 s at thirty-three on 2026-11-11 with every core held, 12.7 s
alone at thirty-eight on 2026-11-12 at a load of 9.5 on 12 threads and 17 to
18 s inside the gate's `ctest -j12`, and 14.1 s alone at forty the same day at a load of 3.3 — and it
is what catches an anchor counted wrong, a revert that leaves a mutant behind, a
verdict on the wrong branch or a missing marker. Each was observed
red under a cut to the guard it names before it was kept -- the tool held to
its own rule (DEC-141). Three of them come from S196's own fast check and are
worth knowing before you edit the loop: a mutant whose pairs interact can fail
while being applied, with the first pair already on disk, so `apply_mutant`
sits inside the `try` that reverts; `SIGTERM` is caught and raised, because
Python's default disposition exits without unwinding and a detached run is
stopped with `kill`; and ctest's trailing summary belongs to no binary, so the
chunk that collects a failing test's output ends at it rather than at end of
file. S239's six went red under five cuts: the baseline count guard deleted,
which scored the mutant `survived` over `fast ?/?` exactly as 2026-09-21 did;
its exit-code branch removed, which blamed the label for a ctest that never
started; the status narrowed back to `src/`, which measured a tree whose
`tests/` was not the one its header claimed; the `list` line dropped; and the
count read from the first summary line in the log instead of the last, which
alone broke three cases. S338's two went red on a plant each: the run's
`-LE mutant_list` absent, and the anchors entry's labels cut to `mutant_list`
alone. S339's five went red on the tool as it stood: a quiet mutant over a
baseline with a skipped or a disabled test read `killed`, and so did one whose
only listed row was `(Not Run)`; a kill beside a skipped test listed that test
among what caught it; and five malformed pairs and an own-`m` entry with no
pairs each ended in a traceback, the pair with a number for its replacement
only after the baseline had run. S342's two went red on the tool as it stood:
twelve malformed entries each ended in a traceback, six of them after the
baseline, and an `unmeasured` row from a lone `(Timeout)`, a lone `(Not Run)`
or a ctest that listed nothing carried no note.
The sandbox's top, where a case writes its mutant list, has no `.git`, so the
tool runs under `GIT_CEILING_DIRECTORIES` at the top's parent, and the case
that reads that list as `outside any git tree` first shows that git finds no
repository from there and fails by name when it does (S416): under a `TMPDIR`
inside a checkout, each run that got as far as the list's header line asked
that checkout about a list written at the top, and with `TMPDIR` under its
gitignored `.tuning/` the header read `clean`. A run refused before that line
asks git nothing about the list; every run gets the ceiling all the same, which
is harmless there and simpler than choosing.

**`test_mutant_anchors` holds the real list to the tree, in the fast suite
(S338).** The file's second class, `MutantAnchorsTest`, reads `tools/mutants/`
with the tool's own `load_mutants` and `validate` against the `src/` beside it.
It imports them rather than running the tool, because `main` refuses the main
tree and wants a clean commit and a green baseline, none of which bears on an
anchor; it builds nothing and applies nothing. Four cases, 0.15 to 0.16 s
in ctest with every core held. It is red when a mutant file does not load or
defines none, an entry is malformed (below), the directory holds no mutant
file, an id repeats, an `expected`
is neither verdict, a file is outside `src/` or missing from it, a mutant has no
pair, a pair that is not two strings or a pair that changes nothing,
and when an anchor matches no line or more than one. Each of the validator's
reds names the mutant and its file, and an anchor's its count and text too:

```
M22_castling_rights_on_capture in /home/max/ws/chesso/tools/mutants/board.py: pair 0 anchor occurs 0 times in src/bitboard.cpp, needs exactly 1
    anchor 'board->castling & castling_rights[move.from] & castling_rights[move.to]);'
```

**The fix is a re-anchor, never a deletion**: the pair takes the text the tree
now holds at that site, and the mutant keeps what it breaks. A mutant file that
does not compile or raises while loading is a Python traceback ending at its
own line. Two malformed shapes are refusals by name instead, since S339, where
each was a traceback naming neither mutant nor file: a pair that is not an
(old, new) pair of strings -- a bare string, one or three strings, a number for
either side -- reads `<id> in <file>: pair <n> is not an (old, new) pair of
strings: <the pair>`, and in a file that brings its own `m`, as the two
evidence copies under `adocs/data/` do, an entry that gives no pairs reads
``<id> in <file>: an entry from the file's own `m` gives no pairs``. Since
S342 every entry passes one shape check as it is loaded, and the rest of the
malformed shapes are refused the same way, before the baseline: an own-`m`
entry that leaves out `id`, `file`, `klass` or `note` reads ``gives no
<field>``; one that is not a mapping reads `a <type>, not a mapping of a
mutant's fields`; an `id`, `file`, `klass` or `note` that is not a string, from
either `m`, reads `<field> is not a string: <value>`, and an `origin` that is
neither None nor a string and own-`m` pairs that are not a list or tuple are
refused alike. An entry with no usable id is named by its index in its file,
`entry <n> in <file>`, counted from 0. Before S342 each was a `KeyError`,
`ValueError`, `AttributeError` or `TypeError`, a missing `klass` or `note` and
a non-text `id`, `klass`, `note` or `origin` only after the baseline had run.
S102 is why this test exists:
giving `outside_pawn_terms` a sixth argument left `PT08`'s anchor in
`tools/mutants/S118_pawn_cache.py` matching nothing, the tool would have
refused every run over the directory, and both gates stayed green, because
nothing in them read the real list. A candidate that moves an anchor now goes
red in its own fast gate, a screen's included, and its re-anchor lands with it.

What it does not cover. **A mutant that validates and is no longer killed is
still the mutation run's to find** -- a test that stopped biting, or an anchor
that still matches once at a site whose meaning moved. So is a mutant that no
longer compiles, and one whose first pair makes its second ambiguous, which
`apply_mutant` refuses at run time (`P01` in the driver's gate). It reads
`tools/mutants/` only, never the two evidence copies under `adocs/data/`. And
**the loader reads only the `*.py` files directly in the directory it is
given**: a mutant file saved under another name, or one directory down, is not
read and nothing says so, in a mutation run or here, because this test's
precondition filters the directory the same way. That stays as it is (S339).

**A mutation run leaves it out.** A mutant applied removes its own anchor, so
inside a run this test is red -- under 261 of the 264 mutants the day it landed
-- and each would score killed by a test that never ran the engine. Its ctest
entry carries the label `mutant_list` beside `fast`, and every ctest call the
tool makes adds `-LE mutant_list`, so a run's baseline count is the fast
label's less one. The 2026-09-04 review's own driver,
`adocs/data/2026-09-04_test_review/run.py`, is evidence and is not edited: it
runs `ctest -L fast` with no exclusion, and re-run on a tree after S338 it
would credit `test_mutant_anchors` with nearly every kill.

**The registration is checked as cmake reads it.** `MutantAnchorsTest` reads
the live calls in `tests/CMakeLists.txt`, comments dropped, line and bracket:
every `add_test` whose command mentions `test_mutation_check.py`, whatever the
interpreter, has to name exactly one class of the file after it and nothing
else, every class has to have such an entry, and every entry running
`MutantAnchorsTest` has to carry `mutant_list` in the labels its last live
`set_tests_properties` leaves it. Labels set through `set_property` are refused
rather than read. An entry naming no class, a `-v` or a `Class.method` would run
this class under `fast` alone; a commented-out `set_tests_properties` is no
registration. Its first form read the raw text with two regexes, and S338's
fast check found four such registrations it passed green. The fixture case
`test_the_registration_guard_reads_what_cmake_reads` plants those four and four
more into a registration the guard passes; the first form passed six of the
eight. That the anchors entry keeps `fast` is checked by
`MutationCheckTest`, because an anchors entry without it stops running, and
its own guard with it.

## Format

```bash
./clang-format.sh           # format in place
./clang-format.sh --check   # dry run, non-zero if anything is unformatted
```

Pins clang-format major version 23 and refuses to run on anything else,
deliberately: clang-format changes its output between major versions and an
unpinned formatter rewrites files nobody touched. Override with
`CLANG_FORMAT_MAJOR=15 ./clang-format.sh --check`.

Covers every `.c .cc .cpp .h .hpp .hh` file git reports as tracked **or
untracked and not ignored** — `git ls-files --cached --others
--exclude-standard`. So a source file you have just written is checked before it
is staged, which is the whole of S054: until then the selection was
`git ls-files` with no flags, the index only, and a step that added a file got a
vacuous pass for exactly the files it added. `--exclude-standard` is what keeps
the generated sources under `build*/` and the checked-out engine copies under
`.ref-builds/` out, so those stay unformatted; a file the index still names but
the worktree no longer has is skipped rather than handed to clang-format, which
cannot open it. `test_clang_format_script` holds all of that.

## Measure

Node counts first, timings second. `bench_movegen` verifies perft counts before
printing anything and reports its own resolution — the disagreement between the
two halves of the run. Anything smaller than that resolution has not been shown
to exist.

```bash
./build/tests/bench_movegen        # perft and generator throughput
./build/tests/bench_movegen -r 40  # long enough that a profiler window cannot leave the phase
```

### The node signature

One number for the whole search tree, over eight fixed positions at a fixed
depth. It is what every commit touching `src/` carries and what `tools/gate.sh`
checks; `MANUAL.md` has the command's contract and its caveats.

```bash
chesso bench                          # the argv form OpenBench runs
printf 'bench\nquit\n' | chesso      # the same number over stdin
chesso bench 9                        # a shallower run; NOT the signature
```

**At `S189`, on the workstation: `24880255`. At `S203`: `26851183`. At `S207`:
`26491479`. At `S208`: `30046849`. At `S042`: `27322394`. At `S024` v1:
`22363740`, reverted the same day on H0 (DEC-194), so the shipping total went
back to `27322394`. At `S109`: `7111579`** — the shallow-depth pruning block
takes 74 % of the tree, which is what four rules skipping quiet moves at every
non-PV node do, and the SPRT is what says whether the tree it leaves is a
better one. **At `S210`: `7105111`**, 0.09 % less on the bench positions:
quiescence no longer enters a child that a move -- any move, not only a
capture -- leaves without the material to mate, and scores it a draw instead
(F22); over the census corpus the rule cost 0.018 % more nodes, so the sign is
the positions', not a saving. **At `S091`: `6267842`. At `S222` phases one and
two: `5950740`**, 5.1 % less — a one-ply continuation table summed into the
quiet ordering score reorders every quiet, and a better order is a smaller
tree; whether it is also a better move is the lane's SPRT to say and not this
number's (DEC-019). Its nps cost is real and just outside what this machine
calls noise: 3889177, 3908460, 3832251 and 3960101 before against 3771750,
3771310, 3755609 and 3731702 after, four interleaved pairs on an idle machine.
The two groups do not overlap — the slowest before-reading is above the fastest
after-reading — and the means are 3897497 against 3757593, **3.6 % of nodes per
second** for two extra dependent loads per scored quiet, one extra graded
update per cutoff and a 1.125 MiB table. **At `S222` phase three, the fitted
vector: `5685915`**, a further 4.5 % less. Nothing was added: the eleven
history axes the lane fitted moved from their seeds to the values
`src/search_params.hpp` now carries, and a differently graded history orders
quiets differently, which moves every count downstream of it. Only games say
whether the smaller tree is a better one (DEC-019), and
`adocs/data/S222_sprt.sh` is the run that asks — it asked, and H1. **At `S098`
verdict 1, the history-scaled reduction and its removal: back to `5685915`**,
exactly S222's number, and that equality is the entry. The rule scaled the late
move reduction by the move's own history and re-pointed S109's gate to the same
helper; it measured zero at every scale it was given and left the tree
(DEC-213), so the tree this line sits on is the tree before it, bench signature
and `tools/search_bench.py` counts and best moves alike — which is INV-6's own
proof that the removal is a revert and not a rewrite, and why no SPRT is owed
for it. **At `S231`, the two-ply continuation table: `5443203`**, 17.2 % *more*
— the first ordering change in this ledger to move the number that way. A
second history term reorders every quiet again and the tree it leaves is bigger
on these eight positions; whether it is a worse tree is the SPRT's to say and
not this number's (DEC-019), and the lane that fits the two tables' six axes
runs before that verdict. Its nps cost is the first table's again: 3736998,
3728551, 3717272, 3875452, 3670493 and 3707966 before against 3717778, 3564005,
3576959, 3576527, 3555427 and 3577747 after, six interleaved pairs, **−3.84 %
paired with a standard error of 0.95 %** — one more dependent load per scored
quiet, one more graded update per cutoff and a second 1.125 MiB table, which is
S222's 3.6 % shape repeated. Taken at a load average of 2.0 on twelve threads
rather than on an idle machine, which is why it is quoted with its interval and
not as a point. **At `S231` phase three, the lane's fitted vector: `4393575`**,
19.3 % less than phase one and 5.4 % *below* `3a649c0`'s own 4646334 — the tree
the two-ply table grew is smaller than the tree it grew from once the fit has
had it. Nothing was added: six continuation defaults moved to the values
`adocs/data/S231_spsa_trajectory.tsv` ends on, and the seeded equal authority
was what had been growing the tree. Whether the smaller tree is a better one is
`adocs/data/S231_sprt.sh`'s to say and not this number's (DEC-019). **It said
no: back to `4646334`, `3a649c0`'s own total to the node.** The gainer SPRT
accepted H0 at `nElo -3.40 +/- 6.20` over 12070 games and the pre-registered
reading reverted `src/` whole, so this entry is the ledger's second equality
rather than a new number — and it is the whole-revert proof, the same argument
S098 verdict 1's `5685915` makes one line up: identical bench signature and
identical `tools/search_bench.py` counts and best moves at depths 9 and 12
against a `3a649c0` worktree build, which is INV-6's form of it. Two ordering
trees smaller than this one and one 17 % larger were measured getting here and
none of the three was worth Elo.

**At `S095`: `4579468`**, 1.4 % less than the revert's `4646334` — one more
ply of late move reduction at every node whose table entry carries no move,
which in a cold-table bench is most of them. The term
is inert at its off value and that is proved on the tree rather than argued:
the tune build at `LmrNoTtMove` 0 and a Release rebuild with the X-macro
default forced to 0 both print `4646334`. Whether the smaller tree is a
better one is `adocs/data/S095_sprt.sh`'s to say and not this number's
(DEC-019); `tools/search_bench.py` disagrees in sign across its three
positions at both depths and moves kiwipete's best move at depth 12, which
is the ordinary signature of a reordering.

**At `S097` verdict 1, the singular extension: `5066204`, +10.63 %.** The first
number in this ledger that goes **up** for a reason other than a reordering: the
node whose table entry names a move much better than every alternative is
searched again at half depth with that move set aside, and the move is then
searched a ply deeper. Both halves cost nodes at a fixed depth by construction,
which is why the step's own instrument is the other one --
`adocs/data/S097_fixed_node_depth.py`, the depth reached at `go nodes 1000000`,
which reads 17/13/17 on the parent and 16/13/15 here. `tools/search_bench.py` is
**identical on all three positions at depth 9**, because `SeMinDepth` was 10 and
no node in a depth-9 iteration is deep enough to verify anything; at depth 12
kiwipete falls 578047 to 459115 with its best move moving `d5e6` to `e2a6`,
tactical grows 173394 to 239314 and midgame does not move. The multicut ships
inert beside it and its off value is proved on the tree with the full bench
signature: the tune build at `SeMultiCut` 0 prints `5066204` and all eight
`bestmove` replies of the Release binary, and at 1 it prints `4493659`, which is
what verdict 2 will be measured on. Whether a bigger tree that reaches a
shallower depth is a better one is `adocs/data/S097_v1_sprt.sh`'s to say and not
this number's (DEC-019).

**At `S097` verdict 2, the multicut: `4493659`, −11.30 %.** One default and
nothing else in `src/` — `SeMultiCut` 0 to 1 — because the rule it turns on
shipped inert with verdict 1 and the release build folded the branch away at 0.
**The direction is the opposite of verdict 1's and it is pre-registered rather
than read off afterwards** (`adocs/data/S097_v2_sprt.sh`): a multicut prunes, so
the tree at a fixed depth should shrink and the depth at a fixed node budget
should rise, where the extension bought its depth by growing the tree. A total
that does not move would be a rule firing nowhere and a reason to look at the
gates before a night is spent on the match, which is what DEC-212 and DEC-214
price. That the switch is live was already measured at verdict 1 on its own
tree — the tune build printed `5066204` at `SeMultiCut` 0 and `4493659` at 1,
−11.3 % — and the number above is the Release build's own on the tree this
verdict lands on. That tree is a rebase onto S132's landing `474c288`, whose own
commit line reads `Bench: 5066204` — verdict 1's total unmoved, which is what a
time-management change does to a fixed-depth bench — so the reference here is
expected to be the same number. **Expected is not measured**: both sides are
re-taken on the rebased tree rather than carried across, because a pair quoted
across two trees attributes nothing. Measured: the reference printed `5066204` as expected and the
candidate `4493659`, and the tune build at `SeMultiCut` 0 printed the
reference's total with all eight `bestmove` replies identical — the off value
proved on the tree with the full signature (DEC-215). Re-taken after the
rebase onto `f02f59a` and reproduced to the node, replies included; the
candidate's own eight are the reference's as well, so the rule prunes an
eighth of the tree and moves no answer the bench reads.
`tools/search_bench.py` is **identical on all three positions at depth 9**,
because the block wants `ply > 0` at a remaining depth of at least
`SeMinDepth` and a depth-9 root has no such node; at depth 12 midgame falls
154388 to 149688 and tactical 239314 to 219544 while kiwipete is flat at
459115 to 459216, and **no best move moves at either depth**, nor does any of
the eight on the bench. `adocs/data/S097_fixed_node_depth.py` at
`go nodes 1000000`, Hash 16, is the instrument that shows what the pruning
buys: **16 / 13 / 15 to 17 / 13 / 15**, total 44 to 45, so the multicut gives
back one of the two plies the extension cost at a fixed budget. Whether a
smaller tree that reaches further at a fixed budget is a better one is
`adocs/data/S097_v2_sprt.sh`'s to say and not this number's (DEC-019).

**At `S188`, the check extension: `5756104`, +28.1 % -- and then `4493659`
again, because the rule left the tree on its own verdict.** The ledger keeps
both halves because the pair is the lesson. Three forms were measured before a
game was played, against the bar DEC-228 stated -- at most one ply lost on any
of the three `search_bench` positions at `go nodes 1000000` and at most two in
total, `bench` under +30 %, every fast-suite case inside its ceiling:

| form | `bench` | | fixed-node depths | `test_mate_breadth` |
|---|---|---|---|---|
| every move that gives check | `8744373` | +94.6 % | 15 / 11 / 14, total 40 | 212 s, over its 120 s ceiling |
| + the safe-check gate, `see_ge(board, move, 0)` | `7748319` | +72.4 % | 17 / 12 / 15, total 44 | 114.9 s |
| + the horizon restriction, `depth <= CheckExtMaxDepth` | `5756104` | **+28.1 %** | 16 / 13 / 15, total 44 | 109.2 s |

The third met every clause and was the one the SPRT measured: **H0, `Elo
-13.84 +/- 8.95`, `nElo -17.71 +/- 11.44` over 3542 games**, the interval
wholly below zero, so the rule was removed in the same step and `bench` is
`4493659` again -- `d819a09`'s own total, with all eight `bestmove` replies
identical to a build of that commit and `tools/search_bench.py` identical at
depths 9 and 12, which is INV-6's discharge of a removal. **What the
instrument could and could not see**: the fixed-node depths said the third
form cost one ply where the first cost five, and the S145 mined set said it
found 180 mates at depth 10 against 146 -- the largest move that instrument
has recorded -- and the games priced both at -13.84 Elo. A fixed-depth mate
count is a reading of a larger tree and not of a better one (DEC-019), and
this pair is the sharpest example of that the ledger holds.

**What the four settings cost, kept because the shape is worth more than the
verdict.** `LmrHistDiv` was seeded at half the saturated history band, 8675,
where the term read `5968045`, +4.96 %; the step's own census then measured
that value as reached by 0.011 % of the sites the rule reads
(`adocs/data/S098_v1_hist_census.txt`) and it was re-seeded to the census's
75th percentile, 430, at `9133516`, +60.6 %; DEC-212 then fitted both constants
in their own SPSA lane over 60000 games, which returned 699 and a clamp of 3 at
`11046420`, +94.3 % — **the largest single move this ledger has ever recorded,
and it lost**: `nElo -3.70 +/- 6.34` over 11524 games, H0
(`adocs/data/S098_v1_sprt.log`). The pre-registered second bisection leg took
the divisor to the census p90, 1442, at `9268371`, +63.0 %, and lost again:
`nElo -2.94 +/- 5.95` over 13078 games, H0
(`adocs/data/S098_v1_leg2_sprt.log`). A `bench <depth>` sweep on the tune build
at `LmrHistClamp 0` against the shipped clamp is what made the first seed's
inertness visible, and the four rows are worth keeping side by side as the
shape of an inert setting beside three live ones — at 8675 with clamp 2: +0.00,
+0.00, +0.00, −0.02, −1.33, +4.96 per cent over depths 9 to 14; at 430 with
clamp 2: +0.60, +28.04, +23.61, +41.47, +35.75, +60.63; at the fitted 699 with
clamp 3: +16.21, +26.70, +31.81, +70.69, +63.54, +94.28; at 1442 with clamp 3:
+4.07, +14.80, +14.30, +27.87, +30.36, +63.01. **The off column was the
parent's totals exactly at all four settings and every depth**, which is the
inert-by-rebuild property
measured over the whole engine rather than argued.

**At `S098` verdict 2, the node-type adjustments: `5469072`, −3.81 %.** Four
signed plies on the reduction — `LmrCutNode`, `LmrNotImproving`, `LmrTtCapture`
and `LmrPv`, the last subtracted — with S109's shallow-depth gate reading the
same adjusted number. The by-depth ablation on the tune build, the shipped seeds
against all four at 0, is the first one in this ledger that is **not monotone**:
−21.74, −10.04, −17.70, **+3.77**, −10.46, −3.81 per cent over depths 9 to 14,
with the off column the parent's totals exactly at every one of them. A signed
rule does not cost the same in both directions — three terms lengthen the
reduction and the PV term shortens it — so which effect wins at a given depth is
a property of that depth's tree. `tools/search_bench.py` says the same from the
other side: all three positions smaller at depth 9 (51189 → 22078,
146616 → 104682, 39389 → 29842) and two of three larger at depth 12
(143205 → 205096, 570238 → 646466, 148060 → 149330), with midgame's depth-9 best
move moving `c3d5` → `g5f6` and every other best move the parent's. Whether a
mostly smaller tree is a better one is `adocs/data/S098_v2_sprt.sh`'s to say.

**At `S098` verdict 3, the re-search depth: `4025871`, −26.39 %.** The
zero-window repeat a reduced late move that beat alpha is owed no longer always
runs at `child_depth`: it goes one ply shallower where the score beat alpha by
less than `LmrShallowerMargin` with a reduction of at least 2, and one ply
deeper where it cleared the node's own fail-soft best by `LmrDeeperMargin` with
a reduction of at least `LmrDeeperMinReduction`. The by-depth ablation on the
tune build, the shipped seeds against `LmrShallowerMargin` 0 and
`LmrDeeperMinReduction` 126, is the second non-monotone row in this ledger and
the first that **changes sign**: +12.61, −0.65, +4.10, −18.40, −20.32,
−26.39 per cent over depths 9 to 14, with the off column the parent's totals
exactly at every one of them. The rule costs at shallow depths and pays at the
depths a game at the harness control reaches, because the shallower path fires
on nearly half of all re-search sites and saves a ply at each while the deeper
path spends one on 4.6 % of them and every ply it spends opens a subtree that
grows with depth (`adocs/data/S098_v3_research_census.txt`; 4.6 % is the share
of the **path after precedence**, the shallower path being tested first — its
condition alone holds on 6.9 %). `tools/search_bench.py`
disagrees with `bench` about the sign at depth 9 and that is the same crossover
read from the other side: midgame **grows** 22078 → 51048 with its best move
moving `g5f6` → `c3d5`, while kiwipete 104682 → 104849 and tactical
29842 → 29842 do not move at all; at depth 12 all three shrink,
205096 → 115959, 646466 → 471175, 149330 → 134331, with every best move the
parent's. Whether the shallower tree is a better one is
`adocs/data/S098_v3_sprt.sh`'s to say.

**At `S098` verdict 3's bisection leg 1, the shallower path off: `4646334`,
+15.41 % on the verdict-3 tree it lands on and −15.04 % on the `efdbc9b` both
runs measure against.** Verdict 3's SPRT read H0 with the whole interval below
zero, and its pre-registration bisects the rule one path at a time:
`LmrShallowerMargin` ships at 0, its own off value, so the shallower branch is
never taken and the deeper path is the whole rule. The by-depth ablation on the
tune build, the shipped seeds against `LmrDeeperMinReduction` 126 — which with
the shallower path already off is the whole rule's off value — is the first row
in this ledger whose predecessor's sign change **disappears**: −0.01, −3.42,
−3.73, −1.92, −6.04, −15.04 per cent over depths 9 to 14, smaller at every
depth and flat at 9, against verdict 3's +12.61, −0.65, +4.10, −18.40, −20.32,
−26.39. The off column is the parent-before-the-verdict's totals exactly at
every depth, as verdict 3's was, and the only thing that moved between the two
rows is the shallower path — so the shallow-depth growth verdict 3 measured was
that path's. `tools/search_bench.py` reads the same tree from the other side
and disagrees about the sign at depth 12: midgame 205096 → 155612 against the
reference while kiwipete 646466 → 683624 and tactical 149330 → 152138 grow, and
at depth 9 two of the three are node-identical to the reference (104682 and
29842) with midgame 22078 → 21995. **Every best move is the reference's at both
depths**, which puts back the one verdict 3 moved (midgame's depth-9 `g5f6` →
`c3d5`). Whether the deeper path alone is a better engine is
`adocs/data/S098_v3_leg1_sprt.sh`'s to say.

**At `S098` verdict 3's shallower path removed: `4646334`, unchanged.** Leg 1
read **H1** — `Elo 5.75 +/- 4.37`, `nElo 7.44 +/- 5.65`, LLR 2.97 over 14510
games in 6 h 49 m — which is the outcome its pre-registration named as the one
where the path leaves, so `LmrShallowerMargin`, the branch it switched off, the
`reduction >= 2` guard written only for that branch and the floor at 1 that
only that branch could reach are gone from `lmr_research_depth`, with five
mutants and one golden row. **The removal is behaviour-neutral at the shipped
configuration and that is what makes it free of an SPRT** (INV-6): the constant
already shipped at 0, so no input reached the branch, and the three instruments
say so rather than the argument. `bench` is `4646334`, leg 1's total to the
node. `tools/search_bench.py` reproduces leg 1 exactly at both depths — 21995 /
104682 / 29842 at depth 9 with `g5f6` / `e2a6` / `d7c8q`, and 155612 / 683624 /
152138 at depth 12 with `c3d5` / `e2a6` / `d7c8q`. On the tune build at
`LmrDeeperMinReduction` 126, which with the shallower path gone is the whole
rule's off value, the total is `5469072` — the `efdbc9b` reference's own
signature, so the off tree is still exactly the engine before the verdict.
There is no ablation row to add: the removal does not move the tree, and the
by-depth row the tune build prints is leg 1's above.

**At `S132`, the node-fraction time manager: `5066204`, unchanged, and the
equality is the entry.** The step adds two things and only one of them could
move a tree. The counting half -- a snapshot of the node counter before each
root move and a bucket keyed on the move after it -- reads the counter and
writes a number nothing in the search consults, so `bench` prints the
parent's total **to the node with all eight `bestmove` replies identical**,
and `tools/search_bench.py` reproduces `9fdd9fb` exactly at both depths:
21479 / 102462 / 33148 with `g5f6` / `e2a6` / `d7c8q` at depth 9, and
154388 / 459115 / 239314 with `c3d5` / `e2a6` / `d7c8q` at depth 12. That is
INV-6's own form of "behaviour-neutral", and it is why no SPRT is owed for
that half (DEC-083). What it is not is *free*, and "expected to be free" was
not taken on trust: the `ply == 0` test sits in the move loop every node
runs, and 12 interleaved `bench` pairs price it at **-0.10 %, sd 1.65 %, se
0.48 %, 95 % [-1.03, +0.83]** of nodes per second -- 3583659 nps against
3579527 -- with `hyperfine -w 1 -r 10` agreeing at 1.434 s +/- 0.023 against
1.438 s +/- 0.019, at a one-minute load of 1.1 to 1.5 on twelve threads.
Inside this machine's noise floor either way. The multiplier half moves no
node at any fixed depth by construction -- it decides when iterations stop --
and the tune build says so rather than the sentence: `bench` is `5066204` at
`TmNodeScalePct` 0, at its shipped 151 and at `TmNodeBasePct` 400 alike. So
this ledger cannot see the rule at all, the off value's proof is the probe
and not the total (DEC-215), and `adocs/data/S132_sprt.sh` is the only thing
that can price it.

**At `S236`, history as a fraction of a ply: `4493659` -> `6858745`, +52.6 %.**
The step ships two things and only one of them moves a node. The accumulator --
the reduction table in ticks of a ply, the node terms scaled to match, the sum
rounded once -- is **bit-identical to the parent at the rounding it ships**,
`LmrRoundBias` 0: the tune build at `LmrHistClamp` 0 prints `4493659` with all
eight `bestmove` replies identical and `tools/search_bench.py` reproduces
`444b808` exactly at both depths, 21479 / 102462 / 33148 with g5f6 / e2a6 /
d7c8q at depth 9 and 149688 / 459216 / 219544 with c3d5 / e2a6 / d7c8q at depth
12. That is INV-6's own form and it is what DEC-215 asks an off value to be
proved by. It is not free in principle -- the table grew from 4 KB to 16 KB --
and twelve interleaved bench pairs of those two identical trees price it at
**the candidate a half per cent faster, not slower**: 3826388 nodes per second
for the parent against 3845136 for the candidate, +0.49 % on the means and
+0.52 % paired, where the run-to-run spread is 1.8 % and 1.2 % and the paired
spread 2.1 %, at a one-minute load of 1.3 on twelve cores. Half a per cent
inside a two per cent spread shows no cost and no speed-up either: the growth
is below this machine's noise floor, which CLAUDE.md puts at 3 %. The runs are
`adocs/data/S236_nps_interleaved.txt`, and the tune build is deliberately not
the binary they use -- its parameters are mutable globals and it would price
its own indirection.

What moves the total is the history term, and it moves it a long way in the
direction that costs time: a quiet the history tables like is reduced **less**,
so the tree grows. The census behind the two constants
(`adocs/data/S236_hist_census.txt`) says the term changes the whole-ply
reduction at 12.54 % of reduction sites and 5.42 % of them by two plies, because
`LmrHistClamp` **shipped on its declared cap at this verdict** -- the entry
below is S236 v2, which flipped it to 1024. At that clamp the same divisor moves
the same 12.54 % by one ply each and `bench` reads 5193174, +15.6 %; at 512,
5406957, +20.3 %. **So half of this entry's +52.6 % is the cap**, and the number
to watch when either constant moves is this one.

**One golden moved with the tree and was re-derived, not relaxed.**
`tests/test_search.cpp` "pruning does not hide a forced mate" carried a row
S095 mined -- a mate in 2 the unguarded no-table-move term hides at depth 11.
On this tree the shipped build reports that position as a mate in **3** at
depth 11 and finds no mate at 12, so the row stopped being true of the engine
it guards. It was re-mined by its own script on the candidate tree
(`adocs/data/S236_remine.log`, DEC-142), and the row it returned holds at
distance 2 over **all ten swept depths** with the unguarded build losing
exactly one of them. The old row's text is kept in the case's GOLDEN block
because an H0 on this step restores the tree it was mined on -- the S188
sequence, which did the same thing and then undid it.

**The rounding the step was written for is not in the tree.** `LmrRoundBias`
512, round-to-nearest, loses the mate in `tests/test_search.cpp` "pruning does
not hide a forced mate" -- and so does every bias from one tick upward with the
term live, which was established by building six of them. The row is knife-edge
at depth 14 from a cold table and any upward move of the reduction loses it. The
parameter therefore ships at 0 with its rule live behind it, the shape
`LmpDepthCoeff` has had since S109, and the release suite cannot see the rule at
all: `tests/test_search_params.cpp` "the rounding bias moves the boundary it is
the rule for" is where it is guarded, in the build that can set it, and W01 in
`tools/mutants/S236_fixed_point_lmr.py` is declared equivalent for the same
reason.

**At `S236` v2, the same term at half the reach: `5193174`, +15.6 %.**
Verdict 1 read a walk -- nElo -2.05 +/- 5.44 over 15658 games, an interval
reaching above zero -- and DEC-231's one pre-registered follow-up is a single
default: `LmrHistClamp` 2048 -> 1024. The census had said before any game what
that does, and the bench agrees to a tenth of a per cent: the same 12.54 % of
reduction sites move, every one of them by one ply instead of a twentieth of
them by two, and the tree grows **+15.6 %** over the parent instead of +52.6 %.
So this entry's number is the same rule at a third of the price. **The eight
replies are the parent's, all of them** -- at 2048 two of the eight moved -- so
on the bench set this reach changes how much tree the engine spends and not
what it decides; `search_bench` says the same at fixed depth, 25231 / 104152 /
29307 at 9 and 221227 / 485833 / 204838 at 12 with every best move unchanged,
the third position shrinking at both while the first two grow. The off value is unchanged and
still proves itself: at `LmrHistClamp` 0 the engine is `666b5a0` to the node
with all eight replies identical. **A second mined mate row moved with the
flip** -- S097's, "mate the multicut hides", which the 2048 tree still passed --
and it was re-derived by `adocs/data/S097_mine_mate_row.py` on this tree, both
old rows kept in the case's GOLDEN block against an H0 that restores them.

**At `S236`'s removal, the term out and the accumulator kept: `4493659`, the
whole-ply engine's own total again.** Two verdicts and no gain: the fractional
history reduction read a walk at two plies of reach (nElo -2.05 +/- 5.44 over
15658 games, `3243c3f`) and a second walk at one (nElo 3.38 +/- 3.40 over 40000,
the harness's limit, `7b47d9f`), so DEC-231's pre-registered reading took the
term out. What went: `LmrHistDiv`, `LmrHistClamp`, `lmr_history_ticks`, the
pre-make read of the sum for the reduction, the third argument through
`lmr_adjusted_reduction` and `lmr_depth_of`, the term's cases and mutants W03 to
W05. **What stayed is the accumulator** -- the table in ticks of a ply,
`LMR_SCALE`, `lmr_plies_of` and `LmrRoundBias` at 0 -- because it is
behaviour-neutral at that bias and because S237 and S238 were to need a
reduction that can carry a fraction. The second reason did not hold: both
left on their H0s without carrying one, S237 having moved whole plies and
S238 measured at 1024 ticks, one ply, so the first is what keeps the unit.
This entry is the proof of it: `bench` is `666b5a0`'s to the node with all
eight `bestmove` replies identical, and `tools/search_bench.py` reproduces it
exactly at depths 9 and 12, 21479 / 102462 / 33148 and 149688 / 459216 /
219544. A reduction table of `int32_t` ticks that plays as a `uint8_t` table
of plies is what the engine now carries, and the nps cost of that width was
measured at the first landing and is below this machine's noise floor
(`adocs/data/S236_nps_interleaved.txt`).

Three mined goldens moved with the term and came back with it: S095's mate row,
S097's mate row and `test_mate_carry`'s `C_mate7_depth11` ceiling, each restored
by dropping the candidate's own grid from its re-derivation rather than by
editing a number (DEC-142 in both directions). The rows the term's trees used
stay recorded beside them.

**At `S234`, the table's score as the node's estimate at the reverse-futility
margin: `4493659` -> `4803214`, +6.89 %.** The rule is S109's and is not new --
the estimate has fed the futility margin in the move loop since that block
landed -- so what this step changes is the number the **reverse-futility** test
is decided on and the bound it returns. The total moves by construction and in
both directions: a node whose entry carries a certified lower bound above its
static score now cuts off where it used to search, and one whose entry carries a
certified upper bound below it now searches where it used to cut off, so the two
do not cancel at a fixed depth and INV-6 does not discharge this step. One of
the eight `bestmove` replies moves, kiwipete's `e2a6` -> `d5e6`.

**The off value is proved on the tree and not declared from a range's end**
(DEC-215): a Release build with `RfpTtEstimate` defaulted to 0 prints
`4493659`, `7c12686`'s own total to the node, with all eight replies identical
(c3d5 e2a6 d7c8q g7h8q d8e7 a1b2 e5e6 e5e6), and `tools/search_bench.py`
reproduces that commit exactly at both depths -- 21479 / 102462 / 33148 with
g5f6 / e2a6 / d7c8q at depth 9 and 149688 / 459216 / 219544 with
c3d5 / e2a6 / d7c8q at depth 12. That equality is what an H0's revert returns
to and it is INV-6's own form.

**`search_bench` disagrees with `bench` about the sign, and the disagreement is
the shape of the change.** At depth 9 midgame **grows** 21479 -> 48522 with its
best move moving `g5f6` -> `c3d5` while kiwipete falls 102462 -> 85714 and
tactical 33148 -> 28080; at depth 12 all three shrink, 149688 -> 129499,
459216 -> 411457 and 219544 -> 172984, with every best move the parent's. A
rule that both buys cutoffs and takes them away does not move every tree the
same way, and a single total hides that. Whether the tree this leaves is a
better one is `adocs/data/S234_sprt.sh`'s to say and not this number's
(DEC-019).

**What it costs on a cold fixed-depth mate sweep, stated because it is not
flattering.** Over the 141 positions of S095's mate candidate set at depths 3 to
12 -- 1410 cells, the regime `search_fen()` and the mining driver use, not the
iterative deepening a game plays -- the candidate reports **489 mate cells
against the parent's 497**, sixteen rows losing one somewhere and nine gaining
one (`adocs/data/S234_remine.log`). One of the sixteen is the row
`tests/test_search.cpp` "pruning does not hide a forced mate" carried for S095,
which is why that golden was re-mined; the position and its distance survived
and only the depth moved, 11 to 8. A fixed-depth mate count is a reading of a
different tree and not of a better one (DEC-019) -- S188's check extension found
180 against 146 on the S145 set and lost 13.84 Elo -- and the instruments that
are not cold single-depth searches are unmoved: `test_engine`'s mate safety over
48 constructed mates, `test_mate_carry`'s grid, and the engine driven through
iterative deepening, where that row's mate in 2 comes back at every depth from 3
to 12 with node counts identical to the parent's at Hash 16 and at Hash 4.

**At `S235`, the reverse-futility return blended toward beta: `4803214` ->
`4823539`, +0.42 %.** The rule that decides is untouched
and the nodes that prune are the same nodes -- what moves is the number a pruned
node hands its parent: `beta + (bound - beta) * RfpReturnWeight / 100`, where
`bound` is what the site's own test argued and the weight ships at the declared
range's midpoint, 50. The total moves because a smaller fail-soft bound is a
weaker claim: the parent's own best score, the entry it stores and the
aspiration window above it all see a different number, so the tree below and
beside the pruned node reorders. Nothing about the direction of that move is a
prediction (DEC-019) and `adocs/data/S235_sprt.sh` is what prices it.

**The off value is proved on the tree and not declared from a range's end**
(DEC-215): a Release build with `RfpReturnWeight` defaulted to 100 returns
`bound` itself and must print the reference commit's own total with all eight
`bestmove` replies identical, with `tools/search_bench.py` reproducing that
commit at depths 9 and 12. MEASURED 2026-09-25: **`4803214`**, `169b4cb`'s own
total to the node, with all eight replies identical -- c3d5 d5e6 d7c8q g7h8q
d8e7 a1b2 e5e6 e5e6 -- and `search_bench` reproducing that commit at both
depths, 48522 / 85714 / 28080 at 9 and 129499 / 411457 / 172984 at 12, every
best move the parent's.

**At `S235`'s removal, the blended return taken back out on its verdict:
`4823539` -> `4803214`, -0.42 %.** The SPRT of the blend against the tree
without it accepted H0 at 11978 games, `nElo -3.45 +/- 6.22`, an interval
reaching above zero and read as a zero by the pre-registration's own third row;
the weight went to its off value of 100 and the code left with it. The total is
the one the paragraph above measured at that off value and is `3b717a7`'s, node
for node, with all eight `bestmove` replies identical -- which is what says the
removal put the tree back rather than approximately back (INV-6).

**At `S237`, hindsight reductions: `4803214` -> `4845333`, +0.88 %.** A node
reached through a reduced first search reads the plies its parent took off the
move beside the mover's static-evaluation delta across it and corrects its own
depth by one ply -- back for a heavy reduction whose evaluation got worse, up
for a light one whose evaluation improved -- at the seeds
`HindsightHeavyReduction` 3, `HindsightLightReduction` 1 and both margins 24
(`adocs/data/S237_census.txt`). All eight `bestmove` replies are unchanged;
`search_bench` moves at both depths and changes two best moves (midgame at 9,
kiwipete at 12). Nothing about the direction is a prediction (DEC-019);
`adocs/data/S237_sprt.sh` is what prices it.

**The off values are proved on the tree** (DEC-215): a Release build with
`HindsightHeavyReduction` 126 and `HindsightLightReduction` 0 prints
**`4803214`**, `6d9c5ce`'s own total, with all eight replies identical -- c3d5
d5e6 d7c8q g7h8q d8e7 a1b2 e5e6 e5e6 -- and `search_bench` reproducing that
commit at depths 9 and 12, 48522 / 85714 / 28080 and 129499 / 411457 / 172984,
every best move the parent's.

**At `S237`'s removal, hindsight reductions taken back out on their verdict:
`4845333` -> `4803214`, -0.87 %.** The SPRT of the rule against the tree
without it accepted H0 at 8072 games, `nElo -6.34 +/- 7.58`, an interval
reaching above zero and read as a zero by the pre-registration's own third row;
the two thresholds went to their off values, 126 and 0, and the code left with
them. The total is the one the paragraph above measured at those off values and
is `cd9d0e7`'s, node for node, with all eight `bestmove` replies identical
(INV-6).

**At `S238`, the cutoff count: `4803214` -> `4722025`, -1.69 %.** Each node
counts how many of its children failed high in their own move loops so far
(`search_state_t::cutoff_counts`, the children's slot cleared just before the
move loop), and a late quiet it reduces while that count is over
`CutoffCountThreshold` 5 gets `CutoffCountReduction` 1024 ticks, one ply, more
(`adocs/data/S238_census.txt` for the threshold). All eight `bestmove` replies
are unchanged; `search_bench` moves at both depths and changes no best move.
The step was built on `1a35f16`, where S237's hindsight rule was live and the
same change read `4845333` -> `3727164`; it was rebased onto S237's removal and
every number here is the rebased tree's. At these seeds the fast suite first
read red on one mined capture-mate row, and DEC-233 resolved it without
relaxing an assertion: the four capture-mate rows re-derived by their own
script, the node-type drives given back their premise; the step file has the
output. Nothing about the direction is a prediction (DEC-019);
`adocs/data/S238_sprt.sh` is what would price it.

**The off value is proved on the tree** (DEC-215): a Release build with
`CutoffCountReduction` 0 prints **`4803214`**, `1680439`'s own total, with the
whole `bench` stream identical -- all eight replies c3d5 d5e6 d7c8q g7h8q d8e7
a1b2 e5e6 e5e6 -- and `search_bench` reproducing that commit at depths 9 and
12, 48522 / 85714 / 28080 and 129499 / 411457 / 172984, every best move the
parent's.

**At `S238`'s removal, the cutoff count taken back out on its verdict:
`4722025` -> `4803214`, +1.72 %.** The SPRT of the rule against the tree
without it accepted H0 at 32574 games, `nElo 0.31 +/- 3.77`, an interval
reaching above zero and read as a zero by the pre-registration; the adjustment
went to its off value of 0 and the code left with it, and the four capture-mate
rows DEC-233 had re-derived went back to `1680439`'s. The total is the one the
paragraph above measured at that off value and is `1680439`'s, node for node,
with all eight `bestmove` replies identical (INV-6).
**At `S112`, per-move futility in quiescence: `4803214` -> `4649650`, -3.20 %.**
Out of check, a capture whose best case -- the stand pat, `QsFutilityMargin`
188 and the victim's price in `qs_futility_value` -- is still at or below
alpha is skipped before the exchange gate, unless it is a promotion or gives
check, and the best case is folded into the node's fail-soft value. Built on
`1680439`; S238 read H0 and left, so the landing tree's engine is
`1680439`'s and these numbers stand there unchanged. All eight `bestmove` replies are unchanged;
`search_bench` moves at both depths and changes no best move. Before a game
was booked the rule skipped 10.47 % of the captures reaching quiescence's
filter loop over the eight bench positions at depth 12
(`.tuning/coord/S112_fire_d12.txt`). Nothing about the direction is a
prediction (DEC-019); `adocs/data/S112_sprt.sh` is what prices it.

**The off value is proved on the tree** (DEC-215): the margin has none -- at 0
it still skips a capture whose victim alone cannot reach alpha -- so the rule
has a switch, `QsFutility`, and the tune build at `QsFutility` 0 prints
**`4803214`**, `1680439`'s own total, with all eight replies identical and
`search_bench` reproducing that commit at depths 9 and 12, 48522 / 85714 /
28080 and 129499 / 411457 / 172984, every best move the parent's.

**At `S113`, ProbCut: `4649650` -> `3591364`, -22.76 %.** At a non-PV node out
of check, below the root, outside S097's verification search, at a remaining
depth of at least `ProbCutMinDepth` 8, with beta above the losing mate band
and the bar below the winning one, each capture and promotion the exchange
evaluation does not write off is tried against `beta + ProbCutMargin` (49): a
zero-window quiescence, then where that holds a search of the capture's reply
at `depth - ProbCutDepthOffset` (5), four plies of the node's own at depth 8,
and one that clears the bar ends the node. Built on `1e9827d` (`3cede8c` after
DEC-235's rewrite) and rebased onto `308b388`, S112's tree with per-move
futility in the quiescence the preliminary calls (DEC-236); every number here
was re-taken there. All eight `bestmove` replies are unchanged; `search_bench`
moves at both depths and changes no best move. Before a game was booked the
block cut 778 of the 1345 nodes that passed its guards over the eight bench
positions at depth 12, out of 240525 reaching its site
(`.tuning/coord/S113_fire_rebased.txt`). Three mined mate rows moved with the
combination, S097's multicut row, S112's capture row 4 and this step's own, and
each was re-derived by its own script (DEC-233). Nothing about the direction is
a prediction (DEC-019); `adocs/data/S113_sprt.sh` is what prices it.

**The off value is proved on the tree** (DEC-215): no setting of the three is
off -- the margin's top still pays the preliminary quiescence -- so the block
has a switch, `ProbCut`, and the tune build at `ProbCut` 0 prints
**`4649650`**, `308b388`'s own total, with all eight replies identical and
`search_bench` reproducing that commit at depths 9 and 12, 53598 / 80389 /
25691 and 154098 / 472358 / 107876, every best move the parent's.

**At `S131`, quiet queen promotions in quiescence: `3591364` -> `3429473`,
-4.51 %.** Out of check, quiescence searches a promotion to a queen that takes
nothing as well as every capture; the three underpromotions that take nothing
stay out, a promotion that takes something is searched as a capture, and the
admitted move meets S112's promotion exemption and S015's exchange gate, which
it reaches through `see_ge` because `capture_cannot_lose` answers false on an
empty target -- a capturing promotion, being a pawn's capture, never gets that
far. Built on `029ff61` while S113's SPRT measured ProbCut, and rebased onto
`3c7cf84` once ProbCut stayed on its H1 -- the tree whose ProbCut preliminary
calls this quiescence; every number here was re-taken there. Seven of the
eight `bestmove` replies are unchanged and the second position's, kiwipete's,
moves from d5e6 to e2a6; `search_bench` moves at both depths, the tactical
position not at all, and changes no best move. Before a game was booked the
class was 0.85 % of the moves reaching quiescence's filter loop over the eight
bench positions at depth 12, the exchange gate declined 96.5 % of those and
143 were searched (`.tuning/coord/S131_admission_rebased.txt`). Nothing about
the direction is a prediction (DEC-019); `adocs/data/S131_sprt.sh` is what
prices it.

**The off value is proved on the tree** (DEC-215): the rule has no setting, so
it has a switch, `QsQueenPromotions`, and the tune build at
`QsQueenPromotions` 0 prints **`3591364`**, `3c7cf84`'s own total, with all
eight replies identical and `search_bench` reproducing that commit at depths 9
and 12, 34773 / 71512 / 25413 and 110496 / 244771 / 117798, every best move
the parent's.

**At `S022` verdict 1, S015's exchange gate in quiescence deleted: `3429473`
-> `6049266`, +76.4 %.** Out of check, quiescence no longer declines a move
the exchange evaluation writes off: every capture and queen promotion that
passes the filter's drop and S112's futility test is searched, and quiescence
calls neither `capture_cannot_lose` nor `see_ge`. Built on `cbaa699`, S131's
tree, whose `src/` and `tests/` are `d664a8a`'s. All eight `bestmove` replies
are unchanged; `search_bench` moves at both depths and changes no best move.
Before a game was booked the exchange evaluation wrote off 378178 of the
774938 moves reaching quiescence's filter loop past its drop over the eight
bench positions at depth 12; per-move futility skipped 26425 of those first,
7.0 %, and the gate declined the other 351753, 45.4 % of the loop's moves
(`.tuning/coord/S022_census_summary.txt`). That is reach and not a forecast
(DEC-239): nothing about the direction is a prediction (DEC-019), and
`adocs/data/S022_v1_sprt.sh` is what prices it. Four goldens moved with the
deletion and were re-derived by their own scripts -- the capture-mate table,
the band of "ordering keeps the tree small", `test_mate_carry`'s ceiling for
`C_mate7_depth11` and S097's multicut row, which stayed green and stopped
separating E21 until the miner's guard mode re-derived it -- each kept beside
its predecessor for an H0.

**The on value is proved on the tree** (DEC-215): a deletion has no setting,
so the gate has a switch, `QsSeeGate`, the other way round from the
precedents -- its 1 is the parent -- and the tune build at `QsSeeGate` 1
prints **`3429473`**, `cbaa699`'s own total, with all eight replies identical
and `search_bench` reproducing that commit at depths 9 and 12, 48304 / 71580 /
25413 and 104784 / 244824 / 117798, every best move the parent's.

**At `S022` verdict 1's revert, S015's exchange gate in quiescence kept on its
H0: `6049266` -> `3429473`, -43.3 %.** The SPRT of the deletion against the
tree with the gate accepted H0 at 900 games, `Elo -65.22 +/- 17.66`, `nElo
-85.89 +/- 22.70`, a regression; `QsSeeGate` went to 1, the tree before the
verdict, and the switch's code left with it, and the four goldens the landing
re-derived went back to `d446783`'s byte for byte, their rows in the table
above with them -- `C_mate7_depth11`'s ceiling to 0 by dropping
`adocs/data/S022_v1_sweep.txt` from the `--ceilings` command (DEC-241). The
total is the one the paragraph above measured at `QsSeeGate` 1 and is
`d446783`'s, node for node, with all eight `bestmove` replies identical and
`search_bench` identical at depths 9 and 12 (INV-6).

**At `S022` verdict 2, the node-level delta early-out in quiescence: `3429473`
-> `3656950`, +6.63 %, on the tree verdict 1's H0 leaves.** Out of check,
above `QsDeltaPhaseMin` and before anything is generated, a node whose ceiling
-- S112's futility base, the queen's price in S112's victim table, and that
table's queen less its pawn when a pawn of the side to move stands on its
seventh -- is at or below alpha ends there, returning the ceiling as an upper
bound. Verdict 1 read H0, so the exchange gate is on both sides: this is
F+S+D against F+S. Built on `05ab85d`, the tree with the gate deleted, where
the same change reads `6049266` -> `7722782`, and rebased onto `39841ed`,
the revert, where every number here was re-taken. Seven of the eight
`bestmove` replies are unchanged and kiwipete's moves from e2a6 to d5e6;
`search_bench` moves at both depths, and at depth 12 kiwipete's best move
moves from e2a6 to d5e6. Before a game was booked the early-out ended 31200
of the 246317 out-of-check quiescence nodes that reach generation over the
eight bench positions at depth 12, 12.67 %; a generation at 22569 of them
would have kept no move, and 804 held a move the tree without the early-out
searches (`.tuning/coord/S022_v2_census/S022_v2_census_summary.txt`). That is
reach and not a forecast (DEC-239); `adocs/data/S022_v2_sprt.sh` is what
prices it. One mined golden moved: S097's multicut row stopped separating E21
and was re-mined in guard mode, S097's own row coming back. `test_engine`'s
first-iteration case moved its stop half to a heavier board by its own rule
-- the early-out cut the old board's depth 1 under the case's floor -- and
re-took its timer half's dead-timer figure.

**The off value is proved on the tree** (DEC-215): the rule is a verdict's,
so it has a switch in the precedents' shape, `QsDeltaEarlyOut`, whose 0 is
the parent, and the tune build at `QsDeltaEarlyOut` 0 prints **`3429473`**,
`39841ed`'s own total, with all eight replies identical
and `search_bench` reproducing that commit at depths 9 and 12, 48304 / 71580 /
25413 and 104784 / 244824 / 117798, every best move the parent's; on `05ab85d`
it prints that commit's `6049266` and its `search_bench` counts the same way.
`QsDeltaPhaseMin` 24 with the switch at 1 prints the parent's totals on both.

**At `S022` verdict 2's removal, the node-level delta early-out taken back out
on its reading: `3656950` -> `3429473`, -6.22 %.** Its `{0, 5}` nElo SPRT
against the tree without it reached the 40000-game cap with no verdict on
2026-09-30, `nElo 3.03 +/- 3.40` over 40000 games, a zero (DEC-063), and
`adocs/data/S022_v2_sprt.sh` had written the consequence before the first game: `QsDeltaEarlyOut` went to
its off value of 0 and the code left with it, `QsDeltaPhaseMin` with it, and
the three goldens the landing re-derived went back to `58585f8`'s byte for
byte -- S131's multicut row in "pruning does not hide a forced mate", and in
`test_engine`'s first-iteration case the stop half's eight-queens board and
the timer half's dead-timer figure, each site recording the move and its
return. The total is the one the paragraph above measured at that off value
and is `58585f8`'s, node for node, with all eight `bestmove` replies identical
and `search_bench` identical at depths 9 and 12 (INV-6); S244's screen, which
landed on the early-out's tree, moves no node on these positions either.

**At `S114` verdict 1, the null move's static-score term: `3429473` ->
`4192793`, +22.26 %, on the tree S022 verdict 2's removal leaves.** Past the
null-move block's guards the reduction gains one ply for every whole
`NullMoveEvalMargin` (94) the static evaluation stands above beta, at most
`NullMoveEvalCap` (8), clamped at zero, and the floor tests the whole
reduction, so a lead that would leave the null search no ply makes the pass
impossible and the node is searched. The entry gate `static_eval >= beta` is
in the tree behind `NullMoveEvalGate` at 0: it is S114's second verdict
(DEC-243). The base and the divisor stay at 3 and 6: a node-count sweep over
S021's 300 positions, taken on `6e8bc63` (`0c0db1b` with S244's screen) before
the rebase, ranked (3, 5) first by 0.8 % pooled, a lead that flips on two of
its three samples, and re-decided nothing (DEC-244). First built on `6e8bc63`,
the early-out's tree, where it read `3656950` -> `4189351`; rebased onto the
removal's tree, where every number here was re-taken. Seven of the eight `bestmove` replies
are unchanged and kiwipete's moves from e2a6 to d5e6; `search_bench` moves at
both depths -- at depth 9 the midgame's best move from c3d5 to g5f6, at depth
12 kiwipete's from e2a6 to d5e6. At `go nodes 1000000` the three
`search_bench` positions reach 18 / 14 / 16 against the parent's 17 / 15 / 15
(`adocs/data/S097_fixed_node_depth.py`), which is reach and not a forecast
(DEC-239). Two mined goldens moved with the term and were re-derived by their
own scripts -- the capture-mate table, whose rows had not gone red but whose
rule's answer moved, and the multicut row, S131's again on this tree, which
stopped separating E21 and was re-mined in guard mode to a new board at depth
13 -- and the defender-set guard case moved to the depth the capped term
leaves a ply at, 15 (DEC-243). Nothing about the direction is a prediction
(DEC-019); `adocs/data/S114_sprt.sh` is what prices it.

**The off value is proved on the tree** (DEC-215): the term's is
`NullMoveEvalCap` 0 -- the gate is already at 0, and the clamp at zero is what
makes that exact -- and the tune build there prints **`3429473`**, the
parent's own total, with all eight replies identical and the whole bench
stream identical to a Release build of the parent, and `search_bench`
reproducing it at depths 9 and 12, 48304 / 71580 / 25413 and 104784 / 244824 /
117798, every best move the parent's. No value of the four numbers turns the
gate off, which is why it has a switch.

**At `S114` verdict 1's removal, the static-score term taken back out on its
H0: `4192793` -> `3429473`, -18.21 %.** Its `{0, 5}` nElo SPRT against the
tree without it accepted H0 on 2026-09-30 at 2720 games, `nElo -23.81 +/-
13.06`, an interval wholly below zero, and `adocs/data/S114_sprt.sh` had
written the consequence before the first game: the term's code left with
`NullMoveEvalMargin` and `NullMoveEvalCap`, and the goldens the landing
re-derived went back to `d946b6f`'s byte for byte -- S131's multicut row in
"pruning does not hide a forced mate" at depth 14, the capture-mate table's
rows, and the defender-set case's depth, `NULL_DRIVE_DEPTH` again -- each
site recording the move and its return. What stayed is the row's own list:
`NullMoveEvalGate` at 0 with its clause, the floor inside the block, and the
derived `NULL_DRIVE_DEPTH`. The total is `d946b6f`'s, node for node, with the
whole bench stream and all eight `bestmove` replies identical to a Release
build of it, `bench 12` 1694808 the same way, and `search_bench` identical
at depths 9 and 12 (INV-6). S248 then re-derived the restored capture-mate
rows on this tree, where S113's pass was already not the rule's answer: 7,
7, 10, 10.

**At `S115`, the aspiration loop's fail-low pull: `3429473` -> `3513310`,
+2.44 %, on the tree S114 verdict 1's removal leaves.** A root search that
fails low brings the window's top down toward its bottom by
`AspirationFailLowPull` (2) quarters of the window before the bottom is pushed
below the returned score, never on an infinite bound; the ratio the band
widens by is `AspirationWidenPct` (200, the doubling S021 shipped, which a
sweep over S021's 300 positions with the pull on did not move, DEC-244). All
eight `bestmove` replies are unchanged; `bench 12` reads `1694808` ->
`1619863` with all eight replies unchanged; `search_bench` moves counts at
both depths and no best move -- 34236 / 71552 / 25351 at 9 against the
parent's 48304 / 71580 / 25413, 70283 / 240680 / 80264 at 12 against 104784 /
244824 / 117798. At `go nodes 1000000` the three positions reach 17 / 15 / 16
against the parent's 17 / 15 / 15 (`adocs/data/S097_fixed_node_depth.py`), no
move changing, which is reach and not a forecast (DEC-239). Over S021's 300
positions at depth 11 the pull costs **1.94 % more nodes** pooled, on every
sample. The published companion -- a ply off each consecutive root fail-high's
re-search -- was built beside it and refused on the fast suite's mate guards
(DEC-245). S115 was first built on S114 verdict 1's tree, `cd50c7a`, where the
same pull read `4192793` -> `4054253`; that verdict's H0 took the term out, and
every number here is re-taken on the tree it leaves. Nothing about the
direction is a prediction (DEC-019); `adocs/data/S115_sprt.sh` is what prices
it.

**The off value is proved on the tree** (DEC-215): `AspirationFailLowPull` 0,
with `AspirationWidenPct` at 200, and the tune build there prints
**`3429473`**, the parent's own total, with all eight replies identical and
the whole bench stream identical to a Release build of the parent, `f5eaa99`,
`bench 12` the parent's `1694808` the same way, and `search_bench` reproducing
it at depths 9 and 12, 48304 / 71580 / 25413 and 104784 / 244824 / 117798,
every best move the parent's.

**At `S114` verdict 2, the null move's entry gate: `3513310` -> `4041913`,
+15.05 %, on the tree S115 leaves.** `NullMoveEvalGate` goes from 0 to 1, so
the null move is tried only where the node's raw static evaluation stands at
or above beta; the switch, its clause and its row were already in the tree,
kept at 0 through verdict 1's H0 for this (DEC-243), and no other line of
`src/` but comments moves. Seven of the eight `bestmove` replies are
unchanged and kiwipete's moves from e2a6 to d5e6; `bench 12` reads `1619863`
-> `1776047` with all eight replies unchanged; `search_bench` moves counts at
both depths and no best move -- 33312 / 64982 / 25242 at 9 against the
parent's 34236 / 71552 / 25351, 71035 / 178581 / 110744 at 12 against 70283 /
240680 / 80264. At `go nodes 1000000` the three positions reach 19 / 13 / 16
against the parent's 17 / 15 / 16, 48 both, kiwipete's move changing
(`adocs/data/S097_fixed_node_depth.py`), which is reach and not a forecast
(DEC-239). Eight null-move guard cases took their premise back under DEC-233's
second repair -- their drives now at the node's own static score, the in-check
case at `TT_EVAL_NONE`, the positive mate edge's with a tune-only leg at gate
0 -- every assertion kept. Nothing about the direction is a prediction
(DEC-019); `adocs/data/S114_v2_sprt.sh` is what prices it.

**The off value is proved on the tree** (DEC-215): `NullMoveEvalGate` 0, and
the tune build there prints **`3513310`**, the parent's own total, with all
eight replies identical and the whole bench stream identical to a Release
build of the parent, `465b43b`, `bench 12` the parent's `1619863` the same
way, and `search_bench` reproducing it at depths 9 and 12, 34236 / 71552 /
25351 and 70283 / 240680 / 80264, every best move the parent's.

**At `S114` verdict 2's removal, the entry gate taken back out on its zero:
`4041913` -> `3513310`, -13.08 %.** Its `{0, 5}` nElo SPRT against the tree
without it reached fastchess's 40000-game cap without a verdict, `nElo 1.40
+/- 3.40`, LLR -1.83, an interval reaching above zero, and
`adocs/data/S114_v2_sprt.sh` had written the consequence before the first
game: a zero, read on the H0 row's terms. The switch left with its clause in
the null-move condition, its row, its `golden_defaults` row (72 -> 71), its
`MANUAL.md` row, the direct case and NG01 to NG03; the goldens the landing
re-derived went back byte for byte -- S131's multicut row in "pruning does
not hide a forced mate" at depth 14, mate in 6, and the capture-mate table's
row 4 label `R02, since S248`. What stayed is the row's own list: the eight
repaired null-move guard cases keep their drives at the node's own static
score and the in-check case at `TT_EVAL_NONE`, since each premise holds
without the gate. The total is `465b43b`'s, node for node, with the whole
bench stream and all eight `bestmove` replies identical to a Release build of
it, `bench 12` 1619863 the same way, and `search_bench` identical at depths 9
and 12 (INV-6).

**At `S116`, razoring at depth one: `3513310` -> `4081329`, +16.17 %, on the
tree S114 verdict 2's removal leaves.** At a node off the principal variation,
out of check, outside S097's verification, at most `RazorDepth` (1) plies from
the leaves and at least `RfpMinPly` (3) from the root (DEC-248), with alpha
outside the mate band, a raw static evaluation `RazorMargin` (282) or more
below alpha sends the node to quiescence on its own window, and that score
ends the node only if it is at or below alpha. Six of the eight `bestmove`
replies are unchanged, kiwipete's moves e2a6 -> d5e6 and the fifth position's
d8e7 -> d8d6; `bench 12` reads `1619863` -> `1860699`, kiwipete d5e6 and the
fifth d8e7 -> d8d7; `search_bench` 32932 / 70095 / 25178 at 9 against the
parent's 34236 / 71552 / 25351, 67792 / 280873 / 137893 at 12 against 70283 /
240680 / 80264, kiwipete's move e2a6 -> d5e6 at 12. At `go nodes 1000000` the
three positions reach 17 / 14 / 16 against 17 / 15 / 16, 47 against 48
(`adocs/data/S097_fixed_node_depth.py`), which is reach and not a forecast
(DEC-239). The rule counts the node twice, once in negamax and once in the
quiescence it drops to, as the leaf drop always has. Nothing about the
direction is a prediction (DEC-019); `adocs/data/S116_sprt.sh` is what prices
it.

**The off value is proved on the tree** (DEC-215): `RazorDepth` 0, and the
tune build there prints **`3513310`**, the parent's own total, with all eight
replies identical and the whole bench stream identical to a Release build of
the parent, `f82e5a3`, `bench 12` the parent's `1619863` the same way, and
`search_bench` reproducing it at depths 9 and 12, 34236 / 71552 / 25351 and
70283 / 240680 / 80264, every best move the parent's. No value of
`RazorMargin` is off, which is why the depth is the switch.

**At `S261`, the search block's SPSA vector: `3872032` -> `5636835`, +45.58 %,
on `870d210`.** Twenty-one defaults of `src/search_params.hpp` move and no rule
of the search does: the lane's rounded vector with four axes held at their
incumbents (the S261 step file). Six of the eight `bestmove` replies are
unchanged; the second goes d5e6 -> e2a6 and the fifth d8e7 -> a7a6.
`search_bench` moves at both depths: 32829 / 69892 / 25174 -> 43496 / 160453 /
30816 at 9, best moves `c3d5 e2a6 d7c8q` on both, and 68090 / 246712 / 114555
-> 180917 / 509438 / 147594 at 12, `c3d5 d5e6 d7c8q` on both. Which of the
twenty-one moves grows the fixed-depth tree is not measured here; nothing
here is Elo (DEC-019), and `adocs/data/S261_sprt.sh` is what prices it.

A bench total is quoted with its commit, the way every other number on this
page is quoted — it moves
with every functional change by design, which is the whole point of it. S203 is
the example worth remembering: it redrew the Zobrist keys, which changes which
positions share a table slot and therefore the whole tree, without changing a
single rule of the search.

`BENCH_DEPTH` is 14, chosen as the largest depth whose mean is at most five
seconds here. The sweep, 2026-09-08, idle, on mains, governor `performance`,
`hyperfine -w 1 -r 5`:

| depth | mean | nodes |
|---|---|---|
| 9 | 0.208 s ± 0.003 | 1587743 |
| 10 | 0.344 s ± 0.007 | 2580811 |
| 11 | 0.583 s ± 0.007 | 4437125 |
| 12 | 0.997 s ± 0.008 | 7408328 |
| 13 | 1.754 s ± 0.006 | 13064004 |
| **14** | **3.445 s ± 0.028** | **24880255** |

The search is not perft. perft measures generate, make and unmake; a search also
evaluates, orders moves and probes the transposition table, so a change can move
one number and not the other:

```bash
tools/search_bench.py ./build/src/chesso 9
```

Three positions: midgame, kiwipete, tactical. Depth 9 is **1225840 nodes and
about 0.19 s** for all three on this machine at S021 — raise the depth when a
difference is small, and do not budget from the "about ten seconds per binary"
this line used to claim, which was measured on the pre-DEC-049 machine and on an
engine with less pruning in it.

**Every timing on this page taken before S104 is on a binary with no architecture
flag and does not transfer**, the same way nothing before DEC-049 transfers across
the machine move. `build/` is `-march=native` since 2026-08-19 and the same three
positions at depth 9 read **0.149 s before the flag and 0.143 s after** — which is
also a demonstration of why three positions do not time anything: the effect is
+18 % and this reads 4 %. Node counts are unaffected and stay comparable.

**That figure moves with every change to the search or to the evaluation, so
quote it with the commit it was taken at.** It read 3136397 before S065 refitted
the constants, 3752725 at `c56ab41` after that fit, 1422053 once S033 added
reverse futility pruning at margin 100, 1216123 once S068 cut that margin to
75 — 14.5 % of the tree, for the +5 Elo or so of DEC-063's pooled estimate —
and 1225840 once S021 added aspiration windows, **918962 once S094 gave
quiescence a transposition probe** -- 164123 / 670488 / 84351 against 174078 /
927856 / 92855, same best moves. A count from one of those is
not a baseline for another.

**S021 is the one that went the wrong way, and it is the reason three
positions do not price a search change.** Aspiration windows cost 0.8 % *more*
nodes here at depth 9 and 7.5 % fewer over the 300 positions of
`adocs/data/S021_aspiration_sweep.tsv`, and the SPRT that decided the step
accepted H1. At depth 12 the same three positions read +10.2 %, -6.8 % and
+63.6 %. Use this to check that a change meant to be neutral *is* neutral, for
which three positions are enough; do not read a saving off it.

**The node count is printed next to the time on purpose.** A change meant to be
a pure speed-up must leave it identical; if the node count moved, the search
changed behaviour and the times are not comparable. That comparison is how INV-6
is discharged for a behaviour-neutral change, and it is what caught two bugs
that timings did not.

The tool keeps the last `info` line, and since S037 that line's `nodes` is the
**whole search's** count, cumulative over every iteration, so the comparison
covers the whole tree. **Every node figure recorded from this tool before
S037 — 2026-08-13 — is a sum of last iterations only**, roughly half of the
search on these positions, and a figure from before that date is not comparable
with one taken after it. The counts themselves did not move: the same run reads
609848 / 2058510 / 468039 at depth 9 where it used to read 254082 / 1022573 /
168767.

**Two searches in one process are not two cold searches.** No `position`
clears the transposition table since S271 (DEC-264); until then a `position`
with a FEN differing from the one already loaded did. So a second `position`,
carrying the same FEN or another, keeps whatever the previous search left, and
the search that follows runs warm. Measured 2026-09-10 on the midgame position,
`go depth 8` cold against warm: **77612 nodes then 8460**, and the gap holds at
every depth from 5 to 10. `bench` is safe, since it sends the whole of
`ucinewgame` before every position, and so is `tools/search_bench.py`, which
since S271 sends `ucinewgame` and waits for `readyok` before each position's
`position` and `go`. Until S271 the tool relied on its three FENs differing,
which cleared the table inside `position`, possibly after the tool had
started its clock; the wait puts the clear before the clock on both sides of
any comparison. Its counts and best moves read the same as before the change
at depths 9 and 12, on `16c8883` and on S271 (2026-10-10). What is not safe is
searching a position twice, or re-running one search to double-check a count:
send `ucinewgame` between them, or start a new process. This is a property and not a bug -- the Chess
Programming Wiki's Transposition Table page, section Aging, is why an engine
carries entries between root positions on purpose -- and it is pinned as one by
`tests/test_engine.cpp` "a repeated go depth is cold only across ucinewgame".
Its other half, that the same `go nodes N` repeated across `ucinewgame` visits
the same tree, is `tests/test_engine.cpp` "node-limited searches repeat across
ucinewgame": the shape of Stockfish's reproducibility test, which caught a
counter their `ucinewgame` did not reset and which no SPRT could have seen.
S195.

Neither of those can price an evaluation term. A term that changes the score
changes the tree, so the two builds visit different nodes and a wall time at
fixed depth mixes the cost of the term with the shape of the search it caused.
`bench_eval` calls `evaluate()` and nothing else, over ten compiled-in positions
running from a full board down to bare kings:

```bash
./build/tests/bench_eval                  # ns per call, and the resolution of the run
./build/tests/bench_eval -r 9 -n 4000000  # longer sweeps when the difference is small
```

`-n` is repetitions of the position list per sweep and it matters: the same `-n`
that gives a 640 ms sweep with an expensive term gives a 6 ms sweep without one,
and the cheap build is then the one that cannot be trusted. Compare two builds
at the same `-n`, and raise it until the printed resolution is small against the
difference being claimed. The scores and a checksum are printed before any
timing, so a build that evaluates differently says so instead of quietly being
timed as though it were the same function.

Today's evaluation is **53.90 ns per call, 18.6 M calls per second**, measured
2026-08-19 by `./build/tests/bench_eval` on the DEC-049 machine, 4000000 calls a
sweep over 7 sweeps, spread 3.9 %, printed resolution 0.2 %.

**It read 83.35 ns / 12.0 M earlier the same day and the difference is S104, not
the evaluation.** That figure is on a binary with no architecture flag, where
`std::popcount` was a software SWAR popcount; `count_bits` runs once per piece per
evaluation in the mobility and king-safety loops and in `game_phase`, so a third
of the call went on it. The function did not change — `-march=native` did.

**The figure here read 1.31 ns / 762 M until 2026-08-19 and does not reproduce.**
It came from DEC-036, dated 2026-08-11 — two days before DEC-049 moved this
project off Apple silicon — and the evaluation has since gained S027's terms and
S065's refit of 827 constants. Both the machine and the function changed, so the
old absolute number is not comparable and is not restated as though it were.
**DEC-036's argument is unaffected**: it rests on the *ratio* between recomputed
mobility at 15.93 ns and the evaluation beside it, 12.2 times, both measured in
the same run on the same machine, and on the 33 % of nodes per second that ratio
cost in a real search at depth 12 — worse than the 25 % S014 removed.

The lesson is the one this file already gives about `-n`: **an absolute timing is
a property of a machine and a build, and only a ratio measured in one run
travels.**

**`bench_eval` calls the pure form, and the pawn table is not in it** (S118,
DEC-332). `evaluate(board)` takes no table and runs the pawn pass every call, so this
figure stays comparable across S118 and says nothing about what the table buys: the
search's two sites call `evaluate(board, table)` and `evaluate_lazy(..., table)`, and
ten positions in a table would sit at a hit rate no search has, which is what
DEC-046's reading of 61 % recovered was. Read the table with its own two tools:

```bash
# what it buys, DEC-266's form: 9 comparisons, 1 h 47 m, the machine idle, detached.
# It refuses an OUT holding a reading.txt. On record: adocs/data/S118_cost_reading.txt
CACHE_SHA=<the cache's commit> SHELTER_SHA=<the slot's commit> OUT=<a fresh directory> \
  nohup adocs/data/S118_cost.sh run > <console> 2>&1 &
# its hit rate over a real search, on a tune build: about 4 min, one process.
# On record: adocs/data/S118_hitrate.txt
~/.venv/chess/bin/python adocs/data/S118_hitrate.py build-tune/src/chesso --pgn <games.pgn>
```

The second works through `CHESSO_PAWN_TABLE_CENSUS=<file>`, which only a tune build
reads: `pawn_table_census_t` in `src/evaluation.cpp` appends one line to it at the
process's end, `hits <n> misses <n> slot_hits <n> slot_misses <n>`, the slot's counted
per king. The size is the one constant `PAWN_TABLE_BITS` in `src/data_structures.hpp`,
no UCI option; the table is zeroed with `search_state_t`, every `go`. A cost-only build
that forces a pawn group (DEC-047, `adocs/data/S125_cost.sh`'s form) prices it through
the table from S118 on, which is its shipped cost; `adocs/data/S125_cost_only.patch` is
a recorded run and no longer applies. S101's family is no pawn group: `adocs/data/S101_cost_only.patch` forces its sets and cells in stage two (DEC-333). The Debug build asserts every hit of the entry
and of the slot against a fresh computation, for +0.33 % of the instructions of `bench
11`, a hit recomputing what the tree before the table computed anyway.

A/B timing with statistics, always interleaved so machine drift cancels:

```bash
hyperfine --warmup 1 --runs 10 './bench_before -r 2' './bench_after -r 2'
```

Check the machine is idle first: `ps aux | sort -rnk3 | head`.

**Instruction and cycle counters, Linux only (S268).** `perf` is not installed
on the workstation and installing it needs the owner, so
`build/tools/perf_counters` reads the same hardware counters through
`perf_event_open`: user space only, which `kernel.perf_event_paranoid` 2
allows, over the command's whole process tree from its exec to its exit. It
prints one line to stderr, or appends it to `-o FILE`, and exits with the
command's status. Interleave it like `hyperfine`. The instruction count
repeats to about a hundred instructions in ten runs of `chesso bench`, so it
resolves a change wall time cannot; cycles spread 0.3 to 0.6 % (sd) here.
macOS does not build it.

```bash
./build/tools/perf_counters -o counters.txt ./build/src/chesso bench 16 > /dev/null
# perf_counters instructions <n> cycles <n> wall_ms <ms> scaled 0
```

### Depth at a fixed node budget, and the one thing a node count cannot see

`bench` and `tools/search_bench.py` both hold the **depth** fixed and report
nodes. That is the right question for a reordering or a pruning rule and the
wrong one for anything that spends depth: an extension trades nodes for plies by
construction, so its total can move in either direction and say nothing about
whether the trade was a good one.

```bash
adocs/data/S097_fixed_node_depth.py ./build/src/chesso
adocs/data/S097_fixed_node_depth.py ./build/src/chesso --nodes 1000000 --hash 16
adocs/data/S097_fixed_node_depth.py ./build-tune/src/chesso --option SeMultiCut=0
```

One row per `search_bench` position, and the columns are
`position depth nodes best score`: the depth the search reached at
`go nodes N`, the nodes actually spent, the best move and the score. There is
no seldepth column, because this engine prints no such field (`MANUAL.md`,
"What a search prints"); the depth is the **last completed** iteration's,
which is what the engine's own `info` line carries (`src/chesso.cpp`,
`last_complete_depth`) and what this instrument is about. Run it on the tree before a change and on the tree after it. **A depth
that falls on every position is the explosion signature** — the rule is
spending the budget on one line — and it is worth knowing before a night is
spent on a match rather than after. A depth that holds while a best move moves
is the rule doing what it is for.

The budget is enforced exactly (`check_limits` in `src/search.cpp` compares the
count, it does not sample a clock), so the depth reached is a property of the
tree and not of the machine's load. Exactly since S279: until then a
quiescence table cutoff that spent the budget went unchecked, and a search
could end past it, measured up to three past it, on 30 of 1028 probe
budgets. Depth at a fixed budget is not Elo and
nothing reads it as Elo (DEC-019): what decides a step is its SPRT.

### What share of the root's nodes the best move took

```bash
cmake --build build -j12 --target node_share_census
build/tools/node_share_census --depth 12 --hash 16 < fens.txt

# the census S132's two constants are solved from: 300 stratified positions,
# the distribution, and the pair the two constraints then give
adocs/data/S132_node_share_census.py build/tools/node_share_census \
    --depth 12 --out adocs/data/S132_node_share_census.tsv
```

One row per FEN — `fen depth best total_nodes root_nodes best_nodes
share_pct` — where `root_nodes` is the sum of the per-root-move buckets,
`share_pct` is the engine's own integer percentage, the number the time
manager reads, and `best_nodes` is `share_pct * root_nodes / 100`, re-derived
from that percentage rather than read on its own, so it carries no information
the two columns beside it do not. The instrument links the engine and drives the real UCI layer
instead of talking to a pipe, for `mate_trace`'s reason: the buckets live in
`search_state_t`, which is built and destroyed inside one `go`, so nothing
outside the process can see them. It captures the engine's channel rather than
printing it, so its stdout is the rows and nothing else, and it sends
`ucinewgame` before every position, which is what makes a row independent of
the order it was asked in (the warm-search trap above).

`root_nodes` is **not** the search's node count: every `search()` call counts
its own root node outside every bucket, and the loop makes one call per
iteration plus one per aspiration widening, so
`nodes == root_nodes + iterations + widenings` exactly. That identity is
asserted in `tests/test_engine.cpp` "the share is taken over the whole search,
not over one iteration" and is the thing that catches a denominator taken over
the wrong tree. A distribution is not Elo either (DEC-019): what this decides
is where a sweep starts.

### What the history sum looks like where the reduction reads it

```bash
# S236's census: the distribution of quiet_history_sum at the reduction's own
# sites, over the eight bench positions, and the two seeds it derives
~/.venv/chess/bin/python adocs/data/S236_hist_census.py census
~/.venv/chess/bin/python adocs/data/S236_hist_census.py census --depth 12
~/.venv/chess/bin/python adocs/data/S236_hist_census.py census --keep
```

Builds **two** binaries in a throwaway `.ref-builds/` worktree from the working
tree's `src/` — a control and an instrumented copy, both with `LmrHistClamp`
forced to 0 — and refuses to report unless their `bench` totals are equal. That
comparison is the whole guarantee: the counters are write-only, so a difference
would mean the patch is not what it claims and the distribution belongs to some
other tree. Forcing the clamp off is deliberate and is what makes the numbers
the term's **input** rather than its output.

It prints the percentiles of the absolute sum at depths 10 and 12, then the two
seeds its own stated rules give — `LmrHistDiv` at twice the p90, so the p90 site
is worth half a ply, and `LmrHistClamp` at the p99's contribution under that
divisor — and then drives the same binary once more with
`CHESSO_HIST_TRY_DIV` and `CHESSO_HIST_TRY_CLAMP` set to that pair, counting per
site whether it would have moved the whole-ply reduction and by how much. The
last number is the one worth reading: for a fractional term the percentiles say
how large the term is and only the crossing count says how often it does
anything. A distribution is not Elo (DEC-019); it decides where two constants
start and `adocs/data/S236_sprt.sh` decides the step.

## Size the lazy evaluation margin

```bash
build/tools/eval_spread --data .tuning/selfplay_v2.tsv            # 11.0 M positions, 18.6 s
build/tools/eval_spread --data .tuning/selfplay_v2.tsv --limit 200000
```

Reads `tools/datagen`'s `fen result score phase` and uses only the FEN. Prints
the distribution of the **unclamped** expensive-stage correction in absolute
centipawns — p50, p90, p95, p99, p99.9, max — for mobility, for king safety and
for what the clamp reads, those two and S101's threats combined, then the threats
alone, then how many positions exceed each candidate margin, then the worst position
per term. The first candidate is the shipped
`LAZY_EVAL_MARGIN`, read from `src/search_params.hpp` and not typed, so the
combined column of its row counts the positions the clamp binds on; 150, 200,
225, 250, 275, 300, 350 and 400 follow, less any equal to it
(`tools/eval_spread_margins.hpp`, S288; S122 added 225, 275 and 350).

Three terms and not one because a margin that binds on the sum and a margin that
binds on a single term are different problems. `--limit N` stops after N
positions; the corpus is 11003693 lines and the first N are consecutive plies of
the same games, so a limited run is a smoke test and not a sample.

**The unclamped number is not observable any other way.**
`evaluate_expensive()` clamps to `LAZY_EVAL_MARGIN` before it returns, which is
what makes the shortcut sound by construction, and it also means every caller
outside `evaluation.cpp` sees the truncated figure. `evaluate_expensive_terms()`
in `src/evaluation.hpp` exists for this tool and rides the collecting
instantiation `king_safety_features()` already uses, so the instantiation the
search compiles keeps one caller — S027's 21 % regression came from giving a
hot-path function a second one.

Since S101 it reports three terms: mobility's own, S121's column, which S122 reads;
king safety; and the threat family, the taper of mobility and the family together
less the taper of mobility alone (DEC-333 (10)), so the three add up to the number the
clamp reads digit for digit. The "combined" column holds the three, and a short table
below the first prints the threats alone. At S101's landing they were zero; as the family ships, the screen's 1234567 fit since its H1, p99 50 and max 151, mobility p99 107 and max 229, the three together p99 156 and max 415, and the clamp binds on 0.400 % of S083's rows (`adocs/data/S101_goldens.txt`).

Every run re-checks itself: clamping the sum it reports must reproduce
`evaluate() - evaluate_cheap()` on every position, and it says so on the last
line or exits non-zero.

**What that check covers, and what it does not (S122, DEC-344 (5)).** It holds the
collecting instantiation of stage two, which reports the pair, to the search's,
which `evaluate()` runs: a term present in one and missing from the other turns it
red. It reads no trace, so it cannot see the tuner's side at all -- a trace whose
count is off by one, an `exact_score()` that divides by the wrong divisor or takes
a side with the wrong sign all leave it green, as S122's research plants showed
(`adocs/data/S122_identity_plants.patch`). `tools/truncation_scan` is the check
for those: it holds `exact_score()` to `evaluate()` on every row it reads, and the
tuner's `load()` does the same on every row it fits. And neither sees a count that
is wrong in the engine, since both read the engine's own variables:
`tests/test_eval_model.cpp` holds those to the walk in
`tests/test_walked_counts.hpp`. **It does not see S124's endgame family at all**
(DEC-350 (6)): the factor scales E1 inside stage one's taper and mop-up sits in
stage one's pair, reading A, so `evaluate() - evaluate_cheap()` is stage two as
before, green and blind whatever their weights; `truncation_scan` is the factor's
identity check, on a build with every cell forced off F
(`adocs/data/S124_phase1_plants.sh`). **Nor S102's outposts and space** (DEC-351
(1)), both in stage one's positional pair: `truncation_scan` is their identity
check, on a build with every weight forced off zero
(`adocs/data/S102_phase1_plants.sh`).

### The clamp's census at a fit's own weights, `tools/margin_census`

```bash
build/tools/margin_census --data CORPUS --vector FIT.vector             # K from the vector
build/tools/margin_census --data CORPUS --k 0.74 --also 325             # the build's weights
build/tools/margin_census --data SAMPLE --vector FIT.vector --k 0.74 \
    --loss-margin 250 --games games.txt                                 # per-game losses
```

S122, DEC-344 (4). Reads a corpus through the tuner's trace (`load()`, the identity
checked at the build's weights and margin on every row) and a fit's vector, the
one `tools/tuner --vector FILE` writes beside its header: the header's integers in
the layout's order, with K and the margin the fit was at. At those integers,
with `exact_score()`'s arithmetic and the clamp put at each margin in turn, it
prints per margin -- `eval_spread`'s candidates, `--also`'s, the build's first --
the rows bound, the graded set's bound rows and the share of the graded set's
gradient mass on them, sigma(1 - sigma) at K, at the clamped score and beside it
unclamped, and the mean squared error against the result column; then `pick`, the
build's margin when it passes DEC-344 (4)'s two bars (rows bound at most 0.5 %,
graded mass bound at most 10 % at the clamped score) and otherwise the smallest
multiple of 25 above it that does, up to 2000. The graded set is a king with three
or more attackers, a queen among them, and a safe check under the research pass's
reading 2, a check that captures counted (`king_danger_t::checks_any`); `x > 0` is
the share of kings whose curve sum is positive in each half. `--games FILE` writes
`index game rows sse` a game at `--loss-margin`, a game a run of one id at a rising
ply, so two pools joined in one file whose ids both start at 0 stay apart, and
prints the games and rows it wrote; for pairing two vectors by game
(`adocs/data/S122_screen.py side-read`, which refuses two files whose games
differ in id or rows, line for line). The id is the fifth field, read whole as
the tuner reads it: one that is not a whole number of nine digits at most refuses
the corpus with its line named (S465), where `7x` was game 7 and `x` game 0. A
row of four fields has none, and `--games` refuses it. It decides nothing;
`adocs/data/S122_screen.sh margin` acts on it.

The two distributions on record differ in weights as well as corpus, so quote
them apart. Mobility with the pre-fit weights over 149084 positions: p50 19,
p95 60, p99 81, max 143 — what `LAZY_EVAL_MARGIN` was set from. Mobility with
the fitted weights of DEC-040 over all 1490839 of `.tuning/selfplay_v1.tsv`:
p50 24, p95 81, p99 113, max 244, and 0.104 % already past 150 with king safety
still at zero weight. Put the pre-fit weights back and the tool returns the
first set to within 2 cp, which is what says the gap is the fit and not the
measurement.

## Play games

```bash
./fastchess.sh                  # vs HEAD, gainer SPRT, elo0=0 elo1=5, hours
./fastchess.sh --fast           # vs HEAD, looser bounds, few hundred games
./fastchess.sh --nonreg         # vs HEAD, non-regression, elo0=-5 elo1=0
REF=HEAD~1 ./fastchess.sh       # measure against some other commit instead
OUT=<dir> ./fastchess.sh        # where the pgn and log land
AA=1 ./fastchess.sh             # A/A: identical builds, calibrates the harness
SRAND=<n> ./fastchess.sh        # replay another run's openings, seed off its banner
ROUNDS=<n> AA=1 ./fastchess.sh  # fixed rounds, no SPRT: never a verdict
SPRT_BOUNDS="elo0=<x> elo1=<y> alpha=<a> beta=<b>" ./fastchess.sh   # the SPRT's pair, no mode
SPRT_ROUNDS=<n> ./fastchess.sh  # cap the SPRT at n rounds, 2n games, and keep it
TC=32+0.32 ./fastchess.sh       # another time control; the default is 8+0.08
HASH=64 ./fastchess.sh          # another hash per engine; the default is 16 MB
CAND=<ref> REF=<ref> ./fastchess.sh   # play two commits; the tree is not played
BARE_FEN=1 ./fastchess.sh       # both sides through the bare-FEN relay (S272)
```

The reference is built from a git ref into a worktree under `.ref-builds/`, so
a result is always attributable to a commit range, and both binaries are
snapshotted before the first game. Both exist because an SPRT once reported
+301 Elo and meant nothing — DEC-020.

**`REF` defaults to `HEAD`, so the three bare forms measure the uncommitted
diff.** The banner prints each side's short sha and its commit date before the
first game, the configuration both sides were built with, whether each side's
build pads branches (read from that build's `CMakeCache.txt`; a commit before
S273 records nothing and never padded), and then what each binary answered when
it was asked who it is:

```
candidate  eaad88b  2026-08-22  + uncommitted changes
diff       <repo>/.tuning/sprt_fast_20260822_101500/candidate.diff  blob 3f1c09d2a7b4
reference  eaad88b  2026-08-22
sha256     cand <64 hex>  <out>/chesso-candidate.<6>
sha256     ref  <64 hex>  <out>/chesso-reference.<6>
config     arch native  tune off
build      type Release  cxx /usr/bin/c++
padding    cand on  ref on
...
id name    cand-eaad88b+3f1c09d2a7b4  Chesso eaad88b-dirty native
id name    ref-eaad88b  Chesso eaad88b native
```

Both shas are the same one because that is what the default means: the diff on
disk against the commit it sits on. A passed `REF` puts that commit and its own
date on the reference line — `reference  7b4d9a4  2026-08-08` beside a candidate
dated `2026-08-22` is the two-week gap the date column exists to show. The
`diff` line appears on a dirty tree only: it is where the run saved the diff it
played, whose blob id ends the candidate's name (S256, under "Every candidate is
named so a block can carry it").

It used to default to the fixed `7b4d9a4`, the 2026-08-08 pre-achesso baseline,
set that day and never moved — several hundred Elo stale by the time it was
found (S028's fit alone measured +188.74 since it). A bare `--fast` run reached
H1 in minutes whatever the change under test was, which is DEC-020 armed in the
default of the per-change instrument: S160, closing
`2026-08-22_adversarial-F02`. Two consequences worth knowing:

- **Whenever the two sides differ in nothing that reaches the binary** they are
  the same build, and the run is refused rather than played. An SPRT between
  identical engines does not return zero; it random-walks until a bound is
  crossed by luck, which at `--fast` alpha 0.10 is one run in ten reporting a
  gain that does not exist. The test is on that state, not on how `REF` or
  `CAND` was spelled: `REF=$(git rev-parse HEAD)`, `REF=master` and a saved
  runner script that pins the sha it was written at all reach it. What reaches
  the binary is `build_inputs` in the script: `src/` (the embedded book
  `src/openings.bin` with it), `cmake/` and `CMakeLists.txt`. The reference
  commit's tree is compared with the candidate commit's, or with the tree
  `candidate.diff` is made of, tracked and untracked alike, for every `REF`.
  So an untracked note or an edited document beside `HEAD` is an A/A, and so is
  a clean tree against `REF=HEAD~1` with only a pre-registration commit
  between them; the refusal names up to three of the paths (S361,
  `2026-12-01_tools_methods-F01`). Until S361 any change stood the guard down,
  and HEAD played HEAD as an SPRT named `cand-<HEAD>+<hex>`. A path that
  reaches the binary and is missing from the list is refused by name; add it to
  `build_inputs`.
- `AA=1` is how that match is asked for on purpose, and the run prints
  `A/A CALIBRATION` before the banner. It measures the harness — pairing,
  adjudication, forfeit rate, the variance floor concurrency leaves — and never
  the engine.

**`CAND=<ref>` makes the candidate a commit too**, which is what a reading
taken long after a change landed needs — S151 replays S085's shipped vector
against its own parent, and neither is checked out. Both sides are then built
by the same `build_ref` into `.ref-builds/<sha>`, and a build that fails stops
the run with `SPRT-RUN-FAILED: building the candidate <sha> ...` before a game
is played rather than handing fastchess a path to a binary that was never
produced.

**A commit's short name is seven hex digits, asked for.** `fastchess.sh` names
each side, its banner line and its `.ref-builds/<sha>` by `git rev-parse
--short=7`, and `rating.sh`, `tools/gate.sh --build-parent` and the build stamp
ask the same, so one commit has one name in a label, a cache directory and `id
name`. Git gives more digits only where seven are ambiguous. A bare `--short`
widens with the object count: it printed eight here from 2026-12-10 until S451,
so a run of those days named its sides and its cache by eight. A directory it
left under eight digits is neither played nor cleared; the reference is built
again under seven beside it. Its log still reads: the gate holds a block to the
names its log carries, eight digits included, and `tools/ledger.py` takes a
verdict carried at seven and at eight as one. A binary stamped with eight
digits still passes the identity check, which compares stamp and label by
prefix.

**Both sides are snapshotted, in either mode, into the run's directory** (and
the relay, under `BARE_FEN=1`, below). Each is copied to a `mktemp` file in
`OUT` before the first game, `chesso-candidate.<6>` and `chesso-reference.<6>`,
so a rebuild of `build/` or of a `.ref-builds/<sha>` worktree cannot swap
either under the match. The banner's two `sha256` lines name them, and the exit
trap leaves them, because a resume plays them (S363, below). Until S363 only the
candidate was copied, to TMPDIR, and removed on exit, and the reference was
played from `.ref-builds/<sha>/build/src/chesso`. The two copies are the
directory's weight: about 3.2 MB each for chesso.

**`BARE_FEN=1` plays both sides through `tools/bare_fen_relay.py`** (S272),
which replaces every `position ... moves ...` line fastchess sends with
`position fen <the board it reaches>`, the board computed by python-chess, and
passes every other line both ways unchanged. That is a client that sends the
board each move: the one regime where S271's kept table (DEC-264) changes play,
and not this harness's own, which holds the base fixed for a game. Off by
default; a run that sets it is a different regime and its pre-registration
says so. What it does to the run:

- fastchess is handed `cmd=<python> args="-I <relay> <binary>"` for each
  side. `RELAY_PYTHON` names the python, `~/.venv/chess/bin/python` by
  default; one that cannot import python-chess under `-I` stops the run
  before anything is built, and a `BARE_FEN` other than `1` is refused.
- The relay is copied into a `mktemp -d` directory of its own under TMPDIR,
  and the banner prints its blob, whether it is
  `HEAD's`, and the notes file below:

  ```
  relay      bare FEN each move, both sides: tools/bare_fen_relay.py blob <12 hex> (HEAD's)
             on /home/max/.venv/chess/bin/python -I, python-chess 1.11.2
             notes to <out>/relay_notes.txt
  ```

  The `id name` probe of each side goes through it, so a relay that cannot
  start stops the run before a game. The PGN's `Event` ends `bare-fen`.
- A line the relay cannot read (an invalid FEN, an illegal move) it passes
  unchanged and notes in the file `BARE_FEN_RELAY_NOTES` names, which
  `fastchess.sh` empties at the start and sets to `<out>/relay_notes.txt`,
  because fastchess discards an engine's stderr; a watcher can poll it while
  the run plays. The census prints `relay     <n> position line(s) passed
  unrewritten`, and any `n` above 0 voids the run with `SPRT-RUN-INVALID`, as
  a crash does: that position reached its engine as base plus moves.
- **The console is mostly blocks no one reads.** A bare FEN hides the game's
  history from both sides, so their PVs run past repetitions and fastchess
  prints a four-line "PV continues after threefold repetition" block for
  each: 79 to 97 % of S272's smoke consoles, 4.5 to 17 KB a game. A run's
  console can pass `tools/gate.sh`'s 20 MB at a few thousand games, so the
  log a verdict commits is the console through
  `tools/trim_console.py --summary`, which keeps the `Results of` line the
  gate checks the block against (DEC-235).
- **What it costs a move**, `adocs/data/S272_relay_latency.txt`
  (`adocs/data/S272_relay_latency.py`): fastchess sends `isready` after
  `position` and starts the clock at `go`, after the `readyok` — an engine
  held 0.3 s on every `position` line played a 2+0.02 game without a forfeit —
  so the rewrite is paid off the clock. The clock pays the hop of `go` in and
  `bestmove` out: a median of 0.05 ms and a 99th percentile of 0.28 ms with
  nothing else running (load average 0.3), 0.02 ms and 2.4 ms beside twelve
  busy engines, on both sides alike. The relay runs under `-I`, from a
  `mktemp -d` directory of its own: without it python puts the script's
  directory and `PYTHONPATH` ahead of python-chess, and a `chess.py` beside
  the snapshot was imported in its place.
- fastchess splits `args=` on spaces, so a path to the relay or a binary
  holding one is refused rather than handed over wrong.

`adocs/data/S272_aa.sh` and `S272_sprt.sh` are its first use: the A/A
calibration through it, and S271's landing against its parent.

**A cached `.ref-builds/<sha>` is checked before it is played, and rebuilt
rather than refused.** It used to be played whenever its binary existed, with
nothing asking anything else of it — so a worktree somebody had `git
checkout`ed inside, or one built two months and one arch flag ago, was served
under the name of a commit it no longer held. Measured over the 30 directories
on this machine: one was dirty and 11 predated S104, whose binaries carry no
hardware popcount — a +12.62 % nps difference by S104's own measurement, on the
side of a match whose whole output is the difference between the two sides
(`2026-09-10_adversarial-F06`, S212). Three questions, and any *no* clears the
worktree and rebuilds it:

- is it a git worktree, and is `git status --porcelain` empty (`build/` does
  not disturb that — `.gitignore` covers it);
- is it at `<sha>`;
- does its `CMakeCache.txt` carry the same `CHESSO_ARCH`, `CHESSO_TUNE` and,
  when `build/` records them, `CMAKE_CXX_COMPILER` and `CMAKE_CXX_FLAGS_RELEASE`
  as `build/`'s, and is it a plain Release build: `CMAKE_BUILD_TYPE`
  `Release`, no `CMAKE_CXX_FLAGS`, `SANITIZER` off, `CHESSO_PGO` `off`; and
  when its cache names a compiler, does that compiler still answer the first
  line of `--version` kept beside the build in `chesso_cxx_version.txt`. A
  build with no such file, every one before S361, is rebuilt once (S361).

The third is also what the reference is *configured* with, which is what keeps
the check from looping: `build_ref` passes `build/`'s arch, tune, compiler and
release flags through to `cmake` with `Release`, and writes the version line
after the build, so a reference built for a candidate
configured `bmi2` is `bmi2` too, and it answers the same question green on the
next run. A commit predating the options takes them as unused `-D`s and keeps
them in its cache, so it is stable there as well. With no `build/` to read the
arch and tune fall back to cmake's own defaults, `native` and `OFF`, and the
compiler to the one each commit's CMake finds.

**The working-tree candidate is asked the same before anything is written**,
before the output directory and `candidate.diff` (S361,
`2026-12-01_tools_methods-F02`): a `build/` whose cache records another build
type, an empty one included, extra `CMAKE_CXX_FLAGS`, `SANITIZER` on or
`CHESSO_PGO` other than `off` is refused, the setting named, with
`SPRT-RUN-FAILED: build/ is configured <setting> (<cache>), and the reference
is a plain Release build, ...; remove build/ and configure it as DEV_MANUAL.md's
Build section gives, rebuild and run again`. A RelWithDebInfo or a `-pg` moves
speed by a few percent, the size of effect `{0, 5}` decides, and until S361
nothing read them. Then a file under `build_inputs` newer than
`build/src/chesso` is refused with `<file> is newer than <binary>, so the
binary may not hold the tree's change; rebuild it with 'cmake --build build
--clean-first' and run again`: built `-dirty` and edited again, the stamp and
`git diff HEAD` still agree, and the binary would play under a `candidate.diff`
it does not hold. Plain `--build` is not enough: for a newer `cmake/` file, or
a header `chesso` does not read, Ninja reruns cmake or nothing and does not
relink, so the binary stays older and the refusal recurs. A `git checkout`
across commits moves those times. `rating.sh` asks the same, in the same
words. Under `CAND` `build/` is not played and not asked. The banner's `config`
line is the arch and tune both sides were built with, as before; the `build`
line under it is the candidate's own build type and compiler, `unrecorded` for
a key its cache does not hold, as a stub's does; a cache cmake wrote holds
every one.

**Both sides are asked `uci` before the first game, and a mismatch refuses the
run.** The engine answers `id name Chesso <sha>[-dirty] <arch>[ tune]`, stamped
through a header regenerated on every build, and `fastchess.sh` compares that
sha with the one it labelled that side with. Until S212 the engine answered the
literal `id name Chesso`, so every archived PGN's engine names were the
script's assertion about what it meant to build rather than a property of what
played — the loop the project has closed on every *opponent* since DEC-068 and
could not close on itself (`2026-09-10_adversarial-F05`). Three answers:

- the sha agreeing with the label — plays;
- `Chesso` with nothing after it — plays, with a line saying the check did not
  happen. Every commit before S212 answers the bare literal and most of what
  `REF` exists to reach is one of them;
- anything else — `SPRT-RUN-FAILED`, before a game. That includes a stamp
  under 7 characters, empty included, which names no commit (S356).

`-dirty` is held to the stamp's own test, `git diff --quiet HEAD`, in the tree
that side was built from, either way (S356, as `rating.sh` since S349): the
checkout for the working tree, `.ref-builds/<sha>` otherwise. That test reads
tracked files, staged or not, `adocs/` included, and never an untracked one. A
`-dirty` binary where it finds nothing was built from edits no longer on disk;
a clean binary where it finds something was built without them. Both are
refused, and the message says how to rebuild. An untracked note does not need
a rebuild; an edit to a tracked document does.

**One consequence to know before it surprises you: rebuild after a commit, and
after any edit to a tracked file.** `build/src/chesso` built from a dirty tree
answers `<parent>-dirty`; commit, and `HEAD` is a new sha the binary has never
heard of, so the run is refused until `cmake --build build` has run — about
ten seconds, and the check is right to ask for it. The binary that plays has to
be the code being measured, which is the whole of DEC-020.

Three consequences of `CAND` the banner and the PGN show:

- the candidate line carries that commit and its own date **with no dirty
  flag** — the flag describes the working tree and the working tree is not
  being played;
- the engine is named `cand-<sha>`, so the PGN says which commit it held --
  as a working-tree candidate is named `cand-<HEAD>` or `cand-<HEAD>+<hex>`
  since S256, where it used to be the bare `candidate`. Anything reading the
  PGN by engine name has to be told that name. `adocs/data/S105_pairs.py`'s
  `report()` scores each pair from the side it is named, and since S257 it
  exits 1 when that name is not White in exactly one game of every complete
  pair (the colours reverse within a pair), where it used to score every
  game as Black's points and print a wrong variance with exit 0. Its command
  line, `python3 adocs/data/S105_pairs.py <run>/games.pgn`, takes the name
  from the PGN since S258: the one side `S024_pair_stats.is_candidate`
  accepts (`candidate` or `cand-...`), or `chesso-a`, S105's own
  calibration, only where no side matches and the PGN names it; anything
  else exits 1 with a sentence. `adocs/data/S198_pairs.py` derives the name
  by the same rule, without the fallback;
- the A/A guard asks whether the two **commits** are the same one, and a dirty
  tree does not rescue a run where they are. `AA=1` is still the opt-in.

**`TC=` and `HASH=` override the regime, and they travel together.** The
defaults — `8+0.08` and `16` MB — are what every verdict this project has
taken was taken at, so a run that moves either is a different regime and says
so in its pre-registration. They are not independent: four times the clock is
about four times the nodes a game writes, so `TC=32+0.32` at the default hash
would quadruple the overwrites per entry that DEC-088 fixed 16 MB to hold, and
`TC=32+0.32 HASH=64` is the pair that keeps it (fishtest's own LTC setting).

**Fetch the book first, once per machine.** `fastchess.sh` plays
`noob_3moves.epd`, balanced, 150932 positions -- picked over the harness's own
former book and two other CC0 candidates (one of them, `popularpos_lichess_v3.epd`,
balanced) by S219's measured verdicts per hour (DEC-189):

```bash
./books/fetch_book.sh           # noob_3moves.epd, 9.4 MB unpacked
./books/fetch_book.sh --list    # what is pinned
```

It checks the zip's sha256 and the unpacked file's, refuses on either, and is a
no-op when the file is already there and matches -- which is the case for
`noob_3moves.epd` today. Its zip digest is not pinned yet: the local copy was
already unpacked when S219 picked it, so `--list` marks the entry and a fetch
of it (the file absent) refuses until the owner re-downloads the zip and its
digest is recorded. The source is `official-stockfish/books`, which is
**CC0-1.0**; Stefan Pohl's own UHO pages state no usage licence, so nothing is
taken from there. The committed `8moves_v3.pgn` is pinned in the same table
and comes from the same CC0 repository -- `./books/fetch_book.sh 8moves_v3.pgn`
verifies the tracked copy against upstream instead of downloading it. The
script fails with `FETCH-BOOK-FAILED:` and `fastchess.sh` refuses to start
without the file.

### What the PGN carries, and how a run's openings are replayed

**The seed is in the banner and nowhere else fastchess put it.** `-openings
... order=random` has always been passed, so the opening sequence — and with
`-repeat` the pairing that follows from it — came from a seed the harness never
recorded. Measured on `alpha 1.8.1 20260720-daa3ea2`: fastchess echoes its seed
on no stream, in no log and in no PGN header. `fastchess.sh` now derives one
from the run stamp, prints it, and passes it:

```
book       UHO_Lichess_4852_v1.epd
seed       20260908021500
```

(That excerpt is from the 2026-09-08 run it was measured on; the book line
reads `noob_3moves.epd` since DEC-189.) `SRAND=<n>` overrides it, which is how a sequence is played again; a value that
is not an unsigned integer is refused by name before the output directory is
made. The parser is 64-bit — a 20-digit value is refused with `stoull: out of
range`, and `seed + 2^32` gives a different sequence, so nothing is truncated.

**A replay reproduces the openings, not the games.** Search under a clock is
not deterministic, and the seed-to-sequence mapping is fastchess's own, so the
same openings come back only with the same book (pinned by
`books/fetch_book.sh`), the same fastchess build and the same `-openings`
options. Each PGN carries the seed in its own header —
`[Event "chesso full 20260908_021500 srand=20260908021500"]` — so a file
separated from its log still says what it played.

**Every move carries its node count and the clock left after it.** `-pgnout`
is passed `nodes=true timeleft=true`, both of which default to false, so a
census reads them without a log at `trace`:

```
3... Nc6 {+1.00/3 0.000s, tl=0.000s, n=2437}
```

The existing score, depth and time come first; `tl=` and `n=` follow.
`tools/error_profile.py` takes the comment whole and anchors at its start, so
it is unaffected.

**`ROUNDS=<n>` plays a fixed number of rounds and runs no SPRT** — the mode a
calibration and a drift reading need, and never a verdict (MEASUREMENT rule).
An SPRT stops where its likelihood ratio happens to cross a bound, so variance
read over an A/A that stopped that way is read over a denominator the answer
chose; fixed rounds give a known one and an error bar of `v * sqrt(2/(n-1))`,
about 6.3 % of `v` at 500 pairs. The banner prints no bounds line there:

```
bounds     none -- fixed 500 rounds, a calibration or drift reading, NOT a verdict
```

### Not every change goes to a match

**A change that leaves the node count identical is not sent to an SPRT.**
DEC-083. An SPRT at short time control cannot see a speed-up below about
0.24 %, and it costs a night to say so. Instead:

1. `tools/search_bench.py` on both builds — identical node counts and identical
   best moves discharge INV-6 and prove the change is behaviour-neutral.
2. `hyperfine` or `bench_movegen` for the speed, interleaved, with the noise
   floor read off the run rather than assumed.
3. Convert if a strength number is wanted, and **name it as a conversion**:
   the published figure is 1.43 Elo per percent of nps at long time control and
   2.10 at short. It is not a verdict and is never written as one.

An SPRT is for a change that alters play. That is what the rest of this section
is about.

### The regime, and why each part of it is what it is

| | `fastchess.sh` | why |
|---|---|---|
| time control | `8+0.08` | what the engines this plan reads figures from test at, and about 29 s a game against 52 s at the old `10+0.2` — DEC-083 |
| hash | `16` MB | chosen to match table **pressure**, not table size. DEC-088 estimated that at the rating list's 2'+1" a game writes ~660 M nodes against 5.6–11 M entries, 60–120 overwrites per entry, and that 16 MB at 8+0.08 reproduces that ratio where 128 MB undershoots it about eightfold. **Measured, it does not reproduce it:** the harness's own PGNs (the `n=` fastchess writes per move, counted in S119) give about 2e7 nodes a side a game, so 35 to 40 overwrites per entry on the 524288 entries 16 MB bought before S119 and 23 to 26 on the 786432 it buys since. Whether to move the harness `Hash` is put to the owner (S119); the setting stays 16 until that ruling |
| book | `noob_3moves.epd` | balanced, 150932 positions. S219 measured four CC0 candidates by `nElo^2 x games/hour` of a fixed doubling-of-time handicap and picked the largest, which was this one — DEC-189, superseding DEC-083's unbalanced pick |
| threads | `1` | the target is the CCRL Blitz **1CPU** scale — DEC-089 |
| concurrency | every core the machine reports: `sysctl -n hw.physicalcpu`, else `nproc` | DEC-048, DEC-050 |
| pairing | `-repeat` | paired colours, controlling for any one opening's own bias regardless of the book. Never dropped |
| adjudication | `-draw movenumber=40 movecount=8 score=10 -resign movecount=3 score=400 twosided=true` | unchanged by S105, deliberately: the book was the one variable moved. `twosided=true` since S212 — DEC-174, below |

`rating.sh` deliberately does **not** match this. It runs `Hash=128` because
its job is the rating list's absolute regime, and the list runs 128 to 256
(DEC-089). The two scripts match different invariants and S105 is where they
parted; `rating.sh`'s own time control is still `10+0.2` and is S128's
question.

**Concurrency is every core the machine reports**, whatever kind it is — 12 on
this machine, which is 6 physical cores with SMT (DEC-050); efficiency cores on
Apple silicon (DEC-048, superseding DEC-042). The scripts read it from `sysctl
-n hw.physicalcpu` where that exists and from `nproc` otherwise -- `fastchess.sh`
since S167, `rating.sh` and `build_release.sh` since S177 -- so they need no
edit per machine. `CONCURRENCY=N` overrides it; do not lower it
to be polite, since nothing else should be running during a match, and a run
that does lower it records why. `CONCURRENCY=6` is the way to one game per
physical core here if a result has to be as clean as this machine can make it.

Everything else that parallelises follows the same policy: `-j12` for a build,
and `datagen` and `tuner` default to every hardware thread rather than to a
number written into the source.

**Resignation is two-sided, and that is not fastchess's default; two-sided does
not mean the engines agree.** `twosided=true` is passed by both scripts since
S212; without it the losing side's own score alone ends the game. With it, in
the installed fastchess (`daa3ea2`), `ResignTracker::update` in
`app/src/matchmaking/match/match.hpp` counts each ply whose mover's score is
400 or more in magnitude, of either sign, or a mate;
`ResignTracker::resignable` waits for `movecount` such moves from each engine
in a row; then `Match::adjudicate` in `match.cpp` gives the loss to the engine
that just moved, on its own first score below zero. Both must report large
scores, and their signs are never compared (`2026-12-03_claim-F03`). In S152's
two runs 9 of 12024 games fired without three moves of agreement, 5 of 4721
decisive adjudications at 10+0.2 and 4 of 4613 at 30+0.6, and in each both
engines' last scores agree with the result. `adocs/data/S377_agreement.py`
counts them, per pairing, in a run's PGN. What the omission was worth,
counted from the tracked PGNs rather than argued: 76 % of the A/A's games and
84 % of the S088 rating run's ended by adjudication, and of the decisive ones
**11 of 676 were one-sided in self-play (1.6 %) against 514 of 2627 (19.6 %) in
the rating run**, where chesso conceded alone 311 times and its opponents 203.
In self-play with one evaluation scale the exposure is that 1.6 % floor, which
is why the SPRT ledger is not corrupted by it — and why the flag is close to
free here, while removing the hazard the evaluation block creates as soon as a
candidate's scale moves: under one-sided adjudication the side with the larger
scale resigns first in equal positions, and that is the candidate.
`score=400` and `movecount=3` are unchanged — fastchess's own example and
fishtest both use 600, so this truncates earlier than the practice it came
from, and moving it is a throughput trade with its own decision owing.
DEC-174, `2026-09-10_adversarial-F04`.

**The busy-machine guard reads the one-minute load average against the core
count**, and warns above **a quarter of the machine** — `3.00` of 12 cores
here. It refuses nothing; the judgement is the reader's. It summed
`ps -A -o %cpu=` until S212, which is each process's average over its own
*lifetime*: at a load average of 0.79 that sum read 255 against a threshold of
60, so it fired on every run and carried no information
(`2026-09-10_adversarial-F32`). A quarter is the threshold because a match
already books every core it can see, so what matters is not whether anything
else is running — something always is — but whether enough is running that the
games queue behind it rather than behind each other. An idle machine here reads
0.00 to 1.00, so the guard stays quiet, which is what makes it worth reading
when it does not. On a machine with neither `/proc/loadavg` nor `sysctl -n
vm.loadavg` the run says the check did not happen rather than passing silently.

### Which bounds

The hypothesis pair sets the cost of a verdict as much as the hardware does,
and this is measured, not argued. **S068 measured one constant twice with the
same binaries**: `elo0=0 elo1=5` ran 6 h 36 m over 9036 games and returned
nothing, `elo0=-5 elo1=5` returned H1 in 1 h 41 m over 2312 — both at 1371
games/h. DEC-063.

| flag | bounds | for |
|---|---|---|
| *(none)* | `elo0=0 elo1=5`, α=β=0.05 | a change claimed to gain. The published band for an engine of this strength: CPW tabulates `{0,5}` for top-200 and `{0,10}` below it |
| `--nonreg` | `elo0=-5 elo1=0`, α=β=0.05 | a change not expected to gain that must not cost — a simplification, a rewrite, a constant moved for another reason |
| `--fast` | `elo0=0 elo1=10`, α=β=0.10 | a first look |

**A pair or a cap no flag carries comes from the environment, with no flag.**
`SPRT_BOUNDS="elo0=<x> elo1=<y> alpha=<a> beta=<b>"` replaces the bare form's
pair and `SPRT_ROUNDS=<n>` its 20000-round cap while keeping the SPRT, which
`ROUNDS` does not; `fastchess.sh` reads both just below its mode block, checks
every field (four numbers in that order, `elo0` below `elo1`, alpha and beta
strictly between 0 and 0.5, the cap an integer above 0 with no leading zero)
and refuses either one beside `--fast`, `--nonreg` or `ROUNDS` before anything
is built. The banner's `bounds` line is then the pair the run plays, a `cap`
line gives the cap in rounds and games, and the run is tagged `env` in its PGN
event, its default directory and its `SPRT-RUN-DONE` line. S284, DEC-289.

**Those numbers are normalized Elo, not logistic Elo.** `fastchess.sh` passes
`model=normalized`, which is fastchess's default and which its own `--help`
glosses as "normalized — Uses nElo (default)". So `--nonreg` excludes a
regression of 5 **nElo**, and the logistic figure that corresponds to is
*smaller* and is not a constant: the ratio is a property of the draw rate, so it
is read off each run's own printed `Elo` and `nElo` pair rather than converted
with a fixed number. Four worked examples, all from runs recorded in
`specs.md` — 5 nElo is **3.54** logistic Elo at S165's 44.75 % draws
(`nElo 1.34` / `Elo 0.95`), **3.64** at S108's 42.20 % (`3.13` / `2.28`),
**3.92** at S107's (`16.18` / `12.67`) and **3.99** at S021's
(`44.04` / `35.12`). Quote the bound as nElo and, if a logistic figure is
wanted, take the ratio from the run in hand.

**The two sides are wrong in opposite directions if you forget this.** A
non-regression verdict rejects "at or below `elo0`", so `--nonreg` excludes a
regression of about 3.5 to 4.0 logistic Elo — which *implies* the looser "5 Elo
or more is excluded" and then some, so that phrasing is merely conservative. A
gainer verdict is the dangerous half: accepting H1 at `elo1=5` establishes a
gain of 5 nElo, about 3.9 logistic Elo, so writing it up as "gains 5 Elo or
more" claims about 1.1 logistic Elo the run did not demonstrate.

**Do not "fix" this by switching to `model=logistic`.** The CPW table the row
above cites states no scale of its own, but its Stockfish rows — STC `{0,2}`,
LTC `{0.5,2.5}` — are fishtest's bounds, and fishtest expresses bounds in
normalized Elo. `model=normalized` is what makes `{0,5}` mean what the source it
was taken from means, and changing it would re-price every verdict this project
has taken. 2026-08-21 adversarial F09, S157.

Neither default brackets an effect from one side only, and a bound pair that
cannot contain the truth random-walks to the round limit. When the expected
effect is genuinely two-sided, pass the pair in `SPRT_BOUNDS` and record which
pair ran — `adocs/data/S021_sprt.sh` and `S076_sprt.sh` are the two worked
examples, both with the reading of all three outcomes written down *before*
launch. Both predate S284 and call `fastchess` themselves, each with its own
committed argument list, `-sprt elo0=-5 elo1=5` included.

**An SPRT stops early exactly when the observed effect has run favourable**, so
its point estimate is biased upward and is never reported as the effect size.
S068's pooled estimate fell from +12.18 to +5.02 on that correction.

**What the stopping rule costs is priced by two tools, and neither changes
it.** `tools/sprt_replay.py` reads every `adocs/data/S*_sprt.log` (`--logs DIR`
for another directory). From each printed 20-game pentanomial it recomputes the
GSPRT LLR in normalized Elo and holds it to the printed two decimals. A log it
cannot hold is named with its first disagreeing block, and the exit is 1. On
the `{0, 5}` logs it then replays six rules: today's; the cap decided by the
last LLR's sign; sign cuts at 12000, 16000 and 20000 games; and a 2-SPRT. It
prints games, hours at `--rate` games an hour (default 2110) and decisions, per
run and per rule. `--check-only` stops after the check. `tools/sprt_sim.py`
draws pairs from the latest A/A's pentanomial shifted by a true effect. It
prints each rule's P(H1) and mean games with their own error, the Wald test
without a cap against DEC-143's formula, and each rule's expected true Elo
shipped per machine-hour under a prior fitted to the `{0, 5}` rows. Defaults:
`--paths 20000` per named truth, `--grid-paths 4000` per other grid point,
`--jobs 4` (1 to 4), `--seed 20261206`. `--calibrate-2sprt` re-derives the
2-SPRT's boundary. Both tools print to standard output and write no file. The
simulation gives the same output for any `--jobs`. The reading is
`adocs/data/S373_stopping_rules.txt`, and S373 reads it. No rule clears the
first branch of S373's accept (5): in the same simulation, each of the five
accepts a true zero more often than today's. The second branch's frontier waits
on the owner's false-accept rate. Every candidate's P(H1) at a true zero is
above 0.05 (the lowest, the 2-SPRT's, 0.0522 +/- 0.0016), so at a rate of 0.05
that branch reads zero as well. `fastchess.sh`'s bounds and `SPRT_ROUNDS`'s
20000-round cap stay as they are until the owner rules (DEC-143).

#### The longer control, once per block

**A verdict that moves a pruning or reduction parameter has its class's
transfer to a longer control measured — once per block, not once per verdict.**
The parameters are the margins, depth bounds, reduction coefficients and
divisors in `src/search_params.hpp` that decide whether a node or move is
searched at all, or how much shallower: `RFP_*`, `NULL_MOVE_*`, `LMR_*`,
`MAX_QSEARCH_DEPTH`, and every constant the pruning steps add. The reading is
**one fixed 1000-pair match at `TC=32+0.32 HASH=64`**, taken beside S199's
drift point at the block boundary, read as an estimate with its own interval
and never as a verdict. The `8+0.08` SPRT still decides whether a change ships;
the longer control decides what may be written about its magnitude, and a
regression there is a finding that opens a decision rather than an automatic
revert. Outside it: evaluation weights, ordering tables, `TM_*`, hash and table
layout, and any change proved behaviour-neutral on node counts. S151, DEC-202.

**Why it is per block and not per verdict, in the only currency that decides
anything here.** The scope holds 13 bound verdicts (16 counting extensions). A
`{-5, 0}` re-take of each averages about four times the ledger's mean per
verdict, roughly 19 h, so 13 of them is about 240 h — more than the whole
plan's budget, which is the "roughly doubles the plan's machine budget" the
step's `accepts:` refuses. The same 13 as fixed 1000-pair matches is about
50 h at the measured 2110 games an hour divided by the control ratio (the step
file's 44 h is the same arithmetic at the older 584 games an hour), around
+20 % on `plan.md`'s "What this costs" range — and the block boundary takes
**one** of them, not 13. That is the arithmetic, not a preference.

**The reason the reading exists at all is published and specific.** vondele's
`nevergrad4sf`: optimal parameters "are often time sensitive, i.e. can be
verified to be a gain at the VSTC used for tuning, but regress at STC or LTC".
Stockfish issue #2600 counted, of the last 40 LTC tests with gaining bounds,
"23 reds, 16 yellows, 1 green". A depth-bounded pruning rule is exercised
differently at every control — the wiki's own phrasing is that such a change
"may only be effectively tested on time controls where this new condition is
triggered frequently enough". S085's vector, tuned at `2+0.02` and verified
once at `8+0.08`, is the first instance and `adocs/data/S151_ltc.sh` is its
pre-registration.

**What 1000 pairs buys, and it is not a verdict's resolution.** With pair score
on the 0-to-2 scale `adocs/data/S105_pairs.py` uses, the nElo half-width is
`1.96 C / sqrt(2N)` with `C = 800 / ln 10`, which depends on the pair count
alone — not on the book, not on the draw rate — and the logistic half-width is
`1.96 × 694.8 × sd_pair / (2 sqrt(N))`. At `N = 1000` pairs and the current
book's measured pair variance of 0.2905 that is **± 15.2 nElo and about ± 11.6
logistic Elo**. Both formulas reproduce S085's own printed run at its 1473
pairs — `nElo 26.81 ± 12.55` exactly, and 9.82 against its printed `Elo ±
9.86`. So the reading separates "the gain transfers" from "it is gone" and
cannot separate −4 from 0, which is why DEC-143's "an estimate is not a
verdict" is the sentence that governs it.

#### The drift instrument, and what it is not

**The sum of the kept verdicts is measured, not assumed.** A one-stage `{0,5}`
SPRT passes a true zero one run in twenty, and the fishtest FAQ's own sentence
is that the estimates "are only unbiased if one takes all patches into account,
both passed and non-passed ones" — so a sum of the survivors drifts up by
construction. The answer is fishtest's regression test, at this project's
scale: `adocs/data/S199_drift.sh` plays the engine as it stands now against a
**pinned** early-S105 commit, `f548ff4` (2026-08-20, the first commit after the
harness regime landed), as one fixed 1000-pair match at `fastchess.sh`'s own
defaults — `8+0.08`, `Hash=16`, `noob_3moves.epd`, no `-sprt`, about 56 minutes
at the measured 2133 games an hour. `adocs/data/S199_drift.py <outdir>
<runlog>` appends one row to `adocs/data/S199_drift.tsv` — both shas, the
regime, Elo and nElo with their 95 % half-widths, the pentanomial, the pair
variance, and by hand the step ids whose verdicts and whose conversions landed
since the previous point — and `--check` prints the trend. The rule, in one
sentence: a point inside the previous point's interval plus the verdicts landed
since, plus the conversions landed since at DEC-083's published 2.10 Elo per
percent of nps, is as expected; a point below that band names those verdicts as
the suspects for S183's discount; and no point is a verdict on any one of them.
Within a series the reference never changes, which is what makes the column a
series.

**Two pins since DEC-258 (3), and the near point beside them.** `f548ff4`'s
series in `adocs/data/S199_drift.tsv` has its last point on 2026-09-13.
DEC-258 (3) takes a fixed drift match against `1680439`, the build S240 rated,
at each block boundary; that series is `adocs/data/S267_drift.tsv`, four points
by 2026-12-11. S374 adds a near point at the same HEAD against `81db9a3`,
S267's HEAD, in a file of its own, `adocs/data/S374_drift_near.tsv`, because
`--check` differences only rows that share a reference. The far series reads
the total since `1680439`; the near point reads the increment since `81db9a3`
directly. At S126's boundary the near point's Elo half-width was ±11.67, and
the far series' last increment carried ±27.38 (S374).

**Running a boundary's readings again.** S126's boundary took three fixed
1000-pair runs on one HEAD, in this order:
`adocs/data/S126_boundary.sh drift <bench>` (HEAD against `1680439`), then
`adocs/data/S374_near_drift.sh near` (the same binary against `81db9a3`), then
`adocs/data/S126_boundary.sh ltc` (the drift pair at `TC=32+0.32 HASH=64`). The
drift stage writes HEAD, bench and the candidate's sha256 to
`.tuning/s126_boundary_candidate.env`; the two later runs refuse unless that
file names their HEAD and the binary hashes to it. Every run refuses a tracked
difference from HEAD, so nothing tracked changes and nothing is committed from
the first launch to the last run's end: after the first two runs only their
readings and `S199_drift.py ... --dry-run` run, and both rows are appended
after the last run is read. The scripts export `core.abbrev=7` through
`GIT_CONFIG_COUNT` (DEC-422), so `fastchess.sh` finds the references cached
under seven-digit names; since S451 it asks for seven itself, so the export
no longer decides its names. The references' sha256 holds do not pass again by
that: a cached reference with no record of its compiler's version, as every
build before S361 is, is cleared and built afresh (S361). Each script's `check`
mode runs every check without a game. `S126_boundary.sh`'s header is the
pre-registration of its two stages; the near point's is in S374's step file,
"Pre-registration", and `S374_near_drift.sh`'s header points there. The
scripts hold S126's pins and file names.

**What it is not.** Not a rating and not `rating.sh`: it is self-play against an
older self, on the self-play scale every verdict here is taken on, where
`rating.sh` plays external engines with published figures and answers an
absolute number. Not the gauntlet either — DEC-108 re-rates the engine near
the goal and not at a block boundary, and its rating is the newest dated
reading in `adocs/specs.md`: since 2026-12-04 S375's, certain by DEC-385 over
sixteen anchors (R - h 3023.17 at 10+0.2, 3029.91 at 30+0.6, DEC-389; the
interval covers less than its nominal 95 %, DEC-385 (2)), beside S152's claim of
2026-12-02 over nine anchors, met by DEC-258 (1) (R 3034.87 >= 3000 at 10+0.2).
Not a verdict, and not an
attribution: a fixed match gives a sum, and per-patch attribution is what it
cannot give, so nothing in the engine changes on any
outcome of it. At 1000 pairs a point carries about ±11.6 logistic Elo, so two
points differ by ±16 or more before they differ at all. S199, R14, DEC-139.

**A block boundary produces two numbers, and neither is read without the
other.** Drift at the regime is this instrument; transfer to four times the
control is the longer-control reading above, one fixed 1000-pair match at
`TC=32+0.32 HASH=64` over the block's own commit range. The first pair of them
is the S109 boundary: `adocs/data/S199_drift.sh` against the pin, and
`adocs/data/S109_ltc.sh` — `600f448` against its parent `50e3661`, the same
pair the block's `8+0.08` SPRT measured, about 3.7 h at the measured 545 games
an hour. One says whether the kept verdicts are in the engine at the size they
were measured at; the other says whether this block's gain survives a longer
clock. F30 of the 2026-09-10 audit, DEC-170 and DEC-172.

#### What each pair costs, before the run and after it

Two numbers, and a pre-registration states the first one (DEC-143). The nElo
run-length formula prices the **worst** run — the truth sitting at the
interval's midpoint, where the test has least to go on
(`adocs/testing_strategy.md` section 1.1 has the derivation and the sources).
The ledger of this project's own eight verdicts since S105 prices the
**expected** one, and `adocs/plan.md`'s "What this costs" carries that table
and is re-derived at every verdict-landing commit (DEC-136).

| pair | truth at the midpoint | truth on a bound | hours here, at 2110 g/h |
|---|---|---|---|
| `{-5, 5}`, alpha=beta=0.05 | 10465 games | 6398 games | 5.0 h / 3.0 h |
| `{0, 5}` or `{-5, 0}`, alpha=beta=0.05 | 41861 games | 25591 games | **19.8 h / 12.1 h** |
| `{0, 10}`, alpha=beta=0.10 (`--fast`) | 5828 games worst case | | 2.8 h |

**2110 games an hour is the measured figure on this workstation on the
current book** (`noob_3moves.epd`; S219's DEC-143 A/A, 2026-09-12;
`adocs/data/S219_aa_calibration.md`; the table under "What a verdict costs,
measured" below). Budget from it, never from the wall clock of a previous
run. S198 measured **2277 games an hour** on the book this harness played
before (`UHO_Lichess_4852_v1.epd`, 2026-09-08) -- kept here as the figure
recorded for that book, not the current one.

**The ledger's realized cost is lower than the midpoint column and that is not
a contradiction.** Nine verdicts, mean **4 h 49 m**, median **5 h 27 m**,
2334.6 games an hour across 101366 games — and five of the nine hit a bound
rather than sitting at the midpoint, which is why the mean lands at about
15600 games. Split by where the truth sat: the four fast runs mean **2 h 28 m**
(S149, S107, S093 v1, S207) and the five slow ones **6 h 42 m** (S108, S148,
S093 v2, S130, S165). **A step that budgets on the mean and gets the midpoint
waits three times as long**, which is the whole reason the worst case goes in
the script before the first game.

**And "outside the interval" is not one price.** S207 landed H1 at
**+4.47 nElo**, outside `{-5, 0}` but close to the near bound, and took
**10258 games**; the three earlier fast runs were far outside and took 2522 to
6412. 10258 is still under half the 25591 the pair costs with the truth *on* a
bound, which is the case S207 nearly was. Read the two formula columns as the
ends of a curve and not as two outcomes.

### What the run prints when it ends

Every run writes to its own stamped directory — `.tuning/sprt_<tag>_<stamp>/`
since DEC-235 (it was under `/tmp`, which this machine wipes at boot) with
`games.pgn` and `fastchess.log` in it, or wherever `OUT` points — and then
counts the terminations, the draw and decisive rates and the time forfeits out
of **that run's** PGN. The last line is `SPRT-RUN-DONE <tag> <dir>`, or
`SPRT-RUN-FAILED:` on any abort, which is the terminal marker a watcher exits
on (DEC-061).

**A crash or a disconnect voids the run; a time forfeit does not.** A game
ending outside `normal`, `adjudication` and `time forfeit` prints

```
SPRT-RUN-INVALID: 2 crashes/disconnects -- 2 game(s) ended
                  outside normal, adjudication and time forfeit. ...
SPRT-RUN-FAILED: the run is void: 2 crash/disconnect termination(s) in ...
```

and exits non-zero. The `INVALID` line is *beside* the marker and never
instead of it: every watcher breaks on `SPRT-RUN-(DONE|FAILED)` and on nothing
else, so a void that stopped at `INVALID` would leave a detached run's watcher
spinning to its ceiling. The forfeit rate stays a report and is not a void:
a forfeit is a real game result and both sides are chesso, so a thin
time-management margin costs both about equally. A crash does not divide that
way — only one side carries the change under test — and `rating.sh` has voided
on it since DEC-075 while this script only counted it
(`2026-09-10_adversarial-F31`, S212).

**A fastchess that dies of a signal takes its engines with it (S371).**
fastchess ends its engines when it finishes, stops on an exception or catches
SIGINT, and on nothing else: killed by SIGPIPE, TERM or KILL it leaves them
running, and on 2026-12-02 ten engines of an S152 probe ran on at full speed
into the next launch. So `fastchess.sh` and `rating.sh` run it through
`run_reaped`, as a job of its own process group (`set -m` in a subshell),
which its engines inherit. When fastchess exits, for any reason, whatever is
left in that group gets TERM, up to two seconds, then KILL, before the run's
marker. Nothing else is in the group -- not the script, `rating.sh`'s console
filter, a watcher or another run -- and the group is named by its id,
fastchess's PID, never by a process name; the kernel gives that id to no new
process while the group has a member.

**A stopped run is resumed by the script: `RESUME=<its OUT> ./fastchess.sh`
(S363, `2026-12-01_tools_methods-F04`).** It replaces S267's hand procedure.
The first launch appends a record to `<OUT>/preflight.txt`, after any lines a
wrapper wrote there, each line starting `fastchess.sh `: the tag and the side
names, the sha256 of both snapshots, of the `fastchess` on `PATH`, of the book
and of the script, the kernel release, cores and CPU governor, and `segment 1`.
fastchess runs in `OUT`, so its saved state, `config.json`, is there too.

**The one stop a resume takes is TERM to the script, its PID or its group, or
a Ctrl-C at its terminal.** The script records `stopped <signal>`, sends
fastchess SIGINT, on which it saves its state and ends its engines, waits up
to 20 s for it (0.2 s measured, 2.2 s with an engine thinking past its clock),
ends its group as S371 does, records the sha256 of `config.json` and
`games.pgn` on a `saved` line, and prints, last,
`SPRT-RUN-FAILED: stopped by SIGTERM; resume it with RESUME=<OUT> ./fastchess.sh`.
INT sent from a script started with `... &` is ignored, so TERM is the stop.
**Every other end is void, as DEC-362 keeps it**, and a resume refuses it by
name: a KILL, a power cut, a crash, a fastchess dead of a signal, and SIGINT
sent to fastchess itself, which exits 1 as on its own fatal errors. The run
restarts from zero in a new directory.

A resume refuses, before a game and with no file changed: a setting or a mode
beside `RESUME` (the state is what plays); a directory with no record, as every
run before S363 has; a run that ended; a `BARE_FEN` run, whose relay copy was
in TMPDIR; no `stopped` and `saved` lines after the last `segment` line, or a
`config.json` or `games.pgn` whose digest is not the `saved` line's; any other
digest that moved, or another kernel, core count or governor (DEC-362 (2)); a
`run.lock` left by another resume, which says how to clear it; and a state
whose games are not twice its pairs, or whose nine counts are not those of
`games.pgn`'s counted games (DEC-362 (3)).

fastchess counts a game when its pair, one Round's two games, completes, and
resumes at the round after its count. So the resume keeps the stopped PGN as
`games.stop<n>.pgn`, cuts `games.pgn` to the counted games, moves the others
to `games.stop<n>.uncounted.pgn`, records `stop <n>` with the counted games,
the pairs and the rounds that will be played twice or never, and
`segment <n+1>`, and runs `fastchess -config file=<OUT>/config.json`. At
concurrency 1 the counted pairs are rounds 1 to P and the resumed run plays the
games of an unbroken one. Above it a few rounds complete out of order, so a
few are played twice and a few never: S363's reviewer saw rounds 88 and 89
twice and 81 and 87 never at concurrency 4. The counts are fastchess's and the
SPRT is not harmed; the openings differ a little.

It ends as a first launch does: the census over `games.pgn`, the crash void
over the uncounted games too, and the marker. A run of two segments or more
also holds fastchess's final state to the pooled `games.pgn` and prints a
`segments` line with the games each segment starts after. DEC-363's bins
(`adocs/data/S267_bins.py`) and DEC-362 (4)'s comparison of the segments are
read by hand from `games.pgn`, as the bins always were. A reader that pairs by
Round over the whole file, `adocs/data/S105_pairs.py`, reads one segment at a
time. DEC-369 (5) keeps a gauntlet out: `rating.sh` restarts from zero.

**HUP is passed on to fastchess's group and is no stop.** Not passed on: a
KILL to the script's group, which before S371 took fastchess with it and now
leaves it playing the match on, unwatched, when its output is a file. A run
started at a terminal with `stty tostop` stops at fastchess's first line with
no marker, its group not the terminal's, so a run is launched detached.
`tests/test_fastchess_script.sh` case 41 and `tests/test_rating_script.sh`
cases 22 and 23 hold the ending, each with a bystander of the engine's name
and a watcher that must outlive the run.

**The pairs reading comes after the marker, and the run does not take it.**
The reading recorded beside a verdict (`adocs/data/<step>_sprt_pairs.txt`)
takes the pairs out of the run's PGN with

```bash
python3 adocs/data/S105_pairs.py <run>/games.pgn   # pentanomial, pair score mean and variance
```

which scores each pair from the candidate, by the rule the `CAND` section
above states. Its five `pair score` counts should be the pentanomial fastchess
printed as the run's last `Ptnml(0-2)`: S258's scan found 24 recorded pair
blocks equal to it and the ten below different, and its re-read of those ten
equal to it. Read the two side by side before quoting the variance. Before
S258 the command
scored a `fastchess.sh` PGN from Black's side, and ten recorded readings, S095
to S237, carry those numbers: `adocs/data/S258_reread_pairs.txt` re-reads them
beside what was recorded (2026-10-06). The verdicts are fastchess's and were
never read from them.

**Watch the draw rate anyway.** **Below about 45 % draws is a failure mode,
not a win** — at that point the opening is simply winning for one side and the
pair scores 1:1 with no signal in it. That is Pohl's own floor for the book
class, and the harness already runs under it on every book measured so far,
book choice included (S219, DEC-189) — see below.

### What a verdict costs, measured

**The regime change was calibrated before any verdict was taken with it**
(2026-08-20, S105). Two A/A runs of 1000 games each, same machine, same hour,
fixed rounds so both numbers share a denominator —
`adocs/data/S105_calibration.sh` is the script and the PGNs are beside it.

The third column is the same measurement re-taken on 2026-09-08 under DEC-143,
which makes a fixed-rounds A/A follow every harness change — here the move to
the workstation, the seed and the two PGN fields. `adocs/data/S198_*` is its
evidence and `adocs/data/S198_pairs.py` is the band check.

| | before: 10+0.2, `8moves_v3.pgn` | after: 8+0.08, UHO | workstation, 2026-09-08 | workstation, 2026-09-12, `noob3` |
|---|---|---|---|---|
| games a minute | 23.1 | **38.7** | **37.9** | 35.2 |
| seconds a game | 30.4 | 17.9 | 18.3 | 19.8 |
| seconds a ply | 0.2579 | 0.1831 | 0.1791 | 0.1733 |
| plies a game | 117.8 | 98.0 | 102.1 | 114.0 |
| draws | 40.3 % | **29.5 %** | 32.3 % | 35.3 % |
| time forfeits | 0 of 1000 | **0 of 1000** | **0 of 1000** | 0 of 1000 |
| pair score variance | 0.2343 ± 0.0148 | 0.2395 ± 0.0152 | 0.2430 ± 0.0154 | 0.2905 ± 0.0184 |

**Budget a verdict at 2277 games an hour**, the measured figure: 1000 games in
26 m 21 s. The pair variance is inside its band at `z = +0.16`, so what a
verdict costs at fixed bounds has not moved. The throughput difference against
S105 is game length and not machine speed — seconds a ply went *down* while
plies a game went up, which is the engine, not the harness.

**The book changed again on 2026-09-12** (S219, DEC-189), and the fourth
column is the DEC-143 A/A that followed, read the same way
(`adocs/data/S219_aa_calibration.md`). Budget a verdict at **2110 games an
hour** now, the current measured figure: 1000 games in 28 m 26 s, under
governor `powersave` rather than the first three columns' `performance` --
games an hour fell about 7 % against S198, and the time control bounds a
game's wall time regardless of governor, so nothing beyond that number is
claimed here. The pair variance moved to 0.2905 ± 0.0184: outside S105's band
(`z = +2.14`) and at the edge of S198's own figure (`z = +1.98`, diff 0.0475
over a combined error of 0.0240) -- the noise per pair rose, as a book change
is expected to move it. Read alone, variance over throughput would price a
verdict at 1.29 ± 0.12 times S198's; read with S219's comparison, which
measured the balanced book turning the same strength difference into 1.13
times the score, a verdict on `nElo` bounds costs **0.97** of what it did if
that advantage holds near zero difference, where SPRTs run, and **1.29** if it
does not -- a bracket, not a tie (DEC-190 read it as a tie; DEC-191 corrected
that after the fast check showed the slope was measured only at the
doubling). The book stays provisionally and S220 measures the trend at a
quarter handicap. The DEC-143 band for the next A/A on this book is this run's
0.2905 ± 0.0184.

**The adjudication changed on 2026-09-13** (S212, DEC-174), which is a harness
change, so DEC-143 asks for the next A/A before the next verdict:

```bash
ROUNDS=500 AA=1 ./fastchess.sh             # 1000 games, fixed rounds, never a verdict
adocs/data/S198_pairs.py <run>/games.pgn   # pair variance against the band above
```

The reader takes the candidate's name from the PGN by
`adocs/data/S024_pair_stats.py`'s `is_candidate`, the rule the S024 and S203
readers use: the side named `candidate` or starting `cand-`, so a run's
`cand-<sha>` or `cand-<HEAD>+<hex>` and the band's own `candidate` alike. A PGN
in which none or both sides match exits 1 with a sentence and prints no
variance. It passed the literal `candidate` until S257, and on a PGN named
since S256 that read S219's own games, renamed, at 0.3563 and `z +2.26`,
outside their own band. `S198_pairs.py --self-test` is `test_s198_pairs` in
the fast label.

Fixed rounds and not an SPRT, for the reason the flag exists: in an A/A the
true difference is zero by construction, so an SPRT accepts H1 with probability
alpha exactly and stops at a game count the result itself chose — variance read
over a denominator the answer picked. It is read against the band in the
paragraph above, `0.2905 ± 0.0184`, and its games an hour is recorded beside
S219's 2110 so the throughput cost of `twosided=true`, if any, is a number
rather than an argument. The exposure the flag removes is bounded at 1.6 % of
adjudications in self-play, so the expectation is no measurable change in
either; the run is what turns that expectation into a measurement.

**Throughput went up ×1.67, not ×3.** DEC-083 priced the change at "roughly
three times the verdicts per night"; measured, it is 23.1 → 38.7 games a
minute. It decomposes cleanly: the control is ×1.41 (seconds a ply) and the
book is ×1.20 (shorter games, from more resign adjudications), and 1.41 × 1.20
= 1.69 against the 1.67 the wall clock says.

**The book buys game length and nothing else.** Its stated purpose is to spend
fewer games on draws that carry no signal, and at this engine's strength it
does not do that. The pair score variance — the quantity that sets how many
games a verdict costs at fixed Elo bounds — is **the same to within its own
error bar**, ratio 1.022. What moved instead is the wrong way: pairs scoring
1:1 went 41.6 % → 46.8 %, and pairs where whoever had white won **both** games
went 13.4 % → 19.8 %. Those are exactly the pairs Pohl's ≥ 45 % draw floor
exists to prevent.

**And the floor was already unreachable here.** Pohl measured 91.6 % draws on a
balanced book; chesso self-plays the same balanced book at **40.3 %**, below
the floor before any book was changed. His bands were measured between engines
600 points stronger, where a draw is the default outcome and an unbalanced
opening is what breaks the tie. At 2559 the games are decisive on their own.
The book is kept — it costs nothing measurable and buys ×1.20 — but the reason
DEC-083 gives for it does not hold at this strength, and if the book ever comes
up again this is the measurement to argue from. Re-run it with
`adocs/data/S105_pairs.py`.

**2026-09-12: the book did come up again.** S219 measured four CC0 candidates
by verdicts per hour and picked `noob_3moves.epd`, balanced (DEC-189) -- the
regime table above and `adocs/data/S219_book_compare.md` carry the numbers.

**0 time forfeits in 1000 games at 8+0.08** was checked first, because the
faster control leaves `MOVE_OVERHEAD_MS 50` about 2.5× less room per move.
Both runs' `fastchess.log` files were **0 bytes** — the WARN-only default,
again, which is why the count comes from the PGN.

Budget from games a minute, not from the wall clock of a previous run. The
pre-S105 record, for comparison: S065 accepted H1 in 3396 games and 2 h 30 m,
S033 in 1012 games and 44 m 10 s, both at about 23 games a minute — so
throughput is the machine and games-to-verdict is the size of the effect. A
verdict cost 3 to 4.5 hours at four cores on the Apple machine (S027, six
verdicts in roughly twenty hours over 13462 games); those figures do not carry
here and neither does the four-core baseline they were taken against.

#### The ledger, `tools/ledger.py` (S233, DEC-220)

What a verdict has actually cost is `adocs/plan.md`'s "What this costs" ledger,
and that table is no longer typed:

```bash
python3 tools/ledger.py                     # the table and the figures
python3 tools/ledger.py --table             # the table alone
python3 tools/ledger.py --figures           # the figures paragraph alone
python3 tools/ledger.py --no-git            # the seed rows only, no git call
python3 tools/ledger.py --audit-seed-class  # the seed's class column vs the rule
python3 tools/ledger.py --stamp             # the stamp plan.md's two sections carry (S359)
python3 tools/ledger.py --rev <commit> ...  # any of the above, as at <commit> (S359)
python3 tools/ledger.py --pending <file> ... # any of the above, as the commit about to
                                            # be made with that message leaves it (S359)
```

The first command prints the markdown table in the ledger's own column order
-- run, what it measured, wall, games, bounds, verdict -- then one paragraph
carrying the count, the mean, the median, the total games, the total hours,
the games an hour and the two class means. **Both replace what stands in
`plan.md` at every verdict, whole.** It reads two sources: every commit whose
message carries DEC-220's `SPRT |` block, parsed by `parse_block`, and
`adocs/data/ledger_seed.tsv`, the twenty verdicts taken before that decision,
copied once from the table and never rewritten.

A block carries shas, not step ids, so `split_run_and_what` takes the run and
the description from the commit subject: the first `S<nnn>` plus any ` v<n>`,
` leg <n>` or ` F<nn>` after it is the run, and what is left once a leading
`Record `, the possessive, a verdict word and a leading `for ` are stripped is
the description. So write the subject as **"Record S231's H1 for the null
child's two-ply key"** and the row reads `S231 | the null child's two-ply
key`. A subject with no `S<nnn>` is a hard error, as is any malformed block:
the script refuses to print rather than drop a verdict.

A subject written outside that form stays in `git log`, because history is
never rewritten, so its row is corrected in `tools/ledger_overrides.tsv`
instead (S334): one row per closing commit, keyed by its **full** sha, with
the description the table prints and the step or decision that recorded it.
It replaces the description and nothing else, unless the row carries the
optional fourth cell, `run` (S337, under the header `sha what by run`), which
replaces the run as well: "Record S022 verdict 1's H0: ..." reads run `S022`,
because "verdict 1" is no qualifier the rule reads, and its row names `S022
v1`. The script refuses to print on a short or repeated sha, a `run` that is
not a run id the rule could read from a subject or that names another step
than the subject's, a sha that closes no verdict
the ledger prints, a sha whose subject already reads out cleanly -- in the
form around exactly what the rule reads from it, and read back unchanged from
every variant of the form, asked of the parser itself -- and a row whose run
and description are both what the rule already reads, so the file holds only
the commits that need it. It holds S122's `1ffc96e` (S334) and S112's, S022
v1's, S023 v1's and S289's closing commits (S337). `--no-git` reads no commit
and so no override.

The class of a run is `classify`'s: the `Elo |` line's **nElo** estimate and
interval against the `SPRT |` line's bounds pair, which is also nElo under
`model=normalized`. Disjoint is fast class, overlapping is slow -- "on a
bound" and "a true zero" are statements about the truth, so an interval that
reaches the pair is not outside it. Seed rows carry the class in the file;
eighteen of the twenty are what the rule says and the two that are not,
S149 and S207, are recorded in the seed's header and in `plan.md`.

Durations print truncated to the whole minute, hours to two decimals and games
an hour to one. `tests/test_ledger.py` holds the four figures and the row count
as goldens with the command that re-derives them (DEC-142) and covers every
refusal the parser and the override file owe.

**`--rev <commit>` prints the ledger as at that commit, since S359.** It reads
`git log <commit>` and the seed and the override file out of that commit's
tree (`git cat-file blob <commit>:<path>`), never the working tree's, and
combines with any option above; at a clean HEAD it prints byte for byte what
the plain run prints. A name that is no commit is refused (`--rev [<name>]
names no commit in this repository`), and so is a commit whose tree lacks a
file it reads, by name (`--no-git` reads the seed alone): the override file
arrived with S334, so the ledger reads back to S334's commit and no further. The gate's fourth rule runs it at the
parent of the commit under test ("The gate" above).

**`--stamp` prints the line `plan.md`'s "Where chesso stands" and "What this
costs" each carry**, `from the ledger at <n> rows, the last <run> (`<sha>`)`:
the row count, the last row's run and the first seven hex digits of the commit
that closed it. A ledger whose last row is a seed row -- `--no-git`'s always,
the real one's never since its first block commit -- has no such commit and is
refused. `--stamp` takes
precedence over `--table` and `--figures`, `--audit-seed-class` over it.
`tests/test_ledger.py`'s `LedgerAtRevision` holds both over a throwaway
repository: each commit's ledger, HEAD byte for byte the plain run in every
mode, the files read as committed, and the refusals.

**`--pending <message file>` prints the ledger the commit about to be made
leaves, since S359's fast check.** It reads `git log` from HEAD, the seed and
the override file as staged (`git cat-file blob :<path>`, which a refusal
names as `:tools/ledger_overrides.tsv:<line>`), and the row the message's own
block adds, read as `git commit -F` records the message: blank lines before
the subject dropped, the subject the first paragraph joined by spaces, as
git's `%s` gives it, so the row is the one `git log` will give. A message with
no `SPRT |` line adds no row, and a block carried again adds none, as for any
later carrier. A working-tree candidate's diff (`+<hex>`) is looked for in the
index. It combines with any option above but `--rev`; `--stamp` over the
pending row is refused, since the row has no sha until the commit is made, and
no override can name it. It writes nothing into the repository -- no
`commit-tree`, no `hash-object -w`. The gate runs it before the suite with
`--message` ("The gate" above). `LedgerOfThePendingCommit` holds it over the
same throwaway repository: equal to `--rev HEAD` when nothing is staged, both
files read from the index and not from HEAD or the working tree, a staged row
closing no verdict refused, the message's row last and equal to the one `git
log` gives once it is committed, a subject naming no step refused, a block
carried again adding nothing, the diff held to the index, the object store and
the index unchanged.

**A verdict's message is committed with plain `git commit -F <file>`**, with
`commit.cleanup` unset or `whitespace`, `scissors`, `default` or `verbatim`:
under `-F` each of those keeps the lines led by `#` and gives git's `%s` the
same subject, while `strip`, `--cleanup=strip` and `-e` drop those lines (git
2.43.0, tried in a scratch repository), and `--pending` reads the message as
the first set records it. A line of blanks ends the subject, as it does for
`%s` under all of them. A message carrying a block whose first paragraph holds
a line led by `#` is refused, since its subject, and the run id in it, would
differ between the two sets (S359's second fast check, G2); a `#` line further
down passes, the subject and the block being the same either way, and so does
one in a message with no block. The four cases after
`test_a_subject_naming_no_step_is_refused` hold this, the first three against
a real `git commit -F` and the two with a block and a `#` line under
`commit.cleanup=strip` as well.


### Detach the run, and arm a watcher that outlives the turn

```bash
REF=<sha> nohup ./fastchess.sh --fast > .tuning/sprt_<what>.log 2>&1 &
```

Same for `tuner`, which takes tens of minutes. Never hold either open in the
foreground.

Then watch the log with something **session-scoped**. In Claude Code that is
`Monitor` with `persistent: true`; a backgrounded shell loop is scoped to the
turn that started it and is killed the moment the user types, without saying so.
The run itself survives — it is `nohup`'d — so the failure is silent and looks
exactly like a match that has not finished yet. It happened twice in one
session before the rule was written down. AGENTS.md carries it too.

**The watcher also has to end by itself.** `persistent: true` outlives the turn
and it outlives `/clear` as well: the context holding the task id goes, the
process stays, and `TaskStop` is then unreachable — the only way out is `kill
<pid>`. `tail -f` has no exit condition of its own, and `| grep -m 1 DONE` does
not add one, because a log that goes quiet never makes `tail` write again and so
never delivers it SIGPIPE.

**There is no `--watch` primitive any more.** moltke v1 ships no tooling at all
(DEC-109), so the poll loop below is the mechanism and not the fallback it used
to be. It needs the same four exits the primitive had — success marker, failure
marker, watched process died, hard ceiling — and `fastchess.sh` prints the
markers itself, so nothing has to be appended to the log by hand.

**A ceiling is wall-clock only while the machine is awake.** S024's first run
hibernated for 42 hours under a 9 h ceiling and the watcher did not fire, which
is the one exit that is supposed to bound every mistake in the other three. On
a laptop the POWER rule is what actually prevents this: no timed match starts
on battery. Poll — never follow:

```bash
log=.tuning/sprt_<what>.log
pid=<the detached run's pid>
seen=0
end=$(($(date +%s) + 8 * 3600))
while true; do
  tot=$(wc -l < "$log")
  if [ "$tot" -gt "$seen" ]; then
    sed -n "$((seen+1)),${tot}p" "$log" \
      | grep -E "^Elo:|^LLR:|^SPRT-RUN-|Error|Killed|Aborted"
    seen=$tot
  fi
  grep -qE "^SPRT-RUN-(DONE|FAILED)" "$log" && break
  kill -0 "$pid" 2> /dev/null || { echo "watch: run $pid is gone"; break; }
  [ "$(date +%s)" -ge "$end" ] && { echo "watch: 8h ceiling"; break; }
  sleep 30
done
```

**The last two conditions are not optional and this loop went without them.**
AGENTS.md WATCHERS requires four exits, and a marker-only loop has one: a run
killed by the OOM killer or by `kill -9` writes no marker, and the watcher then
polls a finished log forever. The pid check is placed *after* the marker grep so
a run that wrote `SPRT-RUN-DONE` and exited between two polls is read as done
rather than as vanished.

Breaking out of a loop fed by `tail -f` leaves the `tail` behind for the same
reason `-m 1` does not work. This loop leaves nothing.

An S033 sweep that finished in nine minutes left a bare `tail -f` holding for two
hours on an otherwise idle machine. DEC-061.

To find one already armed:

```bash
ps -eo pid,ppid,etime,cmd | grep '[t]ail -f'
```

Progress without disturbing the match:

```bash
grep -E "^Elo:|^LLR:" .tuning/sprt_<what>.log | tail -2
grep -c "^Finished game" .tuning/sprt_<what>.log
```

### One trap when reading a fastchess.sh result

**The `fastchess.log` is WARN-and-above and is routinely empty.** Measured:
`-log file=X` over a 2-game match wrote **0 bytes**, the same match with
`-log file=X level=trace` wrote **230 KB**. A time loss does appear at WARN —
that is how `rating.sh` caught Stash — but an **empty log is indistinguishable
from a log that was never written**, so grepping it for time losses is weak
evidence and passes for free when the file is missing or stale.
`/tmp/fastchess_fast.log` sat at 0 bytes dated two days earlier while a run
completed against it.

**Check the PGN, not the log**, whenever a step's hazard is losing on time.
S089 is the case this is written for, and it is why the script now does the
count itself.

**The trap that used to sit beside it is gone.** Until S105 the PGN was a fixed
`/tmp/fastchess_<tag>.pgn` and fastchess *appends*, so a census over the whole
file mixed runs: after S089's 500-game SPRT the file held **587** games, 87 of
them against `ref-c56ab41` from an earlier run, and a straight
`grep '^\[Termination'` reported 421/166 instead of the run's real 359/141.
The per-run stamped directory removes it by construction. Old PGNs written
before S105 still have it, and `adocs/data/README.md` records which committed
files came from a shared path.

## Rate the engine against the public lists

```bash
./rating.sh --bracket           # 476 games, checks the reference set brackets chesso
./rating.sh                     # 4676 games, solves an absolute rating with ordo
TC=2+1 ./rating.sh              # pick the time control
CONCURRENCY=6 ROUNDS=50 ./rating.sh
```

`fastchess.sh` answers "is this commit stronger than that one" and cannot answer
"how strong", because both sides of it are chesso. `rating.sh` plays a gauntlet
against engines with published CCRL Blitz ratings and solves the PGN into an
absolute figure with `ordo`. It is not a gate: run it after a milestone, not
before a commit. S087, DEC-067, DEC-068.

**What it needs on the machine is checked before anything runs, and every exit
prints one marker (S177).** `fastchess`, `ordo` and a GNU `timeout` -- `timeout`
itself, or `gtimeout` from Homebrew's coreutils on macOS -- and a way to count
cores (`sysctl`, else `nproc`). Each missing one is refused as
`RATING-RUN-FAILED: <what is missing>`, the run's one terminal line, and the
marker trap is armed before the first command that can fail, so a detached run
never dies silently: before S177 the script died at `$(nproc)` with exit 127
and no marker on the machine this project is developed on
(2026-09-03_adversarial-F03), the class S167 fixed for `fastchess.sh`.
`tests/test_rating_script.sh` holds it on a PATH with none of those tools.

**Run it when substantial work has been done to the engine, and not on a
threshold.** DEC-074 is the owner's decision and it replaced DEC-071's "any
landed step an SPRT credits with 20 Elo or more". Per-change decisions belong to
the SPRT; a rated run over the sixteen anchors in `references.tsv` since S375
costs about 7 h 15 m to 8 h 40 m at 10+0.2 -- S152's claim played 6012 games in
4 h 18 m 49 s, 1393.7 games an hour, S267's second gauntlet read 1470, S264's
smoke run 1299 and S375's extension, every pairing near the mark, 1231 (4676
games in 3 h 47 m 55 s), so `668 x pairings / 1470` to `/ 1231` hours; and about
23 h 10 m to 26 h 20 m at 30+0.6, `668 x pairings / 461.7` to `/ 406.4` hours,
three times the 10+0.2 hours as each run set measured it (S152's two controls
1393.7 and 461.7 games an hour, 3.02; S375's extension 1231.0 and 406.4, 3.03,
4676 games in 11 h 30 m 21 s) -- and "substantial" is
the owner's judgement rather than something an agent totals up and books for
itself.

**The two numbers are never quoted against each other.** `ordo`'s intervals are
trinomial; every SPRT verdict here runs `model=normalized` and reports nElo.

**`ROUNDS` is rounds per pairing, and each round is two games.** The totals
above are for the sixteen engines in `references.tsv` today -- `rounds x pairings x
2` -- so they move when the manifest does, and the run prints the derived total
before it plays. The rated default is 334 rounds = **668 games per pairing**,
which is measured and not chosen: S087 got +/-34 at 334 games per pairing and
+/-24 to +/-28 at 668. In a gauntlet only chesso plays everybody, so chesso's
rating under a given anchor is fixed by that one pairing alone -- adding a rung
adds an independent estimate and narrows none of the existing ones. Both
defaults carried comments computing against three pairings until S088, and were
already wrong for the four engines DEC-069 installed.

**Resignation is adjudicated two-sided here, and this is the harness where
that matters most.** `twosided=true` since S212; the comment above the setting
had claimed agreement since the script was written, and the flag was missing
(`2026-09-10_adversarial-F04`, DEC-174). The flag makes both engines report
large scores, not agree on their sign (`2026-12-03_claim-F03`). Re-scored from
`S088_rated_c6.pgn`, the run that produced the 2559: **514 of 2627 decisive
adjudications were one-sided, 19.6 %** — chesso conceding alone 311 times and
its opponents 203, and opponent-specific in direction. Against Leorik 2.1 and
the two Blunders chesso conceded alone 311 times to their 22; against Stash
v21.0 and Leorik 2.4, never once, to their 181. Net one-sided concessions per
game correlate with that anchor's solved rating at `r = -0.505` on `n = 5`,
which is the sign the mechanism predicts and a hypothesis rather than a cause
at that sample size. It is a **second candidate beside DEC-077's time control**
for the 121.8 Elo anchor spread, never considered when that entry was written.
Any figure from S152 onward is played under a different adjudication from
S088's and the comparison says so.

Opponents come from `references.tsv`. The binaries are not in this repository
and never will be — the file records which build each result was played against.
**Every engine is asked `uci` before a game is played** and the run refuses on a
mismatch between `id name` and the manifest, because a filename is not evidence:
the first install of this set put the Rustic workspace development build
(`id name engine 3.99.36`) at `/usr/games/rustic`, which has no published rating
and would have been anchored at the tag build's.

**`quit` is sent only after the engine has answered, since S370.** `identify()`
sends `uci` alone, writes the engine's answer to a scratch directory under
`$TMPDIR` (`/tmp` when unset), polls it every 0.05 s, and sends `quit` once
`uciok` is in it, once the engine has ended, or after 100 polls, a backstop the
engine's own limit reaches first: `timeout -k 1 5` (`gtimeout` on macOS), so
`TERM` at 5 s and `KILL` a second later. `id name` is read from what the engine
printed, and the scratch directory is removed before the next engine is asked;
one that cannot be made is refused by that name, not blamed on the engine. A
quick engine costs one poll. Until S370 `uci` and `quit` went in one write, and
on 2026-12-02 Asymptote 0.8 and Daydreamer 2.0.0-pre2 printed nothing to it:
each acts on a `quit` already in its input before answering, and answers in
full when `quit` comes later -- `TOOLCHAIN.md`'s "The chess oracle, and the one
way to ask it that lies" race, reached through `uci`. An engine that never exits
on `quit`, as Blunder 8.5.5 does not, is ended by the limit and identified from
what it printed first. `adocs/data/S152_reading.sh` asks the same way, for a
probe's `id name` and its `options.txt`.

**The candidate is asked too, since S349, and refused unless it is `HEAD`.**
`rating.sh` plays a snapshot of `build/src/chesso` and does not build it, so
build it first. Before a game it asks the snapshot for `id name` --
`Chesso <sha>[-dirty] <arch>[ tune]`, stamped by `cmake/build_info.cmake` on
every build -- and parses it as `fastchess.sh`'s `check_identity` does. Each
of these is refused as `RATING-RUN-FAILED`, before fastchess starts, naming
what the binary said and what `HEAD` is:

- no `id name` within 5 s of `uci`, or one that is not `Chesso`;
- a bare `Chesso` with no stamp: a build from before S212, so not `HEAD`.
  `fastchess.sh` plays that one, because its references reach those commits;
  this script rates `build/` of a checkout that stamps;
- a stamp under 7 characters, which names no commit;
- a sha that is not `HEAD`'s, compared as prefixes: a `build/` left from an
  earlier commit;
- a `-dirty` that disagrees with `git diff --quiet HEAD`, the test the stamp
  itself is made by (tracked files against `HEAD`, staged or not, submodules
  included, untracked files not): `-dirty` where it finds nothing was built
  from edits no longer on disk, and no `-dirty` where it finds something was
  built before those edits;
- in a rated run, the tune build, whose `id name` ends ` tune`, e.g.
  `Chesso d10092f native tune`: its search parameters are UCI options, a
  different program (DEC-118). A bracket run plays it as `chesso-<sha>-tune`;
- a binary older than a file under `src/`, `cmake/` or `CMakeLists.txt`, with
  `cmake --build build --clean-first` in the words, as `fastchess.sh` asks it;
- a `build/` that is not a plain Release build, read from its cache as
  `fastchess.sh` reads its own: another build type, an empty one included,
  extra `CMAKE_CXX_FLAGS`, `SANITIZER` on or `CHESSO_PGO` other than `off`,
  the setting named (S361, `2026-12-01_tools_methods-F02`). The banner's
  `build` line prints the build type and the compiler, `unrecorded` when
  `build/` has no cache.

Every refusal but the tune one and the build settings is cleared by
`cmake --build build`, `--clean-first` for the older binary, and a rerun,
because the rebuild stamps by the same test; a clean build refused for tracked
edits can also be cleared by reverting them. So a `-dirty` build plays
only on a tree whose tracked files differ from `HEAD`, and the stamp proves it
was built from some such state, never which: the run saves `HEAD` against the
tree at launch as `candidate.diff` beside the report, by the plumbing
`fastchess.sh` uses (S256, DEC-254), untracked sources included, with its blob
id on the banner. A change only inside a submodule leaves it empty and the
banner says so. When anything is uncommitted, tracked or untracked, the
banner counts both on an `uncommitted at launch` line and says that what
played is the candidate line. **A run whose figure is attributed to a commit
is taken on a tree with nothing uncommitted and a build that answers that
commit**; untracked documents do not reach the stamp, but they put the line on
the banner. The banner's old `git diff --quiet` read a fully staged tree as
clean.

Until S349 the banner printed git's `HEAD` and the PGN named the candidate
`chesso`, so a stale build was rated under the checkout's commit with nothing
on record able to show it (`2026-12-01_adversarial-F02`, the DEC-020 class):
S349 planted a 7214ce5 binary in `build/` under `HEAD` d10092f and the script
played it as `candidate   d10092f`. Now the banner's `candidate` line is the
binary's own `id name`, and the line under it, `pgn name`, is the name
fastchess writes into the PGN, the console and ordo's tables:
`chesso-<sha>[-dirty][-tune]`. Runs before S349 say `chesso`; the solve's
match on `chesso` reads both, and S240's PGN solved to the same table under
either name (S349's step file).

**The set is sixteen rungs from fourteen families, 2388 to 3153 on the list
computed 2026-11-28**: Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5 and Leorik 2.4
(S087, S088), Weiss 1.1 at 2987 and Stash v30.0 at 3153 (S264), Nawito 22.07 at
2743, Puffin 5.0 at 2978 and FabChess 1.16 at 3053 (S152), then Inanis 1.5.0 at
2994, Drofa 3.1.0 at 2995, Marvin 3.5.0 at 2996, Altair 3.0.0 at 2999, Counter
3.7 at 3003, Topple 0.7.5 at 3004 and Bread 1.6.0 at 3008 (S375, DEC-385), seven
families new to the set added for the owner's bar, the interval of the anchor
mean above 3000 at both controls. S152's claim and its second control were read
on the first nine; S375's extension plays the claim's engine against the seven
alone and reads them with the nine in one sweep (its section below). The two S264 rungs
exist because S240's top anchor, Leorik 2.4 at 2830, still outscored chesso, and
S152's reading near 3000 would otherwise be solved past the top of the set;
Weiss puts a rung at the mark. Stash v21.0, S088's fifth rung, left at S152
after its forfeit rate voided S267's first gauntlet and put the second under
DEC-370 (DEC-377 (3)); S152 put Nawito in its place and added Puffin and
FabChess near the mark, three families new to the set, each chosen by a rule
written before the list was ranked and admitted by a probe chesso does not play
(DEC-382 (2), DEC-383; the slot below the mark stayed empty, and two first
choices failed their probes: Amoeba 3.4 on illegal moves, Supernova 2.4 on
disconnects). S375's seven were chosen the same way, by a rule fixed before
its window was ranked, from twelve candidates: two did not build, and three were
rejected by their probes -- Pingu 4.0.0 on stalls and Amoeba 3.1 on uppercase
promotions, each its own void, and Monolith 2 on two time forfeits. The choices,
the candidates refused and why are in `adocs/data/S264_anchors.md`,
`adocs/data/S152_candidates.tsv` and `adocs/data/S375_ccrl_window_2026-11-28.tsv`
with S152's and S375's step files; the binaries live in
`/home/max/ws/engines/` (DEC-069), each row's header note in `references.tsv`
says how it was built or fetched.

Anchors are read from the CCRL Blitz list at run time, never hardcoded:

```bash
tools/ccrl_rating.py "Leorik 1.0" "Blunder 5.0.0" "Rustic Alpha 3.0.0"
```

It exits non-zero when a name is not on the list, so a missing anchor stops a
rated run instead of silently dropping a reference. Its URL,
`https://computerchess.org.uk/ccrl/404/rating_list_all.html`, answers a 302
to `https://computerchess.org.uk/404/rating_list_all.html` since at least
2026-10-12; `urllib` follows it, so the tool still reads the list. A name is
matched with " 64-bit" stripped, so a version the list carries both as 64-bit
and as 32-bit -- `Zahak 7.1`, at 2972 and 2900 -- resolves to whichever row
comes first; no anchor in the set has a twin.

**The request names nobody, and a rated run reads the list before its first game
(S355, DEC-369 (2)).** The tool sends `User-Agent: rating-list-reader/1.0`,
which says what it is and names nobody; until S355 it sent `chesso-S087`. It
exits 2, with a sentence, when the list cannot be downloaded, and keeps a
download in its `--cache` file only when the page names every engine asked for,
so a page that is not the list is never kept. `CCRL_LIST_URL` replaces the
list's address; `tests/test_rating_script.sh` points it at a fake site on
127.0.0.1, and when it is set the banner's `list` line names it, so a rating is
never solved on another address unseen. Before the banner, a rated run takes the
page already at `<outdir>/ccrl_list.html` when there is one, as S152's and
S267's scripts hand theirs over; else today's copy,
`.tuning/ccrl/ccrl_list_<YYYY-MM-DD>.html`, which the tool fetches when it is
not there. It refuses before a game, the run's one `RATING-RUN-FAILED` line
saying what to do next, when the site does not answer and there is no copy of
today's ("run again once the site answers"), when the page does not name every
anchor, and when it has no "Computed on" line. Yesterday's copy is never read.
The page is copied into the run directory and read whole by the tool, into
`anchors.tsv`; the banner's `list` line carries its "Computed on" date. The end
reads the run's own copy and fetches nothing, so a run that crosses midnight is
solved on the list it started with, and a site that stops answering cannot cost
a finished run. A bracket run reads no list.

Every other outside request the tree makes sends nothing about the project:
`books/fetch_book.sh` and the record scripts `adocs/data/S152_reading.sh` and
`adocs/data/S267_reading.sh` call `curl` with its own client string, and
`adocs/data/S403_fresh_clone.sh` runs `git submodule update --init`, which asks
`.gitmodules`' doctest URL on GitHub, unless the clone points it at a local
path, with git's.

`option.Threads` is deliberately not sent, and chesso's is `min 1 max 1`. The
four S087 and S088 engines and Nawito 22.07 do not expose it; Weiss 1.1, Stash
v30.0, Puffin 5.0, FabChess 1.16 and S375's seven do, with a default of 1 (Bread
1.6.0's maximum is 1), so not sending it keeps every engine on one thread.
`option.Hash=128` is inside every engine's maximum, and the binding one is
Puffin 5.0's 512 MB, then Altair 3.0.0's 1024, Leorik's 2047 (2.1 and 2.4
alike), Nawito 22.07's 2048 and Bread 1.6.0's 4096; the Blunders allow 32000,
Weiss 1.1, Counter 3.7 and Drofa 3.1.0 65536, FabChess 1.16, Marvin 3.5.0 and
Topple 0.7.5 131072, Inanis 1.5.0 1048576 and Stash v30.0 33554432. All read
from each binary's own `uci` answer, on 2026-10-13 (S264), on 2026-12-02 for
S152's three and on 2026-12-03 for S375's seven. The 256 MB once named here as the binding maximum
belonged to the first set's Blunder 5.0.0.

**Weiss 1.1 crashes on a `go` sent before any `isready`**: its hash table is
allocated by `isready`, so a search before one dereferences a null table (20/20
segfaults from a shell pipe, S264). fastchess sends `isready` with every
`ucinewgame` and waits for `readyok`, and `rating.sh`'s identity probe sends no
`go`, so a run does not reach it: S264's smoke run played Weiss 200 games
without a crash. Probe Weiss by hand with `isready` first.

**A crash voids the run at zero; a time forfeit is weighed against a rate.**
DEC-075 split what used to be one check.

A termination outside `normal`, `adjudication` and `time forfeit`, or a log line
matching `disconnect`, `stall`, `illegal move` or `crash`, is a broken instrument
and **voids the run at zero**. The script still asserts the set of
`[Termination ...]` values actually present rather than grepping for a string it
guessed, so a failure cannot hide behind an unanticipated spelling.

A **time forfeit** is a real game result and is tolerated up to `FORFEIT_MAX_PCT`
(default **1.0**) of an **individual engine's own games**:

```bash
tools/forfeit_report.py <games.pgn> [--max-pct 1.0]   # 0 under, 1 over, 2 unreadable
FORFEIT_MAX_PCT=0.5 ./rating.sh                       # tighten it for one run
```

**The denominator is the engine, not the run, and that is the whole point.** 3
forfeits in 3340 games is 0.09 % overall but **0.45 % of Stash's 668**, so a
whole-run threshold of 0.5 % would tolerate sixteen forfeits landing on one
engine while printing a comfortable number.

The report prints each overrun, because the rate alone cannot tell a thin
`Move Overhead` from a broken search. S088 measured both: 149, 1118 and 1309 ms
of ordinary margin overrun at concurrency 12, and a **25360 ms hang** after 137
normal moves at concurrency 6. Raising `FORFEIT_MAX_PCT` above 1 needs a recorded
decision, not a flag on a command line.

On any failure the script prints `RATING-RUN-INVALID` with the reason and exits
non-zero.

The run ends with `RATING-RUN-DONE <mode> <OK|INVALID> <outdir>` as its last
line, which is the terminal marker a watcher exits on. DEC-061.

**What the run leaves, and what the tree takes (DEC-235, S241).** `<outdir>`
-- `.tuning/rating_<mode>_<stamp>/` unless `OUT` says otherwise -- holds
`games.pgn`, `fastchess.log`, `console.txt` (fastchess's output, unfiltered),
`report.txt` (the same through `tools/trim_console.py`, which drops the
four-line block fastchess prints when an engine's PV runs past a threefold
repetition or the fifty-move rule, and the block of the same shape it prints
when a move in an engine's PV is illegal, `Warning; Illegal PV move`, and
counts them per rule or warning and engine where the output ends),
`forfeits.txt`, the list page `ccrl_list.html`, `anchors.tsv` and the `ordo`
outputs.
`adocs/data/` takes the reading and `report.txt`; the run directory goes to
the owner's archive, a Synckeeper folder named in `.moltke.local.md` on this
machine -- on another, ask the owner -- as a `tar.xz` with a `.sha256`
sidecar. `tools/gate.sh` refuses a commit adding a file over 20 MB. S240's
two reports were 59 MB each before this, 98.9 % that block, 55065 of them;
trimmed they are 0.6 MB, and history was rewritten to carry the trimmed ones.
S152's claim, trimmed of the first two kinds only, was 17 MB, 14787
`Illegal PV move` blocks from Nawito 22.07 in 6012 games; with them dropped
too it is 1.5 MB, and its second control's 16.5 MB, 14925 such blocks, is
1.5 MB. Both record copies were remade from each run's `console.txt` by the
trimmer with the third kind, between the run's banner and `rating.sh`'s own
sections, and the runs' own reports went to the archive (S152, DEC-386).
`rating.sh`'s broken-instrument check reads `fastchess.log`, not the report,
and its pattern does not match that warning.

**The interval is set by game count and the anchor spread is not.** 1336 games
gave ±34; 2672 gave ±25. Run twice and concatenate the PGNs when one run is not
tight enough — `ordo` takes the combined file, and both runs must use the same
binaries and the same time control. No number of games narrows a disagreement
between the references themselves; that is what the anchor sweep reports.

**Last result: certain by DEC-385 (DEC-389), R - h 3023.17 at 10+0.2 and
3029.91 at 30+0.6 over sixteen anchors (S375); S152's claim, met by DEC-258 (1)
(R 3034.87 >= 3000 at 10+0.2).** S152 read nine anchors from seven families,
6012 games of `0178dd8` at each control, `Hash=128`, the list computed
2026-11-28: at 10+0.2 (2026-12-02) R 3034.87, h ±37.32, 2997.55 to 3072.19,
spread 140.9; at 30+0.6 (2026-12-03) R 3043.94, h ±26.53, 3017.41 to 3070.48,
spread 119.9. DEC-258 (1), the pre-registered rule, reads the point estimate at
10+0.2. DEC-385 is the owner's bar for certainty, R - h at or above 3000 at both
controls, set after the claim had been read. S375 added seven anchors and played
the claim's engine, shown to be `0178dd8`'s by four gates, 4676 games against
them at each control, read in one sweep with the claim's games: over sixteen
anchors, at 10+0.2 (2026-12-03) R 3045.69, h ±22.52, 3023.17 to 3068.21, spread
153.0; at 30+0.6 (2026-12-04) R 3044.32, h ±14.41, 3029.91 to 3058.73, spread
120.1 (`adocs/data/S375_ext_10_reading.txt`, `adocs/data/S375_ext_30_reading.txt`).
The interval covers less than its nominal 95 %, the set having been extended after
the first interval missed; no correction is applied (DEC-385 (2)).

Beside h, and neither effect measured: the conditions differ from the list's.
The list plays "Ponder off, General book up to 12 moves, up to 6 piece EGTB"
at the equivalent of 2'+1" on an i7-4770K. The gauntlet plays
`8moves_v3.pgn`, no tablebases for anybody, 10+0.2 (and 30+0.6), twelve games
at once on six physical cores, every engine at its defaults but `Hash=128`.
That leaves Stash v30.0 its 100 ms move overhead, half of 10+0.2's increment,
and FabChess 1.16 its 25 ms, and Weiss 1.1 without the tables it has on the
list. Each weakens an anchor here against its list rating; Stash's solve was
higher at 30+0.6 (3011.2) than at 10+0.2 (3000.5) (`2026-12-03_claim-F05`).

The records are `adocs/data/S152_gauntlet_reading.txt` and
`S152_second_reading.txt`; `adocs/specs.md` keeps the reading with the second
control beside it and the readings it follows: S267's 3043.1 over six anchors
(2026-12-01), S240's 2766 over five (2026-09-27) and S088's 2559 ±25 soft
(2026-08-18), none of them like for like with it. S088's was
played at **`Hash=64`** against five engines from three families; S105 raised
this script's hash to 128 to match the list's own 128-to-256 (DEC-089), so no
later run is comparable in absolute size with the 2559 -- the instrument moved,
the way it moved at DEC-049. Record and caveats in
`adocs/data/rating_2026-08-18_S088_ccrl_blitz.md`; S087's four-engine 2570 is in
`rating_2026-08-18_ccrl_blitz.md` and is not superseded as a record, only as the
current figure. `src/` is byte-identical between those two, so their difference
is the instrument and not the engine.

### S152's claim: probing new anchors, and the two gauntlets

S152 reads the 3000 claim (DEC-258 (1)) on an extended set: Stash v21.0 out
(DEC-377 (3)), up to four new anchors in (DEC-382 (2)), each admitted on a probe
first -- three were, Nawito 22.07, Puffin 5.0 and FabChess 1.16, and the slot
below the mark stayed empty (DEC-383). Its step file holds the selection rule,
the candidates, the admission rule, the second control's options and the
pre-registration; the scripts under `adocs/data/` run it, all from the main
tree:

```bash
adocs/data/S152_reading.sh check probe "<id name>" <binary> "<list name>"   # every check, nothing played
adocs/data/S152_reading.sh probe "<id name>" <binary> "<list name>"         # candidate vs two bridges, 400 games
adocs/data/S152_reading.sh check gauntlet && adocs/data/S152_reading.sh gauntlet            # the claim, 10+0.2
adocs/data/S152_reading.sh second <the claim's OUT>                          # the ruled second control
adocs/data/S152_reading.sh banner <probe|gauntlet|second> <OUT> <console>    # the banner against the pin
adocs/data/S152_reading.sh read <probe|gauntlet|second> <OUT> <console> <census>   # the only way a run is read
python3 -I adocs/data/S152_load_census.py log --out <census> --run <PID> --watcher $$    # the watcher, each minute
python3 -I adocs/data/S152_load_census.py read <census> --run-start <t> --run-end <t> --run-pid <PID>...   # what read runs
python3 -I adocs/data/S152_select.py --unique <page> "<list name>"...       # each name once on the list
```

**A probe does not contain chesso.** The candidate plays the bridges, Leorik
2.4 and Weiss 1.1, directly: fastchess under `rating.sh`'s own settings (the
stage refuses if `rating.sh`'s adjudication line has moved), the candidate as a
gauntlet's seed, 200 games against each bridge, with a sampler reading every
candidate process's CPU time over its age from `/proc`. `read probe` admits on a
standing census, a clean run, no forfeit by the candidate, 400 games with
`Threads` absent or 1 and `Hash` 128 accepted, no process over 0.80 of a core,
and its rating solved from its games against the bridges within 100 of its list
rating -- a gate against a broken or wrong binary, not a calibration: it admits a
defect of 100 about half the time. A bridge that voids a probe twice is replaced
by the next of Leorik 2.4, Weiss 1.1, Blunder 8.5.5, Leorik 2.1, Blunder 7.1.0.

**Nothing of a run is opened before `read`.** `rating.sh` prints every
per-anchor solve before its marker, so abort clause (4), another load on the
machine, is a census test fixed in advance: the watcher logs every process's CPU
each minute with `S152_load_census.py log`, and `read` runs `S152_load_census.py
read` first, prints only its verdict unless it is `S152-LOAD: STANDS`, and only
then reads the run -- or, on a forfeit void, applies the void-anchor rule with
`S152_gauntlet_solve.sh` itself. The reader and the solve refuse a directory
whose `S152_LOAD.txt` does not stand. What counts as the run's own is ancestry
from the run's and the watcher's PIDs, not names: a second fastchess is foreign.

**The census is read for its own run, or refused** (S376, the claim audit's
F02). `S152_load_census.py read` needs the run's first game, its end and the
PIDs of its root, and `read` takes them from the run's own files, never from an
argument: `launched` and `run pids` in `preflight.txt`, and `games.pgn`'s last
write. Each stage writes `run pids` just before it starts the run: its own PID
(a gauntlet stage `exec`s `rating.sh`, which keeps it; a probe stage does not
exec, and its fastchess is its child), and the `setsid` that forked it, when one
did. `nohup setsid -w nice ...` forks when it leads its process group, as both
of S152's launches did, and `$!` of the launch, the watcher's `--run`, is then
that `setsid`. Blocks up to the first game logged against another process are
an earlier run's, on a census path a restart or a re-probe reused, and are
dropped first. The census is then refused (`S152-LOAD: REFUSED`, exit 2, and
`read` voids the run, `S152-READ-VOID`) when no block is left, when it starts
more than two minutes after the first game, has a gap over three minutes, ends
more than three minutes before `games.pgn`'s last write (a watcher that died
while the run played on), or holds a block logged against any other process
among those it reads -- the last one at or before the first game and every one
after it (a wrong census path, another run's census). A run directory with no
`run pids` line was launched before S376, S152's two among them: `read` refuses
it before the census.

**The two gauntlets** read their pins -- `head`, `bench`, `cand_sha256`,
`manifest_sha256` -- from the untracked `.tuning/coord/S152/pins.env`, and refuse
a tree, binary, bench or `references.tsv` that is not the pin, Stash v21.0 in the
manifest, any of the six incumbents' rows changed, and an anchor that is not on
the day's list exactly once. The day's CCRL page is fetched once by `curl` with
its own client string into `.tuning/coord/S152/list/ccrl_<date>.html` and reused
that day; `tools/ccrl_rating.py` then reads it as `rating.sh`'s cache and sends
nothing. `second` refuses a claim run that `read` did not find valid, and reads
the claim's own page. `second_tc` in the script is 30+0.6, as DEC-382 (5)
rules; the stage refuses one that is not base+increment, or is 10+0.2.

**The reader** imports S267's (`gather`, `figures`, `render`, unedited), prints
"THE CLAIM: R <x> over <n> anchors, met|not met" above every qualifier, refuses
under six anchors, and adds the random-effects interval (DerSimonian-Laird with
Hartung-Knapp's half-width) and, with `--beside`, the two controls side by side.
Since S152's third probe it also refuses a run any of whose pairings holds other
than `2 x rounds` games, `rounds` as the run's own report states it, or whose
report's opponents are not `references.tsv`'s rows (in a void-anchor hand solve,
less exactly the anchors it left out), the second control's directory alike: the
banner and ordo were checked against the PGN, the count never (DEC-383).
Its `--self-test`, `S152_probe.py --self-test` and `S152_load_census.py
--self-test` are `test_s152_gauntlet_reading`, `test_s152_probe` and
`test_s152_load_census` in the fast label. `test_s152_void_anchor`
(`tests/test_s152_void_anchor.sh`) holds the void-anchor rule with two anchors
over the forfeit rate: `tools/forfeit_report.py` prints them on one line,
`FORFEIT-RATE-EXCEEDED: A, B`, and `read` and `S152_gauntlet_solve.sh` split it
on ", " (a manifest name holding ", " is refused), since 2026-12-02 (DEC-383).
Where `/proc/stat` is not readable (the MacBook) the test exits 77, which ctest
reads as skipped, so its 14 checks run on Linux only (S440, DEC-441).

**A probe's fastchess is still the stage's child, in a process group of its
own** (`set -m`, S371). After it exits the stage ends that group -- TERM, up to
two seconds, KILL -- before the census and the marker, and its exit trap does
the same when the stage is stopped first; a TERM to the stage's group thus
reaches fastchess through that trap and no longer directly. The gauntlets
`exec` `rating.sh`, which does the same ("What the run prints when it ends").
The pre-launch `ps` check stays (DEC-383 (4)). `tests/test_rating_script.sh`
case 23 runs the stage from its "THE PROBE" line with a fake fastchess.

### S375: anchors past the nine, and the interval at both controls

S152's claim read R 3034.87 with h 37.32 over nine anchors at 10+0.2; the owner's
bar for starting the network is the interval above 3000 at both controls, 10+0.2
and 30+0.6 (S375's step file). S375 adds anchors chosen by a rule written before
the list was ranked, admits each with `S152_reading.sh probe` unchanged, plays the
claim's engine against the admitted only, and reads them with the nine in one
sweep. Seven were admitted on 2026-12-03 (the set above), so the extension plays
4676 games at each control and the pooled reading is over sixteen anchors:

```bash
adocs/data/S375_reading.sh check ext 10+0.2 && adocs/data/S375_reading.sh ext 10+0.2    # the extension at 10+0.2
adocs/data/S375_reading.sh ext 30+0.6 <the 10+0.2 extension OUT> <S152's second-control OUT>   # only after its pass
adocs/data/S375_reading.sh banner ext <OUT> <console>          # the banner against the pin
adocs/data/S375_reading.sh read ext <OUT> <console> <census>   # census first, then the pooled sweep and reading
python3 -I adocs/data/S375_pooled.py verdict --r10 <reading> [--r30 <reading>]   # the verdict line
```

**The same engine without the same bytes.** `rating.sh` rates `build/src/chesso`
only under HEAD's stamp, so after any commit the binary differs from the claim's
in its `id name` sha and its GNU build id. The stage proves the rest equal before
the first game, from the untracked `.tuning/coord/S375/pins.env`: nothing changed
since `0178dd8` under `src/`, `cmake/` or `CMakeLists.txt`; `build/`'s
configuration the claim's; bench 4586026; and `S375_pooled.py gates`, every byte
that differs from the preserved copy of the claim's binary
(`.tuning/coord/S375/engine/chesso-0178dd8-native`) inside the stamp or the build
id. Only the run's `S375_gates.txt` ending `S375-GATES-OK` lets the read rename
the new run's candidate to `chesso-0178dd8`. The stage also refuses a `rating.sh`
whose fastchess arguments, book, control, Hash, adjudication or ordo line differ
from `0178dd8`'s, and any engine, snapshot or fastchess still alive.

**The manifests and the list.** The claim's is `git show 0178dd8:references.tsv`;
the extension's is the rows HEAD's `references.tsv` adds, at least three, given
to `rating.sh` through `MANIFEST`. Every anchor is solved on the claim's own page
(computed 2026-11-28), copied into the OUT before `rating.sh` starts, so nothing
is fetched.

**The read** runs the census first (`S152_load_census.py`), then
`S375_pooled.py combine` -- one PGN of both runs and the sweep `rating.sh` issues
over all n anchors, refused on a pairing of either run short of `2 x rounds`
games, a PGN name in neither manifest, or two runs under different settings --
then `S375_pooled.py read`, on S267's and S152's readers imported: R, h, n, the
spread and sd, S152's recorded solves beside the pooled ones, and a last line a
watcher can grep, `S375-CERTAIN-AT <tc>: yes|no`. `ext 30+0.6` refuses unless the
10+0.2 reading ended `yes`; a 10+0.2 `no` writes `S375-VERDICT: not certain on
this engine` and nothing more is played. `S375_pooled.py --self-test` is
`test_s375_pooled` in the fast label.

### Watching a rating run

Use a watcher that **exits on the marker**, not one that merely reports it:

```bash
log=.tuning/rating_<what>.log
until grep -qE "RATING-RUN-(DONE|FAILED|INVALID)" "$log" 2>/dev/null; do sleep 30; done
grep -E "RATING-RUN-|unexpected terminations|^anchored on" "$log"
```

`tail -f "$log" | grep RATING-RUN-DONE` looks equivalent and is not: it emits
the marker as an event and then keeps running forever, because `tail -f` has no
exit condition and a log that stops growing never delivers it SIGPIPE.

**The marker is not the only way a run ends, so watch the process too.** A run
that dies before printing its marker -- an OOM kill, a `fail()` on a path the
`tee` never reaches -- leaves the loop above spinning on a log that will never
change again, which is a leaked watcher by a different route. Add a liveness
arm, and **capture the pid from `$!`**:

```bash
nohup env OUT=.tuning/rating_<what> ./rating.sh > "$log" 2>&1 &
pid=$!                       # nohup, env and bash all exec in place, so this
                             # is rating.sh's own pid
while ! grep -qE "RATING-RUN-(DONE|FAILED|INVALID)" "$log" 2>/dev/null; do
  kill -0 "$pid" 2>/dev/null || { echo "gone with no marker"; break; }
  sleep 60
done
```

**A `grep -c` guarded with `|| echo 0` produces `0\n0`, and every integer test
against it is an error that evaluates false.** `grep -c` already prints `0` on no
match -- it just exits 1 while doing it -- so the guard appends a second zero.
The symptom is an alarm that never fires and a progress line reading
`0\n0 forfeits`, which looks like good news. This was live for 45 minutes of
S088's five-hour run: the early forfeit alarm could not have fired at all. Write
it as `n=$(grep -c ... 2>/dev/null); n=${n:-0}` and **prove the alarm is
non-vacuous by pointing it at a log that did forfeit** -- `adocs/data/` keeps
one, and the expression must return 3 against
`S088_rated_c12_INVALID`'s fastchess log before it is trusted to return 0
against a live one.

**Do not recover the pid with `pgrep -f 'bash ./rating.sh' | head -1` after the
launch.** That was tried during S088 and it returned a pid that had already
exited -- a transient in the `nohup`/`env` chain -- so the watcher declared the
run dead **60 seconds in, while it was playing game 15 of 3340**. A false death
is cheaper than a leak and it is still wrong: the next thing an agent does with
that report is relaunch a two-and-a-half-hour match that is already running.

**This is not hypothetical. It leaked a watcher for 10 h 46 m during S087.** All
four of that step's watchers were armed as `tail -f | grep`, three were rescued
by a hand-typed `TaskStop`, and the fourth was skipped because reading the run's
result felt like closing the loop. It was found when the owner noticed the CPU
was idle and asked what was being monitored. `rating.sh` had printed the
terminal marker the whole time — the mechanism was built in the same session and
then not used. DEC-070, DEC-061.

When you take a run's result, also check nothing is still watching it:

```bash
ps -eo pid,etime,cmd | grep '[t]ail -f'
```

## Archive a finished run, and what may then leave the disk

A run's console, PGN and log stay under `.tuning/` while it is worked, the tree
takes the reading, and a run worth keeping goes to the owner's archive as a
`tar.xz` with a `.sha256` sidecar (DEC-235). The folder is machine-local:
`.moltke.local.md`, "The owner's archive on this machine", names it here; on a
machine without that file, ask the owner. **Nothing leaves the working disk
before its archive is verified and the owner has ruled on a list** (DEC-386 (6)).
An archive holds regular files: an empty directory or a symlink is not
restored from it.

**The table, `adocs/data/S358_archive_table.py`** (S358). Stdlib, no build. MB
in its output is 1000000 bytes:

```bash
python3 -I adocs/data/S358_archive_table.py .tuning "$ARCHIVE" \
    --hold adocs/data/S358_hold.tsv --rulings adocs/data/S424_rulings.tsv \
    --cache .tuning/archive_index.json > table.txt
```

An entry is a top-level entry of `.tuning/`, directory or loose file, except
`coord/`, whose own entries are entries instead (`--split`). Its size is du's:
allocated blocks, each inode once, no symlink followed, which is what removing
it frees. An entry over 100000000 bytes (`--min-bytes`) is a unit, in the
table's first section; every other entry is in the second, and only a unit can
be a removal candidate. For each the table gives the step in its name and its
plan state; the records naming it, a tracked file or a commit message holding
`.tuning/<entry>`, a path under it, a glob over it
(`.tuning/coord/S<nnn>_debug_selfplay*`; `.tuning/*` names nothing), its own
name as a token when ten characters or more, and, for `coord/S<nnn>_files`, the
`.tuning/coord/S<nnn>/` its records were written with in a worktree (not
records: S358's own outputs and step file, S406's step file, and `plan.md`,
`status.md`, `decisions.md` and `adocs/register.md`, which copy the step
files' lists); the tracked scripts that read it; which archives hold its
files, a regular member of the same size and sha256 at the same path under a
`.tuning/` or bare root, or at any path from 1024 bytes up, since some archives
hold a renamed copy and short files recur; whether each such archive's sidecar
is one line naming the file bare with its digest, so that `sha256sum -c` passes
inside the folder; and a status, the first that applies:

| status | when |
|---|---|
| `hold` | on `--hold`, read by a tracked script, or linked into by a symlink elsewhere under `.tuning/`, unless a ruling released it (below) |
| `open` | the step in the name is not done, or a step file in `plan_current/` or `plan_todo/` names it |
| `marker` | a `RUNNING.md` or `NO_COMPILE` inside |
| `not a run` | second section only. Under `coord/`, the coordinator's hand-back area, it neither is nor holds a `.pgn` or a console fastchess wrote (`Started game`, `Finished game` or `fastchess --- ` in its first 64 KiB): diffs, reviews, binaries, gate, suite, bench and mutation logs. At the top level it holds no `.pgn`, `.log`, `.console` or `.out`, or its name starts `gate` or `mutation` |
| `no record` | nothing names it |
| `not archived` | no file of it is held |
| `sidecar fails` | an archive that holds its files fails its check |
| `archived in part` | a regular file no archive holds that is not a binary, or a symlink or special file |
| `archived whole` | every regular file held, binaries apart (an executable or library by its first bytes: ELF, Mach-O, `!<arch>`) |

**A read is code, a mention is prose.** A tracked `*.py` or `*.sh` at the top
level or under `adocs/data/`, `tools/` or `tests/` reads an entry when its code
names it by the record's rules: in Python every string literal outside a
docstring or another statement made of strings alone, each alone and those of
one logical line joined by `/`, so `os.path.join(root, '.tuning', 's380',
'ledger.tsv')` names `s380`; in shell every line that is not a comment line. A
test under `tests/` joins its paths under a planted root, so there a literal
names an entry only alone (`tests/test_s380_stage.py` does not read the real
`s380`). A script also reads what a tracked `.txt`, `.tsv`, `.md`, `.csv` or
`.json` tied to it by name names, by those rules or as a relative path through
the entry. Two ties, and only two: the file beside it with its stem, its
output (`S347_machine_hours.txt` names `coord/S263_files/run_s263`,
`S124_adjudication.txt` the PGNs `S124_adjudication.py` was given); and, in
Python, a name it makes by joining an element of a fixed list of string
literals to a suffix written after an f-string field, after `+` or after a
leading `%s` or `{}`, in its own directory or directly in `adocs/data/`:
`S258_reread.py`'s `RUNS` and `f'{run}_sprt_pairs.txt'` make
`S097_v1_sprt_pairs.txt`, whose `out` line it opens. A file one whole literal
names is not tied (a script names its own output so, to skip it). A `.log` or
`.out` beside a script is the console of the run it started, whose banner names
the directory it wrote, so it is not a read. The search does not see a path
given at run time, as an argument (`S380_causes.py --run`, `S105_pairs.py`'s
PGN, `S267_bins.py`), from the environment or from a walk whose output is not
tied to the script, nor a script elsewhere (`.tuning/*.py`,
`books/fetch_book.sh`), in another language or untracked. For those the
candidates file lists, per unit, the tracked files that name it.

**A ruling releases a read.** `--rulings adocs/data/S424_rulings.tsv` is the
owner's rulings on finished readings (DEC-414, S424), one line each,
`holder<TAB>unit<TAB>ruling<TAB>decision`: the holder a script's tracked path,
or `links from <entry>` for the symlinks in that entry; the unit as the table
names it; `final` or `kept`; the decision's id. A unit's hold is dropped only
when every reason is a read or a link that a `final` line names for that unit
and no `kept` line names the same pair. One reason left keeps them all: a
hold-list line, a reader added after the ruling, a `kept` ruling. `open` and
`marker` stand whatever the rulings say. The unit's section and its candidate
block print each released reason with the decision that released it, and a
unit released but not a candidate says so beside its status. A line that is
not four fields, or names another ruling, a decision not `DEC-<n>` or a holder
that is neither, stops the table. A new ruling is a new line with its
decision; without `--rulings` nothing is released.

Each unit's section gives every hold reason, its records and readers in full,
what each archive holds of it, the binaries no archive holds, the other files
no archive holds (how many, their bytes and the largest eight), how many
symlinks or special files it holds (the first five named) and how many empty
directories. The first run reads every archive whole: 2 min 47 s
over 70 archives, 1286.6 MB, at a load of 1.1, and 3 min 30 s over 135,
1553.9 MB, at 4.1 to 5.0 (S358). `--cache` keeps each archive's members under
the archive's sha256, which is taken afresh on every run; a rerun over the 2344
entries took 64 s over 70 archives at a load of 0.6, 87 s over 70 at 7.0, and
90 to 94 s over 135 at 3.8 to 6.5. It moves and deletes nothing and writes only
the cache.
`adocs/data/S358_hold.tsv` is the hold list, `path<TAB>reason` relative to
`.tuning/`: the corpora and pools (DEC-372 (4)) and what an open step keeps; an
entry that is, lies under or contains a held path is held. `.tuning/` is
gitignored except the `.py` files `.gitignore` keeps (`!.tuning/*.py`). After
any edit to the script, `python3 -I adocs/data/S358_script_mutants.py >
adocs/data/S358_script_mutants.txt` runs the uncut test and then its 195
single-site cuts against `--self-test`, each in a temporary copy inside a decoy
repository of its own (a commit, a staged and an unstaged change), its working
directory and `TMPDIR` inside that decoy, with a home and an inherited
`GIT_DIR`, index and work tree of its own; it exits 0 only when the uncut test
passes having started git, every cut dies, and no home, trap or decoy moved.
The self-test's own helpers write only under its temporary directory: each
path, a hard link's source included, is checked there first. The test's
working directory is that temporary directory while it runs. Its git, its own
calls and the script's, runs in an environment built from nothing: the
caller's `PATH`, the planted home, the switches that shut the user's and the
system's git configuration out, and `GIT_CEILING_DIRECTORIES` at the temporary
directory's parent, so git's search for a repository stops at the temporary
directory. A guard, run before the first git call and again before each of the
test's own, stops the test if any other variable is set or a planted value
differs; the test plants `GIT_DIR`, `GIT_INDEX_FILE`,
`GIT_WORK_TREE` and command-line configuration first and checks that none
reaches git. The test's own git calls run in the temporary directory whatever
the process's working directory, and refuse a path argument outside it in four
forms: absolute, after `--option=`, climbing with `..`, or an existing name
such as a link. A new name under the test's link `up`, such as `up/x`, gets
through: only an added call can make one, no cut can, and it reaches TMPDIR's
top, where `up` points. What none of this holds: two cuts together, such as the
environment's clearing with the guard (git then takes a caller's
`GIT_OBJECT_DIRECTORY` or `GIT_TEMPLATE_DIR` and writes or runs hooks there),
and a write that does not go through the test's helpers.

**One archive per run set**: a run directory with its console, or, for runs
under the threshold, the runs of one step (the step in the name, else the step
of the entry's first record under `adocs/plan_*`). From the checkout's root,
`$ARCHIVE` the folder:

```bash
mkdir -p .tuning/archive_build
python3 -I adocs/data/S358_archive_table.py .tuning "$ARCHIVE" --hold adocs/data/S358_hold.tsv \
    --cache .tuning/archive_index.json --manifest <entry>... > .tuning/archive_build/list.txt
tar -C .tuning --no-recursion --verbatim-files-from -cf - -T .tuning/archive_build/list.txt \
    | nice -n 19 xz -T6 -c > .tuning/archive_build/NAME.tar.xz
cd .tuning/archive_build
xz -t NAME.tar.xz
sha256sum NAME.tar.xz > NAME.tar.xz.sha256     # the file named bare
sha256sum -c NAME.tar.xz.sha256
tar -tJf NAME.tar.xz | diff - list.txt         # the members are the list, in order
```

then extract one member with `tar -xJOf` and compare its sha256 with the file
on disk, `mv` the archive and then its sidecar into the folder, and run
`sha256sum -c NAME.tar.xz.sha256` from inside it. **Never build in the folder**:
the Synckeeper daemon syncs a file while `tar` still writes it and splits it
into conflict copies (`.moltke.local.md`, S292); the build directory and the
folder are on one filesystem here, so each `mv` is one rename. The name is
`chesso_S<nnn>_<what>_<date>.tar.xz`; the date is the start stamp in the run's
name (`sprt_s236_v2_20260923_180311` is 2026-09-23), the earliest of a step's
runs, or, for a folder or file whose name has none, the last write of its
files. An archive already in the folder is never rewritten; one that fails its
check is reported.

`--manifest <entry>...` prints, relative to `.tuning/`, every regular file of
the entry that no archive holds yet, that is under no hold-list path, that lies
outside a source or build tree (a directory holding `.git`, `CMakeCache.txt`, or
`CMakeLists.txt` beside `src`: a checkout, a `git archive` export or a build),
and that is not an executable or a library by its first bytes; stderr says what
it leaves, files and bytes per kind, and each tree's root. A tree's files are
left out and stay unheld, so a unit with a tree reads `archived in part` and is
no candidate: S358 found a clone in one whose `HEAD`, a scratch commit, is in
no other repository (S406 archived its sources and showed the other trees there
rebuild from commits, `adocs/data/S406_trees_rebuilt.md`). Name the run's
console in the same `--manifest` as its directory. Then the table again.

**The candidates.** `--candidates` prints, instead of the table, the units that
read `archived whole`: A1, every regular file held, and A2, held but for their
binaries, each with its bytes, its archives and their sha256, the units over the
threshold that are not candidates and why, the check to run before a removal,
and per unit the tracked files that name it, the rulings that released it and
its restore command. S358's is
`adocs/data/S358_removal_candidates.txt`, and its question to the owner is in
S358's step file.

**A restore** is one command per unit and archive, from the checkout's root,
`$ARCHIVE` the folder; the candidates file prints it for each:

```bash
tar -xJf "$ARCHIVE/NAME.tar.xz" -C .tuning <unit>     # members named from .tuning/'s top
tar -xJf "$ARCHIVE/NAME.tar.xz" .tuning/<unit>        # members named .tuning/...
```

`members_of` reads which of the two an archive uses from its member names: every
archive this procedure builds is the first (`tar -C .tuning`), six older ones in
the folder are the second, and one, the `selfplay_v2` corpus's, mixes both, for
which the candidates file prints no command but says so. An archive that names
its members `./.tuning/...` gets `./.tuning/<unit>`, and a unit held across
several archives gets one command from each, by that archive's own form. GNU
tar takes a directory's name for every member under it, so `<unit>` restores
the whole unit (S358 tried both forms in list mode and restored
`sprt_s234_20260924_160533` byte for byte). **An archive restores files only**:
this procedure archives regular files (`--no-recursion` over the manifest), so
an empty directory or a symlink was never in it, and a file an archive holds at
another path (`content` in `--verify`) comes back at that path. Once a unit is
removed, any reading of it, whether a script the table found or one given the
run as an argument, needs the unit restored first.

**Just before a removal: `--verify`**, on exactly the units to be removed,
without `--cache` (`./<unit>` and `<unit>/` name the same unit; a path out of
`.tuning/`, or one that passes through a symlink at all, is refused with exit 2,
as by `--manifest`, before any archive is read: removing `B/sub`, `B` a link to
`A`, would delete part of `A`):

```bash
python3 -I adocs/data/S358_archive_table.py .tuning "$ARCHIVE" --verify <unit>...
python3 -I adocs/data/S358_archive_table.py .tuning "$ARCHIVE" --allow-binaries --verify <unit>...   # A2
```

It reads every archive whole, keeps only those whose sidecar passes, hashes
every file of each unit, and prints per unit how many files an archive holds at
their path (`path`), at another path (`content`), with other bytes (`differing`,
or `changed` when the file is newer than the archive), not at all (`missing`,
`binary`), the symlinks and special files (`odd`) and the empty directories,
then `VERIFY-OK` or `VERIFY-FAILED`; it exits 1 on anything but an empty
directory, and on a binary unless `--allow-binaries`. "Still reads `archived
whole`" is not this check: the table is a reading taken earlier, through
`--cache` and with binaries allowed, while `--verify` reads every archive and
every file at the moment of the removal and passes only what it names.

**What may then leave the disk is the owner's.** A candidate is a candidate and
no more. The list goes to the owner as a question in DEC-265's form, with the
bytes each unit frees, the archive and sha256 that hold it, and the risk read
first: until another machine holds the archive, the folder and the run sit on
one filesystem. No corpus or pool is on it (DEC-372 (4)), nor an entry an open
step keeps, a tracked script reads, a symlink points into or a marker holds.

## Regenerate the magic numbers and the Zobrist keys

Two tables in this tree are drawn from a pseudorandom stream rather than
derived: the 128 sliding-attack magic numbers in `src/bb_tables.hpp`, and the
851 Zobrist keys `init_zobrist` fills. One command draws both, under one seed —
`CHESSO_PROJECT_SEED` in `src/bitboard.cpp`, 20260904 — so that neither is a
table whose origin can only be argued (S179, DEC-132, DEC-139).

Since S411 the magics are the only *typed* numbers left in `src/bb_tables.hpp`.
Everything else there is derived at compile time from the twenty lines of board
geometry at the top of the file — the relevant-bit counts are `std::popcount` of
the masks those lines build, the castling table is the four right bits cleared
on the six squares that carry them, the five pawn masks are one or two
rectangles of rows and columns (`squares_in`) — so `magics` is the only
generator whose output is transcribed into that file (it prints to stdout;
nothing writes the file), and a table there that looks wrong is a bug in the
geometry rather than a transcription to re-check.

```bash
cmake --build build -j12 --target magic_gen

# The magics: both arrays on stdout, the per-square attempt counts and the
# coincidence line on stderr.
./build/tools/magic_gen magics --seed 20260904 > /tmp/magics.txt

# The keys: the quality report, and whether the engine's are these.
./build/tools/magic_gen zobrist --seed 20260904
```

**The engine uses both since S203.** `zobrist` prints `matches init_zobrist:
yes`; if it ever prints `no`, either the seed passed here is not
`CHESSO_PROJECT_SEED` or `init_zobrist`'s four loops have been reordered, which
changes every key.

`magics` prints the two arrays in `src/bb_tables.hpp`'s exact form. Paste them
over the existing ones, leave the relevant-bit counts and everything else in that
file alone, and run `./clang-format.sh` to restore the column alignment. Then
rebuild and run the tool again: its stderr must read `coincide with the
compiled-in arrays: 128 of 128`, which is the proof that what is committed is
what the seed reproduces. Against a *different* set that same line is the
coincidence check — it read `0 of 128` when S179 replaced the 2023 arrays, which
is the number that ended their coincidence with a published set.

The generator is deterministic by construction: one thread, fixed square order,
no wall-clock input, unsigned arithmetic only. The same seed prints
byte-identical arrays on any machine. Finding all 128 takes about 1.6 s here,
9270054 candidates over the 64+64 squares.

**New magics do not change what the engine plays and new keys do.** A magic is a
perfect hash of a square's relevant occupancies into a table whose size is fixed
by the relevant-bit count, so a different valid set moves which slot an occupancy
lands in and nothing `generate_moves` returns: prove it with
`./build/tests/bench_movegen` (it verifies its perft counts before it times
anything), `ctest --test-dir build -L slow -R test_perft`, and identical node
counts and best moves from `tools/search_bench.py`. New keys move which positions
share a transposition-table slot, so the node counts move once — and they also
retire the `go` budgets in `adocs/data/S170_cases.tsv`, whose cases are eviction
reproductions. Re-derive them with `adocs/data/S203_case_sweep.sh`, which is
cheap and needs no match; the games survive a redraw and only the budgets move.
DEC-154 and DEC-156 are the history, and the grid is a knife edge — one case,
`C_mate7_depth11`, reported 13 mate lines at 1500000 nodes and 0 at both
1000000 and 2000000 when S203 swept it, and on S245's grid
(`adocs/data/S245_sweep.txt`) reports 16 at 1000000 and 0 in every other
stride-1 cell, 1500000 and 2000000 included.

**A key redraw is not the only thing that retires those budgets, and since
2026-09-09 that is measured.** Any change that moves the tree does, which is
DEC-156's own consequence, and the grid is sparse enough that the guard fires
on changes it has no opinion about: over the nine stride-1 budgets,
`C_mate7_depth11` reports a mate line in **exactly one cell** at `c982f9d`, and
that cell is its configured budget. So a red `test_mate_carry` after a `src/`
change is a question and not a verdict — sweep both sides before concluding
anything, as `adocs/data/S204_sweep_head.txt` and
`adocs/data/S204_sweep_killer_iter_clear.txt` do.

**S204 answered it: re-pinning at every step is not a guard, and the test no
longer asks you to.** DEC-162 deleted the per-case floor on mate lines, which
was the number a tree-moving change moved, and replaced it with a fixture-wide
majority — three of the five guarded cases must report a mate line; four of six since S202 guarded F, a strict majority as before (the old `(guarded + 1) / 2` gave 3 of 5 and would have given 3 of 6), DEC-251. A short
mating PV is no longer forbidden either; it is S202's residue, counted against a
per-case ceiling that `adocs/data/S203_case_sweep.sh --ceilings` re-derives from
the two recorded grids. What is asserted at zero and pinned to nothing is the
one thing that does not move: a line as long as the distance it claims ends in
checkmate. So a red `test_mate_carry` now names which of the three fired, and
only the ceiling one is a budget question. The budgets themselves did not move
and a redraw still retires them. They are re-derived as a set: the script with
no argument prints the grid, each row takes the cheapest cell at its own
stride that reports a mate line -- DEC-162 left the choice on the mate count
alone, and `adocs/data/S170_pick_budgets.sh` applies it to a recorded grid since
S290 -- and `--at` confirms the six cells. S245 did that on 2026-09-29 and
four moved (`adocs/data/S245_sweep.txt`, the old rows quoted in the TSV), and
S114's first verdict did it again on the tree it lands on and four moved again
(`adocs/data/S114_sweep_s170.txt`), and its removal on the tree it leaves,
where two moved (`adocs/data/S114_rm_sweep_s170.txt`), and S115's landing on
the tree the fail-low pull makes, where three moved
(`adocs/data/S115_sweep_s170.txt`), and S116's landing on the tree razoring
makes, where four moved (`adocs/data/S116_sweep_s170.txt`). S202 swept the same tree with its two reporting fixes in and nothing moved: every mate count is S116's, cell for cell (`adocs/data/S202_sweep_s170.txt`), and that grid alone is now the `--ceilings` command (DEC-251).

`zobrist` reports the checks the wiki's linear-independence rule asks for at the
sizes that can be enumerated — no key zero, all 851 distinct, no pair XOR equal
to a key, no two pair XORs equal — plus the minimum pairwise Hamming distance,
which is reported and not asserted.

## The engine's own opening book

Not the match books under `books/` — this is the book the *engine* plays from,
off by default and enabled with `setoption name OwnBook value true`.

`src/openings.bin` is the built-in one: 2755712 bytes, 172232 Polyglot entries
over 129613 positions, linked into the binary by `.incbin` from
`src/openings_embedded.S`. It is the raw file, not a header — editing it and
rebuilding is all it takes to ship a different book, and `OBJECT_DEPENDS` in
`src/CMakeLists.txt` is what makes the rebuild happen.

**This project builds it, and these two commands are the whole origin** (S146,
DEC-131). The input is the committed CC0-1.0 `books/8moves_v3.pgn`, which
`fetch_book.sh` pins by both digests; the moves are read by the engine's own
`algebraic_to_move` and keyed by its own `get_key`, so nothing in the path comes
from another engine:

```bash
./books/fetch_book.sh 8moves_v3.pgn
build/tools/make_book build books/8moves_v3.pgn --out src/openings.bin

shasum -a 256 src/openings.bin
# 77f47f1bd184df6d1e6be539c354b526558d2e4970c6dc565c5ea53e5db06b58
```

The build is deterministic — output is sorted by key and then by weight, so the
digest above is reproducible from the PGN — and the defaults are the ones used:
`--max-ply 16`, which is the full depth of every line in that PGN, and
`--min-games 1`, which drops nothing. Because every game in it is recorded
`1/2-1/2`, an entry's weight is exactly the number of book lines that played the
move.

**Checked from outside since S175.** `adocs/data/S175_book_conformance.py`
(python-chess, `~/.venv/chess`) re-derives every entry from the PGN with an
independent implementation of the key and compares the multiset with the file;
`missing 0 extra 0 weight_mismatch 0` is what the shipped file reports, exit 0.
It exists because `make_book` keys with the engine's own `get_key()`, so a book
it builds agrees with the engine whether or not the key is the format's: the
2026-09-03 file (sha256 `3b89a4ad…15b873dd`) carried 7 keys that wrapped round
the board edge on an edge-file en-passant square, the engine probed them
happily, and only a reader outside the project could see it
(2026-09-03_adversarial-F01). Run it after any rebuild:

```bash
~/.venv/chess/bin/python adocs/data/S175_book_conformance.py \
    books/8moves_v3.pgn src/openings.bin
```

The book this replaced was 2610256 bytes and 163141 entries, sha256
`47a81735…ce78fb5`. It was inherited from the `bitboard` branch, no document or
commit recorded where it came from, and the owner could not place it, so it was
deleted rather than shipped unaccounted for.

`build/tools/make_book` is the only thing in the tree that can produce such a
file. It builds one from a PGN with the engine's own parser and the engine's own
`get_key()` — a book keyed by a second definition of "the same position" loads
and then finds nothing, silently — and it reads one back:

```bash
# From a PGN. --max-ply is how deep a book line goes, --min-games how many
# games a move needs before it is written at all. A game the parser cannot
# follow to its end refuses the whole build; --allow-cut-short drops such
# games from the bad token on and builds from the rest.
build/tools/make_book build books/8moves_v3.pgn --out /tmp/x.bin \
    --max-ply 16 --min-games 1

# What a book contains, and whether the engine can load it.
build/tools/make_book dump src/openings.bin --top 10
```

`dump` runs the same two checks the engine's loader runs — the size is a whole
number of sixteen-byte entries, and the keys are sorted — and exits non-zero
when either fails, so a book it calls `loadable` is a book `Book File` will
accept.

**`loadable` does not mean complete, and neither check can make it mean that.**
Entries are 16 bytes and sorted, so *any prefix of a book is also a valid book*.
Found while doing S146: writing the 2755712-byte book onto a 1 MB volume left
901120 bytes, `dump` called the result `loadable` with 56320 entries, and the
engine loaded it.

Since S173, `build` never writes to `--out` at all until the bytes are safe. It
writes them to `<out>.tmp` beside the destination, flushes it, and renames it
over `--out` only once the write is verified, so a failed write — a full volume,
a file-size limit, a kill — leaves any previous book at `--out` byte-for-byte
unchanged, and a reader sees the old book or the new one and never anything
between. Every failure the process lives through removes the temporary and says
`book not written` with the reason; a `SIGKILL` mid-write leaves `<out>.tmp`
behind, which the next build to the same destination reuses. The name is fixed
rather than unique, so two concurrent builds to one `--out` would clobber each
other's temporary. `SIGXFSZ` is ignored by the tool for this to work: by default
it *kills*, and before S173 that killed the process mid-write — under
`ulimit -f 200`, exit 153 and a 204800-byte truncated book left at `--out` that
`dump` accepted. Ignored, the limit arrives as `EFBIG` from `write` instead.

The portable reproduction, no `sudo` and no ram disk, is a file-size limit in a
subshell (`RLIMIT_FSIZE` is per process, and the message must go through a pipe
or it hits the same limit):

```bash
printf 'previous book' > /tmp/keep.bin
( ulimit -f 200; build/tools/make_book build books/8moves_v3.pgn --out /tmp/keep.bin ) 2>&1
# wrote 204800 of 2755712 bytes to '/tmp/keep.bin.tmp': File too large -- book not written
cat /tmp/keep.bin   # previous book, 13 bytes, untouched
```

None of that makes `loadable` mean complete: if a book reaches you by any other
route than this tool, its digest is the only thing that says it is whole.

**A cut-short game refuses the build, and `games cut short 0` is evidence
since S174 and not before.** `algebraic_to_move` — the engine's SAN parser,
which this tool and `pgn_to_positions` both read moves through — used to fail
with `assert(false)` and no return, so the Release build handed back a
fabricated move that `make_move` applied: at `1d8cbac`, `1. e4!? e5 2. Nf3
Nc6 *` built a `loadable` book whose first entry was the start position with
move `a8a7`, reported `games cut short 0` and exited 0
(2026-09-03_adversarial-F02). The parser returns 0 for a token it cannot read --
which since S201 includes one beginning with anything but a piece or a file
letter, because a leading `.` or `-` used to fall to the pawn branch and the
disambiguation walk then swallowed the piece letter, turning `.Nf3` into the
legal pawn push `f2f3` -- and strips PGN suffix annotations (`!`, `?`, `!?`,
`?!`, `!!`, `??`) as it strips `+` and `#`; `build` exits non-zero and writes nothing when any game was
cut short, naming the game, the token and the reason on stderr (the first
twenty). The token is quoted as the PGN wrote it, so a glued move number is part
of the quote: `cannot parse '2.Qxf7' at ply 2` names the one line that holds it
where `Qxf7` would name every line that plays the move somewhere (S200).
`--allow-cut-short` is the deliberate form of the old behaviour: such a game is
dropped from the bad token on and the count is reported.
`tests/test_make_book_tools.sh` holds all of it, and the shipped book rebuilt
through the gated tool is byte-identical to the committed file.

**The parser returns only a move the generator produced.** It reads the token
into a piece, a destination, an origin file and rank, a capture mark and a
promotion, scans the legal moves, and returns the one that matches; none, or
more than one, is a refusal, and its reason closes the tool's message: `not a
SAN move`, `no legal move matches it` or `more than one legal move matches it`.
So `O-O` is read only where castling is legal (2026-12-01_adversarial-F01) and
an ambiguous `Nd2` is refused. The origin is the first file and the first rank
met walking back from the destination, so `Qh4e1` names the queen on h4 (F03).
After the first character an `x` anywhere marks a capture, and a character
before the destination that is neither a file nor a rank is skipped: `N.f3` and
`NNf3` read `g1f3` (DEC-148). `0-0`, `a8Q` and `Nf3.` are refused.
`tests/test_audit_san_parser.cpp` holds it: a grammar table,
`tests/assets/san_grammar.tsv`, whose third column is the contract written by
hand with python-chess's reading beside it, and a round trip over every legal
move of seventeen positions, `tests/assets/san_round_trip.tsv`. Both are
written by `adocs/data/S348_san_oracle.py`; `test_s348_san_oracle` re-derives
them.

**Move numbers are read in every PGN form.** `movetext_to_san` drops a move
number indication whether it stands alone, which is export format (`1. e4 e5`,
`2... Nc6`), or is glued to the move it introduces, which import format allows
(`1.e4 e5`, `2...Nc6`, `4.O-O`): digits, then one or more dots, then the move,
and only the move survives (S178). Whitespace *between* the digits and the dots
— `1 . e4`, `1 .e4`, `1. ... e5`, which 8.2.2.1 allows as well — is read too
(S200). The dots then arrive as a token with no digits in front of them and the
same rule runs from the front: `.` and `...` alone are dropped, `.e4` gives
`e4`, `...Nc6` gives `Nc6`. Nothing legal begins with a period — 7.3 makes it a
token by itself and 7.9 keeps it out of a symbol's continuation characters — so
a leading run of dots is always an indication. A token of digits and dots alone
is still dropped and a bare number is still dropped. What is left after the dots
is handed to the parser and never re-classified: `.2` cuts the game short as
`.2`, the same as `1.2` does, because silently dropping broken input is the
fault class S174 closed.

Weights are two for a win, one for a draw and nothing for a loss, from the
moving side's point of view, summed over every game that played the move; an
entry that ends at zero is dropped, since the engine's weighted draw could never
play it. Weights are clamped to 65535 and the build reports how many were.

**Pin the draw with `CHESSO_BOOK_SEED` when you need the same book move twice.**
`MANUAL.md`'s "The book it ships with" is the user-facing statement — read once
at startup, a whole base-10 unsigned number, anything else refused on the
channel and the seeding left to `std::random_device`. It is what makes the UCI
book path testable at all, and the fast suite drives it through three cases in
`tests/test_engine.cpp`: `OwnBook draws a book move for the start key, and the
seed replays it`, `Best Book Move plays the heaviest entry, and the S175
position d2f3`, and `an unreadable CHESSO_BOOK_SEED is refused, and the engine
plays on`. The numbers they pin about the shipped book are goldens, re-derived
from outside the project by

```bash
~/.venv/chess/bin/python adocs/data/S194_book_start_key.py src/openings.bin
```

By hand, the whole of it is one pipe — and the reply to a book hit is a
`bestmove` line with no `info` line before it, which is what says `command_go`
answered from the book and never started a search:

```bash
printf 'setoption name OwnBook value true\nposition startpos\ngo depth 1\nquit\n' \
  | CHESSO_BOOK_SEED=42 ./build/src/chesso
```

## Analyse a game

Never by reading it. See `CLAUDE.md` and DEC-023.

```bash
# SAN moves, one per line or whitespace separated, no move numbers. Suffix
# annotations (e4!?) are fine; a token that names no single legal move exits 1
# naming the ply and the reason. The lines printed before it stay in the output,
# so check the exit status before reading positions.tsv.
build/tools/pgn_to_positions < moves.txt > positions.tsv
tools/analyse_game.py positions.tsv --engine ~/.local/bin/stockfish --depth 18
```

Prints every move that cost more than the threshold, with what was played, what
Stockfish wanted, and the evaluation either side of it. `pgn_to_positions` uses
the engine's own `algebraic_to_move`, so there is no `python-chess` dependency.
It also emits the engine's own `game_phase()` as a fifth column, which
`error_profile.py` reads and this script ignores.

`positions.tsv` has one tab-separated row per move: the ply from 0, the token
as given, the move as UCI writes it, the FEN before the move, and the phase. The
UCI form comes from the engine's own printer: `e2e4`, castling as the king's
move `e1g1`, and a promotion with its piece in lower case, `a7a8q` or `a7a8n`
(S461; before it the letter was missing). One last row holds the position after
the final move, with `-` in both move columns.

**It refuses rather than defaulting** (S214, `2026-09-10_adversarial-F28`). A
position the engine answered without one `info` line carrying both a score and a
`pv` exits 1 naming the ply, the move and the FEN; so does an engine that closes
its output before `uciok` or before `bestmove`. `lowerbound` and `upperbound`
lines are read past, because the search proved "at least beta" and nothing more
and the number beside one is a window edge. Until S214 each of those returned
`0, "-"` instead, which is a dead draw for every position of the game and a
table of costs that looks exactly like a real one — the DEC-023 failure arriving
through the instrument that exists to prevent it. `tests/test_analyse_game.py`
is the gate, a `/bin/sh` stub engine per case.

That one game took about 45 seconds at depth 18. **Do not budget from it.**
Fixed depth has no bounded cost: over 12 positions sampled from real games,
depth 18 ran a median of 0.71 s and a maximum of 925.90 s. Use node limits for
anything bigger than a single game — DEC-030.

## Profile the engine's own errors over many games

```bash
tools/error_profile.py match.pgn --player achesso \
    --engine ~/.local/bin/stockfish --nodes 1000000 --workers 4 \
    --raw-out raw.tsv --resume
```

Centipawns lost bucketed by game phase, by error size, and the two crossed, plus
evaluation bias — the engine's own score against the reference's, which comes
free because fastchess writes the engine's eval into each move comment. Book
moves are excluded. Scores are clamped to +/-1000 cp so one mate cannot outweigh
a game of real errors.

Node limits, not depth, and the reason is DEC-030. Measured over 20 sampled
positions: 500000 nodes is 0.83 s mean and reaches median depth 18, 1000000 is
1.63 s and median depth 21, 3000000 is 4.84 s and median depth 24.

Records are flushed per game, so an interrupted run keeps what it had and
`--resume` continues from there. `--from-raw raw.tsv` re-buckets an existing run
with no engine at all, which is how a finished run is asked a different question
without repeating it.

**It refuses rather than defaulting, since S379** (ruling 1 of its step), as
`analyse_game.py` has since S214. A position answered with no score line, with
`lowerbound` or `upperbound` lines only, or with a score that has no pv beside a
real move stops the run: exit 1, `ERROR: game <n>, ply <p>: ...` naming the FEN,
the games already flushed kept for `--resume`, the queued ones cancelled. The
one answer with no pv that is a value is a position with no legal move, which
Stockfish answers `score mate 0` or `score cp 0` beside `bestmove (none)`.
`tools/depth_vs_eval.py` imports the same `Engine`, so its reference refuses too:
exit 1 with the `EngineError` naming the position and the move, no `--out` file
(it does not know the game and ply; S379's own driver adds them). Before S379 the first shape read as 0 and the bound and pv-less lines
as values; S018's profile (DEC-032, DEC-033) was taken with that code.
`tests/test_error_profile.py` is the gate.

**Matches played for profiling are adjudicated differently from matches played
for strength.** The `fastchess.sh` settings stop games as soon as the result is
known, which produced zero endgame moves out of 115 and would have made the run
blind to the phase it was for. Use loose settings instead, and do not compare
the two kinds of match to each other — DEC-031:

```bash
-draw movenumber=80 movecount=10 score=5 -resign movecount=8 score=900 -maxmoves 200
```

## Ask whether an error was the search or the evaluation

```bash
tools/depth_vs_eval.py adocs/data/S018_raw.tsv \
    --engine build/src/chesso --reference ~/.local/bin/stockfish \
    --out probe.tsv
```

Samples the expensive moves out of a raw profile, re-asks chesso at its in-game
node budget and at 16 times it, and re-costs both answers with the same
reference. A big drop means horizon errors and the payoff is in search; a small
one means the engine still likes the same move much deeper and the payoff is in
what it believes a position is worth.

The default sample of 160 positions at 4M against 64M nodes took 683 s on three
workers with the machine otherwise busy. `--min-cost` and `--decided` select
which errors are asked about; the defaults take errors of 100 cp or more in
positions inside +/-300, because centipawns given away in an already-decided
position do not decide games. DEC-033 is the run this produced and
`adocs/data/DEC033_depth_vs_eval.tsv` is its output.

An engine that closes its output, or answers with a `bestmove` line holding no
whole move, stops the run: exit 1, a message naming the wait, no `--out` file, no
move handed to the reference. A worker opens its two engines at its first task, so
one with no task opens none, and when it leaves it sends them `quit`, waits up to
5 s and kills what is left (S304).

## Generate self-play data and fit the evaluation

S028. Two programs: `datagen` plays chesso against itself and writes labelled
positions, `tuner` fits the evaluation constants to those labels. Since S082 a
row names the position its sampled position resolves to, and a fit reads its
held-out error on a fixed validation set built once:

```bash
build/tools/datagen --out .tuning/s082/pool.tsv --leaf root,qs,pv \
    --games 150000 --nodes 100000 --threads 12 --seed 20261013

python3 tools/corpus_split.py split --seed 20261013 --validation-games 12000 \
    .tuning/s082/pool.tsv.root .tuning/s082/pool.tsv.qs .tuning/s082/pool.tsv.pv
python3 tools/corpus_split.py sample --in .tuning/s082/pool.tsv.qs.train \
    --validation .tuning/s082/pool.tsv.qs.validation \
    --rows 1000000 --per-game 8 --seed 1 --out .tuning/s082/corpus.tsv

build/tools/tuner --data .tuning/s082/corpus.tsv \
    --holdout .tuning/s082/pool.tsv.qs.validation \
    --out .tuning/s082/tuned.hpp --threads 12
```

Those are S082's comparison settings, `adocs/data/S082_recipe.sh`, and not a
recipe. That script's pre-registered reading, 2026-10-21, chose **leaf `qs`,
46 rows a game** (`adocs/data/S082_compare.log`); the corpus size and node
budget are S083's. The pool it read was not that one command: a power cut
stopped it at 122748 games, and a 27252-game top-up from the same binary
completed it, joined by `S082_recipe.sh merge` (DEC-296). The fixed validation
set every later fit holds out is the split above,
`.tuning/s082/pool.tsv.<view>.validation`, its digests in S082's record and a
copy in the owner's archive (DEC-235).

Since S286, which relanded S099's correction, each `datagen` worker carries its
own pawn correction table, cleared before every game as `ucinewgame` clears the
engine's, so the games are played by the search a match plays. A corpus written
before S286 was played without one, unless it was written while S099's own
landing stood (`8758622` to its revert `5a04ffa`).

**Since S126 the corpus the shipping weights descend from is S122's corpus
under the laws, filtered**: chesso's own self-play at 100000 nodes a move
(`datagen --leaf root,qs,pv --games 150000 --seed 2026500349` at `7fe9f89`,
2026-11-04), its qs leaves at 46 rows a game with 12000 games held out (split
seed 20261102), 137991 games; less DEC-373's 373 games, 137618 games and
6290136 rows; less the 4902 games the harness's adjudication would score
differently (DEC-381 (4), DEC-387 (1)), 225439 rows: 132716 games, 6064697 rows
(`.tuning/s126/l2/corpus/corpus.tsv`, sha256 `8edc7167...`,
`adocs/data/S126_l2_filter.txt`). Fitted by `tools/tuner` built at `f75e546`
(sha256 `1b42bef6...`), Adam at lr 1 with `--hold-levels`, K 1.3083 fitted once
at the parent's constants and held, `LAZY_EVAL_MARGIN` 275 then 300 by DEC-344
(4)'s fixed point, best epoch 3800, mop-up frozen at its shipped weights
(DEC-387 (2)); chosen over a `--lambda 0.5` trial by `S126_refit.sh select` and
guarded on 12000 fresh games, seeds 2027140000 on (DEC-387 (5)). S126's step
file and `adocs/data/S126_refit.sh` have every command, seed and count. The
paragraph below is the corpus the weights before S126 descend from.

**From S083 until S126 the corpus the shipping weights descended from was
S082's pool's training side**: 137998 games of chesso's own self-play at 100000 nodes a move
(S082's two `datagen --leaf root,qs,pv` runs, seeds 20261013 and 2026102000,
`adocs/data/S082_pool.log`), the qs leaves sampled at 46 rows a game,
undeduplicated -- 6226944 rows from 137994 of the games,
`tools/corpus_split.py sample --rows 6226944 --per-game 46 --seed 1` with
S082's fixed validation set's three views held out -- fitted with S082's
compare settings, held-out L 0.071838 against the weights before it 0.072864,
and the queen re-anchored by `.tuning/reanchor.py` before the paste (DEC-059's
form, DEC-307). S083's step file has every command, seed and count, and
`adocs/data/S083_corpus.sh` the stages. The paragraphs below are the corpus the
weights before S083 descend from, which S083's curve and its SPRT measured
against.

**The corpus the weights before S083 descend from is
`.tuning/selfplay_v2.tsv`**, S065's, made before S082 by

```bash
build/tools/datagen --out .tuning/selfplay_v2.tsv \
    --games 120000 --nodes 100000 --threads 12 --seed 20260814 \
    --allow-tactical 1
```

which `datagen` refuses since S082, the flag having been retired with its
clause; its rows are the ones `--leaf root` writes now, less the three columns
S082 added. The run's own log, rather than a comment here:

```
datagen: 120000 games, 100000 nodes per move, 12 threads, seed 20260814, quiet-limit 1000, allow-tactical 1
120000 games, 11003693 positions written to .tuning/selfplay_v2.tsv
filter: 13759085 considered, 11003693 recorded; skipped in-check 957698, tactical best move 0, mate 0, score past 1000 1205452
```

11003693 positions from 120000 games, 715409623 bytes, generated 2026-08-14
between 01:05:11 and 08:13:32 — **7 h 08 m** on 12 threads, 4.669 games/s and
428.2 positions/s, 91.70 positions per game, 65.0 bytes per row. Faster per game
and slightly thinner per game than the 600-game smoke run below, which is the
figure the size was extrapolated from. `tactical best move 0` is
`--allow-tactical 1` doing its job: the clause is switched off, so it rejects
nothing and the counter has nothing to count. S065, DEC-055.

`.tuning/selfplay_v1.tsv` was S028's corpus — 1490839 positions from 20000 games
at seed 20260810, under the old filter — and it **does not exist on this
machine**: `.tuning/` is gitignored, the work moved machines at DEC-049, and the
engine that generated it is seven steps behind the one that generated v2, so it
is not regenerable identically either.

`datagen` writes `fen result score phase game ply distance`, one line per
position, since S082; `fen result score phase` before it. `result` is the
game's outcome from White's point of view and `score` the search's score for
the **sampled** position, White relative, so a row keeps one perspective
whoever moves at its FEN — the tuner turns its White-relative model into the
side to move's by the FEN's own side to move. `phase` is `game_phase()` of the
position the FEN names. `game` numbers the game inside the run, the same number
in every leaf's file (worker `i` of `T` plays games `i`, `i + T`, `i + 2T`
...); `ply` is the sampled position's half-move, `2 * (fullmove - 1) + (black
to move)`; `distance` is how many plies past it the FEN stands. The tuner reads
the first four and `ply`, and `tools/corpus_split.py` reads `game`. Openings
are 8 uniform random plies, discarded if the game is already over there, or if
the search found a mate or scored the position past `--opening-limit`; games
are adjudicated once one side holds `--resign-score` for `--resign-plies`.

**What ends a game**, S331, `terminal_result()` in `tools/datagen_rules.hpp`:
mate, scored 1 or 0; stalemate, insufficient material, the fifty-move rule or
the **third occurrence** of a position, scored 0.5; adjudication, scored for the
side that held the margin; or `--max-plies`, scored 0.5 unless the rules end
the game on the position the last move reached. The repetition test is
`classify_repetition()` with every earlier entry treated as before the root
(`history.size`), so only a third occurrence draws: the
search's rule for a position from before its root since S207 (DEC-173), the
occurrence FIDE 9.2 lets a player claim, and fastchess's `Draw by 3-fold
repetition`. **Until S331 the second occurrence ended the game**, drawn, by
`is_position_repeated()`, and an opening whose last position had occurred
before was discarded. From S207 on the search no longer read one earlier
occurrence as a draw, so a game could repeat a position once and be scored a
draw there that the laws do not give. Every corpus written before S331 was
generated under that rule, S082's, S083's and S122's among them;
`adocs/data/S331_measure.sh` reads how many games and labels it changed, and
every run prints the same figures for its own games (the `repetition:` line
below).

**Since S352 the rules are read in the laws' order**: no legal move first --
mate or stalemate, which FIDE 5.1.1 and 5.2.1 end the game on at once and 9.6.2
puts above the move-count rule -- then insufficient material, a dead position
under 5.2.2, then the fifty-move rule, then the repetition. **Until S352 the
clock was read first**, so a game whose mating move took the halfmove clock to
100 was scored 0.5, though the search plays that mate for the win (S162;
`2026-12-01_adversarial-F06`). Every corpus before S352 was written under that
order. No corpus keeps its games' final positions, so the games it touched
cannot be listed; `adocs/data/S352_count.py` bounds them from a corpus's root
leaf and `--games-out` file, and `adocs/data/S352_compare.sh` shows on a fixed
seed that the two orders play the same games and differ only in those labels.
The clock stays ahead of the repetition so that the `repetition:` line keeps
S331's meaning; the laws rank neither draw above the other.

**Since S357 the position a game stops on at `--max-plies` is read.** The
game loop is `play_game()` in `tools/datagen_rules.hpp`, the search passed in,
so `tests/test_datagen.cpp` drives it. It reads each position before its move,
and until S357 it stopped at the cap after the last move without reading the
position that move reached, so a mate there was scored 0.5. That position is
now read by `terminal_result()` before the cap's draw is given: a mate is
scored for the side that gave it, anything else the rules end the game on is
their 0.5, and a position they do not end is the cap's 0.5. The `repetition:`
line and `--games-out`'s recurrence column are not told of that position, so
the positions they count are the ones they counted before; the line's won and
lost counts follow the corrected result of a game that recurred and stopped on
a mate at the cap. Every corpus before S357 was written without that read;
`adocs/data/S357_count.py` counts, from a run's log and `--games-out` file, the
games that stopped at the cap, the upper bound on those scored 0.5 on a mate:
397 of S122's 150000 (`adocs/data/S357_count.txt`). No row is marked as the
position a game stopped on, and a stop position with no legal move is never a
row: the cap asks no search there, so no root row, and the walks refuse it
(`rules_decide()` in `src/leaf_walk.cpp`), so no `qs` or `pv` row. So the
script reports the bound and not the mates.

**Which position a row names is `--leaf`'s choice**, S082:

| `--leaf` | the row's FEN |
|---|---|
| `root` | the position the game reached — every corpus before S082 |
| `qs`, the default | the leaf quiescence resolves the sampled position to, a function of its FEN alone |
| `pv` | the last completed iteration's principal variation played out, its end resolved as `qs` resolves a position |

Several kinds, comma separated, write `--out` with each kind appended —
`pool.tsv.root`, `pool.tsv.qs`, `pool.tsv.pv` — from the same games and the same
sampled positions: the pool a recipe is chosen from offline, each file a corpus
the tuner reads as it is.

**The walk is `src/leaf_walk.cpp`**, which `datagen` and the tests link and no
engine binary does; its header carries every policy. From the sampled position,
`quiescence()` runs at the widest window on a table of the walk's own, cleared
for every call; the move it chose is read from the exact entry the call's own
root stored; the walk plays that move and asks again, one fresh call a ply,
until quiescence stands pat — no capture or promotion it searches beats the
static score. That position is the leaf. Nothing about what quiescence does
changes, and the walk carries no copy of its move set: the line is
quiescence's own. A leaf the walk refuses is not written, and is counted:

| refused as | when |
|---|---|
| terminal | the line reached a position the rules decide as the search sees it from the sampled position — mate, stalemate, insufficient material, the fifty-move rule, or a repetition `classify_repetition()` calls a draw with the sampled position as root: one inside the line, or a third occurrence. `evaluate()` is never the last word there. A single occurrence before the root is not terminal: the search goes on searching that position, so refusing it would drop a real leaf for the game's history. A policy outcome, counted and never a sign of a broken walk |
| truncated | `MAX_QSEARCH_DEPTH` plies walked, quiescence's own horizon, without a position it stands pat at. A leaf reached by exhausting the bound is not quiet |
| aborted | one call searched `LEAF_WALK_NODE_CAP` nodes, a million |
| uncertified | the call's root entry was not exact, or named a move the generator does not produce here, or quiescence stood pat in check or on a number other than `evaluate()`'s; or a PV move the generator does not produce. None is reachable on a cleared table at the widest window, and each is refused rather than assumed |

A promotion to a queen that takes nothing is in quiescence's move set (S131),
so the walk plays it like a capture; the three underpromotions that take
nothing are not, and do not make a position unquiet. The PV walked is the last
**completed** iteration's: the move the game plays may be an aborted
iteration's (`run_search()`), but an aborted line is never walked, and a search
that completed no iteration writes no row at all.

**Three independent clauses decide whether a sampled position is written**,
each read at the position the game stands on, and every run prints what each
one cost:

| clause | flag | default |
|---|---|---|
| the side to move is not in check | none, always applied | — |
| the search found no mate | none, always applied | — |
| `abs(score) < --quiet-limit` | `--quiet-limit N` | 1000 |

Until S082 a fourth dropped a position whose search-chosen move was a capture
or a promotion — `--allow-tactical` from DEC-055 on, which S065 ran at 1, so
`selfplay_v2.tsv` already admitted those rows and labelled them as if they were
quiet. The clause rested on the claim that the root might not be quiet; DEC-055
had already found quiescence evaluating exactly those positions at the top of
every node. The row names a quiet position now whatever the root was, so the
clause and its flag are retired rather than kept switched off, and
`--allow-tactical` is refused as an unknown option. The decisions behind the
other three are in `adocs/plan_done/S065_corpus_regen_loosened_filter.md`.

The closing lines of a run, in this shape — S082's smoke and pool runs record
the first figures:

```
filter: <n> considered, <n> passed; skipped in-check <n>, mate <n>, score past 1000 <n>; no completed iteration <n>
leaf qs: <rows> rows from <games> games written to <file>, <x> a game; the leaf differs from the root on <n> (<p> %), <d> plies on average
leaf qs: not written of <n> passed: terminal <n> (<p> %) truncated <n> (<p> %) aborted <n> (<p> %) uncertified <n> (<p> %)
coverage qs, rows by the written position's phase and the sampled position's |score|
  phase              <50       <150       <300       <600       rest
      0 to  4        ...
walk: <n> nodes, <p> % of the <n> the games' searches spent
repetition: <n> games reached a position that had occurred before, which drew a game until S331; <n> of them ended other than drawn, <n> won by White and <n> lost; <n> positions passed in them, a root row each, <n> before the first recurrence; <n> openings ended on one, discarded until S331
```

Each `filter` figure is the number of positions that would have been written but
for that one clause — a position failing two clauses is in neither count — and
`no completed iteration` is what a budget too small for depth 1 would cost. Per
leaf, how often the leaf differs from the root is the share S082's accepts asks
for, and the refusal shares are what the walk declined; the `pv` line adds how
many of the plies were the line's. The coverage matrix is the print the
2026-09-27 tuning comparison kept (DEC-237): counts, never a resampling. The
`walk` line is what the leaves cost, in nodes against the games' own.

The `repetition` line, S331, is what the rule before S331 would have changed
in this run's games. A game counts once a position on the board had occurred
before in it, after its opening -- where the old rule ended it, drawn -- and
the line says how many of those ended 1 or 0 instead. Its rows are the
positions that passed the filter in those games, a root row each, and the
ones sampled before the game's first recurrence are the rows the old rule
would have written, labelled 0.5. A game whose opening ended on a recurrence
is counted apart: the old rule discarded that opening and played another. A
game is a function of its opening at a node budget -- the table and the
correction history are cleared per game and the random draws are the
opening's -- so up to its first recurrence it is the game the old rule
played; S331's premise check (`adocs/data/S331_measure.sh premise`) found
the old datagen's rows equal to the new one's before each first recurrence,
over all three leaves.

`--games-out FILE`, S331, writes one line a game, five tab-separated columns,
under the same lock as the game's rows: the game's number, its result as its
rows carry it, the ply of its first position after the opening, the ply of
its first recurrence or -1, and the ply it ended on, each counted as the
rows' `ply` column counts. A row is before its game's first recurrence when
its `ply` is below the fourth column, which is how S331's reading splits the
rows. Nothing is written there unless it is named; a failed write to it fails
the run as a failed row write does.

**The exit status says whether the files hold what those lines count.**
`datagen` exits 1, after printing them, when a write or a flush to an output
file failed -- every worker stops at its next game -- or when fewer games were
played than `--games` booked, a worker having stopped at its attempt cap; each
case adds a `datagen: FAILED` line. Until S082's phase 2 both exited 0, the
counts describing rows the files did not hold (`tests/test_datagen_exit.sh`).

Both programs default to every hardware thread, 12 here — DEC-050. **Rate on
this machine** before S082, 12 threads, 100000 nodes per move,
`--allow-tactical 1`: 600 games in 143.93 s, 56304 positions — 4.169 games/s,
391.2 positions/s, 93.84 positions per game, 64.15 bytes per row. Under the old
filter, 73.3 positions per game. 100000 nodes reaches depth 4 to 6 in a
middlegame. The Apple three-thread figure it replaces was 200 games in 61 s and
about 77 positions per game, and DEC-049 says that one does not carry. With
the walks, S082's smoke run (`adocs/data/S082_recipe.sh smoke`) is the figure
to budget from.

### The fixed validation set, and a corpus fitted against it

S082, DEC-259. Every fit and screen from S082 on reads its held-out error on one
set built once, so two corpora — or a fit with a term and one without — are
compared on the same rows. A split of each corpus could not do that: a
different corpus is a different held-out set (DEC-055).

`tools/corpus_split.py split` holds out whole games, chosen before anything is
sampled: the game numbers of every file named are pooled and shuffled under
`--seed`, the first `--validation-games` are the validation side, and each file
becomes `FILE.validation` — every row of those games — and `FILE.train`, in the
order `datagen` wrote them. No game is on both sides by construction, and the
written files are read back to show it. It prints the seed, the held-out game
list's sha256 and each output's rows, games and sha256; the step that builds
the set records them, and refuses to overwrite an existing file.

`tools/corpus_split.py sample` makes one corpus from a `.train` file: games in
an order shuffled under `--seed`, every row standing on a position some
`--validation` file holds dropped, then at most `--per-game` rows of each game
(0 for every row), chosen under the same seed and kept in their order, until
exactly `--rows` are written. A pool too small is refused, never answered with
fewer rows. Name every view of the set a fit will be read on: a position on
both sides measures recall, not generalisation.

`tuner --holdout FILE` fits on every row of `--data` and reads every held-out
figure — the start, each report, the best, the emitted header's `split` line —
on `FILE`, loaded and checked against `evaluate()` exactly as the corpus is;
`--validation` and `--seed` go unused. **It refuses a corpus that stands on any
position `FILE` holds**, counted by `tuner_split::shared_positions()` over the
FEN's first four fields — placement, side to move, castling, en passant — so
the same position at other clocks counts. K is still fitted on the training
rows. Without `--holdout` the by-game split below is the held-out set, as
before.

The set is too large for the tree (`tools/gate.sh` refuses a file over 20 MB):
it lives under `.tuning/`, goes to the owner's archive with a `.sha256` beside
it (DEC-235), and is named everywhere by its digest.

### S126's refit, stage by stage

`adocs/data/S126_refit.sh STAGE` (DEC-371, DEC-373) runs the refit of every
shipped constant in stages the coordinator launches detached. Every stage ends
on one marker line as its last action: `S126-<STAGE>-DONE [what]`,
`S126-<STAGE>-FAILED <reason>`, or `S126-<STAGE>-STOPPED <which stop>` for a
pre-registered stop, the coordinator's. It runs from any checkout: its files are
under the main checkout's `.tuning/` (found through git's common directory;
`TUNING` overrides), under `s126/` -- `SAMPLE_OUT`, `DEC373_OUT`, `CORPUS_OUT`,
`PRE_OUT`, `MAIN_FIT`, `FIT_OUT`, `GUARD_OUT` and `SELECT_OUT` override each
directory -- and no stage writes over an output it finds. Since S126's restart
(2026-12-03, DEC-381 (4), DEC-387) every stage after `l2` reads and writes under
`s126/l2/`: `CORPUS_OUT` `s126/l2/corpus`, `PRE_OUT` `s126/l2/pre`, `FIT_OUT` and
`MAIN_FIT` `s126/l2/fit`, a trial `s126/l2/trial_<name>`, `SAMPLE_OUT`
`s126/l2/sample`, `SELECT_OUT` `s126/l2/select`. The header is the
pre-registration.

| stage | what it does | needs |
|---|---|---|
| `seeds` | the sample's seed range against every datagen settings line under `.tuning/` and `adocs/data/`, and the ranges reserved by `S122_corpus.sh`, `S331_measure.sh`, S352's compare (from `adocs/data/S352_compare.txt`'s command lines) and the guard games themselves; writes nothing | |
| `sample` | 12000 games of HEAD's `datagen` at S122's corpus's settings, `--leaf qs`, seed 2027140000, into `s126/l2/sample/` (DEC-387 (5); the first sample, seed 2027126000 in `s126/sample/`, stays reserved and bound to the first candidate) | `DATAGEN=<build>/tools/datagen` |
| `filter` | `adocs/data/S126_filter.py`: S122's `corpus.tsv` less the rows of DEC-373's 406 games, into `s126/corpus/` (`DEC373_OUT`) | |
| `l2` | `adocs/data/S126_l2_filter.py` (DEC-381 (4)): DEC-373's corpus, the fixed set's qs view and S122's side sample's band rows, each less the games rule H scores differently, three new files into `s126/l2/corpus/`; the corpus's record names the second as the `holdout` | `POOL_GAMES`, `SIDE_GAMES`: two `adocs/data/S126_phase5.py games` files |
| `audit` | `feature_audit --free` the refit's free names (DEC-371 (2) with `king_safety.attackers` frozen, DEC-376 (1)), judged by `adocs/data/S126_audit_check.py`: 1131 columns, rank 1084, nullity 47 | `BUILD` |
| `k` | K at HEAD's constants on the filtered corpus, the refit's mask, `--hold-levels --margin 275 --epochs 0`; first the same without `--hold-levels`, which must be refused | `TUNE_BUILD` |
| `ties` | `adocs/data/S126_ties.py` over the audit's support lines | `audit` |
| `ksr2` | `adocs/data/S126_ks_r2.cpp` built against `BUILD`'s trace library: the linear five's R^2 on the curve's columns | `BUILD` |
| `precheck` | the four readings held to their inputs as `fit` holds them, and nothing else; strict even under `SMOKE=1` | the four above, `TUNE_BUILD` |
| `fit` | the refit, its margin's fixed point and its readings | all four above, `TUNE_BUILD` |
| `guard` | DEC-371 (1)'s side reading on the guard games, S122's side sample beside it, into `FIT_OUT/guard`; on `l2`'s corpus every set less its own H games (the guard games' by `S126_phase5.py games --view qs --order s352` and `adocs/data/S126_l2_sample.py`), only the second sample read, and a fit the feasibility check alone stopped read when the check passes it now (DEC-387). The second sample (seed 2027140000) is read on these labels only, for the fit `s126/l2/select/select.txt` itself chose, every fit of these labels among its candidates and its `files` line carrying the candidate's digests; its read record `s126/l2/sample/reads.txt` names one fit, another refused, a re-read of the same fit stated in its reading | `sample`, `fit`, `select`, python-chess (`CHESS_PYTHON`) |
| `guard-record` | the second sample's read record, once, from a reading taken before the stage kept one; refused when a record exists | a guard reading |
| `select` | DEC-380 (4) under DEC-381 (4): `CANDIDATES` (fit or trial directories, finished or stopped by the feasibility check alone), each through `feasible` at HEAD, the ones it passes read on S122's side sample less H's games and rows on a training position, `S126_phase3_rows` and `S126_phase3.py scale`: the largest gain with each vector at its own K per phase bucket is chosen; into `s126/l2/select/` | `l2`, `k`, `TUNE_BUILD` |
| `feasible <candidate>` | DEC-380: whether the engine can be built with a candidate, every weight-reading `static_assert` checked without building the engine; `fit` runs it before `candidate.txt` | a C++ compiler (`FEASIBLE_CXX`, default `c++`) |

**The engine every stage reads is HEAD's, checked, never built.** `sample` takes
the datagen of a Release build; the others `BUILD` (default `build/`, Release)
and `TUNE_BUILD` (default `build-tune/`, the tune build, which `--margin` needs).
Each is refused unless its `src/chesso` answers `id name Chesso <sha> ...` with
no `-dirty` (and ` tune` exactly when the tune build is wanted), `<sha>`'s
`src/`, `tools/`, `tests/` and build files are HEAD's, `chesso bench` prints
HEAD's `Bench:` line (`tools/gate.sh`'s rule for a parent), and each binary read
is no older than the library it links. `sample` also refuses unless S122's
corpus log's command line is the expected one and `tools/datagen.cpp` is the
corpus's build's byte for byte, so every option and default is the corpus's;
it freezes the datagen into its output with its sha256, records HEAD, the
stamp, the bench, the invocation, the command and the start time, and its log
ends `S126-SAMPLE-RUN-DONE`. `fit` freezes the tuner, `margin_census` and the
test binary into `FIT_OUT/bin/`, and runs the two cases "the fit copies the
ties before it holds the levels" and "the fit holds the eight mobility levels
still under --hold-levels" from that test binary, built from the tuner's own
tree, before any fit.

**The filter** (`adocs/data/S126_filter.py`, DEC-373 (2)) reads S122's
`prepared.txt` for the corpus's path, sha256 and row count and the fixed set's
qs view, and checks both files by digest first. It drops by game id the 9 games
of `adocs/data/S352_count.txt`'s `--ids` block and every game scored 0.5 whose
end ply less its first is 400 or more, `S352_count.py`'s rule, refusing unless
the counts are 9 and 397; writes `corpus.tsv` through a `.tmp`, `ids.tsv` (id,
reason, result, rows removed, rows in the fixed set) and `filter.txt` (both
sha256, rows and games before and after, rows by reason, what the fixed set
holds of the 406). The fixed set is read and not touched (DEC-373 (3)).

**The tie list** (`adocs/data/S126_ties.py`, DEC-376 (2)) is every tie that ships
and nothing else: S121's four queen ties (26 and 27 to 25, both halves) and
S125's `phalanx` 5 to 4 (both halves). It enumerates them from the families'
own records -- S121's mask 5 block in `adocs/data/S121_screen_reading.txt` and
every backticked tie line in `adocs/plan_done/` and `adocs/data/` -- and refuses
if the records name a tie it does not carry; S124's `endgame_scale 11 10` is
named and held by the freeze, its group frozen at F. Each tie is then read under
its own step's rule, `adocs/data/S121_screen.py` and `adocs/data/S125_screen.py`
`ties` imported and run over the audit's support lines (a half of a cell
supported from 1000 games, an unsupported one tied to the nearest supported
cell); a shipped tie the rule no longer names stays, one the rule anchors
elsewhere, or a free cell under 1000 games no shipped tie covers, is refused.
`S126_ties.py --check FILE` holds a list to exactly that set, and `fit` refuses
any other.

**The R^2 reading** (`adocs/data/S126_ks_r2.cpp`) builds `feature_audit`'s design
(`tools/audit_design.hpp`) at HEAD's weights, the curve linearised each side at
its own x, over every corpus row, and regresses each of the linear five --
king_safety's four attacker counts and its zone attacks, each half -- on the
curve's 22 free columns and an intercept, from moments summed in long double,
centred and scaled, printing beside each the one curve column that explains
most alone. It prints every R^2 and `rule pass`, exit 0, or `rule STOP` at 0.99
or more, exit 3 (DEC-371 (14)). The stage stops on that STOP unless the freeze
list holds `king_safety.attackers`, which freezes the five: then the readings
stay in the record and it passes on the freeze (DEC-376 (1)). It reads the five
alone, never the group's shield and file columns.

**The fit** refuses unless the audit's pass, K, the tie list and the R^2 pass are
recorded on the filtered corpus's sha256 and bound to what they must have been
read with: the audit's record names this script's free names and freeze list,
K's command its freeze list and margin 275, the tie list is byte for byte what
`S126_ties.py` writes from the audit's report now, the R^2 record names the
current `S126_ks_r2.cpp`'s sha256 and the freeze list, and each reading was taken
on a clean build whose `src/` and `tools/` are those of the commit the fit's
tuner was built at; each failure is named (`precheck` runs these alone).
Since S126's phase 3 the audit's clause runs `adocs/data/S126_audit_check.py` on
the audit's report itself, not a stored `check.txt`. It fits
`--only all --freeze <the 73 and king_safety.attackers>
--hold-levels --tie <the list> --k <K> --margin <m> --optimiser adam --lr 1
--lambda 0 --epochs 20000 --report 100 --patience 20 --threads 12` against the
fixed set's qs view, or the file the corpus's record names as its `holdout` (the
fixed set's qs view less rule H's games, `l2`), the fixed file then read beside it
at the decided round into `gain_fixed_whole.txt`, deciding nothing. A stop on the
cap is run again at 80000 (`ESCALATE_EPOCHS`)
from the same start; a stop there is `STOPPED`. `margin_census` at the fit's
vector and `adocs/data/S122_screen.py margin-read` give DEC-344 (4)'s next
margin, never below 275 (DEC-371 (6)), every round at the one K the `k` stage
fitted (DEC-376 (3)); three rounds that do not settle are `STOPPED`. The
tuner's lines go to the console as they come -- the start's losses, every
report's (a new best marked `*`), the stop and the best -- and whole to the
fit's log. `movement` also lists every input of the curve's two halves, start
and candidate. At the decided round
`adocs/data/S126_refit.py movement` reads every group's L2, largest move and
columns moved by 1 or more against the start and the five piece values; a free
group zeroed, or the clamp share past 1.0 % (`S122_screen.py clamp`), is
`STOPPED`; the fixed set's gain at the rounded vector is read by game
(`margin_census --games`, `S126_refit.py gain`). `decided.txt` names the decided
round's margin and directory. Then `feasible`'s check
(below) on the decided header, into `FIT_OUT/feasible.txt`: a candidate past
one of the engine's overflow proofs is `S126-FIT-STOPPED the engine cannot hold
the candidate: <bound> <value> over <limit>; ...` (DEC-380); the stage also
refuses to start unless the check passes HEAD's own constants. `candidate.txt` names the
header, vector, margin, K, rounds and gain, and `fit.done` follows it; both are
written only once every stop and failure check has passed. `FIT_EPOCHS`, `ESCALATE_EPOCHS` and
`FIT_THREADS` other than 20000, 80000 and 12 are refused without `SMOKE=1`.

**A trial fit** (S126's phase 3): `TRIAL=<name> TRIAL_ARGS="<option> <value>"
adocs/data/S126_refit.sh fit` runs this stage as the fit ran, every reading before
it held the same way, with one tuner option and its value added after the fit's
own -- the tuner takes the last of a repeated option, so `--lambda 0.5` replaces
`--lambda 0` -- into `FIT_OUT`, by default `s126/l2/trial_<name>`, starting at the
margin `MAIN_FIT`'s fit decided (default `s126/l2/fit`), never below 275 -- a fit
that finished (`fit.done`) or that the feasibility check alone stopped
(`decided.txt`, and `feasible.txt` ending `feasible  over: ...`);
its margin rounds, escalation, stops and readings are the fit's. Refused before
anything is written: `TRIAL_ARGS` without `TRIAL`, a name outside `[a-z0-9_]`,
anything but one option and its value, an option the frozen tuner's usage does
not name, one that sets the fit's frame (`--data`, `--holdout`, `--only`,
`--freeze`, `--tie`, `--hold-levels`, `--k`, `--margin`, `--epochs`, `--report`,
`--patience`, `--threads`, `--out`, `--vector`, `--validation`, `--seed`), a
`FIT_OUT` equal to `MAIN_FIT`, and a `MAIN_FIT` neither finished nor stopped by
the feasibility check alone. Under
`--lambda` above 0 the tuner's `validation` column is the blended target's and the
checkpoint and the stop read its `wdl` column, the held-out error against the
result; `S126_refit.py fit-read` prints that pair too. A trial is read against the
candidate by `adocs/data/S126_phase3_rows.cpp` (`--a` the candidate's vector, `--b`
the trial's) and `adocs/data/S126_phase3.py scale` on S122's side sample, the rule
in the step file's "Phase 3".

**What the engine can hold** (DEC-380, S126's phase 4): `adocs/data/S126_refit.sh
feasible <candidate>`, the candidate a fit's or a trial's directory (the header its
`candidate.txt` names, held to its sha256), a decided fit's directory (its
`fit.hpp`) or a header. It builds nothing and takes about ten seconds on one
thread. It prints the screens' readers as they stand -- `adocs/data/S101_screen.py
headroom` (mobility's packed sum with the threats), `S123_screen.py headroom` and
`S125_screen.py headroom` (stage one with S123's, then S123's and S125's,
families) and `S122_screen.py headroom` (king safety's packed sum and the curve's
x) -- then `adocs/data/S126_refit.py bounds --terms`, every weight-reading
`static_assert` with its bound's arithmetic by array, and then asks the compiler:
HEAD's `src/` (`git archive`) in a scratch directory, the candidate applied by
`.tuning/apply_fit.py`, `src/evaluation.cpp` (which includes
`src/eval_tables.hpp`) compiled `-fsyntax-only -Wall -Wextra -Werror` plain,
with `CHESSO_TUNE`, with `CHESSO_TRACE` and with both, about a second each. The
compiler decides; the readers cover four of the eight asserts and miss
`psqt_fits_packed`, the scale factors' range, mop-up's share of
`stage_one_with_mopup`, the factor's int32 numerator and S102's outposts and
space in stage one, which `bounds` and the compile carry. All three must agree --
`bounds`' failing set the compiler's, its value the compiler's reduced comparison
where one is printed, S101's refusal with mobility's, S125's with stage one's,
S122's with king safety's or the curve's -- or the stage is `FAILED` as broken,
as it is on a compile error that is no `static_assert`. It ends `S126-FEASIBLE-DONE
pass` or `S126-FEASIBLE-STOPPED <bound> <value> over <limit>; ...`, writes nothing
but `FEASIBLE_OUT` when given (never over a file), and `FEASIBLE_CXX` names the
compiler. `bounds` holds the constants written inside the source's functions to
their text and refuses when the source's arithmetic has moved. The forms every
reader repeats are S368's, "What the four packed-sum proofs read, since S368"
below.

**The guard reading** lives with the fit or trial it reads, `FIT_OUT/guard`
(`FIT_OUT=<a trial's directory> adocs/data/S126_refit.sh guard` for a trial;
a `GUARD_OUT` set anywhere else is refused), and refuses a candidate `feasible`
does not pass. It splits the guard games at |column 3| < 1000 as S122's side
sample was split and reads every set on **DEC-379 (1)'s population, fixed before
any of it is read**: rows not on a training position, each set -- the guard
games, S122's side sample and the fixed set -- through `S122_screen.py
sample-prep` against the training corpus alone, the rows it keeps counted in the
reading's header. (The first reading prepared the samples against the corpus and
the fixed set's views and read the fixed set whole: phase 3 found that gap.) The
every-row figures of the three sets are read too and printed beneath, deciding
nothing. `reading.txt` opens with the candidate it read, `candidate <header>,
sha256 <sha>` and `candidate.txt <path>, sha256 <sha>`. It fits K on each set at HEAD's constants at the
candidate's margin (a zero-epoch tuner run with the tuner's own split, S122's
side reading's form), reads both vectors' losses by game, and applies DEC-371
(1)'s two conditions with `S126_refit.py guard-read`; S122's side sample is read
beside it and decides nothing. Condition 2 compares the guard games' gain with
the fixed set's gain at the fixed set's own K, fitted by the same probe on the
qs view (DEC-376 (5)); the fixed set's gain at the training K, the fit's own,
is printed beside it, every gain labelled with its K. It refuses a fit without
`fit.done`.

**`DIRTY_OK=1`** lets `audit`, `k` and `ksr2` -- never `fit` -- read on a build
whose stamp is `-dirty`, provided the tree differs from the stamp's commit in
nothing under `src/` or the build files; the files it does differ in are named
on the stage's build line and in its record. **`SMOKE=1`** is for a smoke and nothing else: `PRE_OUT`, `FIT_OUT` and `GUARD_OUT`
must lie under `.tuning/coord/`, and it accepts a `-dirty` stamp, a reading
before the fit that does not pass, and the epochs and threads overridden; every
acceptance is printed. `NICE` sets every stage's own processes' niceness and
`TASKSET_CPUS` pins `feature_audit`, which runs a thread per hardware thread,
and the other readings, for a reading that shares the machine; `FIT_THREADS`
sets the readings' threads.

The verdict is `adocs/data/S126_sprt.sh`: the staged paste against its HEAD,
fastchess.sh's working-tree mode, `{0, 5}` nElo at 8+0.08, Hash 16, cap 20950
rounds; `adocs/data/S126_sprt.sh estimate` is DEC-368's 1000-round estimate at
32+0.32, Hash 64, booked for H0 or no verdict. Both refuse to start while the
coordinator's bracketed pins are unfilled, refuse a tree whose `src/` differs
from HEAD's in more than `src/eval_tables.hpp`, `src/evaluation.cpp` and
`src/search_params.hpp`, hold that last to `S126_refit.py params-check` -- read as
C++ tokens, its code HEAD's but LazyEvalMargin's default and CorrHistMax's top,
which must equal the tree's `PAWN` (DEC-307 (2)), and its comments paired with
HEAD's one for one, a changed one only a block comment of
`CHESSO_SEARCH_PARAMS(X)` whose every changed sentence names the pawn -- and run
`S126_refit.py paste-check`, which holds every value the candidate header emits
to the tree and every frozen group to HEAD's, and refuse a tree whose
`LazyEvalMargin` row is not the margin the candidate header's `// margin` line
records. Since S126's phase 3 both also refuse unless the fit finished -- the
pinned candidate is the one the fit's `candidate.txt` names and `candidate.txt`
the one its `fit.done` records -- and its guard passed: the fit's sibling
`guard/reading.txt` says `guard: pass`, or the coordinator's ruling file
`guard/ruling.txt` rules on that reading as it is, its first line
`S126-GUARD-RULED DEC-<nnn>` (a decision `adocs/decisions.md` holds) and a line
`reading <sha256 of guard/reading.txt>`. Since S126's phase 4 the guard is the
pinned fit's or trial's own, `<FIT>/guard`, its reading must name the pinned
candidate (the header's sha256 and `candidate.txt`'s), and a ruling must also
carry `candidate <the pinned sha256>` and name a decision whose Tags hold both
`s126` and `guard`. No reading from before that binding is read: the main fit's
first one, at `s126/guard` beside it, belongs to a candidate that cannot be built
(DEC-380) and stays a file. `src/eval_tables.hpp` and `src/evaluation.cpp` are
held whole by `S126_refit.py src-check`: HEAD's `src/` by `git archive` into
scratch, the pinned candidate applied there by HEAD's own `.tuning/apply_fit.py`,
and the tree's two files compared with that token for token and word for word in
the comments, clang-format's layout aside -- so a code edit, a relaxed assert or a
constant the tuner does not emit (`piece_placement_reach`, `outpost_reach`,
`space_reach`, mop-up's reach, the curve's `most`) is refused, which
`paste-check`, reading values, does not do. A paste differs from that in nothing;
a comment that states a pasted value stays as HEAD wrote it. `DRY=1` runs every check and
prints `DRY-RUN-WOULD-EXEC` in place of the exec.

### Deduplicate a corpus by position

S076. `datagen` never asks whether it has written a position before, so a
position reached in two games — or repeated inside one game on the way to a
repetition draw — carries its weight once per occurrence.

```bash
build/tools/corpus_dedupe --in .tuning/selfplay_v2.tsv \
    --out .tuning/selfplay_v2_dedup.tsv
```

**With a `corpus_dedupe` built at S042 or later, that command no longer
rebuilds the file at its `--out`** (S330, 2026-11-03).
`.tuning/selfplay_v2_dedup.tsv` is the file S076's refit was taken on, and the
one the step records in `adocs/plan_done/` name by path or digest: sha256
`0a6b59b6af9f50c4360cac7c87c33250318e712250f2653eb09bcb9f0b64b69f`, 10795695
rows. A tool built at S042 (`50b1ff9`, 2026-09-12) or later writes
`cdb43ba2…`, 10795203 rows, from the same `selfplay_v2.tsv` (below), and it
truncates its `--out` path, so that command replaces the recorded file. The
tool at `a3e84e1`, S042's parent, rebuilds the recorded file byte for byte. Its
build needs no doctest, which `git archive` leaves out:

```bash
mkdir /tmp/chesso-a3e84e1
git archive a3e84e1 | tar -x -C /tmp/chesso-a3e84e1
cmake -S /tmp/chesso-a3e84e1 -B /tmp/chesso-a3e84e1/build -DCMAKE_BUILD_TYPE=Release
cmake --build /tmp/chesso-a3e84e1/build -j12 --target corpus_dedupe
/tmp/chesso-a3e84e1/build/tools/corpus_dedupe --in .tuning/selfplay_v2.tsv \
    --out .tuning/selfplay_v2_dedup.tsv
```

`adocs/data/S330_dedup_digests.sh` builds the tool by `git archive` at
`a3e84e1` and at S330's base, then at `a3e84e1` again by these commands, its
folder in a scratch directory and its kept rows to stdout, and runs each over
`selfplay_v2.tsv` read in place (sha256 `ad8c5dfe…`), the kept rows hashed as
they stream: `0a6b59b6…` from both `a3e84e1` builds, whose binaries are
byte-identical, and `cdb43ba2…` from the base
(`adocs/data/S330_dedup_digests.txt`). The archive's `CORPUS_README.md`
(DEC-183) gives the first command, with `0a6b59b6…` expected; it was written on
2026-09-11, the day before S042, when that held. The archive is not rewritten:
S330 prepared a corrected copy of the README, dated, to sit beside it as its
own file.

**Measured on `selfplay_v2.tsv` at S076, 2026-08-17:** 11003693 rows in,
10795695 distinct positions out, **207998 dropped, 1.8903 %**, in 19 s and
1.0 GB resident. The repeats were concentrated rather than spread: 10733523
positions occurred once, 35124 twice, 9585 three times, 10547 four to seven
times, 4284 eight to fifteen, 2632 sixteen or more, and one position appeared
**120** times. **A current `corpus_dedupe` drops 208490 of the same rows,
1.8947 %, and writes 10795203** (S327's run, 2026-11-03,
`adocs/data/S327_verify.txt`): 10732552 positions once, 35598 twice, 9586 three
times, 10550 four to seven times, 4285 eight to fifteen, 2632 sixteen or more,
and one still at 120. The 492 more are rows S042's key merges, below.

The key is the engine's own zobrist — `load_FEN` then `board.hash` — so the four
FEN fields it covers decide identity (placement, side to move, castling rights,
en passant square) and the halfmove clock and move number do not. It is not the
FEN text: two rows of the same position at different clocks are one position to
`evaluate()`.

The first row of a repeated position survives, byte for byte, and no label is
averaged — DEC-065, which records the averaging variant as a separate change
rather than as a better one folded in here. So the output is still exactly what
`datagen` wrote and loads anywhere the four-column format does.

`--verify` additionally holds the four hashed fields per key and counts
key-equal rows that disagree on them, which is what a 64-bit collision looks
like. It roughly doubles memory, 1.9 GB on this corpus, and at S076 reported
**0** of the 207998. Two runs over the same input were byte identical:
`0a6b59b6af9f50c4360cac7c87c33250318e712250f2653eb09bcb9f0b64b69f`.

**Since S327 the fields are the ones the key reads**: the first four fields
`generate_FEN` writes for the board `load_FEN` filled, not the row's text.
Until then they were the text, and from S042 on the key no longer read the text
as written: it takes an en passant square no pawn of the side to move attacks
as no square. So on a corpus written before S042 the text comparison counted
each row S042's key merged as a collision, a row that repeats an earlier merged
row's en passant field included, though `a3e84e1` drops that one too as a plain
duplicate. On `selfplay_v2.tsv` (sha256
`ad8c5dfe1a236af8cbf946a67692e5fbfe533c7d38b6c7468c8a8ec202d14e05`) it counted
0 at S042's parent `a3e84e1` and **503** at S327's base: 11 more than the 492
extra rows the pass has dropped since S042, and those 11 are such repeats
(`adocs/data/S327_gap.cpp`). S327 counts **0**. The kept rows are
byte-identical with and without the flag, and before and after S327. They are
no longer S076's file: since S042 the pass drops 208490 rows and writes
10795203, sha256
`cdb43ba23a090e687957015639ff211c78a582675c2c44e5a094a0f31661a5a0`, where
`a3e84e1` still drops S076's 207998 and writes `0a6b59b6…`
(`adocs/data/S327_verify.txt`).

A row that cannot be read — fewer than four fields, or a FEN that does not load
— refuses the whole pass and removes the partial output. A filter that silently
drops rows is what this tool exists to make visible.

### Re-measure the truncation-bound positions after a fit

S076. `tests/test_eval_trace.cpp` pins four positions whose smooth score --
the one the tuner descends, every taper exact in floating point -- and
`evaluate()`'s integer score part by 69/24 = 2.875, the maximum three
truncating divisions can produce, so the bound in "the smooth score is within
the truncation bound of the exact one" is asserted against positions that
reach it. **A residual belongs to the weights, not to the position**, so those
four stop qualifying every time the constants are refitted — DEC-057. Until
S276 they sat in `tests/test_eval_model.cpp`, against the mirror's float
model, which computed the same function as the smooth score.

```bash
build/tools/truncation_scan --data .tuning/selfplay_v2_dedup.tsv --min 2.8
```

Prints `difference, phase, side to move, fen` per hit and a summary line.
**Since S276 both scores come from the engine's trace** (`tools/tuner_trace.hpp`):
`score()`, the smooth one, against `exact_score()`, the engine's integer
arithmetic over the same record, which is `evaluate()` -- checked on every row,
and a row where it is not stops the scan. It reproduces the test's numbers to
six digits on whatever it is handed, because the test reads the same two
functions. Over the dedup corpus at S276: **10795695 rows, 137108 past 2.0,
105 past 2.8, 33 at 2.875**, the four pinned among the 33, in 27.9 s on an idle
machine (one run, not a timing); the 105 hit lines are byte-identical to the
mirror's tool built at `cead820` (`adocs/data/S276_truncation_scan.txt`).
**Since S124 it is the scale factor's identity check too** (DEC-350 (6)):
`exact_score()` carries the factor's integer form, so on a build whose cells are
off F a candidate cell recorded wrong, E1 without the material, the divisor 24
for 24 F or the strong side read from anything but E1 stops the scan
(`adocs/data/S124_phase1_plants.sh` builds such a build and plants each). On a
row in a cell off F the positional division is by 24 F = 3072, which loses up to
3071/3072 where 24 lost 23/24, so the maximum there is 2 x 23/24 + 3071/3072 =
2.916 while tempo is zero (DEC-350 (1)); at F, the identity every landing ships,
the factor is `taper()`'s integer and the maximum stays 2.875. **Since S102 it is the
outposts' and space's identity check too** (DEC-351 (8)): both sit in stage one's
positional pair, so on a build whose weights are off zero a cell traced into
another's index, the outposts on the mobility site or the open-files product traced
without its multiplier stops the scan (`adocs/data/S102_phase1_plants.sh`); they add
no division, so the bound is unmoved, and the scan reads no pawn table, so space's
byte in the entry is `test_evaluation`'s pawn table cases' to hold. **Since DEC-355
(2026-11-06) each row is read off its own share of S122's curve**,
`tuner_trace::curve_residual()` C: each king's T truncates (x^2 mod 2048) / 2048
in each half, and the two kings' losses, with their sign, go through king
safety's taper as `(d_mg phase + d_eg (24 - phase)) / 24`, under 1 in size and
exactly 0 at the curve's seed. The printed number, the past-2.0 count, `--min`
and the reported worst are |smooth - exact - C|, `tuner_trace::taperings_loss()`:
exactly what the taperings lost, on the 1/24 lattice, wherever stage two's clamp
does not bind, and bounded by the same where it does, against 2.875 and 2.916. A
row counts past 2.0 or `--min` only by more than 1e-6
(`tuner_trace::LATTICE_MARGIN`), so a row exactly at 69/24 is not past 2.875 by
an ulp. The summary adds the largest raw difference and the rows past their own
bound, `tuner_trace::truncation_bound()`, the one definition
`tests/test_eval_trace.cpp` reads, and the scan exits 1 on any. From S122's
landing to then the scan printed the raw difference against a flat 3.916 and
3.875 while the curve was live, and for a few hours of that day `raw - |C|`, a
lower bound on the taperings' loss only (the S124 step file, "the fast check's
three findings"). Over S083's corpus at S122's constants: 108768 past 2.0, 105
past 2.8, the worst 2.875, the largest raw difference 3.690, 0 past their own
bound; at the forced cells, 111582 past 2.0, 1 past 2.875, the worst 2.906576, 0
past their own bound (`adocs/data/S124_rebase_goldens.txt`). Before S276 the smooth
side was the mirror's `model_score_white()` and the scan took 47 s; at S076's
constants it read 135399 rows past 2.0, 99 past 2.8, **30 at 2.875**, and the
four pinned were drawn from those 30 to span the taper with both sides to
move.

`tuner` cost on the same machine, measured on a 56304-row corpus at 12 threads:
0.29 s to load, 2.22 ms per epoch, 10.9 MB resident. All three scale with rows,
and the whole corpus is held in memory. On the real 11003693-row corpus, 12
threads, machine idle: **54 s to load and fit K, 0.35 s per epoch, 1.2 GB
resident**, so 3000 epochs cost 1090.87 s. The per-epoch figure is the
game-level split's; a fully shuffled row index costs 0.76 s instead, 2.14x, for
the identical fit. The resident figure is pre-S075 and is **1.33 GB** since, for
the two target vectors and the `score` column `--lambda` needs; the rest of the
line was not re-measured. Those are the mirror's figures; since S262 the tuner
reads the trace, and "What the tuner fits" below has its own.

S065's full fit over the same corpus took **2082 s** on the same 12 threads for
the load, the K fit and 5000 epochs together — 0.42 s an epoch inclusive, against
the 0.35 s above on an idle machine, this one sharing the machine with a desktop.
Two runs at the same seed and thread count, differing only in `--epochs`, printed
identical epoch reports to six digits through epoch 5000, so the fit is
deterministic and a shorter budget traces the same curve rather than a different
one.

S065's **second** fit over the same corpus, with `--freeze tempo,piece_placement`
(DEC-057), took **2329 s** for 817 free parameters: the same K = 0.7624, held out
0.122560 → **0.118460**, best at epoch 5000. It shared the machine with compiles
and corpus scans for its first quarter, so the 247 s over the first fit is
contention rather than the freeze.

**The second fit's constants were the ones in `eval_tables.hpp`, re-anchored,
from `33aa3b4`, 2026-08-15, until S076's paste two days later.**
The first paste fired three guards and was reverted; the second fired one,
`POSITIONAL_ROOM`, and DEC-059 answered it by spending the degeneracy
`tools/tuner.cpp` documents in its header, "degenerate on purpose", rather than
by widening the guard: 432 off `#define QUEEN` and 432 onto all 128 of her
squares, which moves the evaluation by one centipawn on one of seven pinned
positions and by nothing on the other six.
`adocs/plan_done/S065_corpus_regen_loosened_filter.md` records the
transformation and both fits' guard outcomes. Six commits have changed
`src/eval_tables.hpp` since `33aa3b4`, and three of them moved a constant:
S076's refit (`77d7450`, 2026-08-17, below), S134's fold of passer bucket 5
into the pawn tables' seventh rank, the evaluation identical (`0d9faba`,
2026-10-12), and S083's refit (`01222f3`, 2026-10-25), whose constants the file
still holds on 2026-11-03. S253's, S117's and S262's (`1ec6e89`, `2900cfe`,
`bee84d8`) changed its code and comments, not a constant.

**A fitted material value only means anything together with its own tables.**
`QUEEN` read 716 in the second fit's constants, re-anchored, against the 1067
that shipped before the fit and the 1148 the fit itself produced, and none of
the three is comparable with the others. S076's paste kept 716. From S083's
paste (`01222f3`, 2026-10-25) the file read 983: S083's fit gave 710, and its
re-anchoring moved 273 onto it (DEC-307). Since S126's landing (`d011b158`) it
reads 1011, the fit's own value.
Since S275 a fit with material and psqt both free holds, per piece, the sum of
its `psqt_mg` and `psqt_eg` squares together where it started, and the define
carries any change in what the piece is worth, so a define fitted that way does
compare with the one it started from. Under `--only psqt` or `--freeze material`
only the two king sums are held: the defines are frozen and the tables carry
the change, as before.

**The SPRT decided it: +21.10 +/- 10.47 Elo, H1 accepted at LLR 2.95 over 3396
games in 02:30:12**, candidate against `a2f0065` at 10+0.2 on 12 cores. The
constants are kept. The held-out error ranked nothing and this is the figure
that decided it.

**S076 refitted the same corpus deduplicated, and those constants shipped from
`77d7450`, 2026-08-17, until S083's refit replaced them at `01222f3`,
2026-10-25.** S134's fold changed their form in between, not the evaluation.
Same settings, same seed, same freeze, `--lambda 0`; the only difference is
1.8903 % fewer rows. 1378 s, best at epoch 1600, held-out error against the game
result **0.119608 → 0.119458** over the deduplicated corpus's own held-out rows
— which is not comparable with the 0.118460 above, because a different row set
is a different number. **`fitted K = 0.7801` against 0.7595 for the same
starting constants on the full corpus**, so removing the repeats moved the
score-to-outcome scale itself by 2.7 %. The verdict: **+26.68 +/- 16.40 Elo,
nElo 34.44, H1 accepted at LLR 2.95 over 1044 games in 00:46:48** against
`a579f46`. Bias warning as always — a run that stops early stops when the
observed effect has run favourable, so the recorded claim is "not a regression
of 5 **nElo** or more, sign positive at LOS 99.93 %" rather than +26.68 — and
this run's own pair prices that bound at **3.87 logistic Elo** (`nElo 34.44`
against `Elo +26.68`, ratio 1.29).

**Refitting fires two guards, and both are answered by re-deriving rather than
by relaxing.** `adocs/data/S192_anchors.py` — `.tuning/anchors.py` until S192
moved it into the tracked data directory — recomputes the ten pinned absolute
anchors from the specification: 10 of 10 at the new weights, and the suite
asserts them as exact equalities. `build/tools/truncation_scan` re-measures the
four positions `tests/test_eval_trace.cpp` pins for the truncation bound
(`tests/test_eval_model.cpp` until S276), which
belong to the weights and not to the positions (DEC-057): S065's four fell to
between 0.08 and 1.83 under S076's constants, and the rows that reach the 2.875
maximum are where the replacements come from. Expect both on the next fit.

**S083's fit re-picked them by script, and moved where they live.** Over its
own corpus at its weights, `truncation_scan --data
.tuning/s083/curve/s0/cand_6226944_s1.tsv --min 2.8` reads 6226944 rows, 92103
past 2.0, 64 past 2.8 and 15 at 2.875 (14 distinct positions), S076's four
reading 1.875, 1.708, 2.000 and 1.500; `adocs/data/S083_truncation_pick.py
<its stdout>` takes the lowest and highest phase at the maximum and the two
nearest the thirds between, sides to move b, w, b, w -- phases 5, 11, 17 and
23 (`adocs/data/S083s_eval_only.txt`, re-run on the re-landing's tree, its hits
`adocs/data/S083r_truncation_scan.txt`'s line for line). The four live in
`tests/test_eval_trace.cpp`'s `truncation_positions` alone, and "the smooth
score is within the truncation bound" and "the trace reconstructs evaluate()
exactly" add them, mirrored, to their loops: until S083 they
were also rows of `tests/test_eval_positions.hpp`, which is
`test_tuner_gradient`'s fixture as well, and moving rows there took the
passed pawn's bucket-1 middlegame weight off every row and moved the nonlinear
group's recovery. S076's four stay in that list as coverage rows.

**The counts here were re-taken 2026-09-10 and they had drifted. S206 bisected
it: two commits moved them and neither is a defect.** `--min 2.8` over
`selfplay_v2_dedup.tsv` reads **10795695 rows, 138331 past 2.0, 105 past 2.8, 33
at 2.875** at HEAD against the **135399 / 99 / 30** S076 recorded, and each
number reproduces at its own sha. All four pinned positions are still in the
set, so nothing the suite asserts moved, and the weights did not move either:
`adocs/data/S192_anchors.py` reproduces all ten anchors at the values S076
pinned, and every non-zero entry of the model's starting vector is identical at
the two shas.

- **`21b4a21` — S085's SPSA vector — is the whole of 99 → 105 and 30 → 33**,
  because it raised `LAZY_EVAL_MARGIN` from 150 to 184. The mirror's
  `eval_model::evaluate`, the scan's smooth side until S276 (the trace's
  smooth score since, which clamps the same way), clamped the tapered
  mobility-plus-king-safety sum at that margin and
  `evaluate()` clamps the same sum at the same margin, so **wherever the clamp
  binds, both sides return the margin exactly and the taper's truncation
  residual is not there to be measured**. Raising the margin unclamps positions
  and the residual reappears, which is why the count went *up*. HEAD with the
  margin put back to 150 reads **134408 / 99 / 30** — its parent's reading, to
  the row.
- **`883c255` — S104's architecture flags — moved the 2.0 column alone, by
  −991.** `CHESSO_ARCH` defaults to `native` for `build/`, and `-march=native`
  lets GCC contract the model's `mobility[t] * params[...] + sum` into an FMA,
  which moves the model's double by an ulp. Only that column can see it: a
  residual is a multiple of 1/24, and **2.0 = 48/24 is a value rows sit exactly
  on** where 2.8 is not. The same commit built with `-ffp-contract=off` reads
  135399 again.
- **The candidate the step was opened on moves nothing.** S161's change to what
  `load_FEN` keeps (`ecd735e`) lands *after* `21b4a21`, and `21b4a21` already
  reads what HEAD reads.

**So the reading is re-taken after a refit — DEC-057 — and also whenever
`LAZY_EVAL_MARGIN` moves.** DEC-169. S039 measured retiring the shortcut and
the clamp together and read H0, so both stay and the margin with them (record
`ca578de`, revert `74d0adf`). The suite is safe
from the ulp: the bound `test_eval_trace` holds every position to is 2.875 with
1e-9 of slack against an ulp near 1e-13, and the pinned case's two clauses are
`> 2.0` and `> 2.8`, so the tightest of them keeps 0.075 between the assertion
and a rounding wobble. **The 2.0 column is the scan's, not the suite's, and
it is ulp noise wherever it is read**: the trace's smooth score sums the same
terms as the mirror's model in another order, so rows sitting on 48/24 fall on
either side of it. Measured at S276 against the mirror's tool built at
`cead820`, same corpus and day: 60996 rows print a difference of exactly
2.000000; the mirror counts 6477 of them past 2.0 and the trace 5250, which is
the whole of 138335 against 137108, while 131858 rows lie truly past it in
both and every other printed difference agrees to six decimals. The mirror's
own reading had already moved from S206's 138331 to 138335 by `cead820`, the
2.8 and 2.875 columns holding (not bisected). Read the 2.0 column as "131858
plus some of the rows on 48/24", and compare runs on the 2.8 and 2.875 columns.
`adocs/data/S206_truncation_drift.sh` re-derives all six
readings and both counterfactuals from clean worktrees, eight builds and eight
scans: **8 of 8 reproduced in 7 m 02 s** on the workstation, 2026-09-10. It is
the scans that cost, not the builds, and ccache has nothing to do with it —
the script's own `cmake` line wires no `CMAKE_CXX_COMPILER_LAUNCHER`, unlike
the four build directories above, and nine translation units build from cold
in **4.57 s** at `-j12` behind a 0.97 s configure against **45.7 s** for one
pass over 10.8 M rows. Its six readings at named shas build the scan at those
shas and are untouched by S276; its two `HEAD` readings measured the mirror at
every `HEAD` before S276 and the trace from S276 on, and
`adocs/data/README.md` records that pin beside the script. **Its `HEAD` row
expects 138331 past 2.0 and fails on that column alone**: 138335 at `cead820`
already, 137108 on the trace; the 105 and 33 it expects still hold. Its margin
counterfactual was not re-run at S276.

### Audit what a corpus contains, per feature

S100. Five evaluation terms shipped at zero and one passer bucket fitted below
the bucket beneath it, and five terms at exactly zero is a pattern rather than
five results. This is the tool that answers the corpus half of why.

```bash
build/tools/feature_audit --data .tuning/selfplay_v2_dedup.tsv --sample 200000
```

Four reports off one load, each switchable off with `--no-columns`,
`--no-identities`, `--no-occurrence`, `--no-collinearity`. **Since S276 the
load is the tuner's**: every row through `evaluate()` on the trace build
(`tools/tuner_trace.hpp`), on every hardware thread, and a corpus on which one
row's trace disagrees with `evaluate()` is refused with that row named, as the
tuner refuses it; the second line says how it went, `trace: <rows> rows,
<entries> entries; <n> differ from evaluate(), the clamp binds on <c>`. Until
S276 it was the mirror's, `tools/eval_model.hpp`'s extractors packed per row
by `tools/tuner_model.hpp`, both deleted then. **1 m 8 s** over 10.8 M rows on
12 threads at S134, most of it the load; on the trace, **50 s** at S276 (one run
on an idle machine, not a timing) and 1.96 GB resident, the tuner's figure.
`adocs/data/S100_feature_audit.txt` is the run S100 read;
`adocs/data/S134_feature_audit.txt` is the run over the folded layout;
`adocs/data/S275_feature_audit.txt` adds the gauge lines;
`adocs/data/S276_feature_audit.txt` is the first run on the trace. The three
before it were taken with the mirror's tool, at their own trees.

- **columns** traces every row again from its FEN, one game and one row at a
  time in file order, and compares the result with the row `load()` stored --
  entries, per-side entries, since S124 the two candidate cells, phase and side
  to move: **10795695 rows, 0
  disagree** at S276 (the mirror's version re-extracted its columns and read 0
  disagreements at S275). It runs the same trace `load()` runs, so it is
  not a check of what a coefficient *means* — `tests/test_eval_trace.cpp` holds
  those against the engine's per-colour counts and a hand walk, and
  `tests/test_eval_model.cpp` holds the counts against the walk and against
  hand-computed placements. What it catches is a row stored in the wrong slot,
  an offset off by one, or blocks of `load()`'s threads put back in the wrong
  order. It also counts rows whose stored `phase` column disagrees with the
  engine's phase: `load()` tapers on the phase the trace recorded and reads the
  column for its range only (`2026-09-10_adversarial-F36`), so a corpus written
  under an older `phase_value` fits on the right taper and this line says how
  many rows that was — **0** over the dedup corpus, at S275 and at S276.
- **identities** is the rank of the design the tuner descends and every exact
  linear dependency in it, over every row. Each row is the trace's coefficients
  times their taper weights times 24 -- 24 for a piece value, the phase and 24
  minus it for a tapered pair's two halves -- which is 24 times the derivative
  of the score with respect to every parameter with the stage-two clamp left
  out, as the mirror's version left it out (the tuner's gradient does not, see
  "What the tuner fits"), so every entry is an integer. A design check compares
  `x.params / 24` with the trace's smooth score on the sampled rows where the
  clamp does not bind; S275's mirror read 1.36e-12 against its own model over
  202966 rows, and the trace reads 1.36e-12 over the same 202966. **The two
  figures are not the same check**: the mirror's design and its model were
  built from the mirror's features by two separate sums, while since S276 the
  design row and `score()` read the same trace entries, so the check now
  covers the design builder's assembly -- each entry's taper weight and site --
  and not an independent model of the evaluation. What the entries mean is
  `test_eval_trace`'s and `test_eval_model`'s to check. **At S276
  every line after the design check, through the end of the collinearity
  report, is byte-identical to S275's mirror run**: the same rank, null
  directions and gauges, occurrence, tempo gap and R² figures
  (`adocs/data/S276_feature_audit.txt`). A trace carrying
  per-side entries -- S122's curve -- has its group's columns where they are
  integers: at a shared x, the curve's seed, each the one slope times sign (White's
  count less Black's); **since S124's phase 2a**, anywhere else, the design
  linearised at the weights read, the local form (`tools/audit_design.hpp`): each
  side's own slope at its own x, sign (max(x_W, 0) n_W - max(x_B, 0) n_B) a half
  times the half's taper weight, divisor / 2 = 1024 a factor common to the group's
  columns, integers wherever every side's x is one; otherwise the report says
  `not computed`. The local rank is the design's at that point, which directions
  the loss sees there. In the local form the design check sums the curve's
  columns at 1/divisor, T being of degree 2 in its weights, and a **linearisation
  check** reads every column of the sampled rows, over its scale, against the
  smooth score's central difference at h 1e-3 (rows within a centipawn of the
  clamp, or with a side's x at 0, skipped); `tests/test_audit_design.cpp` holds the
  same against the fixture positions, and the local form at the seed to the shared
  form times x;
  `X'X` is summed exactly, modulo 2^64 with every diagonal held under 2^63 in 128
  bits since the local form's curve columns reach the 10^6s (a diagonal past it is
  `not computed`, never reported); the rank is taken by Gauss-Jordan
  modulo 2^61-1, which can only understate the rank over the rationals; and a
  dependency `v` is checked exactly as `v'X'Xv == 0`, the sum over every row of
  `(x.v)^2`. It prints the columns no row touches, the dependencies the
  parameterisation has by construction, and then every dependency left over
  with its coefficients. The rank is then pinned from both sides: the modular
  rank bounds it below, and the null vectors that hold exactly, checked
  linearly independent (their rank modulo the prime equals their count), bound
  it above; it prints both bounds and the rank when they meet. **At S134, 823
  parameters: rank exactly 784, nullity 39** —
  the 32 pawn columns on ranks 1 and 8, the five material-against-table
  directions, and one per king table (one king a side, so each king table's
  columns sum to zero on every row) — and **0 further dependencies**. Run on
  the 827-parameter layout before S134 the same report found exactly four more,
  rook on the seventh and passer bucket 5 in each half, at the same rank 784
  (`adocs/data/S134_identity_before.txt`): the fold removed four dependent
  columns and nothing the tables could not express. A new term defined on a
  single rank is checked here before it is fitted. **Since S275 the report
  ends on what the fit does about the 39**: each of the seven gauges
  `tools/tuner_groups.hpp` holds (under the tuner, below) is checked null on
  every row, and the gauges with the zero columns are shown to span the whole
  null space — `32 zero columns and 7 held gauges span 39 of at most 39 null
  dimensions` over the dedup corpus. A direction the tuner does not hold reads
  `a null direction the tuner does not hold, pin it or measure it before a
  fit`: with the queen's gauge dropped from the list, the first 1 M rows read
  38 of 39. **At S123's landing, 1013 parameters, over S083's corpus with
  `--free passed_advance,passed_kings,candidate_passers`: rank exactly 966,
  nullity 47** -- the 32 dead pawn columns, S134's seven and S121's eight
  mobility levels held by the freeze -- and 0 further dependencies: the
  family's 58 columns add 58 to S121's 908, and none of them, the rank-7
  increments and slopes included, is a sum of table columns (24 s, phase 1;
  `adocs/data/S123_screen.sh`'s audit is the rule). **At S125's landing,
  1073 parameters, with `--free pawn_structure,isolated_backward,
  isolated_files,doubled_files,backward_ranks,phalanx,supported,
  weak_unopposed`: rank exactly 1026, nullity 47** -- the same 47 -- and 0
  further dependencies: the 60 columns add 60, none zero, the tables' dropped
  baseline cells keeping each from summing to its flat (DEC-331 (4)) (60 s,
  phase 1; `adocs/data/S125_screen.sh`'s audit is the rule). S125's close,
  which moved isolated pawns from backward's column to `isolated_backward`'s,
  reads the same rank and nullity and no new dependency
  (`adocs/data/S125_close_inv6.txt`).
  **At S101's landing, 1121 parameters, with `--free threat_pawn,threat_piece,
  threat_minor,hanging_piece,hanging_pawn,threat_king,threat_push`: rank exactly
  1074, nullity 47** -- the same 47 -- and 0 further dependencies: the 48 columns
  add 48, none zero, the queen having no `threat_king` cell because the rules leave
  it none (66 s, phase 1; `adocs/data/S101_screen.sh`'s audit is the rule).
  **Since S124 the design has the scale factors' columns** while every factor is at
  F: a cell's derivative is E1 w_eg / F, and times 24 with the 1/F dropped as a
  factor common to the column it is the integer E1 (24 - phase) on the rows whose
  E1 picks that cell, zero elsewhere. At F the factor's chain rule leaves every
  other column as it was; off F it moves the material and positional endgame
  columns row by row, and the report says `not computed` instead. The design check
  leaves the cells out of its sum, the factor's term being zero at F, and at a
  shared x the curve's inputs, whose group scores nothing there.
  **At S124's phase 2a, 1190 parameters, over S122's regenerated corpus with
  `--free endgame_scale`, in the local form: rank exactly 1142, nullity 48** -- the
  32 dead pawn columns, S134's seven, S121's eight held by the freeze and the
  mop-up corner pair -- and 0 further dependencies; design check 9.09e-13,
  linearisation check 1.56e-10, largest diagonal 2.6e14 (1 m 02 s,
  `adocs/data/S124_phase2_preconditions.txt`; `adocs/data/S124_screen.sh
  identity` is the rule). At the seed the curve's two constant columns are zero
  and its 22 others duplicate a linear cell; at the shipped point they do neither,
  the 24 the rank gains.
  **Since S126** a level whose every cell and square `--free` frees -- an endgame
  one only with every `endgame_scale` factor frozen at F -- is counted held by the
  tuner's projection (`--hold-levels`, under the tuner below), on a line of its own
  (`held by the tuner's projection under --free ...`), and the span line names how
  many (`, 8 mobility levels held by projection`; a report with none reads as
  before). The report ends on one more line, the same question over the free set
  alone: `the free set under --free LIST: <n> columns, rank modulo 2^61-1 <r>,
  nullity <z>; <a> zero columns, <b> gauges the tuner holds and <c> mobility levels
  its projection holds span <s> of it: ...`, the rank read on the Gram matrix
  restricted to the free columns. Its nullity bounds the free set's from above,
  the held vectors, exact and independent, from below, so `every null direction of
  the free set is a dead column or one the tuner holds` when the two meet; S126's
  refit reads it before its fit (`adocs/data/S126_audit_check.py` is the rule).
  **At S126's phase 1, 1214 parameters, over S122's regenerated corpus with the
  refit's free set (DEC-371 (2)): rank exactly 1166 of 1214, nullity 48, and the
  free set 1094 of 1141, nullity 47** -- the 32 dead pawn columns, the 7 gauges and
  the 8 levels held by projection, spanning all 47; the highest free column's R² the
  fifth passer bucket's, 0.696 (97 s at a load of 2 to 6,
  `adocs/data/S126_audit_free.txt`).
- **occurrence** reports the share of rows where each column is non-zero, whole
  corpus and by phase band. Split by band because a column can be well covered
  overall and empty in the band whose weight it is: phase 0 has `mg_weight`
  exactly 0, so a middlegame weight gets no gradient at all from those rows.
  That is not hypothetical — it is what put three passed pawn parameters out of
  reach of the whole test corpus until S100 added four positions. S123's
  family is listed cell by cell, and S125's after it. After them come the
  `support` lines, per mobility cell and half since S121, per family cell and
  half since S123 (`passer family (S123) support:`) and since S125 (`structure
  family (S125) support:`), the rows with a non-zero coefficient at a phase
  that weights the half and the games they come from, which the three
  screens' ties read. Since S124, `mop-up (S124) support:` the same way, and
  `endgame scale (S124) support:`, one line a cell, `support endgame_scale[c]
  rows N games G candidate_rows M`: the rows whose E1 at the shipped weights
  picks the cell at a phase below 24, their games, and the rows where either
  candidate is the cell, which a refit that moved E1's sign could reach.
- **collinearity** regresses each term column on the piece-square columns that
  could absorb it and prints R². The rook file features get **rook + pawn**
  columns, 128 in all, because an open file is a statement about the pawns as
  much as about the rook. Measured at S100: rook seventh and passer bucket 5 at
  **1.000000**, everything else between 0.168 and 0.621 — so the two exact
  identities were the only redundancy among the term columns. Both are gone
  since S134; the eight left read the same 0.168 to 0.621.

`--plant` is the other half, and it is a writer rather than a report:

```bash
build/tools/feature_audit --data slice.tsv --plant planted.tsv \
    --plant-group passed_pawns --no-columns --no-identities \
    --no-occurrence --no-collinearity

build/tools/tuner --data planted.tsv --out recovered.hpp \
    --threads 12 --epochs 20000 --only passed_pawns
```

It copies the corpus with the result column replaced by
`sigmoid(K * score)` at planted non-zero weights, so the labels come from a
parameter vector that is known. The score is the trace's smooth one since S276,
the score the tuner descends; until then it was the mirror's, the same function
summed by hand. A fit that cannot get it back has a defect; a fit
that can has its pipeline vouched for end to end. Every planted number is printed
into the run's own log and comes from nowhere outside this repository.

**`--plant-group` matters and is not decoration.** `--only GROUP` holds every
other parameter at what the engine ships, so a plant that moved three groups
against a fit that frees one leaves the freed group absorbing the other two — a
real disagreement with the planted vector that says nothing about the pipeline.
Plant one group, free exactly that group. `all` is for the joint fit.

What S100's four runs found: the joint fit reached **train error 0.000000** and
returned 18 of the 22 identified term parameters exactly, with every deviation
inside a documented null direction — the two seventh-rank ones above, plus the
material-against-table one the header of `tools/tuner.cpp` names in its
"degenerate on purpose" paragraph, which showed up as the pawn table uniformly 5
low against `PAWN` 5 high. `--only passed_pawns` recovers all twelve exactly,
bucket 5 included, because holding the table resolves the degeneracy.

**Two parameters could not be fitted jointly and read as values, and S134
deleted both.** Only the sums `psqt[rook][8..15] + placement[seventh]` and
`psqt[pawn][8..15] + pp[5]` were identified. Across three real fits on two
corpora, passer buckets 0 to 4 moved by at most 4 and bucket 5 moved by 39 and
changed sign twice — the ridge, not the pawns. S134 added bucket 5's mg -17 and
eg +42 to the sixteen pawn entries on squares 8..15 and rook on the seventh's 0
to the rook ones, and deleted both features (DEC-090): `evaluate()` is identical
on all 10795695 corpus rows, and `PARAM_COUNT` went 827 to 823. Measured from the
engine first, before anything was deleted: `passed_pawn_counts()` bucket 5 and
`piece_placement_counts()` rook seventh equal the signed occupancy of squares
8..15 on every row, 550880 and 1264773 rows non-zero, 0 violations
(`adocs/data/S134_engine_identity.txt`, produced by the patch beside it).

### What an emitted table says it came from

S077. The header `tuner` writes names the engine commit and the corpus by
content, not by path — `.tuning/selfplay_v2.tsv` has already meant two different
files on two machines, and S082 and S083 write two more:

```
// Fitted by tools/tuner from 200000 self-play positions.
// engine     d9fb0b2-dirty, the commit this tuner was built from
// data       .tuning/selfplay_v2_dedup.tsv
// corpus     sha256 ffdcd801ab59c58390503bfee468a5caeb71a6bb38c012904ec87675382533de
//            200000 rows, 12995744 bytes; `sha256sum` over the same file prints the same
```

The same two lines are printed to stderr before the fit starts, so a run log
carries them even when the emitted file is lost.

**Every flag that decides the answer is in the stamp** (S214,
`2026-09-10_adversarial-F35`). Below the corpus come `K`, the train and
validation errors, the seed, `--lr` and `--validation`, and then the line S214
added — `--epochs`, `--report`, `--patience` and `--threads`:

```
// seed       1, lr 1.000, validation split 0.10
// run        20 epochs max, report every 5, patience 3 reports, 4 threads
//            the emitted vector is the best reported epoch, so --report and
//            --patience choose it as much as the data does
```

Two of the four are not bookkeeping. The vector that comes out is the best of
the epochs that *reported*, and the run stops after `--patience` reports without
a new best, so the same corpus, seed and learning rate at `--report 100
--patience 20` and at `--report 1000 --patience 3` emit different constants. A
fit was not reproducible from its own stamp without them. `--epochs` is the
other way a run ends.

`--threads` is in the line for a weaker reason and it is not "so a timing can be
read": `error_range()` and `gradient()` in `tools/tuner_trace.hpp` stride their
range by the thread count and sum the per-thread partials in thread order, so
the summation order is a function of `--threads` and floating-point addition is
not associative. Measured on a 2000-row corpus at 200 epochs, 1, 4 and 8 threads
emitted byte-identical constants and the same train and validation errors to six
decimals — the constants are rounded to integers, which absorbs a last-bit
difference — but that is one small fit and not a proof of bit-identity over
11 million rows and 20000 epochs. The stamp records it rather than claiming it
does not matter.

**The hash is SHA-256 over the file's bytes, written from FIPS 180-4 in
`tools/corpus_hash.hpp`, precisely so `sha256sum` can check it** — a hash only
this binary can reproduce would not be provenance. Measured on the 706 MB
deduplicated corpus: 2.70 s here against 1.29 s for `sha256sum`, which uses the
CPU's SHA extensions, and both print
`0a6b59b6af9f50c4360cac7c87c33250318e712250f2653eb09bcb9f0b64b69f`. Against a
55 s load and 0.4 s an epoch, the stamp is under a fifth of one percent of a
fit. A corpus that cannot be hashed refuses the run rather than emitting a
table with a blank provenance line. DEC-066.

**The commit is stamped at build time, not at configure time.** `cmake
-S . -B build` runs once, so a sha captured there goes stale on the next commit
and the table would name a commit its binary was not built from.
`cmake/build_info.cmake` runs on every build through the `chesso_build_info`
target, writes `build/generated/chesso_build_info.hpp` only when a value
changes, and appends `-dirty` when `git diff --quiet HEAD` says tracked files
changed. `fastchess.sh` asks more since S256 -- untracked files count there, as
the build globs `*.cpp` -- so a tree changed only by an untracked source plays
a binary answering a clean `<sha>`, which its identity check allows. Nothing to do by hand; a rebuild after a commit picks it up
without reconfiguring. It carries the arch and the tune flag beside the commit
since S212, and the engine's `id name` is the other reader — which is why the
target sits in the top-level `CMakeLists.txt` rather than in `tools/`.
`test_build_info_freshness` covers both halves of that in the fast suite
(S228): it drives the script over a throwaway git repository, dirties a tracked
file and commits it, and asserts the stamp followed both times and that an
unchanged tree leaves the header alone — and it reads the two CMake files as
text to pin the wiring that runs the script on every build, which no run of the
script can show. Where git abbreviates to eight digits it asserts the stamp is
seven and is the name `fastchess.sh`'s `head_sha` line gives the side (S451).

Tables emitted before S077 carry no stamp — `.tuning/tuned_v2*.hpp` and
everything under `adocs/data/S075_fits/` and `S076_fits/`. They are evidence,
byte for byte what the tool wrote, and are not regenerated.

`tuner` fits 831 numbers so that a sigmoid of the evaluation predicts the game
result — Texel tuning. `piece_value[0..4]`, `psqt_mg` and `psqt_eg` are 773 of
them; mobility adds 8 at S034, and king safety 18, passed pawns 12, pawn
structure 6, piece placement 8 and tempo 2 at S027. S134 deleted passer bucket 5
and rook on the seventh, two parameters each, after folding their weights into
the tables (DEC-090): 827 until then, 823 after. S135 added four piece
placement columns, the two bad bishop and two trapped piece counts, eight
parameters: 831. S121 made mobility a table, one cell per count a piece can
have -- knight 0 to 8, bishop 0 to 13, rook 0 to 14, queen 0 to 27, 66 cells a
half where there were 4 -- so mobility is 132 and the vector 955. The count is
`tuner_layout::PARAM_COUNT` and the run prints it on its first line, with the
number the `--only` group left free beside it. It never calls the search, and
since S262 it carries no copy of the evaluation either: it fits `evaluate()`'s
own trace, checked against `evaluate()` on every row it loads ("What the tuner
fits", below). Until S262 it fitted `tools/eval_model.hpp`, `evaluate()` written
out by hand as a linear function of its constants and held to the engine by
`test_eval_model` within the truncation bound. It reports held-out error every
`--report` epochs and keeps the best one, prints a warning if the fit never
beats the constants it started from, and writes a header to paste in.

**Every number the tuner reads is read whole and in its range, or refused**
(S365, `2026-12-01_tools_methods-F09`). Until S365 `atoi` and `atof` read a
prefix or 0, so `--lambda O.5` fitted at lambda 0 and `--epochs 200x` ran 200
epochs, both exiting 0. Now a value with anything after the number, an empty
one, a space before it, a minus before a count, `nan`, `inf` or a number out of
range ends the run with exit 1 before any file is opened, naming the option and the text:
`--lambda: cannot read 'O.5' as a finite number in [0, 1]`. `--help` states each
option's range. `--epochs 0` is still read, the zero-epoch K probe the screens
record. `tests/test_audit_tuner_options.sh` (fast, both builds) holds a row per
rule and per option.

**`datagen`, `feature_audit` and `margin_census` read their numbers the same way
since S395**, with the same parser and message. Until then `datagen --nodes 1e5`
ran at a budget of 1 node a move, `--threads -1` asked for 4294967295 threads,
`feature_audit --sample 0` divided by zero, and `margin_census --k O.7` read 0
and fell back to the vector's K without a word; the vector's K is now read only
when `--k` is absent. Each usage text states the ranges. Three keep a meaning
at their low end: `datagen --opening-limit -1` discards every opening,
`--games 0` plays none, and `margin_census --threads 0` is every hardware thread.
`tests/test_corpus_tool_options.sh` (fast) holds a row per rule and per option.

**Six more tools read their numbers the same way since S468**: `truncation_scan`,
`eval_spread`, `magic_gen`, `make_book`, `mate_trace` and `node_share_census`.
Until then `make_book --max-ply x16` aborted on an uncaught exception, and
`mate_trace --hash 16MB` or `node_share_census --depth 12x` ran at 16 or 12
without a word. Each range is what the tool does with the value: `make_book
--max-ply` from 1, since at 0 the book is empty and the engine refuses it;
`mate_trace --needed` below `MAX_PLY` and `--stride` from 1 to
`POSITION_MAX_PLIES`; each `--hash` in the Hash option's range;
`node_share_census --depth` in `go depth`'s, 1 to `MAX_DEPTH`;
`truncation_scan --min` any finite number, a negative one printing every row.
`make_book dump` refuses a word it does not take, as `build` does. The same
test holds a row per option of the six.

**A corpus row's result and stored phase are read whole too, since S464.** Until
then `atof` read a result of `1.0x` as 1 and let `nan` through the range test,
and `atoi` read a phase of `18x` as 18. Now a result that is not a number in
[0, 1], or a phase that is not a whole number from 0 to `GAME_PHASE_MAX`, is
refused, and the load with it, by a reason that names the column: `could not
load <file>: unusable result column, not a number in [0, 1]: <row>`. `datagen`
writes the result as `%.1f` and the phase as `%d`, so no corpus it wrote reads
differently (`test_eval_trace`, "parse_line refuses a result or phase it cannot
read whole").

**The validation split is cut between games, not between rows.** Without
`--holdout` (above, S082), `--validation F`
holds out that fraction of the corpus and `--seed N` seeds the shuffle; what is
shuffled is whole games. Until S066 it was rows, and `datagen` writes a game's
~92 rows contiguously and gives every one of them the same label — the game's
result — so a row-level split put **119360 of 119999 games, 99.47 %**, on both
sides of the cut over `selfplay_v2.tsv`. A held-out row whose game is in the
training set measures memorisation.

**Since S082 a `datagen` row carries the ply itself**, the sampled position's,
as its sixth of seven fields, and a row that has it is placed by it: its FEN may
name a leaf some plies on, and two rows of one game read from their FENs —
sampled at ply 20 resolving two plies on, sampled at 21 not moving — would be a
boundary inside a game, so a game on both sides of the cut. One row per sampled
position and one sampled position per ply keeps everything below true of the
column. A column that is not a whole number is refused, never read past for
the FEN (`test_tuner_split`, "a row carrying datagen's ply column is placed by
it"). What follows is the four-column reading, every corpus before S082.

The corpus carries no game id, so the boundary is reconstructed from the FEN. The
ply, `2 * (fullmove - 1) + (black to move)`, only ever advances inside a game
(`make_move_impl()` in `src/bitboard.cpp` increments the full-move counter after
Black moves), so a row whose ply does not advance on its predecessor cannot
belong to the same game. The predicate is one-sided and the direction is what
makes the result exact:

- it **never cuts a game in half**, because it only fires where a within-game
  invariant is violated, so **zero games straddle the split by construction**
- it **can miss a boundary**, when the next game's first recorded position stands
  at a later ply than the previous game's last. The two games merge into one
  block, and a merged block still lands wholly on one side — the cost is a
  coarser split, not a contaminated one

Measured on `selfplay_v2.tsv`: **119998 blocks against the 120000 games datagen
reported**, so at most 2 missed boundaries in 120000, 0.0017 %. At most, because
a game whose every position was filtered writes no rows and is indistinguishable
from a merge. The FEN's move number on its own misses 148, 0.123 %, because a
game ending with Black to move and the next starting at the same move number is
no descent in the move number.

**Since S399 a block also starts where `datagen`'s game id changes**, the fifth
of the seven fields. The ply alone merged 3 pairs of games on S126's L2 corpus,
132713 blocks for 132716 ids, and 4 on DEC-373's: each a game whose first kept
row stood above the previous game's last. The id is read for its change only,
never as a game's name: two pools joined in one file number their games from 0
alike, so the ply still cuts where the id stays the same, as
`tools/margin_census.cpp` reads a game. An id that is not a whole number of nine
digits at most is refused, as the ply column is, and the FEN's move number is
now read whole too (`test_tuner_split`, "two games under two ids are two blocks
though the ply rises"). A row without the column reads as id 0, so a
four-column corpus is cut on the ply alone, as above. The id costs 4 bytes a
row: 24.3 MB on that corpus's 6064697 rows.

A block is indivisible, so the held-out fraction overshoots `--validation` by up
to the length of the last block taken: 1100388 rows against the 1100369 asked
for at seed 1, 10.0002 % against 10 %. The run prints the game count and the
realised fraction on its first line and the emitted header records both.

Indivisibility binds at the other end too, so **the last block is never held
out**. A corpus of one game holds nothing out and says so:

```
2 positions, 1 games, 2 train, 0 validation (0.0000%), 831 parameters, group all, freeze (nothing), 831 free
WARNING: 1 game(s) in this corpus, so nothing could be held out. Every validation figure below is over an empty set.
```

Without that clamp the same two-row corpus at `--validation 0.5` held all of
itself out and `gradient()` divided by zero — `0 train, 2 validation
(100.0000%)`, then `epoch 1  train 0.000000  validation -nan`. Two-row corpora
are a real case here: S040 and S041 both measured the `--only` groups over one.

**Do not compare a held-out figure across the change.** The corpus was fitted
under both splitters at the same pinned K, seed and epoch budget: 0.117352 held
out at row level, 0.117380 at game level, a difference of 2.8e-05 against the
3.7e-04 the two held-out **sets** already differ by at the untuned constants. The
splitter was fixed because the old one shared games by construction, not because
a number moved, and 827 parameters over 9.9 M rows have no capacity to memorise a
game. The same two runs put the game-level index at **1090.87 s against 2333.91 s
for 3000 epochs**, 2.14x, because a shuffled row index random-walks a 1.2 GB
dataset every epoch and blocks walk it in near-file order.

**This makes `datagen`'s row order load-bearing.** A game's rows are contiguous
because the whole `samples` loop runs inside one `lock_guard` on `output_lock`,
in `play_games()` in `tools/datagen.cpp`. A change that interleaved two games'
rows would leave the reconstruction silently wrong and
`tests/test_tuner_split.cpp` could not see it: it holds the splitter, not the
writer.

**Paste target is two files, and this is every definition a fit writes.** In
emitted order:

| emitted | paste over |
|---|---|
| `PAWN`, `KNIGHT`, `BISHOP`, `ROOK`, `QUEEN` defines | `src/eval_tables.hpp` |
| `psqt_mg[6][64]`, `psqt_eg[6][64]` | `src/eval_tables.hpp` |
| `mobility_knight_mg[9]` and `_eg[9]`, `mobility_bishop_mg[14]` and `_eg[14]`, `mobility_rook_mg[15]` and `_eg[15]`, `mobility_queen_mg[28]` and `_eg[28]` (S121; `mobility_mg[4]`, `mobility_eg[4]` until then) | `src/evaluation.cpp` |
| `king_safety_mg[KS_FEATURE_COUNT]`, `king_safety_eg[KS_FEATURE_COUNT]` | `src/evaluation.cpp` |
| `passed_pawn_mg[5]`, `passed_pawn_eg[5]` | `src/evaluation.cpp` |
| `pawn_structure_mg[3]`, `pawn_structure_eg[3]` | `src/evaluation.cpp` |
| `piece_placement_mg[7]`, `piece_placement_eg[7]` | `src/evaluation.cpp` |
| `tempo_mg`, `tempo_eg`, two scalars and not an array | `src/evaluation.cpp` |

**Since S117 the `src/evaluation.cpp` definitions are `constexpr int`, not
`const int`, and the tuner emits them that way.** The evaluation reads packed
copies (`score_t`, both halves in one integer) derived from these arrays at
compile time, and a `const` array cannot be read in a constant expression. A fit
file written before S117 says `const int`: pasted as it is, it fails to compile
on the packed copies -- change the keyword. The same build checks headroom:
a fit whose weights could overflow a packed score's 16-bit half fails a
`static_assert` in `src/eval_tables.hpp` or `src/evaluation.cpp` rather than
wrapping at run time.

**What the four packed-sum proofs read, since S368.** Each bounds every partial
sum of its packed pair, a half at a time, over the boards `load_FEN` accepts --
one king and at most fifteen other men a colour, no pawn on rank 1 or 8 -- and
every state `make_move` and `unmake_move` pass the accumulator through. Each
assert's comment states its argument and the order it relies on.

| constant | its bound, per half |
|---|---|
| `psqt_bound` (`src/eval_tables.hpp`, `psqt_reach()`) | the kings' table's highest entry or 0 less its lowest or 0, plus the fifteen largest per-square highest entries of the five other tables, each read as 0 where negative, plus the fifteen largest per-square lowest entries negated, likewise: one man a square, each colour's men on distinct squares in every state, the pawn's cells on ranks 1 and 8 read because a promotion puts the pawn there first |
| `stage_one_bound` | `psqt_reach()`, placement and S102's outposts and space at reach x \|weight\| (`pieces_half()`), the passed buckets, S123's free, safe and candidate arrays and S125's seven at 15 x (highest cell or 0 - lowest or 0) (`pawn_cells_reach()`), S123's two king distances at 7 x that, each structure flat at 15 x \|weight\| |
| `stage_one_with_mopup` | the larger of `stage_one_bound` and `pieces_half()` plus mop-up's term -- mop-up adds only on a board with no pawn, where every pawn term adds nothing -- mop-up's term the larger of its reaches (6, 12, 7) times its positive weights and times its negative weights negated |
| `mobility_bound` | 15 x the half's four mobility tables' spread (highest cell or 0 - lowest or 0) plus that half's `threat_family_half()` |

Before S368 the tables took 15 x their spread (32 x the largest entry for
`psqt_fits_packed`), every pawn array 2 x 15 x its largest magnitude, mop-up its
every \|weight\| added to stage one, and mobility 32 x the largest cell of either
half: at S368's parent 21152, 27929, 30293 and 7521, where the forms above read
8781, 18913, 18913 and 6353. A ninth pawn a side is accepted, so every pawn term
reads fifteen pawns; refusing it would be a UCI-surface change, not made.

`adocs/data/S126_refit.py bounds HEADER --tree TREE [--worktree] --terms`
repeats each form term by term and `S126_refit.sh feasible` prints it beside the
compiler. `adocs/data/S368_bounds.py` reads the same four another way, a dynamic
programme over the men and the squares, and asks the compiler for its own:

```bash
python3 adocs/data/S368_bounds.py enumerate HEAD <header>... --tree . --worktree
python3 adocs/data/S368_bounds.py compiler HEAD <header>... --tree .   # -fsyntax-only, ~1 s a header
python3 adocs/data/S368_bounds.py compiler HEAD --tree . --ref <sha>   # the form <sha> proves
python3 adocs/data/S368_bounds.py accept3 --tree . --ref <sha> --plants adocs/data/S368_plants
```

`enumerate` and `compiler` take `--mopup-from-tree` for a header from a tuner
older than `b5948dd`, which carries mop-up at 0 (DEC-387). `--self-test` is
`test_s368_bounds` in the fast label, and `tests/test_evaluation.cpp` holds
`psqt_reach()` to the same programme over the squares in C++.
`stage_one_with_mopup`'s pawn-free branch rests on a run-time condition no
`static_assert` sees -- `mopup_counts()` fires only when one side is a lone king
and the other has no pawn -- so its guard is a test: `tests/test_eval_trace.cpp`,
"mop-up adds nothing to a board that holds a pawn", which reads `TERM_MOPUP` off
the trace on every pawn of either colour added to eight boards of mop-up's
domain. A change that lets mop-up fire with a pawn on the board is red there.

The emitted header names both files too. Everything below the two tables is the
300 parameters that do not live in `eval_tables.hpp` (58 at S135, 182 since
S121's mobility table, 240 since S123's family, 300 since S125's), and they
are what gets left
behind: a fit that is half applied looks like a fit that did not work, and a
weight still holding the value the engine shipped is indistinguishable from a
term the fit had nothing to say about.

```bash
build/tools/tuner --data .tuning/selfplay_v2.tsv \
    --out .tuning/tuned_ks_only.hpp --only king_safety
```

`--only GROUP` fits one group and holds every other parameter at what the engine
ships. Groups are `all` (default), `material`, `psqt`, `mobility`,
`king_safety`, `passed_pawns`, `pawn_structure`, `piece_placement`, `tempo`,
since S123 `passed_advance`, `passed_kings` and `candidate_passers`, and since
S125 `isolated_backward`, `isolated_files`, `doubled_files`, `backward_ranks`,
`phalanx`, `supported` and `weak_unopposed`, since S101 `threat_pawn`,
`threat_piece`, `threat_minor`, `hanging_piece`, `hanging_pawn`, `threat_king` and
`threat_push`, since S122 `ks_checks`, `ks_weak`, `ks_defenders`, `ks_storm` and
`ks_curve`, since S124 `mopup` and `endgame_scale`, and since S102 `outposts` and
`space`, and the emitted header records which was used. The thirty-four named
groups partition all 1214 parameters: 5, 768, 132, 18, 10, 6, 14, 2, 24, 24, 10, 2,
14, 14, 6, 12, 10, 2, 8, 10, 4, 8, 2, 8, 8, 8, 2, 2, 14, 24, 6, 13, 18, 6 in that order,
which the run's first line reports as the free count. `ks_curve` is the curve's twelve inputs
a half, a nonlinear group's parameters (`tools/tuner_trace.hpp` `engine_model()`),
and no trace feature reaches them. `endgame_scale` is S124's thirteen factors, one
half each as a piece value is: each multiplies E1, a sum of other parameters'
terms, so no feature reaches it either, and `tools/tuner_trace.hpp` carries the
product -- the two candidate cells a row stores, picked by E1's sign at the
weights being read, the chain rule into the piece values and the positional
endgame weights -- and **each factor is boxed to [0, F] after every step** and its
ties, as the gauges are held after one (`tools/tuner_groups.hpp` `box_scales()`,
called by `tools/tuner.cpp`, DEC-350 (5)). `tests/test_tuner_box.sh` (fast) guards
the call sites: a 48-row fit whose step drives one cell to 0 and one to F, every
factor the header and `--vector` emit held to [0, F] at `--report 1`, red with the
in-loop call taken out or moved before the step. The call before the loop boxes the
shipped constants, in [0, F] by a `static_assert`, after ties of scale 1, so no fit
can see it and nothing guards it.
`mopup` is S124's three linear pairs, which DEC-350 (4) fits by SPSA on a
conversion objective and not by the loss. Every group ends at its
own block's end constant in `tools/tuner_layout.hpp` since S123 -- `tempo`
ran to `PARAM_COUNT` until then and would have swallowed the family appended
after it -- and `test_tuner_groups` "every group frees exactly its own block"
holds each to its block, read off the base chain.

**Since S123 `--only` takes a comma-separated list** and frees the union of
the named groups and terms, each as it frees alone: S123's screen fits a part
with the earlier survivors live, `--only passed_advance,passed_kings`. One
name frees exactly what it always did; a list with an unknown name, an empty
name or `all` beside another is refused whole. `tools/feature_audit --free`
reads a list the same way.

**Since S121 `--tie FILE` joins mobility cells**: each line
`mobility_<piece>_<half> <cell> <anchor> [<scale>]` makes the cell share the
anchor's parameter, its value the anchor's times the scale (1 when absent).
Since S123 a line may name one of the family's rank rows instead,
`passed_free_<half>`, `passed_safe_<half>`, `passed_king_own_<half>`,
`passed_king_enemy_<half>` or `candidate_passer_<half>`, its cells the own
ranks from the second (`adocs/data/S123_screen.sh`'s ties, DEC-329 (4)), and
since S125 one of its arrays, `isolated_backward_<half>`,
`isolated_file_<half>`, `doubled_file_<half>`, `backward_rank_<half>`,
`phalanx_<half>`, `supported_<half>` or `weak_unopposed_<half>`, its cells the
weights' (`src/evaluation.hpp`; `adocs/data/S125_screen.sh`'s ties, DEC-331
(6)), and since S101 `threat_pawn_<half>`, `threat_piece_<half>`,
`threat_minor_<half>`, `hanging_piece_<half>`, `hanging_pawn_<half>`,
`threat_king_<half>` or `threat_push_<half>`, the same way
(`adocs/data/S101_screen.sh`'s ties), and since S122 `ks_checks_<half>`,
`ks_weak_<half>`, `ks_defenders_<half>` or `ks_storm_<half>`; the curve has no
tie row, a tie scaling a linear weight and a curve input's entering squared. Since
S124 `endgame_scale <cell> <anchor> [<scale>]`, one half and so no suffix, its
cells `endgame_cell_t`'s: DEC-350 (2) ties OCB_PURE P >= 5 to P 3 to 4 at scale 1,
`endgame_scale 11 10`. A tie on `endgame_scale` takes scale 1 and no other, refused
with a message otherwise: the box comes after the ties are copied, so any other scale
would be broken by it wherever the anchor times the scale left [0, F]. Since S102
`outpost_<half>` and `space_<half>`, their cells `outpost_feature_t`'s and
`space_feature_t`'s (`src/evaluation.hpp`); the page's single space weight is the
tie `space_<half> 2 1 -1`, the pieces product held to minus the open-files one
(DEC-351 Q3).
The tied cell takes no step of its own and its gradient joins the anchor's;
the cell is set to the anchor's value times the scale once the run's start
figures are read at the shipped constants and before the first step, and
again after every step, so a run's start figure is still the shipped
constants' and every gradient is taken on the tied parameterisation. A cell tied twice, tied to
itself, past its row, or a chain -- an anchor that is itself tied -- refuses
the file, and so does a tie with either end outside what `--only` and
`--freeze` leave free. The header's `tie` line names the file, its sha256 and
how many cells it tied. Two uses, both S121's screen
(`adocs/data/S121_screen.sh`): cells the corpus barely reaches tied to the
nearest supported cell, so every shipped entry is a fitted value (DEC-084),
and a whole row tied to its count-1 cell with scale c, the linear model a part
is screened over when the curve is dropped.

**Since S121 the tuner refuses a free set that walks a mobility level.** Every
piece adds exactly one cell of its row, so c on every cell of a row and -c on
every square of the piece's table half moves no row the clamp does not bind;
no gauge holds those eight directions, so `--only all`, the default, and any
`--freeze` that leaves a piece's mobility row and its table half both free are
refused before anything is loaded (`tools/tuner_groups.hpp`
`mobility_levels_held`). Freeze one side -- `--only mobility`, `--only psqt`,
`--freeze mobility` -- or hold the levels with `--hold-levels`, below. **Since
S126's phase 2 freezing the table is not enough when the piece values stay free
beside the rows**: a piece's value is untapered and its two mobility rows' taper
weights sum to one, so `piece_value[t]` + c with every cell of both its rows - c
is a null direction too, wherever the clamp does not bind and S124's factors sit
at F -- the piece's gauge less its two levels -- and it uses no table column, so
neither hold can hold it with the table frozen. `mobility_levels_held` therefore
also refuses, per piece knight to queen, a free set that can walk any null
direction of the piece's value, rows and table halves that the held gauge and
levels do not span: `--only material,mobility` and `--only all --freeze
psqt,...` are refused, the message naming the piece and its value. Freeze the
rows (`--freeze mobility`) or the values (`--freeze material`), or free the table
too and hold the levels with `--hold-levels`, under which the gauge and the
levels span it. `test_tuner_groups` "a free set that walks a mobility level is
refused" holds both masks and the queen's value and rows alone refused, and the
value with its table and the rows without the value passing.
`tools/feature_audit --free GROUP` reads the identity report for a free set
the same way: a level counts as held where the group freezes one of its sides,
or since S126 where the tuner's projection holds it, and S121's screen audits
with `--free mobility`.

**Since S126 `--hold-levels` holds them instead** (DEC-371 (3), (12)). The option
takes no value. A level is held when the run frees every cell of its row and
every square of its table half (`tools/tuner_groups.hpp` `held_levels`): its
sum, the row's cells less the half's squares, is kept at the shipped sum. After
every step and its ties the weights are put back onto the held sums, measured
from the start vector and not from the step before, which removes the step's
component along each level and carries no rounding from one step to the next
(`hold_levels`). Where material and psqt are free as well, a level shares its
squares with its piece's gauge and neither hold keeps the other's sum, so the
levels and those four gauges are held jointly, the one solution of a small
linear system built once a run (`level_hold`; the step file has the algebra):
every gauge stays held, and every move is along a null direction, so no row the
clamp does not bind sees the hold. On the rows it binds -- 9619 of S122's
6307294 at margin 275 -- the level is what the data would have moved and the
hold does not let it. Two more conditions, each refused with a message, flag or
no flag: a tie on a held row takes scale 1 (S121's queen ties do), because the
hold moves every cell of a row alike; and an endgame level is held only while
every `endgame_scale` factor is frozen at F, because the factor scales E1, the
material and the positional endgame sum, which holds the table's endgame
squares and not the mobility row. A level free on both sides that cannot be
held is refused as before. Without the option nothing changes: the hold of no
level writes nothing, and `--only all` is refused with a message that names
the option. The whole step is `tools/tuner_optimiser.hpp` `fit_step()` since
S126 -- the ties' chain rule, `descend()`, the ties' values, the levels, S124's
box, the order the loop always took -- and the run says what it held after the
gauges' line, the header after the gauges' comment:

```
levels held by projection: 8 of 8: knight middlegame, knight endgame, bishop middlegame, bishop endgame, rook middlegame, rook endgame, queen middlegame, queen endgame
// levels     8 of 8 mobility levels held by projection
```

`0 of 8` without the option. `test_tuner_groups` "the levels are held by
projection only where all of one is free" holds the selection, the refusals and
what one hold writes; `test_tuner_gradient` "the fit holds the eight mobility
levels still under --hold-levels" runs `fit_step()` with and without the hold
over the gauge fixture, the plain run walking every level by more than 0.01 a
column, the held one keeping every level's and every gauge's sum within 1e-9,
and the hold's own move leaving every score the clamp does not bind where it
was. At its landing the smallest plain walk is 0.0253 a column, the largest held
sum 4.83e-13, and the move parts the scores of the 92 of 136 rows clear of the
clamp by at most 3.41e-13 (`-s` prints all three; the S126 step file).
`adocs/data/S126_phase1_plants.sh` shows both red on the plants the two
should catch, the hold's call removed among them. `test_tuner_gradient` "the fit
copies the ties before it holds the levels" (S126's phase 2) runs the held run
again with S121's four queen ties, each tied cell out of the mask as the tuner
takes it and the ties copied once before the first step, over the gauge fixture
and three rows of a lone queen on a bare board, so the queen's cells from 25 up
are read at both halves; it checks first that each anchor still takes a step of
its own at the last epoch, then every level's and gauge's sum within 1e-9 and
each tied cell equal to its anchor. With `copy_ties()` and `hold_levels()`
swapped in `fit_step()` (`adocs/data/S126_phase2_plants.patch`) it reads red on
the queen's sums. S126's refit runs as `adocs/data/S126_refit.sh fit`, below,
with the tie list DEC-376 (2) has it -- every tie that ships, S121's four and
S125's two, written before the fit -- as `--tie`:

```bash
build-tune/tools/tuner --data .tuning/s126/corpus/corpus.tsv \
    --holdout .tuning/s122/prepared/pool.tsv.qs.validation --only all \
    --freeze mopup,endgame_scale,outposts,space,tempo,piece_placement.bad_bishop,doubled_files,backward_ranks,ks_defenders,ks_curve.defenders,king_safety.attackers \
    --hold-levels --tie .tuning/s126/pre/ties/ties.txt --k <K> --margin 275 \
    --optimiser adam --lr 1 --lambda 0 --epochs 20000 --report 100 --patience 20 --threads 12 ...
```

**Since S135 `--only` and `--freeze` also take a piece placement term**:
`piece_placement.bishop_pair`, `.rook_open`, `.rook_half_open`, `.bad_bishop`
(the bad bishop count and its rammed share, two columns) and `.trapped` (the
trapped minor and trapped rook counts, two columns), each freeing its columns'
middlegame and endgame weights. They exist for DEC-259's screen -- each term
fitted alone, `--only piece_placement.bad_bishop`, then the survivors together,
`--only piece_placement --freeze piece_placement.trapped` -- and are listed in
`tools/tuner_groups.hpp` `PLACEMENT_TERMS`, outside the partition the groups
form, since each overlaps its group; `test_tuner_groups` holds the terms to a
partition of the group instead. The ranges follow `tools/tuner_layout.hpp`'s base chain,
so S134's narrowing moved them without an edit to `tools/tuner_groups.hpp`;
`test_tuner_groups` is what says so, and with a base left at its 827-layout
value it reads red -- on `tempo` freeing nothing and on the chain precondition,
not on disjointness or union, which a base left too high cannot break here.

**Since S122 they also take the curve's terms**: `ks_curve.core` (the constant, the
four attacker counts and the incidences, six columns), `ks_curve.checks` (four),
`ks_curve.weak` and `ks_curve.defenders` (one each), so DEC-344 (3)'s P5 frees the
curve's core and the inputs of the P1 to P3 parts that survived and no other
(`tools/tuner_groups.hpp` `CURVE_TERMS`; `test_tuner_groups` holds them to a
partition of `ks_curve`).

**Since S124 they also take the scale factor's parts**, DEC-350 (7)'s screen:
`endgame_scale.f1` (P 0 d <= 0, P 0 d 1, OCB_PURE P <= 2), `endgame_scale.f2` (P 0
d >= 2 and every P 1 and P 2 cell) and `endgame_scale.f3` (OCB_PURE P 3 to 4 and
P >= 5, OCB_ROOK), each naming its cells, not adjacent columns
(`tools/tuner_groups.hpp` `SCALE_TERMS`; `test_tuner_groups` holds them to a
partition of `endgame_scale`).

**Since S102 they also take the outposts' and space's parts**, DEC-351's nine
in its screen's order: `outpost.knight` (the four knight cells, own rank 4 on d
and e, 5, 6, 7 and 8), `outpost.exchange`, `outpost.hole`, `outpost.flank`,
`outpost.bishop` and `outpost.reach`, then `space.count`, `space.open` and
`space.pieces`, each freeing its cells' two halves (`tools/tuner_groups.hpp`
`OUTPOST_TERMS` and `SPACE_TERMS`; `test_tuner_groups` holds them to a partition
of `outposts` and of `space`).

**Since S126 they also take the king safety group's terms** (DEC-376 (1)):
`king_safety.attackers` (the linear five: the knight, bishop, rook and queen
attacker counts and the zone attacks, five columns a half), `king_safety.shield`
(the two shield cells) and `king_safety.files` (the open and half-open file
cells), in `king_safety_feature_t`'s order (`src/evaluation.hpp`), each freeing
its cells' two halves; a `static_assert` fails the build if the engine changes
that order or the group's width (`tools/tuner_groups.hpp` `KING_SAFETY_TERMS`;
`test_tuner_groups` "the king safety terms partition the king safety group"
holds them to a partition of `king_safety` by the layout's bases and the
engine's enum, `--freeze king_safety.attackers` under `--only all` holding the
ten and leaving the other eight free, a misspelt term refused). S126's refit
freezes the first. The tuner's usage lists every term family, and its two
refusals of an unknown name list them too.

**Since S122 the tuner takes `--vector FILE` and, in the tune build, `--margin M`.**
`--vector` writes the emitted vector beside the header: `#` lines naming the engine,
the parameter count, K and the margin, then one integer a line in the layout's
order, the header's own `std::lround`s, which `tools/margin_census --vector` reads.
`--margin M` sets `LazyEvalMargin` before anything is loaded, so the load's identity,
the smooth score's clamp and the gradient's are all at M -- DEC-344 (4)'s "a tuner
build whose clamp and identity are at it"; the default build's margin is a
constant and it refuses the option rather than ignore it. Every header now says the
margin it was read at (`// margin`).

```bash
build/tools/tuner --data .tuning/selfplay_v2.tsv \
    --out .tuning/tuned_v2_frozen.hpp --threads 12 --epochs 5000 \
    --freeze tempo,piece_placement,endgame_scale --hold-levels
```

Since S126 a fit that frees a mobility row and its piece-square table must hold
the level with `--hold-levels`, which needs `endgame_scale` frozen, so S065's
`--freeze tempo,piece_placement` alone is refused now (S365). The run lines
quoted below are S065's.

`--freeze LIST` is the inverse and the two compose. It takes a comma-separated
subset of the same group names, holds each of them at what the engine ships, and
fits everything `--only` left free beside them; the default is empty, which
holds nothing. `all` is refused, as is any name `--only` does not know, and a
name it does not know refuses the whole list rather than applying the half it
recognised. The run's first line and the emitted header both carry it — `freeze
tempo,piece_placement, 815 free` (817 before S134) and
`// freeze     tempo,piece_placement` — and `(nothing)` when no `--freeze` was
passed. A `--only` and `--freeze` pair
that between them leave no parameter free is refused rather than run.

**At its default it changes nothing.** The pre-S065 binary and the post-S065 one
over the same corpus at the same seed, thread count and epoch budget printed
identical epoch reports and emitted all 827 constants identically; the only
differences anywhere are the new `freeze` field on the first line and the new
`// freeze` header comment.

`--only` exists for attribution and `--freeze` for the case attribution cannot
express: **hold two groups at zero while the other 815 parameters move** (817 at
S065). S065
needed exactly that — `tempo` frozen so the model-versus-engine truncation bound
stays at three effective divisions, and `piece_placement` frozen because S027
measured it at −5.48 +/- 11.46 and zeroed it so the compiler would delete it.
`--only` can say "fit tempo" and never "fit everything but tempo". DEC-057.

**Freeze during the fit, not afterwards.** Fitting all 823 and then zeroing two
groups is a different and worse result: with the two groups held, the remaining
815 absorb what they would have taken, so post-hoc zeroing leaves those 815
fitted against values that are no longer there.

**Adding a group means re-ending the one before it.** Each group is a contiguous
range and the last one runs to `PARAM_COUNT`, so a new group appended after it
is silently swallowed unless the previous group's end moves. That has now
happened four times — `king_safety` ran past the passed pawn weights,
`passed_pawns` past the pawn structure weights, `pawn_structure` past the piece
placement weights, `piece_placement` past the tempo weights — and the first four
would have failed no test. The symptom is a fit returning the new weights
exactly as it was handed them. `tempo` is the group running to `PARAM_COUNT`
today, so it is the one that swallows the fifth term.

`test_tuner_groups` is what a fifth occurrence fails now. S041 moved
`GROUP_LIST` and `free_mask` out of `tools/tuner.cpp` into
`tools/tuner_groups.hpp` so a test could reach them, and holds three properties
over the ranges: every group frees at least one parameter, the groups are
pairwise disjoint, and their union is exactly `[0, PARAM_COUNT)`. Disjointness
is the clause a swallowing breaks — the predecessor and the new group both claim
the new block. It needs no dataset and carries the `fast` label.

**This is an attribution tool, not a speed tool.** A joint fit of a new term
also refits the constants that were already fitted, so the SPRT that follows
measures two changes at once and its number says nothing about either. Frozen
parameters come out bit-identical, and Adam skips them entirely rather than
being fed a zero gradient — a decaying moment over a decaying velocity still
takes a step from a zero gradient.

What the freeze costs is measurable and was measured at S027: king safety alone
took held-out error 0.107413 to 0.107109, and fitting all 799 jointly reached
0.106964 instead — 799 because that was the whole vector when king safety was
fitted, before the four terms and 28 parameters that followed it. The refit of
the other 781 is worth 0.000145 and is a separate change.

**The fit holds seven null directions still** (S275). The design has 39 —
`feature_audit`'s identity report, above: 32 pawn columns on ranks 1 and 8,
five material-against-table directions (`piece_value[t]` + c, and every square
of `psqt_mg[t]` and `psqt_eg[t]` a piece of that type can stand on − c), and
one per king table, every square + c. No evaluation sees a move along any of
them, and Adam's per-coordinate scaling walks along the last seven anyway.
Measured over the first 1000000 rows of the dedup corpus, real labels, Adam
alone at epoch 2000, where the training error has flattened to six digits
(`adocs/data/S275_walk_real.txt`): both king tables **+16.4 and +15.1 on every
square**, the queen's 128 squares +11.8 each against 11.8 more off `QUEEN`, the
other four tables 1.4 to 2.6 a square — 64 to 129 shipped numbers moved per
direction for nothing, and two fits from one start no longer comparable square
by square. The 32 pawn columns do not move at all: no row touches them, so their
gradient is exactly zero, and Adam's step from a gradient that has always been
zero is 0 / (0 + ε). Measured 0 in every run here, and left unpinned.

So every step is `descend()` in `tools/tuner_optimiser.hpp`: the optimiser, then each held
gauge put back where the run started. What is held is the level, the sum over
the squares its direction moves: for a piece, its `psqt_mg` and `psqt_eg`
squares together, with the define taking the shift; for a king table, that
table's own sum. That is a move along the null direction, so no score the fit
sees changes. The engine's integer score is not quite as blind: a piece's shift
moves from inside the positional taper's truncation to outside it, and
truncation towards zero is not translation invariant where the tapered sum
crosses zero, so along a material gauge `evaluate()` itself moves by at most
one centipawn on the rows where that sum changes sign (S262; DEC-059's queen
re-anchor saw the same one centipawn). An emitted table rounds either way.
Over the same slice
the two descents' training errors agree to six digits at every report and their
scores to within 0.0005 cp on every row at epoch 2000, and `tuner` before and
after S275 printed every line identical from `fitted K` to `best`
(`adocs/data/S275_fits.txt`). The run names what it holds after the line with
the free count, and the header records it:

```
gauges held: 7 of 7: material/table pawn, material/table knight, material/table bishop, material/table rook, material/table queen, psqt_mg[king] sum, psqt_eg[king] sum
// gauges     7 of 7 held at the levels this started from
```

A gauge is held only when every column it moves is free. `--only psqt` and
`--freeze material` hold the king pair alone; `--only material`, `--freeze psqt`
and every term group hold none, because there the free parameters cannot move
along a direction without moving a frozen one, and a hold would write a
parameter the freeze promised to leave bit-identical. Under `--only psqt` or
`--freeze material` the tables therefore carry any change in a piece's worth,
so two fits' tables compare square by square only when both ran with material
and psqt free. `test_tuner_groups` holds
that for every `--only` group and every single `--freeze`. `test_tuner_gradient`
runs the descent with and without the hold over its fixture, from its own list
of the seven, and fails if the held run moves along any of them — which it did
with the king pair or the queen's direction dropped from `gauges()` — or if the
plain run moves along any of them by 0.01 a square or less, which would make
the comparison one between two runs that never left the start. That floor was
0.1 until S083, whose AdaGrad walk reads 0.0587 along `psqt_eg[king]` (DEC-313
(5), `adocs/data/S083s_gauge_walk.txt`); at S135's piece placement fit, with DEC-316's two fixture rows, the smallest AdaGrad walk is 0.0135, the rook's, over the floor by a factor of 1.35 (`adocs/data/S135_goldens.txt`). At S121's candidate, with its re-derived coverage block, it is 0.0671, the rook's, and the clamp case's push is +30 by its rule, +140 at the identity table (`adocs/data/S121_goldens.txt`). With S123's eight coverage rows at its zero landing the smallest walk is 0.0235 under Adam and 0.2272 under AdaGrad, both the bishop's, and the push is +80 by its rule, +30 reading 2.28e-7 there against the rule's 2e-7 (`adocs/data/S123_preconditions.txt`). At S123's candidate, the ABC fit on the same rows, the smallest walk is 0.0409 under Adam, `psqt_eg[king]`'s, and 0.0590 under AdaGrad, the bishop's, and the push is +30 again by its rule (`adocs/data/S123_goldens.txt`). With S125's four coverage rows at its zero landing the smallest walk is 0.0666 under Adam and 0.0760 under AdaGrad, both the bishop's, and the push stays +30 by its rule (`adocs/data/S125_preconditions.txt`). At S125's candidate, the 02567 fit with S121's block re-derived, the smallest walk is 0.0124 under Adam, the pawn's, and 0.0538 under AdaGrad, the bishop's, over the floor by a factor of 1.24, and the push stays +30 by its rule (`adocs/data/S125_goldens.txt`). At S125's close, the same scores with isolated pawns out of backward's column and in `isolated_backward`'s, the smallest walk is 0.0882 under Adam and 0.1165 under AdaGrad, both the bishop's, over the floor by a factor of 8.82, and the push stays +30 by its rule (`adocs/data/S125_close_inv6.txt`). With S101's twelve coverage rows at its zero landing the smallest walk is 0.9618 under Adam and 1.2480 under AdaGrad, both the bishop's, and the push stays +30 by its rule (`adocs/data/S101_preconditions.txt`). At its candidate with DEC-316's pair the smallest walk is 0.7951 under Adam, the knight's, and 0.6157 under AdaGrad, the bishop's, and the push stays +30 by its rule. On the rows before the pair the push read +50, and the AdaGrad runs parted by 4.96e-6, past the case's 1e-6, last-bit rounding grown from 5e-9 at epoch 250: the chaos a step of 10 had been chosen to stay out of, and with the pair 7.39e-12 (`adocs/data/S101_goldens.txt`). Every AdaGrad figure in this paragraph is at that step of 10. **Since S310 the case runs AdaGrad at 2**, by the rule in `adocs/data/S310_adagrad_step.cpp`, because 10 goes chaotic by epoch 900 on those same constants and rows: the smallest walk is then 0.7369, `psqt_eg[king]`'s, and the runs part by 2.84e-12 (`adocs/data/S310_adagrad_step.txt`). At S122's candidate with DEC-316's pair re-derived there (DEC-354) the smallest walk is 1.2516 under Adam, the bishop's, and 0.3832 under AdaGrad at 2, `psqt_eg[king]`'s, the runs parting by 4.77e-12 and 1.02e-12, and the push is +50 by its rule (`adocs/data/S122_goldens.txt`). The king gauges are null only with one king
a side, so `load()` refuses a row without exactly that -- since S262 by reading
every row through `load_FEN()`, which refuses one; none of the 10795695 dedup
rows is refused.

**Where the loss is near zero, a fit is only as reproducible as its floating
point.** Over the same slice with planted labels — `feature_audit --plant`, the
training error printing 0.000000 from epoch 100 on — the runs before and after
S275 part in the seventh decimal: a `0.000001` at a different report, a
different best epoch, a different emitted vector. The unchanged tuner at
`--threads 6` against `--threads 12` parts the same way, so the hold's last-bit
difference sits inside the tuner's own envelope and changes nothing that is
fitted. On real labels nothing parted at six digits.

### What the tuner fits: evaluate()'s own trace

S262. The tuner does not carry a copy of the evaluation any more. It links
`chesso_engine_trace`, the engine built with `CHESSO_TRACE`
(`src/eval_trace.hpp`), runs `evaluate()` once on every row it loads, and keeps
what `evaluate()` recorded: the coefficient of every weight it applied, summed
per weight, zeros dropped. The model it fits is the sum of those records
(`tools/tuner_trace.hpp`). Grant's evaluation wrapping (*Evaluation & Tuning in
Chess Engines*, 2020), implemented from the paper's description (DEC-221).

**The switch is compiled out of every engine binary.** `CHESSO_TRACE` is a
compile definition on one CMake target, `chesso_engine_trace`, built from the
same sources as `chesso_engine` in every build directory; `chesso` never links
it, in release, tune, debug or a `build_release.sh` build, and without the define
each trace call in `src/evaluation.cpp` expands to `((void)0)`. Measured,
not argued: `evaluation.cpp`'s release object is byte-identical with the calls
and without them, in `build` and in `build-tune`, and `bench`, `bench 12` and
`tools/search_bench.py` at depths 9 and 12 print the parent's node counts and
best moves (S262). The material and table coefficients are the exception that
costs something in the trace build: `make_move` accumulates those sums, so the
trace build walks the pieces in `cheap_score()` to write them out -- the
recomputation the search was rid of at S014, present only where the define is.

**Every row is checked against the engine as it loads.** The trace, scored with
the engine's own integer arithmetic at the weights it was built with -- material
untapered, four tapers each truncating towards zero, mobility plus king safety
clamped to `LAZY_EVAL_MARGIN` -- must equal what `evaluate()` returned, and a
corpus on which one row disagrees is refused with that row named. The first line
after the corpus stamp says how it went:

```
trace: 10795695 rows, 266907900 entries (24.72 a row), 9.1 s; 0 differ from evaluate(), the clamp binds on 36503
```

That is the dedup corpus, every row, 12 threads. The identity is what
`tools/eval_model.hpp` could only bound -- `test_eval_model` held it within 3
centipawns against a truncation bound of 2.875 -- and it is checked on every
fit, not on a sample. The header a
fit writes repeats it:

```
// model      evaluate()'s trace, 10795695 rows; 0 differ from evaluate() at the shipped weights
// optimiser  adam
```

**What the fit descends is the smooth form of that score**: every taper exact
in floating point instead of truncated, and the clamp kept. A truncated score
is a step function with no gradient to follow; the smooth one differs from the
engine's by under a centipawn per taper that rounds -- at most 3 x 23/24 = 2.875
while tempo ships at zero, which `test_eval_trace` asserts and finds reached.
The clamp stays in and is differentiated exactly: on a row where it binds, the
mobility and king safety weights cannot move the score, so that row gives them
no gradient. **That reverses the treatment before S262**, whose gradient
ignored the clamp on purpose -- "treating the boundary as flat would stop the
fit moving a weight it should move" -- while its forward model clamped, so it
was not the derivative of the error it reported. The exact one is the true
gradient of the objective the fit minimises, which is what S262's
finite-difference check holds it to. It changes 0.338 % of the dedup corpus's
rows at the shipped weights (the clamp binds on 36503 of 10795695), and S262's
held-out comparison, below, was taken under it. S039 read H0 and kept the clamp
(record `ca578de`, revert `74d0adf`), so the treatment stays; S122's design,
written for an unclamped king safety, took the owner's amendment before S121
started (DEC-258): DEC-324 keeps the clamp, and S122 re-sizes
`LAZY_EVAL_MARGIN` from its own fitted spread.
At exactly the margin the inside derivative is taken.

**Size and time**, measured on the workstation, nothing else running:
extraction is **0.8 s per million rows at 12 threads and 3.0 s at one** (the
first 1 M rows, three runs each), 9.1 s and 32.3 s for the whole dedup corpus.
A row is 24.72 entries on average, and the dataset **119 MB per million rows**
in memory: 4 bytes an entry, 8 for the two offsets, 12 for phase, side to move,
result, score and ply. Nothing is written to disk -- every run traces its
corpus afresh, which is what makes every run check the identity. Resident peak
over the whole corpus is 1.96 GB (1.38 GB for the mirror), most of the
difference the dataset's vectors growing while they load. An epoch is cheaper
than the mirror's: the S262 comparison's default fits ran 2100 epochs in 9 m 03
s against 12 m 16 s, loads and reports included.

**Adding a linear term** is three edits and no model code: the weights in
`src/evaluation.cpp`, an `EVAL_TRACE(TERM_..., index, coefficient)` beside each
place the weight is multiplied in, and the term's line in `term_layout()` in
`tools/tuner_trace.hpp` with its site -- which taper its sum goes through. Its
parameters need a block in `tools/tuner_layout.hpp`, a `--only` group in
`tools/tuner_groups.hpp` and a few lines in `write_tables()`, as before. What
cannot be forgotten any more is the gradient: one loop over the record
differentiates every linear term the trace records. What can still go wrong is
the site and the meaning, and the tests below are for those.

**A nonlinear group** -- a per-side transform of a weighted sum, the shape a
king-safety curve takes -- needs each side's coefficients, not their
difference. The record carries them (`EVAL_TRACE_SIDE`), the dataset keeps them
per row, and a `group_t` in the model names the transform; `smooth()` and
`gradient()` take the chain rule through it. The one transform provided is
`max(0, x)^2 / divisor`. No term in `evaluate()` records per side today, so
`group_of_term()` maps none and `load()` refuses such a record until a group is
declared for it. Two properties of that transform were measured on a synthetic
group over the engine's own per-colour king-attack counts
(`test_tuner_gradient`):

- **It cannot start at zero.** Its slope at x = 0 is exactly 0, so a group
  seeded at zero weights gets a gradient of exactly 0 and never moves.
  `derive_seed()` seeds it from the data instead (DEC-134 form b): each side's
  mean pre-transform sum over the training rows is put at the transform's unit,
  the x at which it reads one centipawn, each input taking an equal share.
- **Its step is its own.** From that seed, at the linear terms' `--lr 1` and at
  0.3 the fit stalled near 9e-8, short of the planted group -- with two endgame
  weights negative on a smaller set of the same positions, their sides on the
  transform's flat part where nothing pulls them back; at 0.2 and 0.1 it
  recovered the planted group exactly. S122 inherits both.

**`--optimiser adam|adagrad`.** Adam (Kingma and Ba, 2014) at the paper's
beta1, beta2 and epsilon, step `--lr` 1 by default as since S028; AdaGrad
(Duchi, Hazan and Singer, 2011), diagonal, step 30 by default. **Adam is the
default**, on a comparison S262 pre-registered over the dedup corpus at every
other default: AdaGrad's step swept over 1, 3, 10 and 30 read held-out 0.118448,
0.118446, 0.118445 and **0.118436**, against Adam's **0.118446**, and the rule
was that AdaGrad takes over only if it beats Adam by more than 1.0e-5 -- it
beat it by exactly that at the printed precision. It also took 34 minutes, best
at epoch 5700, to Adam's 9, best at epoch 100. 30 was the top of the range
swept; a larger step was not tried, and S082's corpus is the place to try it.

**The tests.** `test_eval_trace` holds the trace to the engine over the curated
positions both ways round and the positions of the JSON suites, 2741 since
S427 and 2696 before; 492 of the 2696 bind the clamp at S321 on `d0220d1`, 246
each way, where no curated row
does (478 of the 2764 positions the list held at `f57b92f` bound it): the
identity on every one; every coefficient
against a count the trace did not take (the engine's per-colour accessors, the
bitboards, and for mobility the ray walk in `tests/test_walked_counts.hpp`, the
mirror's until S276, cell by cell of S121's table) -- the check that sees a wrong
coefficient on a weight that ships at zero, where the identity cannot; tracing
changing nothing `evaluate()` returns; the smooth score inside the truncation
bound, and since S276 the four positions pinned to reach it; and the refusals
no legal board reaches (a record past its 1024
entries, an index past its term, a per-side entry without a group, a
coefficient past int16), through synthetic records handed to `sum_record()`,
each leaving nothing behind for the next row. `test_tuner_gradient` holds the
fit: what `load()` stores at any thread
count, the gradient against finite differences on all 823 parameters (worst
4.87e-8, S100 measured 4.9e-8 on the mirror), the clamp's derivative on rows
where it binds, the S275 gauges under both optimisers, S100's planted vectors
coming back per group, and the synthetic group's derivative, its zero seed and
its recovery. Eleven mutants, each red: S262's step file lists them.

**It replaced the mirror on a pre-registered comparison** (S262): the parent's
`tuner` and this one over the dedup corpus, every flag at its default, so the
same split by game at seed 1, the same K (0.7795) and the same start (held-out
0.119455). Held-out at the best epoch, 100 for both: **0.118449 for the mirror,
0.118446 for the trace**, against a pre-registered tolerance of the mirror plus
1.0e-5; all 21 reports within 4e-6 of each other; the emitted vectors 183 of 823
numbers apart, by 2 at most; 12 m 16 s against 9 m 03 s.
`adocs/data/S262_fits.txt` has both logs.

**S276 retired the mirror.** It stayed after S262 for two tools, and both read
the trace now: `feature_audit` loads the corpus the tuner's way and builds its
identities, columns and `--plant` labels from the trace's coefficients and
smooth score, and `truncation_scan` reads the smooth score against the exact
one from the same record. `tools/eval_model.hpp`, the mirror's dataset and
loader in `tools/tuner_model.hpp`, and the `test_eval_model` cases that held
them are deleted; the four truncation positions moved to `test_eval_trace`, and
the mirror's count walks moved to `tests/test_walked_counts.hpp`, where
`test_eval_model` and `test_eval_trace` hold the engine's counts to them. No
second description of `evaluate()` is left to keep in step: a new term reaches
both tools through its trace call and its layout. What `feature_audit` still
names by hand is labels: `column_name()` and its name tables, and the three
piece placement indices its collinearity report reads -- their count asserted
against the engine's arrays, their order held by a comment, since the
engine's enum sits inside `src/evaluation.cpp` where no tool can include it.
A mislabel there changes no rank and no identity. A walk of a new term's count
in the test header is what lets a test catch the engine miscounting it.

### `--lambda`: fit toward the search score as well as the outcome

```bash
build/tools/tuner --data .tuning/selfplay_v2.tsv --lambda 0.7 \
    --out .tuning/tuned_l07.hpp --threads 12 --epochs 5000 \
    --freeze tempo,piece_placement,endgame_scale --hold-levels
```

S075. The label every row is fitted against is

```
target = lambda * sigma(K * score) + (1 - lambda) * result
```

where `score` is `datagen`'s third column — the engine's own score for the
position, White relative — and `result` the game's outcome. `--lambda 0` is the
default and is the outcome alone, which is what every fit before S075 used. The
argument for a blend is `adocs/eval_tuning_strategy.md` section 2.7: the outcome
is unbiased and very high variance, one noisy bit spread over about 92 positions,
and the search score is low variance and biased toward the evaluator that
produced it. A value outside `[0, 1]` is refused, NaN included.

**Two numbers, and only one of them ranks a lambda.** DEC-064:

- `validation` is the error against the target that was trained on. It is **not
  comparable between two lambdas** — they trained against different targets.
- `wdl` is the error against the game result, printed as an extra column at every
  report when `--lambda` is non-zero and stamped into the emitted header as
  `// wdl error`. This is what compares one lambda with another, what the kept
  checkpoint and the early stop are decided on, and what the refusal warning
  tests.

At `--lambda 0` the two are the same function, so the column is not printed and
that path is unchanged. **K is fitted against the game result whatever
`--lambda` says** and then held: the blend is built from K, so fitting K against
it would have K chasing itself and two lambda runs would not share a scale.

**At its default it changes nothing.** The pre-S075 binary and the post-S075 one
over the same 1000000-row corpus, same seed, split, freeze and epoch budget, at
`--k 1.5` so the fit moved on every one of its 30 reports: identical 34-line
logs, bar the output path each was told to write, and identical emitted
constants,
`sha256 9bbf81126aa44f93c90dcc2bb08888183306c9e2717562e980bb5646a7dbdbaa` over
everything from the first `#define`. The only difference anywhere is the new
`// lambda` header line. `--lambda 0.7` over the same fixture emits
`d0d4eb8a…`, which is what makes the equality evidence rather than a tautology.

The corpus costs 1.33 GB resident at 11003693 rows against the 1.2 GB before
S075: two `double` targets at 88 MB each and the `score` column at 22 MB.

**Measured on `selfplay_v2.tsv`, the blend is monotone harm and the flag ships
at 0.** S075 swept six lambdas twice — 5000 epochs at report 100, then epochs
1..200 at report 5 — at `--freeze tempo,piece_placement --seed 1 --validation
0.1`, K fitted at 0.7595 in all twelve runs. Held-out error against the game
result, incumbent **0.118457**:

| lambda | best `wdl` validation | vs incumbent | `validation`, i.e. the training objective |
|---|---|---|---|
| 0.0 | 0.118452 | -5.0e-06 | 0.118452 |
| 0.25 | 0.118530 | +7.3e-05 | 0.074249 |
| 0.5 | 0.118838 | +3.8e-04 | 0.042760 |
| 0.7 | 0.119014 | +5.6e-04 | 0.026729 |
| 0.85 | 0.119122 | +6.7e-04 | 0.020047 |
| 1.0 | 0.119213 | +7.6e-04 | 0.017945 |

The last column is the trap DEC-064 forbids: it improves 6.6x from top to bottom
and ranks the worst vector first. The noise floor is the lambda 0 row's own
wobble, 4e-05 peak to peak over twenty checkpoints with no trend, so lambda 0.25
is just under 2x it and everything from 0.5 up is 10 to 20x. Degradation starts
at the first checkpoint at every non-zero lambda; there is no dip anywhere.
`adocs/data/S075_lambda_sweep.log` and `S075_lambda_fine_grid.log` are the runs.
**No SPRT was spent** — the sweep selected no candidate, which
`adocs/data/S075_lambda_sweep.sh` pre-registered as an outcome before the first
fit, and `adocs/data/S075_sprt.sh` sits unrun for whoever re-asks this.

Why is untested. The available explanation is the paragraph below, and a corpus
generated by today's engine is what would separate "the blend is wrong here" from
"these scores are stale".

**The scores in a corpus are not necessarily this engine's.**
`.tuning/selfplay_v2.tsv` was written at `dd57c3c`, whose evaluator is
`a2f0065`'s to the constant, so its scores predate S065's refit of 827 constants.
That is the only thing keeping `--lambda 1` off the fixed point
`eval_tuning_strategy.md` section 1 describes — training an evaluation toward its
own search at the same depth carries no information. It expires when a corpus is
regenerated by the engine being fitted, which S082 and S083 both do. State the
corpus's generating commit beside the lambda.

**The agent runs the fit**, and every test and measurement, without asking.
DEC-041, which supersedes DEC-015 for tuning. A run of several hours is
scheduled for the night if there is better work to do meanwhile. The constants
still come back to be measured by SPRT like anything else. What DEC-015 still
holds is the S029 network training, which is the owner's and is asked again when
S029 arrives.

Before DEC-041 the rule was that the agent built the tools and the owner
executed the run. The first fit was delegated for that single run and recorded
as DEC-034 rather than left implicit; the second suspension in a day is what
said the rule did not fit.

That fit, S028's, was the first in `eval_tables.hpp`; the file's fit today is
the one the provenance record's row for it names
(`adocs/data/S385_provenance.py`, `src/eval_tables.hpp`'s row). S028's:
1490839 positions, K = 1.1141
fitted from the data, held-out error 0.113852 to 0.108043, stopped at epoch
11200 on patience. It measured +188.74 +/- 32.21 Elo over 438 games. Both error
figures were taken under the row-level split S066 replaced, so neither is
comparable with a held-out figure from a fit run today (2026-08-14) — and K is
refitted per corpus anyway.

`.tuning/` is gitignored. Datasets are hundreds of megabytes and are not
evidence in the sense `adocs/data/` is.

## Profile

```bash
cmake --build build-prof -j12
dsymutil build-prof/tests/bench_movegen        # macOS keeps debug info in the .o files
samply record --save-only --unstable-presymbolicate \
  -r 2000 -o /tmp/prof.json.gz -- ./build-prof/tests/bench_movegen
tools/samply_report.py /tmp/prof.json.gz
```

Two silent failure modes: no `dsymutil` run, or no `--unstable-presymbolicate`,
and every frame prints as a bare hex address. Use a large enough `-r` that the
sampling window cannot leave the phase being measured — a profile taken with
`-r 12` once reported `generate_moves` at 41 % when the true figure was 20 %,
and it reversed the conclusion of the work that followed.

## Reference engines in `/usr/games`

Not `~/.local/bin`, which on the DEC-049 machine holds no engine at all. What is
in `/usr/games` here: `stockfish`, `sgambetto`, `sgambetto-native`, a fixed
`chesso` (an old build — it exposes only `Use Book`, with no `Hash` or `Threads`
option), and the first `rating.sh` set's `blunder`, `Leorik-1.0` and `rustic`,
which DEC-069's set replaced. The current `rating.sh` references are not here:
they live in `/home/max/ws/engines/`, listed in `references.tsv`.

The engines below are the *calibration and cross-check* opponents and are a
different set from the rated ones. For the gauntlet that produces an absolute
CCRL-scale figure, see "Rate the engine against the public lists".

- **A fixed chesso build from `main`**, mailbox move generation. Two uses: an
  independent implementation to cross-check perft against, and a fixed rung to
  measure absolute progress. Chained SPRTs give relative gains that do not
  necessarily add up; a never-changing opponent catches that drift.
- **Stockfish.** Never an SPRT opponent — far too strong, every game is a loss
  and there is no signal. Use it for `go perft N` as an oracle, analysing
  chesso's losses, labelling positions for tuning, and as a calibration opponent
  limited by `go nodes N`. Prefer fixed nodes over `UCI_LimitStrength`, which
  injects random blunders and is high variance.
- **`sgambetto`**, an engine written by a friend, unrelated to this codebase.
  Close enough in strength to give fought games: 39.3 % over 210 games at
  10+0.2 under the loose adjudication of DEC-031, 57.5 % over 20 under the SPRT
  settings. It is the opponent for the S018 error profile (DEC-029), chosen over
  the mailbox build, which loses 6-0 and therefore profiles an already-won
  position rather than a game.

The mailbox build and `sgambetto` are both fixed binaries that this repository
does not build. Record which one produced a number, because they are not
interchangeable.
