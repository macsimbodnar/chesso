#!/usr/bin/env python3
"""S379's oracle: the sample, every sampled position scored, the confirmation, chesso asked again, the calibration.

    PY=~/.venv/chess/bin/python   # python-chess (TOOLCHAIN.md); the system python3 has none
    $PY -I adocs/data/S379_oracle.py sample    --frame A
    $PY -I adocs/data/S379_oracle.py calibrate --frame A --method-sha SHA
    $PY -I adocs/data/S379_oracle.py price     --frame A|B|C
    $PY -I adocs/data/S379_oracle.py score     --frame A --method-sha SHA --stage losses|draws|wins [--part K --parts N]
    $PY -I adocs/data/S379_oracle.py confirm   --frame A --method-sha SHA
    $PY -I adocs/data/S379_oracle.py reask     --frame A --method-sha SHA
    python3 -I adocs/data/S379_oracle.py --self-test [CHESS_PYTHON]

Written 2026-12-03 for S379 (`S379_where_the_gauntlet_games_are_lost.md`, method (a), (c), (e)'s re-ask), before
any game of a frame was opened, and tested on planted games with stub engines only.

ONE ARGUMENT CHOOSES THE FRAME (RP5). `--frame` maps to the frame's PGN (`S379_census.py` FRAME_PGN) and to one
directory, `.tuning/s379/<frame>/`, where every file of the frame is read and written under a fixed name. The
engines, the tablebase, the converter, the claim's chesso binary and the node limits are fixed below (ruling 2,
TOOLCHAIN.md); nothing on the command line can point any of them elsewhere.

THE RULES IT APPLIES, each from the ruled method:
  - The sample (a): `random.Random(379 + k)`, k = 0, 1, 2 for frames A, B, C, consumed in one fixed order --
    losses per anchor (sorted) and colour (white, black), then the screened-in draws, then the audit draws, then
    the control wins, each stratum's games in PGN order -- so the same census files give the same sample. Losses:
    up to 30 an anchor, 15 a colour, the short colour's spare to the other. Draws and wins: in proportion to each
    anchor's population, rounded by largest remainder (U8). Frame C: losses and wins only (U4). Every sampled game
    is scored whole, from the book exit, screened-in draws included (N3).
  - Positions (c): `pgn_to_positions` (DEC-023's tool) and python-chess from the same SAN; a game whose sequences
    differ, or that either cannot replay, is refused, listed with the ply and both FENs, and not scored; it is
    dropped from the sample, never replaced (RP1). Every `score` run replays the frame's whole sample first and
    ends FAILED when the refusals pass 5 % of it. Compared exactly on the board, the side to move, the castling
    field and both counters; the en-passant field on python-chess's legal reading of both, because a FEN may name
    a square no capture can use.
  - Each position (c): a position with no legal move is valued by python-chess's rules, -1000 to the side to move
    when it is mated and 0 when stalemated, and is never sent (W3). Every other position is sent as `position fen`
    with no history (U7) to Stockfish through `tools/error_profile.py` `Engine`, which refuses as ruling 1 makes it
    refuse; `ucinewgame` before each game, or before each position in `confirm`. Stockfish's raw answer is kept
    unclamped beside the clamped one (RP6). At five pieces or fewer and no castling right the tablebase value
    replaces Stockfish's in v, with the WDL, the DTZ, the counter and the flag beside it (W4, RP6).
  - The tablebase and the fifty-move counter (U3), from python-chess's own `probe_dtz` docstring: "Unconditional
    win (assuming 50-move counter is zero), where a zeroing move can be forced in n plies" for WDL 2 and DTZ n in 1
    to 100; "The return value can be off by one: ... a return value +n can mean a winning zeroing move in n + 1
    plies." So with counter h the zeroing ply comes by counter h + n, or h + n + 1: the win (or loss) stands when
    h + |n| <= 99, is a draw when h + |n| >= 101, and at h + |n| = 100 takes the draw value and a flag. A cursed win
    or a blessed loss is a draw.
  - The re-ask (e), RP8: chesso's answers at 4000000 and 64000000 nodes (`tools/depth_vs_eval.py`'s `best_move`,
    imported and not changed) are costed by this script's own value function, the tablebase first.
  - A refusal stops the run naming the game and the ply, exit 1. Records are flushed a game at a time and
    `--resume` keeps them. Every file says in its header which method commit, which scripts (sha256) and which
    PGN (sha256) made it (RP4); the PGN must be the one the census read (RP7).
  - Never a training, tuning or fitting input, now or later (DEC-016): every file it writes says so in its header.

Every run prints `S379-ORACLE-DONE <mode>` as its last line on success and `S379-ORACLE-FAILED <mode>: <why>` on
failure, a bad command line included (RP13). No chess judgement: every value comes from Stockfish, the tablebase or
python-chess's rules.
"""

import argparse
import fractions
import importlib.util
import json
import math
import multiprocessing.util
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from concurrent.futures import ProcessPoolExecutor

# No __pycache__/ left by the suite (S418): the self-test re-runs this file
# under CHESSO_CHESS_PYTHON and starts it again for `score`, neither with
# the -B ctest starts it with.
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SKIP = 77


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


CENSUS = _load('S379_census', os.path.join(HERE, 'S379_census.py'))
# Registered under its own name so that tools/depth_vs_eval.py's `from error_profile import Engine` is this one.
EP = _load('error_profile', os.path.join(ROOT, 'tools', 'error_profile.py'))
Refused = CENSUS.Refused
CLAMP = EP.CLAMP_CP
MATE = EP.MATE

NOT_TRAINING = CENSUS.NOT_TRAINING.replace('Text counts from a PGN, no engine.', 'Oracle records.')
FRAMES = {'A': 0, 'B': 1, 'C': 2}
LOSSES_PER_ANCHOR, LOSSES_PER_COLOUR = 30, 15
DRAWS_IN, DRAWS_AUDIT, CONTROL_WINS = 120, 40, 60
BOOKEXIT_STOP = 2000
REFUSAL_STOP = 0.05
REASK_MAX = 200
TB_PIECES = 5
CALIBRATION_POSITIONS, CALIBRATION_REASKS = 60, 10

# Fixed, not arguments (RP5): the oracle and its limits (ruling 2, TOOLCHAIN.md), the converter (DEC-023's tool),
# the claim's preserved binary for the re-ask (S375's gates compare against it).
FIXED = {
    'engine': '/usr/games/stockfish',
    'syzygy': os.path.expanduser('~/syzygy'),
    'converter': os.path.join(ROOT, 'build', 'tools', 'pgn_to_positions'),
    'chesso': os.path.join(ROOT, '.tuning', 'coord', 'S375', 'engine', 'chesso-0178dd8-native'),
    'nodes': 1000000,
    'confirm_nodes': 10000000,
    'base_nodes': 4000000,
    'deep_nodes': 64000000,
}
SCRIPTS = {name: CENSUS.file_sha256(path) for name, path in (
    ('S379_oracle.py', os.path.abspath(__file__)), ('S379_census.py', os.path.join(HERE, 'S379_census.py')),
    ('error_profile.py', os.path.join(ROOT, 'tools', 'error_profile.py')))}


#-------------------------------------------------------------------------------------------------- files

def setup(args):
    """Fills every fixed value and path the command line does not carry. The self-test sets `base`, `root`,
    `pgn` and the engines on the namespace; the command line has no option that reaches them."""
    for key, value in FIXED.items():
        if getattr(args, key, None) is None:
            setattr(args, key, value)
    args.root = getattr(args, 'root', None) or ROOT
    args.dir = CENSUS.frame_dir(args.frame, getattr(args, 'base', None))
    if getattr(args, 'pgn', None) is None:
        args.pgn = CENSUS.frame_pgn(args.frame)
    os.makedirs(args.dir, exist_ok=True)
    return args


def fp(args, name):
    return os.path.join(args.dir, name)


def suffix(args):
    parts = getattr(args, 'parts', None)
    return '_%dof%d' % (args.part, parts) if parts else ''


def write_rows(path, fields, rows, header_lines=(), append=False):
    with open(path, 'a' if append else 'w', encoding='utf-8') as fh:
        if not append:
            fh.write(NOT_TRAINING + '\n')
            for line in header_lines:
                fh.write('# ' + line + '\n')
            fh.write('\t'.join(fields) + '\n')
        for row in rows:
            fh.write('\t'.join('' if row.get(f) is None else str(row[f]) for f in fields) + '\n')
        fh.flush()
        os.fsync(fh.fileno())


def read_rows(path):
    return CENSUS.read_tsv(path)


def header_values(path, key):
    with open(path, encoding='utf-8') as fh:
        return [l[2 + len(key) + 1:].strip() for l in fh if l.startswith('# %s ' % key)]


def provenance(method, pgn_sha, frame):
    """The header lines every file of this script carries (RP4)."""
    return (['method %s' % method, 'pgn %s' % pgn_sha, 'frame %s' % frame] +
            ['script %s %s' % kv for kv in sorted(SCRIPTS.items())])


def census_pgn_sha(args):
    """The PGN sha256 the census recorded, which every later stage must find again (RP7)."""
    shas = header_values(fp(args, 'games.tsv'), 'pgn')
    if len(shas) != 1:
        raise Refused('%s carries no single pgn line; run the census first' % fp(args, 'games.tsv'))
    return shas[0]


def check_pgn(args):
    """The frame's PGN is the one the census read, byte for byte (RP7)."""
    want = census_pgn_sha(args)
    got = CENSUS.file_sha256(args.pgn)
    if got != want:
        raise Refused('%s has sha256 %s, the census read %s' % (args.pgn, got, want))
    return got


#-------------------------------------------------------------------------------------------------- the sample

def largest_remainder(total, populations):
    """{key: n} summing to min(total, sum N), in proportion to N, the remainders given by size, ties in the given
    order. Exact: fractions, not floats."""
    whole = sum(n for _, n in populations)
    if total >= whole:
        return {k: n for k, n in populations}
    quotas = [(k, fractions.Fraction(total * n, whole)) for k, n in populations]
    alloc = {k: int(q) for k, q in quotas}
    left = total - sum(alloc.values())
    order = sorted(range(len(quotas)), key=lambda i: (-(quotas[i][1] - int(quotas[i][1])), i))
    for i in order[:left]:
        alloc[quotas[i][0]] += 1
    return alloc


def loss_alloc(n_white, n_black):
    w, b = min(n_white, LOSSES_PER_COLOUR), min(n_black, LOSSES_PER_COLOUR)
    spare = LOSSES_PER_ANCHOR - w - b
    add = min(spare, n_white - w)
    w, spare = w + add, spare - add
    return w, b + min(spare, n_black - b)


