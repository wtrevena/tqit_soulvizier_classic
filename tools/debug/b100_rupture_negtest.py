#!/usr/bin/env python3
"""build108 BL-R266-TEXT-6 / TEXT-13: negative + positive tests for the Earth
Rupture family in the B100 weapon/hand gate contract.

The B100 CONTRACT (tools/patches/weapon_gate_truth.py) now holds the two Rupture
pairs: SV's Rupture drxflamesurge with its Flare (gate read through
'gate_record' = drxflamesurge) and Barrage, all Staff + RangedOneHand (thrown),
and the b38 graft Flame Surge drxrupture with Flame Arch, Staff + Bow. Both
halves of the gate must red when one side moves without the other:
  DB half   = weapon_gate_truth.find_gate_drift (verify() in the arz build)
  TEXT half = validate_weapon_gate_text.validate (in the Text.arc build)

  CONTROL  the given arz + Text.arc                         -> both halves GREEN
  PLANT 1  scratch arz, drxflamesurge Bow = 1               -> RED, names Rupture
                                                               AND Flare (gate_record)
  PLANT 2  scratch arz, drxrupture Bow = 0                  -> RED, names Flame Surge
  PLANT 3  scratch Text, tagFlareDESC back to SV's
           "staff attacks" wording                          -> TEXT RED, names tagFlareDESC
  PLANT 4  scratch Text, tagBarrageDESC says
           "staff and bow attacks"                          -> TEXT RED, names tagBarrageDESC

A plant passes only when the gate goes RED AND its failure text names the
planted record or tag. Plants are written to a scratch folder (default: a new
temporary folder, removed afterwards); the inputs are never modified.

Usage:
    py tools/debug/b100_rupture_negtest.py <built.arz> <built Text.arc> [<base Text_EN.arc>] [--scratch <dir>]
Exit 0 = every subtest behaved as specified, 1 = not, 2 = usage.
"""
import contextlib
import io
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))              # tools/
sys.path.insert(0, str(HERE.parent / 'patches'))  # tools/patches/

from arz_patcher import ArzDatabase              # noqa: E402
from arc_patcher import ArcArchive               # noqa: E402
import weapon_gate_truth as WGT                  # noqa: E402
import validate_weapon_gate_text as VWG          # noqa: E402

OLD_FLARE = ("Increases fire damage on staff attacks, turning the caster's staff "
             "into an instrument of destruction.")
BOW_BARRAGE = ("Adds burn damage and a chance to pass through enemies to Rupture's "
               "staff and bow attacks.")


def db_half(db):
    """(GREEN?, drift lines) for the DB half on an in-memory db."""
    drift = WGT.find_gate_drift(db)
    return (not drift), [f"{rec}: {msg}" for rec, msg in drift]


