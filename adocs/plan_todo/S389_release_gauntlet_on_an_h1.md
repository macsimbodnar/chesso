id:         S389
goal:       only if S126 lands an H1, the release engine is rated alone at 10+0.2 and at 30+0.6 on the anchors the owner rules on S380's recommendation, pre-registered before its first game in S152's and S375's form, and read at each control as R, h and R - h with the coverage that reading has
accepts:    (0) **conditional on an H1 of S126** (DEC-392 (1)); on H0 or no verdict, including an H0 at 8+0.08 followed by no H1 at 32+0.32, this step closes unplayed with a stamp saying so, and the release states DEC-389's reading for an engine node-identical to `0178dd8` (S390 shows the identity); (1) the anchors: S380's recommendation for the release's rating run, put to the owner in DEC-265's form, and the owner's ruling recorded as a decision before the pre-registration is written; what is put to him names each anchor's harness warnings with their counts from the recorded runs -- the per-engine counts `tools/trim_console.py` writes into S152's and S375's `report.txt` files (`Illegal PV move` and the two PV blocks, DEC-386 (1)), Nawito 22.07's `Illegal PV move` blocks among them (14787 in the claim's report) -- and says what the recommendation does about each anchor that carries them; a probe stage, if the ruled set needs one, admits by DEC-382 (6)'s rule unchanged and reads a candidate's own void as a rejection (DEC-383 (3)), the label it prints stated beside; (2) the build: the plain Release build `rating.sh` plays, `build/src/chesso` at `-march=native`, built at S388's frozen commit -- the build S152 and S375 played, so the reading is comparable with DEC-389's and passes `rating.sh`'s candidate check; the profile-guided binaries `build_release.sh` ships are another build, and S390 quotes S366's measured speed ratio beside this reading; no reading here claims a rating for a binary it did not play; (3) the harness: each part-II step that edits `rating.sh` -- S371, S377, S361, S355 and S372 -- and S387 shows the `fastchess` argument list `rating.sh` builds byte-identical in both modes before and after its change, S370's form (43 arguments), in its stamp; for any that could not, a rated smoke through `rating.sh` in S264's form (600 games over three engines or more, about half an hour at S264's 1299 games an hour) is played after the batch's A/A and read clean before this step's first game; the pre-registration names which proof each change carries; the batch's 1000-game A/A (DEC-143) read in band, or, if it failed, the batch bisected by change, the failing change fixed or reverted and the A/A re-run; (4) the pre-registration committed in this file before the first game: the engine (S388's frozen commit, its bench, its binary's sha256), each anchor's manifest row, 668 games a pairing (DEC-067, DEC-072), both controls with 10+0.2 first, the load census as S375 ran it with S376's check that it covers its run, the abort, void and anchor-failure rules, DEC-382 (7)'s "read alone, never pooled and never the better of two", every open DEC-171 finding by id, the harness as the A/A after part II's harness batch read it (DEC-143), and its worst-case hours from the measured rates below; (5) each control's reading prints R, h by DEC-369 (1), R - h, n and each anchor's solve, with the coverage sentence the anchor set calls for, stated in the pre-registration before any game; (6) the reading reports the release's strength and does not re-gate phase two, DEC-389 having read certain (the triage's Q1 (b) as DEC-392 (1) took it); a figure under 3000 is recorded as read, with no anchor, control or game added after it (DEC-385 (3)); (7) the run's console, PGN and logs stay with the run under `.tuning/` (DATA) and go to the owner's archive in S392; `report.txt` and the reading committed under `adocs/data/`
touches:    adocs/data/ (the pre-registration's scripts and the readings), references.tsv (only if the ruled set differs from the manifest), adocs/plan_todo/S389_release_gauntlet_on_an_h1.md, DEV_MANUAL.md
excludes:   any `src/` change; any anchor added after the first game; pooling with S152's or S375's games; a third control; anything of the network (DEC-378)
decisions:  DEC-067, DEC-072, DEC-143, DEC-155, DEC-171, DEC-235, DEC-265, DEC-369, DEC-382, DEC-383, DEC-385, DEC-386, DEC-389, DEC-390, DEC-392, DEC-394
closes:
paused_by:
author:
done:

## Why

DEC-382 (7) and DEC-389 (5): a reading stands for the engine it was taken on, and a later reading needs an engine
changed by a change landed on an H1. If S126 lands, the release is not the engine S375 read certain, so it is rated
alone. DEC-385's consequences assumed a release gauntlet "either way"; DEC-392 (1) takes it only on an H1, because an
engine node-identical to `0178dd8` is the engine DEC-389 already read. Which anchors it plays is not decided (DEC-390
(4)): S380 measures why the sixteen disagree and ends with a recommendation for this run. S380's method, fixed at
`f243861`, does not read the anchors' harness warnings, so this step carries them to the owner beside it (the
coordinator's ruling of 2026-12-04, DEC-394). DEC-389 was read on `rating.sh`'s plain Release build, and this step
plays the same build for the same reason; what ships is `build_release.sh`'s profile-guided binaries, so the notes
say which build was rated and quote S366's speed ratio (S390).

## Order and price

After S388's frozen tree, S366's night and the A/A after part II's harness batch; before S390's notes, which quote
it. Machine at sixteen anchors, 668 games a pairing, 10688 games a control, from the rates `adocs/specs.md` and
`DEV_MANUAL.md` record: at 10+0.2, 7.27 h at 1470 games an hour (S267's second gauntlet), 7.67 h at 1393.7 (S152's
claim) and 8.68 h at 1231 (S375's extension); at 30+0.6, 23.15 h at 461.7 (S152's second control) and 26.30 h at
406.4 (S375's extension). **30.4 / 30.8 / 35.0 hours for both controls**, low / middle / high, scaling as `668 x
pairings / rate` for another set. Each control is over four hours and goes to the night (DEC-155); 30+0.6 takes more
than one. The stopping and the census are S375's; preflight, pins and probes are minutes each, a probe about 20
minutes a candidate (S375's ten took 3 h 34 m). The rated smoke of (3), only if a change could not show its
argument list byte-identical: 600 games, 0.46 h at 1299 games an hour.