def draw_sample(frame, games, pairs):
    """The rows of the sample, and the distinct book lines chesso lost with both colours (U6)."""
    rng = random.Random(379 + FRAMES[frame])
    anchors = sorted({g['anchor'] for g in games})
    rows = []

    def take(stratum, cell, pool, n, population):
        chosen = sorted(rng.sample(pool, n), key=lambda g: int(g['idx']))
        for g in chosen:
            # Every sampled game is scored whole, from the book exit; screened-in draws too (N3).
            rows.append(dict(g, stratum=stratum, cell=cell, start_ply=int(g['first_own_ply']), population=population,
                             sampled=n))

    by_idx = lambda gs: sorted(gs, key=lambda g: int(g['idx']))
    for a in anchors:
        pools = [by_idx([g for g in games if g['anchor'] == a and g['chesso'] == 'L' and g['colour'] == c])
                 for c in ('w', 'b')]
        nw, nb = loss_alloc(len(pools[0]), len(pools[1]))
        take('loss', a + '|w', pools[0], nw, len(pools[0]))
        take('loss', a + '|b', pools[1], nb, len(pools[1]))
    strata = [('win', lambda g: g['chesso'] == 'W', CONTROL_WINS)]
    if frame != 'C':
        strata = [('draw', lambda g: g['chesso'] == 'D' and int(g['screen']) >= 0, DRAWS_IN),
                  ('audit', lambda g: g['chesso'] == 'D' and int(g['screen']) < 0, DRAWS_AUDIT)] + strata
    for stratum, keep, total in strata:
        pools = {a: by_idx([g for g in games if g['anchor'] == a and keep(g)]) for a in anchors}
        alloc = largest_remainder(total, [(a, len(pools[a])) for a in anchors])
        for a in anchors:
            take(stratum, a, pools[a], alloc[a], len(pools[a]))
    lines, seen = [], {}
    for p in pairs:
        if float(p['points']) == 0.0:
            if p['book_line'] not in seen:
                seen[p['book_line']] = len(lines)
                lines.append({'key': 'b%d' % len(lines), 'book_line': p['book_line'], 'anchors': p['anchor'],
                              'pairs': 1})
            else:
                line = lines[seen[p['book_line']]]
                line['pairs'] += 1
                if p['anchor'] not in line['anchors'].split('|'):
                    line['anchors'] += '|' + p['anchor']
    return rows, lines


SAMPLE_FIELDS = ['idx', 'round', 'stratum', 'cell', 'anchor', 'colour', 'chesso', 'termination', 'end', 'plies',
                 'first_own_ply', 'screen', 'start_ply', 'population', 'sampled', 'eco', 'book_line']


def positions_count(r):
    return int(r['plies']) - int(r['start_ply']) + 1


def cmd_sample(args, out):
    setup(args)
    games = read_rows(fp(args, 'games.tsv'))
    pairs = read_rows(fp(args, 'pairs.tsv'))
    method = header_values(fp(args, 'games.tsv'), 'method')
    pgn_sha = census_pgn_sha(args)
    rows, lines = draw_sample(args.frame, games, pairs)
    out('S379 sample, frame %s, random.Random(%d)' % (args.frame, 379 + FRAMES[args.frame]))
    out('%-28s %8s %8s %8s %10s' % ('stratum, cell', 'N', 'n', 'weight', 'positions'))
    cells = {}
    for r in rows:
        cells.setdefault((r['stratum'], r['cell']), []).append(r)
    for (stratum, cell), rs in sorted(cells.items()):
        n, big_n = len(rs), int(rs[0]['population'])
        out('%-28s %8d %8d %8.3f %10d' % (stratum + ' ' + cell, big_n, n, big_n / n,
                                          sum(positions_count(r) for r in rs)))
    for stratum in ('loss', 'draw', 'audit', 'win'):
        rs = [r for r in rows if r['stratum'] == stratum]
        if rs:
            out('%-6s games %4d, positions %6d' % (stratum, len(rs), sum(positions_count(r) for r in rs)))
    out('book lines lost with both colours: %d distinct, one position each (U6)' % len(lines))
    head = provenance(method[0] if method else '', pgn_sha, args.frame)
    write_rows(fp(args, 'sample.tsv'), SAMPLE_FIELDS, rows, head)
    out('sample   %s' % fp(args, 'sample.tsv'))
    if len(lines) > BOOKEXIT_STOP:
        raise Refused('%d book lines lost with both colours, over %d: the coordinator rules before the losses '
                      'stage (U6); no book-exit file written' % (len(lines), BOOKEXIT_STOP))
    write_rows(fp(args, 'bookexit.tsv'), ['key', 'pairs', 'anchors', 'book_line'], lines, head)
    out('bookexit %s' % fp(args, 'bookexit.tsv'))


def split_anchors(sample, stage, parts):
    """DEC-155's splitting rule as a fixed assignment: the stage's anchors by their positions, largest first, each
    to the part with the fewest positions so far (ties to the lower part). Same sample, same parts."""
    load = {}
    for r in sample:
        if r['stratum'] in STAGES[stage]:
            load[r['anchor']] = load.get(r['anchor'], 0) + positions_count(r)
    bins = [[0, []] for _ in range(parts)]
    for anchor, n in sorted(load.items(), key=lambda kv: (-kv[1], kv[0])):
        target = min(range(parts), key=lambda i: (bins[i][0], i))
        bins[target][0] += n
        bins[target][1].append(anchor)
    return [sorted(b[1]) for b in bins], [b[0] for b in bins]


#-------------------------------------------------------------------------------------------------- positions

class ReplayMismatch(Exception):
    """The two replays of one game disagree, or one of them cannot replay it. Carries the first ply and both
    FENs there (RP1)."""

    def __init__(self, ply, engine_fen, chess_fen, reason):
        super().__init__('ply %s: %s' % (ply, reason))
        self.ply, self.engine_fen, self.chess_fen, self.reason = ply, engine_fen, chess_fen, reason


def converter_rows(converter, sans):
    done = subprocess.run([converter], input=' '.join(sans), capture_output=True, text=True)
    if done.returncode != 0:
        m = re.search(r'at ply (\d+)', done.stderr)
        raise ReplayMismatch(int(m.group(1)) if m else '', '-', '', 'the converter refused: %s'
                             % done.stderr.strip())
    rows = []
    for line in done.stdout.splitlines():
        ply, san, lan, fen, phase = line.split('\t')
        rows.append((int(ply), san, fen, int(phase)))
    if len(rows) != len(sans) + 1:
        raise ReplayMismatch('', '-', '', 'the converter printed %d rows for %d plies' % (len(rows), len(sans)))
    return rows


def same_position(engine_fen, board):
    """The engine's FEN against python-chess's board: board, side, castling and both counters exactly; the
    en-passant field as python-chess reads it legally for both."""
    import chess
    mine = engine_fen.split()
    theirs = board.fen(en_passant='fen').split()
    if len(mine) != 6:
        return False
    if [mine[i] for i in (0, 1, 2, 4, 5)] != [theirs[i] for i in (0, 1, 2, 4, 5)]:
        return False
    try:
        parsed = chess.Board(engine_fen)
    except ValueError:
        return False
    return parsed.fen(en_passant='legal') == board.fen(en_passant='legal')


def positions_of(converter, sans):
    """(fen, phase) for every position of a game, the final one included, after both replays agree;
    ReplayMismatch at the first ply where they do not."""
    import chess
    rows = converter_rows(converter, sans)
    board = chess.Board()
    out = []
    for ply in range(len(sans) + 1):
        if not same_position(rows[ply][2], board):
            raise ReplayMismatch(ply, rows[ply][2], board.fen(en_passant='fen'), 'the two FENs differ')
        out.append((rows[ply][2], rows[ply][3]))
        if ply < len(sans):
            try:
                board.push_san(sans[ply])
            except ValueError as exc:
                raise ReplayMismatch(ply, rows[ply][2], board.fen(en_passant='fen'),
                                     'python-chess cannot play %s: %s' % (sans[ply], exc))
    return out


def book_exit(converter, book_line):
    return positions_of(converter, book_line.split())[-1]


#-------------------------------------------------------------------------------------------------- one position

def tb_rule(wdl, dtz, halfmove):
    """U3: (value from the side to move, flag). See the module docstring for the docstring it follows."""
    if wdl in (2, -2):
        room = halfmove + abs(dtz)
        if room <= 99:
            return (CLAMP if wdl > 0 else -CLAMP), 0
        if room == 100:
            return 0, 1
        return 0, 0
    return 0, 0


def value_of(fen, engine, tb, limit):
    """Every field of one position: the rule's value of a position with no move, else Stockfish's, with the
    table's in v where it applies. Raises EP.EngineError from the engine, Refused from the table."""
    import chess
    board = chess.Board(fen)
    rec = {'pieces': chess.popcount(board.occupied), 'castling': int(bool(board.castling_rights)), 'terminal': '',
           'sf_raw': None, 'sf_cp': None, 'sf_mate': None, 'tb_wdl': None, 'tb_dtz': None, 'tb_counter': None,
           'tb_value': None, 'tb_flag': None}
    if not any(board.legal_moves):
        if board.is_checkmate():
            rec['terminal'], rec['v'] = 'mate', -CLAMP
        elif board.is_stalemate():
            rec['terminal'], rec['v'] = 'stalemate', 0
        else:
            raise Refused('no legal move and neither mate nor stalemate by python-chess: %s' % fen)
        return rec
    score, _, mate = engine.evaluate(fen, limit)
    rec['sf_cp'] = EP.clamp(score)
    if mate:
        rec['sf_mate'] = (MATE - abs(score)) * (1 if score > 0 else -1)
        rec['sf_raw'] = 'mate %d' % rec['sf_mate']
    else:
        rec['sf_raw'] = 'cp %d' % score
    rec['v'] = rec['sf_cp']
    if tb is not None and rec['pieces'] <= TB_PIECES and not board.castling_rights:
        try:
            wdl, dtz = tb.probe_wdl(board), tb.probe_dtz(board)
        except KeyError as exc:
            raise Refused('the tablebase has no table for %s: %s' % (fen, exc))
        rec['tb_wdl'], rec['tb_dtz'], rec['tb_counter'] = wdl, dtz, board.halfmove_clock
        rec['tb_value'], rec['tb_flag'] = tb_rule(wdl, dtz, board.halfmove_clock)
        rec['v'] = rec['tb_value']
    return rec


#-------------------------------------------------------------------------------------------------- workers

_W = {}


