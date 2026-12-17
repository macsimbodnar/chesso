# Test cases: the rampart fixtures

The eight JSON files here are the test cases of rampart, Mark Schnitzius's move
generator test suite, https://github.com/schnitzi/rampart, under the MIT licence
quoted below.

**Where they come from.** Each file is upstream's
`src/main/resources/testcases/<name>.json`, byte for byte, at commit
`b88859772f35973d28b27fa4f7dbeeda5e09d6b5` (2026-03-31, "Added new "x-fen" field"), the head of
upstream's `master` when S427 read it. S427 fetched them on 2026-12-17 from

    https://raw.githubusercontent.com/schnitzi/rampart/b88859772f35973d28b27fa4f7dbeeda5e09d6b5/src/main/resources/testcases/<name>.json

and checked each against the blob id that commit's tree gives through GitHub's API.

| file | bytes | sha256 |
|---|---|---|
| `castling.json` | 164812 | `7ee3348a6da60b658b3578c33db7daf6a858b262b9afe83198fc8c952cc78a9a` |
| `checkmates.json` | 1713 | `908db92587ce8e93e340e9575f08f4e6b573c9945b173304bef7fba83a0fc105` |
| `famous.json` | 12284 | `947188b72cd9642aec8d7d9238e665d20565254bb1f6fd9234ed250d71ed4286` |
| `pawns.json` | 7909 | `60f080450667a7da3dc159d4efde7e1ae4e1825bbb62517c66a6f9d09069ca2c` |
| `promotions.json` | 35765 | `a03beb080ac50daf64d55dbf8048150337ef35db007c8388585027681b00e352` |
| `stalemates.json` | 2105 | `a23c81408ba233582229925d555c2f6f728ae9969615e56c5ace39486e7094a0` |
| `standard.json` | 7863 | `6fc3a1050e298b3049d75f1c6fc00f65aa4d6ddc2623a3822a7d368dc04e62ea` |
| `taxing.json` | 113451 | `8048462fae2c29692b9f02faaf424a505c8e58cd91fd86e50875a83913e92fe5` |

**The licence.** Upstream states MIT since commit
`eb9e2bcf747723c443641188b4caa0e715a2c6a5` (2025-11-03, "Added LICENSE file."). The
text below is upstream's `LICENSE` at `b88859772f35`: 1079 bytes, no final newline,
sha256 `73a68d8684db3465be8bcd6dface3963fbf4b8c4d876c7e18963722cef372920`.

**History.** From 2025-03-05 (`8ba815f`) until S427 these files were upstream's bytes
at `703e7dc80cf0` (2024-10-23), when upstream stated no licence, beside a one-line
credit and no notice (S385's finding F4). The owner chose upstream's current MIT
files with the notice (DEC-411 (6)).

**What the tests read.** A start's `fen`, and each expected entry's `move` and
`fen`. Since `b888597` upstream adds an `x-fen` field where the X-FEN form differs
from `fen`; no test reads it. `castling.json` spells it `x=fen` once, in
`testCases[36]`, and carries none on the four double pushes of `testCases[58]`,
where the two forms differ (python-chess 1.11.2, S427).

## Licence

```text
MIT License

Copyright (c) 2025 Mark Schnitzius

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the “Software”), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```
