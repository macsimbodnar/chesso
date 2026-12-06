# S406 (a): the source trees in `.tuning/coord/S119_files` and `.tuning/coord/S101`

Read 2026-12-06 17:42 to 17:48 CET on the workstation, from the S406 worktree at
`86098fd`, over the main checkout's `.tuning/`. Seven trees: five rebuild from a
commit the repository holds and compare equal file by file; two do not, and their
sources went to the owner's archive by S358's procedure. Every command, its time,
its load and its whole output are in the hand-back's `S406_checks.txt`; the
rebuilt trees lived in a scratch folder and are gone.

**The comparison** is `adocs/data/S406_tree_compare.py TREE REBUILT`: every
regular file by path, size and sha256, every symlink by its target, every empty
directory by path. Left apart on the disk's side only, each named by its root:
a directory holding `CMakeCache.txt` (a CMake build), Python's bytecode cache, a `.git`
directory (a clone's repository, not its sources), and a file an executable,
object or library by its first bytes, as the table reads a binary. A `.git`
*file*, a submodule's one-line pointer, is compared. `tree listing sha256` is the
sha256 of the sorted `path<TAB>bytes<TAB>sha256` lines of the disk's files outside
those, so a later reading can tell whether a tree moved.

## The five a commit rebuilds

| tree | rebuilt from | files, bytes compared | build outputs apart | result, 17:44:18 | tree listing sha256 |
|---|---|---|---|---|---|
| `coord/S119_files/src_parent` | `b3a93aa`, `tests/doctest` at `ae7a135` | 1169, 217013889 | `build-pa64`, `build-pdum`: 938 files, 22442135 bytes | TREE-SAME | `659a27a78b77cc84259f19340440d435e89a0394ee809f19f0eb5490b130ec1f` |
| `coord/S119_files/src_A` | the parent with `161b9f9`'s two files | 1169, 217015216 | `build-Aa64`, `build-Adum`: 938 files, 22428077 bytes | TREE-SAME | `091144e07fcab4db1f861798bb8f2ef57a369a3669fbca0f0fd386d95da6d5fd` |
| `coord/S119_files/src_AB` | the parent with `cc87dfb`'s four files | 1169, 217018649 | `build-ABa64`, `build-ABchk`, `build-ABdum`, `build-ABfmt`: 1876 files, 44838757 bytes | TREE-SAME | `a1ccddc774c6117e792e870c5476a74b00f09b25d37327704b5bb4049d35d6c0` |
| `coord/S101/base` | `b0338b5`, the six paths the export took | 182, 8159419 | `build`, `build-tune`: 1016 files, 22932668 bytes | TREE-SAME | `493c3d88d52e88e08ddedc5eca70d064c30a340498923efda33130644c7d0cce` |
| `coord/S101/tree` | `4d3edf6` without `adocs/`, patched by the two scripts beside it | 208, 16970141 | `build`: 515 files, 11940265 bytes | TREE-SAME | `73b7e89b3051c558185297797b5e822530a69f785f4eb2f3839e41642589f8e1` |

`b3a93aa` (S273) is the commit S119's parts were built on; `161b9f9` and
`cc87dfb` are part A's and part B's landings, and only a documents commit lies
between `b3a93aa` and `161b9f9`. `b0338b5` (DEC-333's record) holds `4d3edf6`'s
`src/`. The S119 trees are copies of a worktree's checkout, so the doctest
submodule's `.git` there is a 73-byte pointer, written by the recipe; the first
run, without it, read that one file `tree only` and nothing else.

The recipe, from a checkout holding the commits, `$C` the main checkout's
`.tuning/coord`, `$R` an empty scratch folder, `$DOCTEST` the main checkout's
`tests/doctest`, every git command with `GIT_ALLOW_PROTOCOL=file`
`GIT_OPTIONAL_LOCKS=0`:

```bash
mkdir -p "$R"/S119_files/src_parent "$R"/S101/base "$R"/S101/tree
git archive b3a93aa | tar -x -C "$R"/S119_files/src_parent
git -C "$DOCTEST" archive ae7a13539fb71f270b87eb2e874fbac80bc8dda2 | tar -x -C "$R"/S119_files/src_parent/tests/doctest
printf 'gitdir: ../../../chesso/.git/worktrees/chesso-s119/modules/tests/doctest\n' \
    > "$R"/S119_files/src_parent/tests/doctest/.git
cp -a "$R"/S119_files/src_parent "$R"/S119_files/src_A
git archive 161b9f9 src/search.cpp src/transposition_table.hpp | tar -x -C "$R"/S119_files/src_A
cp -a "$R"/S119_files/src_parent "$R"/S119_files/src_AB
git archive cc87dfb src/search.cpp src/transposition_table.hpp src/transposition_table.cpp \
    src/data_structures.hpp | tar -x -C "$R"/S119_files/src_AB
git archive b0338b5 CMakeLists.txt cmake src tests tools adocs/data/S125_objdiff.py | tar -x -C "$R"/S101/base
git archive 4d3edf6 | tar -x -C "$R"/S101/tree --exclude='adocs/*'
( cd "$R"/S101 && python3 -I "$C"/S101/patch_tree.py && python3 -I "$C"/S101/patch_tree2.py )
for t in S119_files/src_parent S119_files/src_A S119_files/src_AB S101/base S101/tree; do
    python3 -I adocs/data/S406_tree_compare.py "$C/$t" "$R/$t"
done
```

`ae7a135` is the doctest commit `git ls-tree b3a93aa tests/doctest` names, taken
from the submodule repository on disk; no `git submodule update` ran.

**A cross-check, not the rebuild**: S119's own part diffs, `partA.diff` and
`partB.diff` beside the trees (written after them), their `src/` hunks applied in
turn to the parent's rebuild with `git apply --include='src/*'`, give `src_A` and
`src_AB` again, TREE-SAME at 17:43:40. `GIT_CEILING_DIRECTORIES` at the scratch
folder is needed: inside a repository's work tree `git apply` silently skips
every path outside its directory, which read DIFFERENT on the first run.

## The two no commit rebuilds: sources archived

`coord/S101/guards_clone` is a clone whose `HEAD`, `f19b29f` ("the phase 1
landing, scratch", author `scratch`, 2026-11-01 03:32:37, parent `b0338b5`), is in
no other repository (S358). Its 1296 regular files outside `.git` and
Python's bytecode caches, 249527100 bytes, equal `git archive f19b29f` taken from the clone
itself, file for file; one empty directory, `s101` in the clone's own run folder, is on disk only. Its
`.git`, 7783 files and 310484008 bytes, is not archived: it is the repository
the scratch commit lives in, not sources.

`coord/S101/costtree` is that export with three files changed and three absent:
`src/evaluation.cpp` (145766 bytes, sha256 `cec83bd7...`, the same bytes as
`coord/S101/evaluation.patched.cpp`), `adocs/data/S101_screen.sh` and
`tools/eval_spread.cpp` differ, and `adocs/data/S101_cost.py`,
`adocs/data/S101_cost.sh` and `build_release.sh` are not in it; beside them a
CMake build `b/` (510 files, 11711083 bytes) and a binary `forced.o` (45792
bytes). No commit holds that tree.

| archive | bytes | sha256 | members, bytes | built and moved |
|---|---|---|---|---|
| `chesso_S101_guards_clone_sources_2026-11-01.tar.xz` | 25929440 | `95633ac75f3e3867dff96b0bfd3db102d21423e79a237404e20d51af24ff0217` | 1296, 249527100 | 17:44:58 to 17:45:18 |
| `chesso_S101_costtree_sources_2026-11-01.tar.xz` | 25919628 | `e8fa233c777c59f3f97341daea236619961a40b069d901db81b5cad829195521` | 1293, 249489645 | 17:45:18 to 17:45:38 |

Each member is the file's path under `.tuning/` (`coord/S101/guards_clone/...`),
regular files only, the build outputs apart as above. Each was built under
`.tuning/`, `xz -t` and `sha256sum -c` passed there, its member list was held to
the list it was built from, its largest member was extracted and compared by
sha256, and it was moved, then its sidecar, into the owner's folder, where
`sha256sum -c` passed again. At 17:48 each was extracted whole from the folder
into the scratch folder and compared with the tree on disk by the same script:
every file identical by path, size and sha256 (1296 and 1293), the tree listing
digests unchanged, and only the empty directories differ, which an archive of
regular files does not carry (that `s101` and `tests/doctest`; `tests/doctest`
in `costtree`).

## What stays, and why neither unit becomes a candidate

The table's held rule is an archive member with the same bytes; it does not know
a tree a commit rebuilds. Many of the rebuilt trees' files are held anyway, by
content: the two new archives carry the same bytes at another path, and from
1024 bytes up that counts. The rest are not. S406's re-derivation, 2026-12-06
19:26 on `ed693f8` (as at 18:33 and 19:01), reads `coord/S119_files` `archived in part` (no longer `open`: S406's step
file is no record), 5016 of its 9940 files held, and 4782 other files, 33543446
bytes, held by no archive: tree files no export carries, such as the doctest
copies and the trees' `adocs/`, and the build directories' text files, beside
its 142 binaries. `coord/S101` still reads `hold`, by S347's read, and past that
would read `archived in part`: 4046 of 13941 files held, 9782 other files,
317431319 bytes, held by no archive, `guards_clone/.git` the bulk of them, beside
its 113 binaries. So neither unit is a candidate, even under `--allow-binaries`.
What may leave the disk of them is the owner's, with this record as the restore
path for the five trees.