def _quit(engine):
    try:
        engine._send('quit')
        engine.p.wait(timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        engine.p.kill()


def _close():
    for key in ('engine', 'chesso'):
        if _W.get(key) is not None:
            _quit(_W[key])
    if _W.get('tb') is not None:
        _W['tb'].close()


def _init(config):
    multiprocessing.util.Finalize(None, _close, exitpriority=0)
    _W.update(config)


def _open():
    """In a task, not the initializer: a raising initializer breaks the pool (tools/depth_vs_eval.py's note)."""
    if 'engine' not in _W:
        _W['engine'] = EP.Engine(_W['engine_path'])
    if 'tb' not in _W:
        if _W['syzygy']:
            import chess.syzygy
            _W['tb'] = chess.syzygy.open_tablebase(_W['syzygy'])
        else:
            _W['tb'] = None
    if _W.get('chesso_path') and 'chesso' not in _W:
        _W['chesso'] = EP.Engine(_W['chesso_path'])


class StageError(Exception):
    """A refusal inside a worker, carried out with the game and the ply it names."""


def _score_item(item):
    """One game (or one book exit): every position from its start, `ucinewgame` first, or one position after its
    own `ucinewgame` each when `per_position`."""
    _open()
    engine, tb, limit = _W['engine'], _W['tb'], _W['limit']
    records = []
    if not item.get('per_position'):
        engine.new_game()
    for pos in item['positions']:
        if item.get('per_position'):
            engine.new_game()
        try:
            rec = value_of(pos['fen'], engine, tb, limit)
        except (EP.EngineError, Refused) as exc:
            raise StageError('%s, ply %s: %s' % (item['name'], pos['ply'], exc)) from None
        rec.update(pos)
        rec['key'] = item['key']
        rec['nodes'] = limit.split()[-1]
        records.append(rec)
    return item['key'], records


RAW_FIELDS = ['key', 'idx', 'ply', 'role', 'stm', 'phase', 'pieces', 'castling', 'terminal', 'sf_raw', 'sf_cp',
              'sf_mate', 'tb_wdl', 'tb_dtz', 'tb_counter', 'tb_flag', 'tb_value', 'v', 'nodes', 'san', 'own_cp',
              'own_mate', 'own_depth', 'own_ms', 'clock_ms', 'fen']


def stockfish_id(path):
    """`id name` as the engine answers it, read with the handshake and nothing else sent."""
    p = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        p.stdin.write('uci\n')
        p.stdin.flush()
        name = None
        for line in p.stdout:
            if line.startswith('id name '):
                name = line[8:].strip()
            if line.startswith('uciok'):
                break
        p.stdin.write('quit\n')
        p.stdin.flush()
        p.wait(timeout=10)
    finally:
        if p.poll() is None:
            p.kill()
    if not name:
        raise Refused('%s answered no `id name`' % path)
    return name


def worker_config(args, limit, chesso=False):
    return {'engine_path': args.engine, 'syzygy': args.syzygy, 'limit': limit,
            'chesso_path': args.chesso if chesso else None,
            'base_nodes': args.base_nodes, 'deep_nodes': args.deep_nodes}


RESUME_KEYS = ('method', 'pgn', 'script', 'nodes', 'tablebase', 'stage', 'confirm_list', 'chesso')


def same_run(path, head):
    """N4: the existing file was written by this run's inputs and code, key by key; Refused naming the first key
    that differs. A stage whose code changed starts again from zero, without --resume."""
    for key in RESUME_KEYS:
        want = sorted(line[len(key) + 1:] for line in head if line.startswith(key + ' '))
        got = sorted(header_values(path, key))
        if want != got:
            raise Refused('%s was written by another run (%s: %s, now %s); start the stage again without --resume'
                          % (path, key, got or 'none', want or 'none'))


def run_items(items, args, limit, raw_out, head, out, resume, task=_score_item, fields=RAW_FIELDS, chesso=False):
    """Runs `task` over `items` on `args.workers` workers into `raw_out`, an item at a time. Returns the count."""
    done_keys = set()
    if resume and os.path.exists(raw_out) and os.path.getsize(raw_out) > 0:
        same_run(raw_out, head)
        done_keys = {r['key'] for r in read_rows(raw_out)}
        out('resuming: %d items already in %s' % (len(done_keys), raw_out))
    else:
        write_rows(raw_out, fields, [], head)
    todo = [it for it in items if it['key'] not in done_keys]
    out('items %d, positions %d, workers %d, limit %s' % (
        len(todo), sum(len(it.get('positions', [1])) for it in todo), args.workers, limit))
    started, done = time.time(), 0
    # Fork, named (S440, DEC-441): Linux forked by default until Python 3.14 and macOS spawns, and a spawned
    # worker cannot import this module when a caller loaded it by path (S380_causes.py does).
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init,
                             initargs=(worker_config(args, limit, chesso),),
                             mp_context=multiprocessing.get_context('fork')) as pool:
        try:
            for key, records in pool.map(task, todo):
                write_rows(raw_out, fields, records, append=True)
                done += 1
                if done % 10 == 0 or done == len(todo):
                    out('done %d/%d  %.0f s' % (done, len(todo), time.time() - started))
        except StageError:
            pool.shutdown(wait=True, cancel_futures=True)
            raise
    return done


def game_positions(game, start, positions):
    """The per-position records of one game from `start` to its final position, with the PGN's fields for the
    move made from each (the mover's own score, depth, time and the clock it started on)."""
    clock = {}
    for colour in (0, 1):
        for ply, before, _ in game['clocks'][colour]:
            clock[ply] = before
    out = []
    for ply in range(start, len(positions)):
        fen, phase = positions[ply]
        rec = {'idx': game['idx'], 'ply': ply, 'stm': 'w' if ply % 2 == 0 else 'b', 'phase': phase, 'fen': fen,
               'san': '-', 'role': 'game'}
        if ply < game['plies']:
            san, c = game['moves'][ply]
            rec.update(san=san, own_cp=c['cp'], own_mate=c['mate'], own_depth=c['depth'], own_ms=c['ms'],
                       clock_ms=clock.get(ply))
        out.append(rec)
    return out


def frame_games(pgn, wanted):
    """{idx: game} for the indices wanted, read by the census's own parser, the frame's control applied."""
    with open(pgn, encoding='utf-8') as fh:
        raw = CENSUS.split_pgn(fh.read())
    tcs = {h.get('TimeControl') for h, _ in raw}
    if len(tcs) != 1:
        raise Refused('more than one TimeControl in %s' % pgn)
    base_inc = CENSUS.parse_tc(tcs.pop())
    return {i: CENSUS.read_game(i, raw[i][0], raw[i][1], base_inc) for i in sorted(wanted)}, base_inc


STAGES = {'losses': ('loss',), 'draws': ('draw', 'audit'), 'wins': ('win',)}
REFUSAL_FIELDS = ['idx', 'stratum', 'cell', 'anchor', 'colour', 'round', 'ply', 'reason', 'converter_fen',
                  'pychess_fen']


def replay_sample(args, sample, games):
    """Both replays of every sampled game of the frame: ({idx: positions}, [refusal rows])."""
    positions, refused = {}, []
    for r in sample:
        g = games[int(r['idx'])]
        try:
            positions[int(r['idx'])] = positions_of(args.converter, [san for san, _ in g['moves']])
        except ReplayMismatch as exc:
            refused.append(dict({f: r.get(f) for f in REFUSAL_FIELDS}, ply=exc.ply, reason=exc.reason,
                                converter_fen=exc.engine_fen, pychess_fen=exc.chess_fen))
    return positions, refused


def check_parts(args):
    """N6: `--part` and `--parts` together or neither, the part within N; and no run of a stage beside another
    run of it split another way: an unsplit file beside parts, or parts of another N."""
    part, parts = getattr(args, 'part', None), getattr(args, 'parts', None)
    if bool(part) != bool(parts) or (parts and not 1 <= part <= parts):
        raise Refused('--part %s with --parts %s' % (part, parts))
    pattern = re.compile(r'raw_%s(?:_(\d+)of(\d+))?\.tsv' % args.stage)
    for name in sorted(os.listdir(args.dir)):
        m = pattern.fullmatch(name)
        if not m:
            continue
        other = int(m.group(2)) if m.group(2) else None
        if other != parts:
            raise Refused('%s is already in %s: this run of stage %s is %s, that one %s' % (
                name, args.dir, args.stage, 'part %d of %d' % (part, parts) if parts else 'unsplit',
                'part of %d' % other if other else 'unsplit'))


def cmd_score(args, out):
    setup(args)
    method = CENSUS.method_commit(args.method_sha, args.root)
    out('S379 oracle, score, stage %s%s, frame %s' % (args.stage, suffix(args), args.frame))
    out('method   %s' % method)
    pgn_sha = check_pgn(args)
    whole = read_rows(fp(args, 'sample.tsv'))
    if header_values(fp(args, 'sample.tsv'), 'pgn') != [pgn_sha]:
        raise Refused('%s was drawn from another PGN' % fp(args, 'sample.tsv'))
    anchors = None
    check_parts(args)
    if getattr(args, 'parts', None):
        groups, loads = split_anchors(whole, args.stage, args.parts)
        anchors = groups[args.part - 1]
        out('part %d of %d: %s (positions %d; the parts hold %s)' % (args.part, args.parts, ', '.join(anchors),
                                                                     loads[args.part - 1], loads))
    games, base_inc = frame_games(args.pgn, {int(r['idx']) for r in whole})
    # RP1: the frame's whole sample is replayed first, so the 5 % rule reads the frame and not the stage.
    positions, refused_all = replay_sample(args, whole, games)
    out('the two replays: %d of the frame\'s %d sampled games refused' % (len(refused_all), len(whole)))
    mine = [r for r in whole if r['stratum'] in STAGES[args.stage] and (anchors is None or r['anchor'] in anchors)]
    mine_ids = {r['idx'] for r in mine}
    refused = [r for r in refused_all if r['idx'] in mine_ids]
    items = [{'key': 'g%s' % r['idx'], 'name': 'game %s' % r['idx'],
              'positions': game_positions(games[int(r['idx'])], int(r['start_ply']), positions[int(r['idx'])])}
             for r in mine if int(r['idx']) in positions]
    # Book exits ride in the losses stage (U6): with the unsplit run, or with part 1 of a split one.
    if args.stage == 'losses' and (anchors is None or args.part == 1):
        for line in read_rows(fp(args, 'bookexit.tsv')):
            try:
                fen, phase = book_exit(args.converter, line['book_line'])
            except ReplayMismatch as exc:
                refused.append({'idx': line['key'], 'stratum': 'bookexit', 'anchor': line['anchors'], 'ply': exc.ply,
                                'reason': exc.reason, 'converter_fen': exc.engine_fen, 'pychess_fen': exc.chess_fen})
                continue
            items.append({'key': line['key'], 'name': 'book line %s' % line['key'], 'positions': [
                {'idx': '', 'ply': len(line['book_line'].split()), 'stm': fen.split()[1], 'phase': phase,
                 'fen': fen, 'san': '-', 'role': 'bookexit'}]})
    for r in refused:
        out('  REFUSED game %s (%s, %s, chesso %s, round %s) at ply %s: %s | converter %s | python-chess %s'
            % (r['idx'], r['stratum'], r['anchor'], r.get('colour'), r.get('round'), r['ply'], r['reason'],
               r['converter_fen'], r['pychess_fen']))
    head = provenance(method, pgn_sha, args.frame) + [
        'stage %s part %s' % (args.stage, suffix(args)[1:] or 'all'),
        'frame_refused %d of %d' % (len(refused_all), len(whole))]
    write_rows(fp(args, 'refused_%s%s.tsv' % (args.stage, suffix(args))), REFUSAL_FIELDS, refused, head)
    if len(refused_all) > REFUSAL_STOP * len(whole):
        raise Refused('the two replays refuse %d of the frame\'s %d sampled games, over 5 %%: a convention '
                      'difference between them, not S348; for the coordinator (RP1)' % (len(refused_all), len(whole)))
    sf = stockfish_id(args.engine)
    out('oracle   %s, %s, nodes %d, tablebase %s' % (sf, args.engine, args.nodes, args.syzygy or 'none'))
    head += ['nodes %d' % args.nodes, 'tablebase %s' % (args.syzygy or 'none'), 'oracle %s' % sf,
             'control %d+%d ms' % base_inc, 'refused %d' % len(refused)]
    run_items(items, args, 'nodes %d' % args.nodes, fp(args, 'raw_%s%s.tsv' % (args.stage, suffix(args))), head,
              out, args.resume)


