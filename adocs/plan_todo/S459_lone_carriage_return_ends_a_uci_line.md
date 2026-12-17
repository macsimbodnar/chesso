id:         S459
goal:       a lone carriage return ends a UCI line as a newline does, as the protocol text allows
accepts:    (1) a test drives the engine's own stdin reader with lines ending in a lone `\r`, in `\r\n` and in `\n\r`, and each line answers as the same input ending in `\n` answers (`isready`, `position startpos moves e2e4` then `fen`, `go depth 1`), red first at the step's base for the lone `\r`; (2) the empty line between the two bytes of a `\r\n` or `\n\r` pair adds no command and no reply, shown by the same test; (3) input ending in `\n` alone reads exactly as before: `test_uci_surface` unchanged and `chesso bench` unchanged; (4) `MANUAL.md` and `specs.md` say what ends a line; both gated builds green
touches:    src/main.cpp, tests/, MANUAL.md, adocs/specs.md
excludes:   what separates two tokens inside a line (S354); any command's meaning
decisions:  DEC-171
closes:
blocks:
paused_by:
author:
done:

## Why

Found by S354 on 2026-12-17, read from the code and not run. `UCI.txt`, the copy of the protocol this repository
ships: "all command strings the engine receives will end with '\n'", and "Note: '\n' can be 0x0d or 0x0a0d or any
combination depending on your OS". `main()` in `src/main.cpp` reads with `std::getline`, which ends a line at
`\n` only. For a GUI that ends its lines with a lone `\r` the read returns at no line: it waits for a `\n` or the end
of the input, so `uci` gets no answer, the same silence as 2026-12-01_adversarial-F08. At the end of the input the
lines arrive as one, and only its first command is dispatched. A `\r\n` line end is already read, its `\r` dropped as trailing white space. No GUI or harness on record
sends a lone `\r`, so this is filler under DEC-171.