def text_half(arz, text, base):
    """(GREEN?, captured output) for the TEXT half on files."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = VWG.validate(str(arz), str(text), base)
    out = buf.getvalue()
    return rc == 0, out


def failure_lines(out):
    return [ln for ln in out.splitlines() if 'GATE FAILURE' in ln]


def names_all(lines, needles):
    blob = '\n'.join(lines)
    return [n for n in needles if n not in blob]


def plant_text(src, dst, tag, new_value):
    shutil.copyfile(src, dst)
    arc = ArcArchive.from_file(Path(dst))
    body = arc.get_text('modstrings.txt')
    lines = body.split('\r\n')
    hit = 0
    for i, ln in enumerate(lines):
        if ln.startswith(tag + '='):
            lines[i] = f'{tag}={new_value}'
            hit += 1
    if hit != 1:
        raise SystemExit(f"plant: {tag} defined {hit}x in {src}; expected exactly 1")
    arc.set_text('modstrings.txt', '\r\n'.join(lines))
    arc.write(Path(dst))


def main(argv):
    args = list(argv[1:])
    scratch = None
    if '--scratch' in args:
        i = args.index('--scratch')
        scratch = Path(args[i + 1])
        del args[i:i + 2]
    if len(args) < 2:
        print(__doc__)
        return 2
    arz, text = Path(args[0]), Path(args[1])
    base = args[2] if len(args) > 2 else None
    for p in (arz, text):
        if not p.is_file():
            print(f"ERROR: missing input {p}")
            return 2
    own_tmp = scratch is None
    tmp = Path(tempfile.mkdtemp(prefix='b100_rupture_')) if own_tmp else scratch
    tmp.mkdir(parents=True, exist_ok=True)
    results = []

    def record(label, ok, detail):
        results.append((label, ok))
        print(f"  [{'ok ' if ok else 'BAD'}] {label}: {detail}")

    try:
        # CONTROL
        db = ArzDatabase.from_arz(arz)
        g_db, lines = db_half(db)
        g_tx, out = text_half(arz, text, base)
        rupture_specs = [r for r in WGT.CONTRACT if r.lower().startswith('records\\skills\\earth\\')]
        record('CONTROL DB half GREEN', g_db, 'GREEN' if g_db else f"RED {lines}")
        record('CONTROL TEXT half GREEN', g_tx,
               'GREEN' if g_tx else f"RED {failure_lines(out)}")
        record('CONTROL contract holds the 5 Rupture-family records',
               len(rupture_specs) == 5, f"{len(rupture_specs)} earth records in CONTRACT")

        # PLANT 1 / 2: scratch arz with a weapon flag moved
        for label, rec, fld, val, needles in (
                ('PLANT 1 drxflamesurge Bow = 1', WGT.RUPTURE_SV, 'Bow', 1,
                 [WGT.RUPTURE_SV, WGT.RUPTURE_SV_FLARE]),
                ('PLANT 2 drxrupture Bow = 0', WGT.FLAME_SURGE, 'Bow', 0,
                 [WGT.FLAME_SURGE])):
            pdb = ArzDatabase.from_arz(arz)
            pdb.set_field(rec, fld, val)          # existing INT field: no dtype (dtype law)
            p_arz = tmp / (label.split()[1] + '.arz')
            pdb.write_arz(p_arz)
            g_db, lines = db_half(ArzDatabase.from_arz(p_arz))
            miss_db = names_all(lines, needles)
            record(label + ' -> DB half RED naming ' + ', '.join(needles),
                   (not g_db) and not miss_db,
                   f"{'RED' if not g_db else 'GREEN'}; drift: {lines}; unnamed: {miss_db}")
            g_tx, out = text_half(p_arz, text, base)
            fl = failure_lines(out)
            miss_tx = names_all(fl, needles)
            record(label + ' -> TEXT half RED naming ' + ', '.join(needles),
                   (not g_tx) and not miss_tx,
                   f"{'RED' if not g_tx else 'GREEN'}; failures: {fl}; unnamed: {miss_tx}")
            p_arz.unlink()

        # PLANT 3 / 4: scratch Text.arc with a tooltip moved
        for label, tag, value, needles in (
                ('PLANT 3 old tagFlareDESC', 'tagFlareDESC', OLD_FLARE,
                 ['tagFlareDESC', WGT.RUPTURE_SV_FLARE]),
                ('PLANT 4 tagBarrageDESC says staff and bow', 'tagBarrageDESC', BOW_BARRAGE,
                 ['tagBarrageDESC', WGT.RUPTURE_SV_BARRAGE])):
            p_txt = tmp / (label.split()[1] + '.arc')
            plant_text(text, p_txt, tag, value)
            g_tx, out = text_half(arz, p_txt, base)
            fl = failure_lines(out)
            # the failure line names the record; the tag is named on the label line
            named = '\n'.join(fl) + '\n' + '\n'.join(
                ln for ln in out.splitlines() if f': {tag} -> ' in ln)
            miss = [n for n in needles if n not in named]
            record(label + ' -> TEXT half RED naming ' + ', '.join(needles),
                   (not g_tx) and not miss and len(fl) == 1,
                   f"{'RED' if not g_tx else 'GREEN'}; failures: {fl}; unnamed: {miss}")
            p_txt.unlink()
    finally:
        if own_tmp:
            shutil.rmtree(tmp, ignore_errors=True)

    print("=" * 72)
    bad = [l for l, ok in results if not ok]
    if bad:
        print(f"b100_rupture_negtest: FAIL ({len(results) - len(bad)}/{len(results)} as "
              f"specified); WRONG: {bad}")
        return 1
    print(f"b100_rupture_negtest: PASS ({len(results)}/{len(results)} as specified)")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