def cmd_confirm(args, out):
    setup(args)
    method = CENSUS.method_commit(args.method_sha, args.root)
    out('S379 oracle, confirm, frame %s' % args.frame)
    out('method   %s' % method)
    pgn_sha = census_pgn_sha(args)
    if header_values(fp(args, 'confirm.tsv'), 'method') != [method]:
        raise Refused('%s was not written under method %s' % (fp(args, 'confirm.tsv'), method))
    items = []
    for r in read_rows(fp(args, 'confirm.tsv')):
        items.append({'key': r['key'], 'name': 'game %s (%s)' % (r['idx'], r['role']), 'per_position': True,
                      'positions': [{'idx': r['idx'], 'ply': r['ply'], 'stm': r['fen'].split()[1],
                                     'phase': r.get('phase', ''), 'fen': r['fen'], 'san': '-', 'role': r['role']}]})
    sf = stockfish_id(args.engine)
    out('oracle   %s, %s, nodes %d, tablebase %s' % (sf, args.engine, args.confirm_nodes, args.syzygy or 'none'))
    head = provenance(method, pgn_sha, args.frame) + [
        'stage confirm part all', 'nodes %d' % args.confirm_nodes, 'tablebase %s' % (args.syzygy or 'none'),
        'oracle %s' % sf, 'ucinewgame before each position (U8)',
        'confirm_list %s' % CENSUS.file_sha256(fp(args, 'confirm.tsv'))]
    run_items(items, args, 'nodes %d' % args.confirm_nodes, fp(args, 'raw_confirm.tsv'), head, out, args.resume)


#-------------------------------------------------------------------------------------------------- chesso again

REASK_FIELDS = ['key', 'game', 'ply', 'ref', 'played_cost', 'base_move', 'deep_move', 'base_after_v',
                'deep_after_v', 'base_cost', 'deep_cost', 'mate']


def _reask_item(item):
    """One decisive position: chesso's move at the base and the deep node count, each costed by this step's own
    value of the position after it, the tablebase first (RP8). Cost = ref + v after, both from the side to move,
    `tools/error_profile.py`'s convention."""
    import chess
    _open()
    dve = _load('depth_vs_eval', os.path.join(ROOT, 'tools', 'depth_vs_eval.py'))
    chesso, engine, tb, limit = _W['chesso'], _W['engine'], _W['tb'], _W['limit']
    name = 'game %s, ply %s' % (item['game'], item['ply'])
    try:
        base = dve.best_move(chesso, item['fen'], _W['base_nodes'])
        deep = dve.best_move(chesso, item['fen'], _W['deep_nodes'])
    except RuntimeError as exc:
        raise StageError('%s: chesso: %s' % (name, exc)) from None
    row = dict(key=item['key'], game=item['game'], ply=item['ply'], ref=item['ref'], played_cost=item['cost'],
               base_move=base, deep_move=deep, mate=0)
    seen = {}
    for label, move in (('base', base), ('deep', deep)):
        if move not in seen:
            board = chess.Board(item['fen'])
            m = chess.Move.from_uci(move)
            if m not in board.legal_moves:
                raise StageError('%s: chesso answered %s, not a legal move here' % (name, move))
            board.push(m)
            engine.new_game()
            try:
                rec = value_of(board.fen(), engine, tb, limit)
            except (EP.EngineError, Refused) as exc:
                raise StageError('%s, after %s: %s' % (name, move, exc)) from None
            seen[move] = rec
        rec = seen[move]
        row['%s_after_v' % label] = rec['v']
        row['%s_cost' % label] = int(item['ref']) + int(rec['v'])
        if rec['sf_mate'] is not None or rec['terminal'] == 'mate':
            row['mate'] = 1
    return item['key'], [row]


def reask_items(events):
    return [{'key': e['key'], 'game': e['idx'], 'ply': e['md_ply'], 'cost': e['md_cost'], 'ref': e['md_v_stm'],
             'fen': e['md_fen']} for e in events]


def cmd_reask(args, out):
    setup(args)
    method = CENSUS.method_commit(args.method_sha, args.root)
    out('S379 oracle, chesso asked again, costed by this step\'s value function (RP8), frame %s' % args.frame)
    out('method   %s' % method)
    pgn_sha = census_pgn_sha(args)
    events_path = fp(args, 'events.tsv')
    if header_values(events_path, 'method') != [method] or header_values(events_path, 'pgn') != [pgn_sha]:
        raise Refused('%s was not classified under method %s and this frame\'s PGN' % (events_path, method))
    every = [e for e in read_rows(events_path) if e['class'] in ('S', 'V', 'L')]
    events = every
    if len(every) > REASK_MAX:
        rng = random.Random(3790 + FRAMES[args.frame])
        events = sorted(rng.sample(every, REASK_MAX), key=lambda e: every.index(e))
        out('%d S, V and L events; %d drawn with random.Random(%d) (U8)' % (len(every), REASK_MAX,
                                                                           3790 + FRAMES[args.frame]))
    else:
        out('%d S, V and L events; every one asked' % len(every))
    head = provenance(method, pgn_sha, args.frame) + [
        'stage reask part all', 'nodes %d' % args.nodes, 'tablebase %s' % (args.syzygy or 'none'),
        'chesso %s sha256 %s at %d and %d nodes' % (args.chesso, CENSUS.file_sha256(args.chesso), args.base_nodes,
                                                     args.deep_nodes),
        'oracle %s' % stockfish_id(args.engine), 'events %d asked %d' % (len(every), len(events))]
    run_items(reask_items(events), args, 'nodes %d' % args.nodes, fp(args, 'raw_reask.tsv'), head, out,
              args.resume, task=_reask_item, fields=REASK_FIELDS, chesso=True)


#-------------------------------------------------------------------------------------------------- calibration

def cmd_calibrate(args, out):
    """60 positions of frame A's sampled losses, at the run's node limit and worker count, and ten chesso re-asks,
    timed on this machine; every stage re-priced from the measured figures (accept (4), RP12)."""
    setup(args)
    method = CENSUS.method_commit(args.method_sha, args.root)
    out('S379 calibration, frame %s' % args.frame)
    out('method   %s' % method)
    pgn_sha = check_pgn(args)
    sample = read_rows(fp(args, 'sample.tsv'))
    losses = [r for r in sample if r['stratum'] == 'loss']
    rng = random.Random(379060)
    size = getattr(args, 'calibration_positions', None) or CALIBRATION_POSITIONS
    # N2: the sampled losses in one seeded order; a game the two replays refuse is skipped and the next one takes
    # its place, as `score` drops it.
    order = rng.sample(losses, len(losses))
    games, _ = frame_games(args.pgn, {int(r['idx']) for r in order})
    items, skipped = [], []
    for r in order:
        if len(items) == size:
            break
        g = games[int(r['idx'])]
        try:
            positions = positions_of(args.converter, [san for san, _ in g['moves']])
        except ReplayMismatch as exc:
            skipped.append('%s (ply %s)' % (r['idx'], exc.ply))
            continue
        ply = rng.choice(range(int(r['start_ply']), g['plies']))
        items.append({'key': 'g%s' % r['idx'], 'name': 'game %s' % r['idx'], 'per_position': True,
                      'positions': game_positions(g, ply, positions)[:1]})
    out('calibration: %d sampled losses skipped as the two replays refuse them%s' % (
        len(skipped), (': ' + ', '.join(skipped)) if skipped else ''))
    if len(items) < size:
        raise Refused('only %d sampled losses pass the two replays, %d needed' % (len(items), size))
    sf = stockfish_id(args.engine)
    head = provenance(method, pgn_sha, args.frame) + ['stage calibration part all', 'nodes %d' % args.nodes,
                                                      'tablebase %s' % (args.syzygy or 'none'), 'oracle %s' % sf]
    started = time.time()
    run_items(items, args, 'nodes %d' % args.nodes, fp(args, 'calibration_raw.tsv'), head, out, False)
    per = (time.time() - started) * args.workers / len(items)
    # The ten re-asks: the first ten timed positions, chesso's answer at both node counts, both costed.
    raw = {r['key']: r for r in read_rows(fp(args, 'calibration_raw.tsv'))}
    reasks = [{'key': it['key'], 'game': it['key'][1:], 'ply': it['positions'][0]['ply'], 'cost': '',
               'ref': raw[it['key']]['v'], 'fen': it['positions'][0]['fen']}
              for it in items if not raw[it['key']]['terminal']][:getattr(args, 'calibration_reasks', None)
                                                                  or CALIBRATION_REASKS]
    started = time.time()
    run_items(reasks, args, 'nodes %d' % args.nodes, fp(args, 'calibration_reask.tsv'),
              head + ['chesso %s sha256 %s' % (args.chesso, CENSUS.file_sha256(args.chesso))], out, False,
              task=_reask_item, fields=REASK_FIELDS, chesso=True)
    per_reask = (time.time() - started) * min(args.workers, len(reasks)) / len(reasks)
    write_rows(fp(args, 'calibration.tsv'), ['positions', 'workers', 'nodes', 's_position_worker', 'reasks',
                                             's_reask_worker', 'oracle'],
               [{'positions': len(items), 'workers': args.workers, 'nodes': args.nodes,
                 's_position_worker': '%.4f' % per, 'reasks': len(reasks), 's_reask_worker': '%.3f' % per_reask,
                 'oracle': sf}], head)
    out('')
    out('CALIBRATION: %d positions at %d nodes, %d workers: %.3f s a position a worker; %d chesso re-asks: %.2f s '
        'a re-ask a worker' % (len(items), args.nodes, args.workers, per, len(reasks), per_reask))
    out('oracle   %s' % sf)
    for frame in sorted(FRAMES):
        other = argparse.Namespace(**dict(vars(args), frame=frame, pgn=None))
        setup(other)
        if os.path.exists(fp(other, 'sample.tsv')):
            price(other, out)


def stage_prices(args, per, per_reask, w):
    """[(stage, positions, expected seconds)] for a frame, from its own sample and the calibrated figures at the
    calibration's `w` workers."""
    sample = read_rows(fp(args, 'sample.tsv'))
    counts = {}
    for r in sample:
        counts[r['stratum']] = counts.get(r['stratum'], 0) + positions_count(r)
    bookexit = len(read_rows(fp(args, 'bookexit.tsv'))) if os.path.exists(fp(args, 'bookexit.tsv')) else 0
    if os.path.exists(fp(args, 'confirm.tsv')):
        confirm, how = len(read_rows(fp(args, 'confirm.tsv'))), 'the confirmation list'
    else:
        events = sum(1 for r in sample if r['stratum'] in ('loss', 'draw', 'audit'))
        confirm, how = 2 * events, 'at most 2 a sampled loss or draw'
    reask = min(REASK_MAX, sum(1 for r in sample if r['stratum'] == 'loss') +
                sum(1 for r in sample if r['stratum'] == 'draw'))
    rows = [('losses, with %d book exits' % bookexit, counts.get('loss', 0) + bookexit,
             (counts.get('loss', 0) + bookexit) * per / w)]
    if 'draw' in counts or 'audit' in counts:
        n = counts.get('draw', 0) + counts.get('audit', 0)
        rows.append(('draws, screened in and audit', n, n * per / w))
    rows.append(('control wins', counts.get('win', 0), counts.get('win', 0) * per / w))
    rows.append(('confirmation at 10x the nodes, %s' % how, confirm, confirm * per * 10 / w))
    rows.append(('chesso asked again, at most %d' % REASK_MAX, reask, reask * per_reask / w))
    return rows


def ceiling(seconds):
    """At least twice the expected time (WATCHERS), two and a half here, never under ten minutes."""
    return max(600, int(math.ceil(2.5 * seconds / 60.0)) * 60)


def price(args, out):
    cal = read_rows(os.path.join(CENSUS.frame_dir('A', getattr(args, 'base', None)), 'calibration.tsv'))[0]
    per, per_reask, workers = float(cal['s_position_worker']), float(cal['s_reask_worker']), int(cal['workers'])
    out('')
    out('frame %s priced at %.3f s a position a worker and %.2f s a re-ask a worker, %d workers:'
        % (args.frame, per, per_reask, workers))
    for name, n, seconds in stage_prices(args, per, per_reask, workers):
        parts = max(1, int(math.ceil(seconds / (3.5 * 3600))))
        out('  %-52s %7d positions  %5.2f h  ceiling %6d s%s' % (
            name, n, seconds / 3600, ceiling(seconds),
            '  FOUR HOURS OR MORE: --parts %d, one run after another, each with ceiling %d s (DEC-155)'
            % (parts, ceiling(seconds / parts)) if seconds >= 4 * 3600 else ''))


def cmd_price(args, out):
    setup(args)
    price(args, out)


#-------------------------------------------------------------------------------------------------- self-test

def stub_engine(path, table, python, best='a1a2'):
    """A UCI stub: each `position fen F` is answered from `table` (F -> [kind, value], 'silent', a move for
    `bestmove`, or {nodes: move}), default `cp 0` and `bestmove <best>`; `best='*legal*'` answers the first of
    python-chess's legal moves, sorted (the tool's list, not a choice). It logs the positions it was sent."""
    with open(path + '.json', 'w') as fh:
        json.dump(table, fh)
    with open(path, 'w') as fh:
        fh.write('#!%s\n' % python + '''import json, sys
table = json.load(open(%r))
log = open(%r, 'a')
fen = None
for line in sys.stdin:
    line = line.strip()
    if line == 'uci':
        print('id name planted stub'); print('uciok', flush=True)
    elif line == 'isready':
        print('readyok', flush=True)
    elif line.startswith('position fen '):
        fen = line[len('position fen '):]
        log.write(fen + '\\n'); log.flush()
    elif line.startswith('go'):
        answer = table.get(fen, ['cp', 0])
        if isinstance(answer, dict):
            answer = answer.get(line.split()[-1], answer['default'])
        best = %r
        if best == '*legal*':
            import chess
            best = sorted(m.uci() for m in chess.Board(fen).legal_moves)[0]
        if answer == 'silent':
            print('bestmove a1a2', flush=True)
        elif isinstance(answer, str):
            print('bestmove ' + answer, flush=True)
        else:
            print('info depth 9 score %%s %%d nodes 1 pv a1a2' %% (answer[0], answer[1]))
            print('bestmove ' + best, flush=True)
    elif line == 'quit':
        break
''' % (path + '.json', path + '.log', best))
    os.chmod(path, 0o755)
    return path


def fast_converter(path, sans_lists, lie_at=None):
    """`pgn_to_positions`'s shape -- ply, san, lan, fen before, phase (planted as 24 - ply // 8, floored at 0),
    then the final row -- computed once here, in-process with python-chess, and served by a `/bin/sh` lookup keyed
    by the md5 of the SAN text it is fed: a converter call costs a `cat`, not a python start (the first version of
    this self-test spent 41 CPU-s starting python per game). `lie_at` bumps one FEN's halfmove counter, the
    planted disagreement the two replays must refuse."""
    import chess
    import hashlib
    os.makedirs(path + '.rows')
    for sans in sans_lists:
        b = chess.Board()
        rows = []

        def fen(ply):
            f = b.fen(en_passant='fen').split()
            if ply == lie_at:
                f[4] = str(int(f[4]) + 1)
            return ' '.join(f)
        for ply, san in enumerate(sans):
            m = b.parse_san(san)
            rows.append('%d\t%s\t%s\t%s\t%d' % (ply, san, m.uci()[:4], fen(ply), max(0, 24 - ply // 8)))
            b.push(m)
        rows.append('%d\t-\t-\t%s\t%d' % (len(sans), fen(len(sans)), max(0, 24 - len(sans) // 8)))
        key = hashlib.md5(' '.join(sans).encode()).hexdigest()
        with open(os.path.join(path + '.rows', key), 'w') as fh:
            fh.write('\n'.join(rows) + '\n')
    with open(path, 'w') as fh:
        fh.write('#!/bin/sh\nkey=$(md5sum | cut -c1-32)\n[ -f "%s.rows/$key" ] || { echo "no planted rows at ply 0" '
                 '>&2; exit 1; }\ncat "%s.rows/$key"\n' % (path, path))
    os.chmod(path, 0o755)
    return path


def planted_sans(chess, pgn):
    """Every game's SAN list and every book line of a planted PGN, the inputs a converter is fed."""
    with open(pgn) as fh:
        raw = CENSUS.split_pgn(fh.read())
    out = []
    for i, (h, body) in enumerate(raw):
        g = CENSUS.read_game(i, h, body)
        out.append([san for san, _ in g['moves']])
        out.append([san for san, c in g['moves'] if c['book']])
    return out


# Planted move lists. Whether a final position is mate or stalemate is python-chess's to say at test time, never
# this file's: the test reads `is_checkmate()` and `is_stalemate()` and requires both to occur among them.
PLANTED_ENDS = ['f3 e5 g4 Qh4#',
                'e3 a5 Qh5 Ra6 Qxa5 h5 h4 Rah6 Qxc7 f6 Qxd7+ Kf7 Qxb7 Qd3 Qxb8 Qh7 Qxc8 Kg6 Qe6']


def planted_legal_frame(chess, extra_losses=0):
    """Four pairs of fastchess-shaped games against two anchors, and `extra_losses` more pairs chesso loses with
    both colours against Anchor X. Moves are chosen by a seeded RNG among python-chess's legal moves, or are
    PLANTED_ENDS; the two games of a pair share their book plies; scores are planted. The two PLANTED_ENDS games
    take their result from python-chess's verdict on their last position (chesso on the mated side, so the mate
    is a chesso loss); every other result is a planted label."""
    rng = random.Random(379379)
    C, X, Y = 'chesso-test', 'Anchor X', 'Anchor Y'

    def legal(n, prefix):
        b = chess.Board()
        sans = list(prefix)
        for san in sans:
            b.push_san(san)
        while len(sans) < n and any(b.legal_moves):
            m = rng.choice(sorted(b.legal_moves, key=lambda m: m.uci()))
            sans.append(b.san(m))
            b.push(m)
        return sans

    def game(rnd, white, black, result, termination, sans, reason, book):
        plies = [(san, 'book' if i < book else '%+.2f/%d 0.100s' % (((i * 37) % 300 - 150) / 100.0, 10))
                 for i, san in enumerate(sans)]
        return CENSUS.planted_game(rnd, white, black, result, termination, plies, reason)

    def ending(sans):
        b = chess.Board()
        for san in sans:
            b.push_san(san)
        return b

    mate, stale = PLANTED_ENDS[0].split(), PLANTED_ENDS[1].split()
    out = []
    b = ending(mate)
    if b.is_checkmate():
        mated_white = b.turn == chess.WHITE
        white, black = (C, X) if mated_white else (X, C)
        result, reason = ('0-1', 'Black mates') if mated_white else ('1-0', 'White mates')
    else:
        white, black, result, reason = C, X, '1/2-1/2', 'Draw by adjudication'
    out.append(game(1, white, black, result, 'normal' if b.is_checkmate() else 'adjudication', mate, reason, 2))
    other = (X, C) if white == C else (C, X)
    out.append(game(1, other[0], other[1], '1/2-1/2', 'adjudication', legal(30, mate[:2]), 'Draw by adjudication',
                    2))
    b = ending(stale)
    result, reason, term = (('1/2-1/2', 'Draw by stalemate', 'normal') if b.is_stalemate() else
                            ('1/2-1/2', 'Draw by adjudication', 'adjudication'))
    out.append(game(2, C, Y, result, term, stale, reason, 2))
    out.append(game(2, Y, C, '1/2-1/2', 'adjudication', legal(24, stale[:2]), 'Draw by adjudication', 2))
    book = legal(4, ())
    out.append(game(3, C, X, '1-0', 'adjudication', legal(26, book), 'White wins by adjudication', 4))
    out.append(game(3, X, C, '0-1', 'adjudication', legal(27, book), 'Black wins by adjudication', 4))
    book = legal(4, ())
    out.append(game(4, C, Y, '0-1', 'adjudication', legal(32, book), 'Black wins by adjudication', 4))
    out.append(game(4, Y, C, '1-0', 'adjudication', legal(28, book), 'White wins by adjudication', 4))
    for k in range(extra_losses):
        book, anchor = legal(4, ()), (X, Y)[k % 2]
        out.append(game(5 + k, C, anchor, '0-1', 'adjudication', legal(12, book), 'Black wins by adjudication', 4))
        out.append(game(5 + k, anchor, C, '1-0', 'adjudication', legal(12, book), 'White wins by adjudication', 4))
    return ''.join(out)


class StubTable:
    """A tablebase that answers one planted (WDL, DTZ) for every position: the value function's branch is under
    test, not the tables. `missing` makes it raise as python-chess does for a table it lacks."""

    def __init__(self, wdl, dtz, missing=False):
        self.wdl, self.dtz, self.missing, self.asked = wdl, dtz, missing, 0

    def probe_wdl(self, board):
        self.asked += 1
        if self.missing:
            raise KeyError('planted: no table')
        return self.wdl

    def probe_dtz(self, board):
        return self.dtz


def expected_sample_ids(frame, games):
    """Re-derives the sample's ids in the test itself (RP3): its own literal seeds, 379 + 0, 1, 2 for A, B, C, and
    rng.sample over each stratum's games in PGN order, in the documented consumption order. Shares only
    loss_alloc and largest_remainder with the code, each tested on its own above."""
    rng = random.Random(379 + {'A': 0, 'B': 1, 'C': 2}[frame])
    anchors = sorted({g['anchor'] for g in games})
    ids = []
    pool = lambda keep: sorted((g for g in games if keep(g)), key=lambda g: int(g['idx']))
    for a in anchors:
        w = pool(lambda g: g['anchor'] == a and g['chesso'] == 'L' and g['colour'] == 'w')
        b = pool(lambda g: g['anchor'] == a and g['chesso'] == 'L' and g['colour'] == 'b')
        nw, nb = loss_alloc(len(w), len(b))
        ids += [('loss', g['idx']) for g in rng.sample(w, nw)] + [('loss', g['idx']) for g in rng.sample(b, nb)]
    strata = [('win', lambda g: g['chesso'] == 'W', 60)]
    if frame != 'C':
        strata = [('draw', lambda g: g['chesso'] == 'D' and int(g['screen']) >= 0, 120),
                  ('audit', lambda g: g['chesso'] == 'D' and int(g['screen']) < 0, 40)] + strata
    for stratum, keep, total in strata:
        pools = {a: pool(lambda g: g['anchor'] == a and keep(g)) for a in anchors}
        alloc = largest_remainder(total, [(a, len(pools[a])) for a in anchors])
        for a in anchors:
            ids += [(stratum, g['idx']) for g in rng.sample(pools[a], alloc[a])]
    return sorted(ids)


def self_test(argv, units_only=False):
    """`units_only`: sections 1 to 3 alone, the ones that need no planted frame, for a mutation check (RP3)."""
    # The caller's repository stays out (S418): every variable git lists as naming a
    # repository is cleared before the self-test runs git. DEV_MANUAL.md, "Test".
    for name in subprocess.run(['git', 'rev-parse', '--local-env-vars'], check=True,
                               stdout=subprocess.PIPE, text=True).stdout.split():
        os.environ.pop(name, None)
    # And none of the caller's git configuration (S420): no global and no system file, for
    # git here and in every program the self-test starts. DEV_MANUAL.md, "Test".
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
    try:
        import chess
        import chess.syzygy
    except ImportError:
        python = argv[0] if argv else os.path.expanduser('~/.venv/chess/bin/python')
        ok = os.path.exists(python) and subprocess.run([python, '-I', '-c', 'import chess'],
                                                       capture_output=True).returncode == 0
        if not ok:
            print('S379_oracle self-test: SKIPPED -- [%s] cannot import python-chess' % python)
            return SKIP
        os.execv(python, [python, '-I', os.path.abspath(__file__),
                          '--self-test-units' if units_only else '--self-test'] + argv)
    python = sys.executable
    failures = []

    def expect(what, got, want):
        ok = got == want
        print('%s  %s: got %r%s' % ('ok  ' if ok else 'FAIL', what, got, '' if ok else ', want %r' % (want,)))
        if not ok:
            failures.append(what)

    tmp = tempfile.mkdtemp(prefix='s379-oracle.')
    lines = []
    try:
        # 1. The U3 rule on planted (WDL, DTZ, counter) triples, and the allocation arithmetic.
        expect('U3: win with room', tb_rule(2, 13, 0), (1000, 0))
        expect('U3: win at h + n = 99', tb_rule(2, 40, 59), (1000, 0))
        expect('U3: win at h + n = 100, uncertain: draw value and flag', tb_rule(2, 40, 60), (0, 1))
        expect('U3: win at h + n = 101: draw', tb_rule(2, 40, 61), (0, 0))
        expect('U3: loss with room, DTZ negative', tb_rule(-2, -30, 10), (-1000, 0))
        expect('U3: loss at 100 from the loser\'s side', tb_rule(-2, -50, 50), (0, 1))
        expect('U3: cursed win and blessed loss are draws', (tb_rule(1, 110, 0), tb_rule(-1, -110, 0)),
               ((0, 0), (0, 0)))
        expect('largest remainder: 120 over 50/30/20', largest_remainder(120, [('a', 50), ('b', 30), ('c', 20)]),
               {'a': 50, 'b': 30, 'c': 20})
        expect('largest remainder: 10 over 5/3/3 (quotas 4.55, 2.73, 2.73)',
               largest_remainder(10, [('a', 5), ('b', 3), ('c', 3)]), {'a': 4, 'b': 3, 'c': 3})
        expect('largest remainder: equal remainders go in the given order',
               largest_remainder(2, [('a', 1), ('b', 1), ('c', 1)]), {'a': 1, 'b': 1, 'c': 0})
        synthetic = [{'idx': str(i), 'anchor': 'Z', 'colour': 'w', 'chesso': 'D', 'first_own_ply': '4',
                      'screen': str(sc), 'plies': '60'} for i, sc in enumerate((20, 9, -1))]
        rows, _ = draw_sample('A', synthetic, [])
        expect('N3: every sampled game starts at the book exit, screened-in draws too',
               [(r['stratum'], r['start_ply']) for r in rows], [('draw', 4), ('draw', 4), ('audit', 4)])
        rows, _ = draw_sample('C', synthetic, [])
        expect('frame C samples no draws (U4)', rows, [])
        expect('losses: 15 and 15', loss_alloc(40, 40), (15, 15))
        expect('losses: a short colour gives all, the other fills', (loss_alloc(4, 40), loss_alloc(40, 2)),
               ((4, 26), (28, 2)))
        expect('losses: fewer than 30 in all', loss_alloc(3, 6), (3, 6))

        # 2. RP3 (a): sub-sampling from pools larger than the sample. Two anchors; P has 40 and 35 losses, 300
        #    screened-in and 200 screened-out draws, 100 wins; Q a third of each. The expected ids come from the
        #    test's own seeds, and frames A and B must differ.
        big = []
        for anchor, scale in (('P', 3), ('Q', 1)):
            for kind, colour, n in (('L', 'w', 40), ('L', 'b', 35), ('D+', 'w', 300), ('D-', 'b', 200),
                                    ('W', 'w', 100)):
                for _ in range(n * scale // 3):
                    big.append({'idx': str(len(big)), 'anchor': anchor, 'colour': colour, 'chesso': kind[0],
                                'screen': '30' if kind == 'D+' else '-1', 'first_own_ply': '16', 'plies': '90'})
        got = {f: sorted((r['stratum'], r['idx']) for r in draw_sample(f, big, [])[0]) for f in ('A', 'B', 'C')}
        for f in ('A', 'B', 'C'):
            expect('RP3 (a): frame %s\'s sample is random.Random(%d)\'s, re-derived in the test' % (f, 379 + FRAMES[f]),
                   got[f], expected_sample_ids(f, big))
        expect('RP3 (a): sub-sampled where the pool is larger: 30 of P\'s 75 losses and Q\'s 24 whole; 120, 40, 60',
               [sum(1 for s, _ in got['A'] if s == k) for k in ('loss', 'draw', 'audit', 'win')], [54, 120, 40, 60])
        expect('RP3 (a): frames A and B draw different games', got['A'] != got['B'], True)

        # 3. RP3 (b): the tablebase branch of the value function across U3's three bands, with the flag. KRK from
        #    TOOLCHAIN.md with its counter set to 86, 87 and 88; a planted table answering WDL 2, DTZ 13 (the
        #    values TOOLCHAIN.md records for that position), and the real tables when they are here.
        sf_stub = stub_engine(os.path.join(tmp, 'sf_tb'), {}, python)
        engine = EP.Engine(sf_stub)
        try:
            fens = ['8/8/8/8/8/8/R7/K6k w - - %d 60' % h for h in (86, 87, 88)]
            tables = [('planted', StubTable(2, 13))]
            syzygy = os.path.expanduser('~/syzygy')
            if os.path.isdir(syzygy):
                tables.append(('real', chess.syzygy.open_tablebase(syzygy)))
            else:
                print('skip  the real tables: no ~/syzygy here')
            for label, table in tables:
                got_bands = [(value_of(f, engine, table, 'nodes 1')['v'], value_of(f, engine, table, 'nodes 1')
                              ['tb_flag']) for f in fens]
                expect('RP3 (b), %s table: h + 13 = 99 stands, = 100 draw value and flag, = 101 draw' % label,
                       got_bands, [(1000, 0), (0, 1), (0, 0)])
                rec = value_of(fens[0], engine, table, 'nodes 1')
                expect('RP6, %s table: WDL, DTZ, counter beside the ruled value, Stockfish\'s raw answer kept' % label,
                       (rec['tb_wdl'], rec['tb_dtz'], rec['tb_counter'], rec['tb_value'], rec['sf_raw']),
                       (2, 13, 86, 1000, 'cp 0'))
                if label == 'real':
                    table.close()
            castling = '4k3/8/8/8/8/8/8/R3K3 w Q - 0 1'
            planted = StubTable(2, 13)
            rec = value_of(castling, engine, planted, 'nodes 1')
            expect('a castling right keeps the position out of the table (U8)', (planted.asked, rec['tb_value'],
                                                                                 rec['v']), (0, None, 0))
            try:
                value_of(fens[0], engine, StubTable(2, 13, missing=True), 'nodes 1')
                expect('a missing table is refused', 'valued', 'Refused')
            except Refused:
                expect('a missing table is refused', 'Refused', 'Refused')
        finally:
            engine.close()
        loud = stub_engine(os.path.join(tmp, 'sf_loud'), {fens[2]: ['cp', 1500]}, python)
        engine = EP.Engine(loud)
        try:
            rec = value_of(fens[2], engine, None, 'nodes 1')
            expect('RP6: a raw cp 1500 is kept unclamped beside the clamped 1000', (rec['sf_raw'], rec['sf_cp']),
                   ('cp 1500', 1000))
        finally:
            engine.close()

        if units_only:
            raise StopIteration

        # 4. A planted frame through the census and the sample, under the fixed layout.
        repo, sha = CENSUS.planted_method_repo(os.path.join(tmp, 'repo'), with_mark=True)
        pgn = os.path.join(tmp, 'games.pgn')
        with open(pgn, 'w') as fh:
            fh.write(planted_legal_frame(chess))
        base = os.path.join(tmp, 's379')
        fdir = CENSUS.frame_dir('A', base)
        os.makedirs(fdir)
        status = CENSUS.run(pgn, 'C', games_out=os.path.join(fdir, 'games.tsv'),
                            pairs_out=os.path.join(fdir, 'pairs.tsv'), out=lines.append, method_sha=sha, root=repo)
        expect('census of the planted legal frame', status, 0)
        pgn_big = os.path.join(tmp, 'big.pgn')
        with open(pgn_big, 'w') as fh:
            fh.write(planted_legal_frame(chess, extra_losses=16))
        sans_small, sans_big = planted_sans(chess, pgn), planted_sans(chess, pgn_big)
        conv = fast_converter(os.path.join(tmp, 'conv'), sans_small + sans_big)
        engine = stub_engine(os.path.join(tmp, 'sf'), {}, python)

        def ns(**kw):
            values = dict(frame='A', base=base, root=repo, pgn=pgn, method_sha=sha, engine=engine, syzygy='',
                          converter=conv, chesso=None, nodes=1000, confirm_nodes=5000, base_nodes=10,
                          deep_nodes=20, workers=2, resume=False, stage='losses', part=None, parts=None,
                          calibration_positions=8, calibration_reasks=2)
            values.update(kw)
            return argparse.Namespace(**values)

        cmd_sample(ns(), lines.append)
        sample = read_rows(os.path.join(fdir, 'sample.tsv'))
        strata = {}
        for r in sample:
            strata.setdefault(r['stratum'], []).append(r['idx'])
        games = {r['idx']: r for r in read_rows(os.path.join(fdir, 'games.tsv'))}
        expect('sample: the losses are the frame\'s losses', sorted(strata.get('loss', [])),
               sorted(i for i, g in games.items() if g['chesso'] == 'L'))
        with open(os.path.join(fdir, 'sample.tsv')) as fh:
            head = fh.read()
        expect('sample header: method, PGN sha256, scripts', ('# method %s' % sha in head,
                                                              '# pgn %s' % CENSUS.file_sha256(pgn) in head,
                                                              '# script S379_oracle.py ' in head), (True, True, True))

        # 5. The scoring stage. Planted answer: every position cp 0 except one the stub answers `cp 250`.
        with open(pgn) as fh:
            raw_games = CENSUS.split_pgn(fh.read())
        first_loss = max((int(i) for i in strata['loss']), key=lambda i: int(games[str(i)]['plies']))
        g = CENSUS.read_game(first_loss, *raw_games[first_loss])
        positions = positions_of(conv, [s for s, _ in g['moves']])
        planted_fen = positions[10][0]
        engine = stub_engine(os.path.join(tmp, 'sf'), {planted_fen: ['cp', 250]}, python)
        cmd_score(ns(engine=engine), lines.append)
        raw_path = os.path.join(fdir, 'raw_losses.tsv')
        raw = read_rows(raw_path)
        expect('losses stage: one key per sampled loss and book line', sorted({r['key'] for r in raw}),
               sorted(['g%s' % i for i in strata['loss']] +
                      [r['key'] for r in read_rows(os.path.join(fdir, 'bookexit.tsv'))]))
        mine = [r for r in raw if r['key'] == 'g%d' % first_loss]
        expect('the game is scored from its start ply to its final position',
               [int(r['ply']) for r in mine], list(range(int(games[str(first_loss)]['first_own_ply']),
                                                         g['plies'] + 1)))
        expect('the planted answer lands on its ply', [(r['ply'], r['v']) for r in mine if r['v'] != '0'],
               [('10', '250')])
        expect('the PGN fields ride along: own depth and time', (mine[0]['own_depth'], mine[0]['own_ms']),
               ('10', '100'))
        for key, want in (('method', sha), ('pgn', CENSUS.file_sha256(pgn)), ('nodes', '1000'),
                          ('tablebase', 'none'), ('frame_refused', '0 of %d' % len(sample))):
            expect('raw header: %s' % key, header_values(raw_path, key), [want])

        # 6. Positions with no legal move: python-chess's verdict decides, and the stub is never asked them.
        verdicts = []
        for idx in range(len(raw_games)):
            gg = CENSUS.read_game(idx, *raw_games[idx])
            b = chess.Board()
            for san, _ in gg['moves']:
                b.push_san(san)
            verdicts.append('mate' if b.is_checkmate() else 'stalemate' if b.is_stalemate() else '')
        expect('python-chess calls one planted ending mate and one stalemate', sorted(v for v in verdicts if v),
               ['mate', 'stalemate'])
        cmd_score(ns(engine=engine, stage='wins'), lines.append)
        cmd_score(ns(engine=engine, stage='draws'), lines.append)
        terminal = [r for name in ('raw_losses.tsv', 'raw_wins.tsv', 'raw_draws.tsv')
                    for r in read_rows(os.path.join(fdir, name)) if r['terminal']]
        expect('both terminal endings were scored', sorted(r['terminal'] for r in terminal), ['mate', 'stalemate'])
        expect('each carries python-chess\'s verdict and the rule\'s value',
               [(r['terminal'], r['v']) for r in terminal],
               [(verdicts[int(r['idx'])], '-1000' if verdicts[int(r['idx'])] == 'mate' else '0') for r in terminal])
        sent = set(open(engine + '.log').read().splitlines())
        expect('no terminal position was sent to the engine', any(r['fen'] in sent for r in terminal), False)

        # 7. RP7: a PGN whose sha256 is not the census's is refused before anything is scored.
        other_pgn = os.path.join(tmp, 'other.pgn')
        with open(other_pgn, 'w') as fh:
            fh.write(open(pgn).read() + '\n')
        try:
            cmd_score(ns(engine=engine, pgn=other_pgn), lines.append)
            expect('RP7: another PGN is refused', 'scored', 'Refused')
        except Refused as exc:
            expect('RP7: another PGN is refused', 'the census read' in str(exc), True)

        # 8. RP1: the two replays disagree at ply 7. Every sampled game that reaches it is listed with its round,
        #    the ply and both FENs; over 5 % of the frame's sample the stage ends FAILED, before any position.
        liar = fast_converter(os.path.join(tmp, 'liar'), sans_small, lie_at=7)
        lines_l = []
        try:
            cmd_score(ns(engine=engine, converter=liar), lines_l.append)
            expect('RP1: refusals over 5 % fail the stage', 'scored', 'Refused')
        except Refused as exc:
            expect('RP1: refusals over 5 % fail the stage', 'over 5 %' in str(exc), True)
        refusals = read_rows(os.path.join(fdir, 'refused_losses.tsv'))
        reach = sorted(i for i in strata['loss'] if int(games[i]['plies']) >= 7)
        expect('RP1: the stage\'s refused games, listed', sorted(r['idx'] for r in refusals if r['stratum'] == 'loss'),
               reach)
        r0 = [r for r in refusals if r['stratum'] == 'loss'][0]
        expect('RP1: each with its round, the ply and both FENs, which differ',
               (r0['round'] == games[r0['idx']]['round'], r0['ply'], r0['converter_fen'] != r0['pychess_fen']),
               (True, '7', True))
        # Under the 5 % line: a frame with 32 more losses, the liar at the last ply of the longest sampled game.
        base_big = os.path.join(tmp, 's379big')
        fdir_big = CENSUS.frame_dir('A', base_big)
        os.makedirs(fdir_big)
        CENSUS.run(pgn_big, 'C', games_out=os.path.join(fdir_big, 'games.tsv'),
                   pairs_out=os.path.join(fdir_big, 'pairs.tsv'), out=lines.append, method_sha=sha, root=repo)
        cmd_sample(ns(base=base_big, pgn=pgn_big), lines.append)
        sample_big = read_rows(os.path.join(fdir_big, 'sample.tsv'))
        lie = max(int(r['plies']) for r in sample_big)
        long_ones = [r['idx'] for r in sample_big if int(r['plies']) >= lie]
        liar_big = fast_converter(os.path.join(tmp, 'liar_big'), sans_big, lie_at=lie)
        lines_b = []
        cmd_score(ns(base=base_big, pgn=pgn_big, engine=engine, converter=liar_big), lines_b.append)
        scored = {r['key'] for r in read_rows(os.path.join(fdir_big, 'raw_losses.tsv'))}
        refused_big = read_rows(os.path.join(fdir_big, 'refused_losses.tsv'))
        expect('RP1: under 5 %% (%d of %d), the refused games are dropped and the rest scored'
               % (len(long_ones), len(sample_big)),
               (0 < len(long_ones) <= 0.05 * len(sample_big), sorted(r['idx'] for r in refused_big
                                                                 if r['stratum'] == 'loss'),
                any('g%s' % i in scored for i in long_ones)),
               (True, sorted(i for i in long_ones if i in {r['idx'] for r in sample_big if r['stratum'] == 'loss'}),
                False))
        expect('RP1: the header counts the frame\'s refusals', header_values(os.path.join(fdir_big, 'raw_losses.tsv'),
                                                                            'frame_refused'),
               ['%d of %d' % (len(long_ones), len(sample_big))])

        # 9. The engine refuses a position: the run stops naming the game and the ply; resume keeps what it had.
        silent = stub_engine(os.path.join(tmp, 'sf2'), {planted_fen: 'silent'}, python)
        try:
            cmd_score(ns(engine=silent, workers=1), lines.append)
            expect('a silent answer stops the run', 'ran on', 'StageError')
        except StageError as exc:
            expect('a silent answer stops the run naming game and ply', 'game %d, ply 10:' % first_loss in str(exc),
                   True)
        expect('the refused game is not in the file', 'g%d' % first_loss in {r['key'] for r in read_rows(raw_path)},
               False)
        cmd_score(ns(engine=engine, resume=True), lines.append)
        expect('resume scores the rest, each game once (one final position a game)',
               sorted(r['key'] for r in read_rows(raw_path) if r['san'] == '-' and r['role'] == 'game'),
               sorted('g%s' % i for i in strata['loss']))
        # N4: a file another run wrote -- here another sha256 for this script -- is not resumed.
        with open(raw_path) as fh:
            kept = fh.read()
        with open(raw_path, 'w') as fh:
            fh.write(kept.replace('# script S379_oracle.py %s' % SCRIPTS['S379_oracle.py'],
                                  '# script S379_oracle.py %s' % ('0' * 64)))
        try:
            cmd_score(ns(engine=engine, resume=True), lines.append)
            expect('N4: resume refuses a file another script wrote', 'resumed', 'Refused')
        except Refused as exc:
            expect('N4: resume refuses a file another script wrote, naming the key', 'script' in str(exc), True)
        with open(raw_path, 'w') as fh:
            fh.write(kept)

        # 10. Splitting by anchor (RP5): a fixed assignment from the sample; the parts cover the stage once.
        groups, loads = split_anchors(sample_big, 'losses', 2)
        expect('split: every anchor once, the largest first', sorted(a for g in groups for a in g),
               sorted({r['anchor'] for r in sample_big if r['stratum'] == 'loss'}))
        os.remove(os.path.join(fdir_big, 'raw_losses.tsv'))
        for part in (1, 2):
            cmd_score(ns(base=base_big, pgn=pgn_big, engine=engine, part=part, parts=2), lines.append)
        keys = [{r['key'] for r in read_rows(os.path.join(fdir_big, 'raw_losses_%dof2.tsv' % p))} for p in (1, 2)]
        expect('split: the two parts hold disjoint games, book exits with part 1 only',
               (keys[0] & keys[1], any(k.startswith('b') for k in keys[1]), any(k.startswith('b') for k in keys[0])),
               (set(), False, True))
        expect('split: a part records its N in the header', header_values(
            os.path.join(fdir_big, 'raw_losses_2of2.tsv'), 'stage'), ['losses part 2of2'])
        # N6: --part alone, an unsplit run beside the parts, and a part of another N are refused at the start.
        for what, kw in (('--part without --parts', dict(part=1)),
                         ('an unsplit run beside parts', {}),
                         ('a part of 3 beside parts of 2', dict(part=1, parts=3))):
            try:
                cmd_score(ns(base=base_big, pgn=pgn_big, engine=engine, **kw), lines.append)
                expect('N6: refused, %s' % what, 'ran', 'Refused')
            except Refused:
                expect('N6: refused, %s' % what, 'Refused', 'Refused')

        # 11. Confirmation: one position at a time, each after its own ucinewgame.
        write_rows(os.path.join(fdir, 'confirm.tsv'), ['key', 'idx', 'ply', 'role', 'phase', 'fen'],
                   [{'key': 'g%d/before' % first_loss, 'idx': first_loss, 'ply': 10, 'role': 'before',
                     'fen': planted_fen},
                    {'key': 'g%d/after' % first_loss, 'idx': first_loss, 'ply': 11, 'role': 'after',
                     'fen': positions[11][0]}], ['method %s' % sha])
        cmd_confirm(ns(engine=engine, workers=1), lines.append)
        confirm_path = os.path.join(fdir, 'raw_confirm.tsv')
        expect('confirm: both positions, the planted value at the first, the confirm node count',
               [(r['role'], r['v'], r['nodes']) for r in read_rows(confirm_path)],
               [('before', '250', '5000'), ('after', '0', '5000')])
        expect('confirm header: nodes', header_values(confirm_path, 'nodes'), ['5000'])
        expect('N5: the confirmation records the list it was made from', header_values(confirm_path, 'confirm_list'),
               [CENSUS.file_sha256(os.path.join(fdir, 'confirm.tsv'))])
        with open(os.path.join(fdir, 'confirm.tsv'), 'a') as fh:
            fh.write('g%d/extra\t%d\t12\tafter\t\t%s\n' % (first_loss, first_loss, positions[12][0]))
        try:
            cmd_confirm(ns(engine=engine, workers=1, resume=True), lines.append)
            expect('N5: confirm --resume refuses a confirmation made from another list', 'resumed', 'Refused')
        except Refused as exc:
            expect('N5: confirm --resume refuses a confirmation made from another list', 'confirm_list' in str(exc),
                   True)

        # 12. RP8: the re-ask costed by this step's value function. A planted chesso stub answers two legal moves
        #     python-chess lists for the position (the tool's list, not a choice of this file's); the stub oracle
        #     answers cp 0 after the first and cp 80 after the second from the side then to move.
        board = chess.Board(planted_fen)
        legal = sorted(m.uci() for m in board.legal_moves)
        after = {}
        for move in legal[:2]:
            b = chess.Board(planted_fen)
            b.push(chess.Move.from_uci(move))
            after[move] = b.fen()
        chesso = stub_engine(os.path.join(tmp, 'chesso'), {planted_fen: {'10': legal[0], '20': legal[1],
                                                                          'default': legal[0]}}, python)
        oracle = stub_engine(os.path.join(tmp, 'sf_reask'), {after[legal[1]]: ['cp', 80]}, python)
        events = os.path.join(fdir, 'events.tsv')
        write_rows(events, ['key', 'idx', 'class', 'md_ply', 'md_cost', 'md_v_stm', 'md_fen'],
                   [{'key': 'g%d' % first_loss, 'idx': first_loss, 'class': 'S', 'md_ply': 10, 'md_cost': 300,
                     'md_v_stm': 250, 'md_fen': planted_fen},
                    {'key': 'g99', 'idx': 99, 'class': 'O', 'md_ply': 1, 'md_cost': 1, 'md_v_stm': 0,
                     'md_fen': planted_fen}], ['method %s' % sha, 'pgn %s' % CENSUS.file_sha256(pgn)])
        lines_r = []
        cmd_reask(ns(engine=oracle, chesso=chesso, workers=1), lines_r.append)
        rows = read_rows(os.path.join(fdir, 'raw_reask.tsv'))
        expect('RP8: base and deep moves, each costed as ref + v after', [
            (r['base_move'], r['deep_move'], r['base_cost'], r['deep_cost']) for r in rows],
            [(legal[0], legal[1], '250', '330')])
        expect('RP9: the log names the population', any('1 S, V and L events' in l for l in lines_r), True)

        # 13. The calibration with its ten re-asks (RP12), on the bigger planted frame; prices with ceilings.
        lines_c = []
        any_chesso = stub_engine(os.path.join(tmp, 'chesso_any'), {}, python, best='*legal*')
        cmd_calibrate(ns(base=base_big, pgn=pgn_big, engine=engine, chesso=any_chesso, workers=2), lines_c.append)
        cal = read_rows(os.path.join(fdir_big, 'calibration.tsv'))[0]
        expect('calibration: the positions and re-asks asked for, timed (60 and 10 on the machine)',
               (cal['positions'], cal['reasks']), ('8', '2'))
        expect('calibration: every stage priced with a ceiling', sum(1 for l in lines_c if 'ceiling' in l) >= 4,
               True)
        expect('ceilings are at least twice the time and never under 600 s', (ceiling(3600), ceiling(10)),
               (9000, 600))
        # N2: a sampled loss the two replays refuse is skipped and the next in the seeded order takes its place;
        #     with every other loss needed, the calibration still runs, and with one more it refuses.
        losses_big = [r['idx'] for r in sample_big if r['stratum'] == 'loss']
        lines_n2 = []
        cmd_calibrate(ns(base=base_big, pgn=pgn_big, engine=engine, chesso=any_chesso, workers=2,
                         converter=liar_big, calibration_positions=len(losses_big) - 1), lines_n2.append)
        timed = {r['key'] for r in read_rows(os.path.join(fdir_big, 'calibration_raw.tsv'))}
        refused_ids = {'g%s' % i for i in long_ones}
        expect('N2: the refused loss is skipped, the others all timed, the skip said',
               (timed & refused_ids, len(timed), any(l.startswith('calibration: 1 sampled losses skipped')
                                                      for l in lines_n2)), (set(), len(losses_big) - 1, True))
        try:
            cmd_calibrate(ns(base=base_big, pgn=pgn_big, engine=engine, chesso=any_chesso, workers=2,
                             converter=liar_big, calibration_positions=len(losses_big)), lines.append)
            expect('N2: too few losses pass the two replays: refused', 'ran', 'Refused')
        except Refused as exc:
            expect('N2: too few losses pass the two replays: refused', 'pass the two replays' in str(exc), True)
        priced = []
        cmd_price(argparse.Namespace(frame='A', base=base_big), priced.append)
        expect('price, as the command line calls it (no --workers): the calibration\'s figures',
               ('priced at' in priced[1], sum(1 for l in priced if 'ceiling' in l)), (True, 5))

        # 14. No frame opened without the method commit, and no option reaches another repository.
        try:
            cmd_score(ns(method_sha=None), lines.append)
            expect('score without --method-sha is refused', 'ran', 'Refused')
        except Refused:
            expect('score without --method-sha is refused', 'Refused', 'Refused')
        done = subprocess.run([sys.executable, '-I', os.path.abspath(__file__), 'score', '--frame', 'A',
                               '--stage', 'losses', '--method-sha', sha, '--root', repo],
                              capture_output=True, text=True, timeout=60)
        expect('RP4/RP13: --root is no option, and the bad command line ends with the marker',
               (done.returncode, done.stdout.strip().splitlines()[-1].startswith('S379-ORACLE-FAILED')), (2, True))
    except StopIteration:
        pass
    except Exception:  # noqa: BLE001 -- printed whole and counted as a failure
        traceback.print_exc()
        failures.append('an exception')
        print('\n'.join(lines[-30:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('%d failure(s)' % len(failures))
    return 1 if failures else 0


#-------------------------------------------------------------------------------------------------- main

def main(argv):
    if argv[:1] == ['--self-test']:
        return self_test(argv[1:])
    if argv[:1] == ['--self-test-units']:
        return self_test(argv[1:], units_only=True)
    parser = CENSUS.marked_parser('S379-ORACLE-FAILED')
    p = parser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='mode', required=True)

    def common(q, engine=True):
        q.add_argument('--frame', choices=sorted(FRAMES), required=True)
        q.add_argument('--method-sha')
        if engine:
            q.add_argument('--workers', type=int, default=6)
            q.add_argument('--resume', action='store_true')

    common(sub.add_parser('sample'), engine=False)
    common(sub.add_parser('price'), engine=False)
    q = sub.add_parser('score')
    common(q)
    q.add_argument('--stage', choices=sorted(STAGES), required=True)
    q.add_argument('--part', type=int)
    q.add_argument('--parts', type=int, help='split the stage by anchor (DEC-155), --part 1 to --parts N')
    common(sub.add_parser('confirm'))
    common(sub.add_parser('reask'))
    common(sub.add_parser('calibrate'))
    args = p.parse_args(argv)
    if bool(getattr(args, 'parts', None)) != bool(getattr(args, 'part', None)):
        p.error('--part and --parts go together (N6)')
    try:
        import chess  # noqa: F401 -- every mode but sample and price needs it; refused here, not halfway
    except ImportError:
        if args.mode not in ('sample', 'price'):
            print('S379-ORACLE-FAILED %s: this python has no python-chess; run it with ~/.venv/chess/bin/python'
                  % args.mode)
            return 1
    try:
        {'sample': cmd_sample, 'score': cmd_score, 'confirm': cmd_confirm, 'reask': cmd_reask,
         'calibrate': cmd_calibrate, 'price': cmd_price}[args.mode](args, lambda line: print(line, flush=True))
    except (Refused, StageError, EP.EngineError) as exc:
        print('S379-ORACLE-FAILED %s: %s' % (args.mode, exc), flush=True)
        return 1
    except BaseException as exc:  # noqa: BLE001 -- the marker is the run's last action whatever ended it
        traceback.print_exc()
        print('S379-ORACLE-FAILED %s: %s: %s' % (args.mode, type(exc).__name__, exc), flush=True)
        return 1
    print('S379-ORACLE-DONE %s' % args.mode, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
