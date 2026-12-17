"""R-266 golden-lane negative test for the A7 golden freeze guard (validate_mastery_golden).

Proves, on a BUILT arz + Text.arc, that the R-266 waivers open exactly the fields they name and
nothing else:
  1. CLEAN   : the gate passes on the build (every drift is waived).
  2. PER-KEY : for each R-266 waiver, the golden minus THAT waiver turns the gate RED with
               exactly that one drift key (each waived field really drifts; none is dead weight;
               no other field of a golden record drifts).
  3. PLANT   : a real arz plant of two UNWAIVED changes on golden records (Dark Invigoration
               Sword 1 -> 0 and Darklings skillManaCost tier 1 + 1) is written to a temp arz and
               the gate goes RED with exactly those two keys.
  4. VALUE   : (build108, BL-R266-GOLDEN-5) for each R-266 waiver, a snapshot copy whose value
               at that key is NUDGED off the approved_value turns the gate RED with exactly
               that one key (a waiver opens its key only AT the approved value).
usage: py tools/debug/golden_r266_negtest.py <built.arz> <Text.arc> [<tmp dir>]
exit 0 = PASS.
"""
import copy
import json
import os
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import validate_mastery_golden as vmg   # noqa: E402
from arz_patcher import ArzDatabase     # noqa: E402

PLANTS = (
    (r'records\skills\stealth\drxopenwound.dbr', 'Sword', lambda v: [0]),
    (r'records\skills\stealth\drxdarklings.dbr', 'skillManaCost', lambda v: [v[0] + 1.0] + list(v[1:])),
)


def _hard(golden, current, overrides):
    return sorted(k for k, _m in vmg._diff(golden, current, check_tags=True)
                  if not vmg.is_waived(k, vmg.value_at(current, k), overrides))


def _nudge(value):
    """A value that differs from value (None = absent -> present)."""
    if value is None:
        return [1, ['0.123']]
    if value and isinstance(value[0], list):          # tag: [[file, text], ...]
        return value + [['negtest.txt', 'nudged']]
    return [value[0], list(value[1]) + ['0']]          # field: [dtype, values]


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    arz, text = argv[1], argv[2]
    tmpdir = Path(argv[3]) if len(argv) > 3 else Path(tempfile.gettempdir())
    golden = json.loads(vmg.GOLDEN_DEFAULT.read_text(encoding='utf-8'))
    overrides = golden.get('owner_approved_overrides', {})
    mine = [k for k, v in overrides.items() if v['approval'].startswith('R-266')]
    print('R-266 waivers in the golden: %d' % len(mine))
    current = vmg.capture(arz, text)
    ok = True

    hard = _hard(golden, current, overrides)
    print('1. CLEAN: %s (%d unwaived drift)' % ('GREEN' if not hard else 'RED %s' % hard, len(hard)))
    ok &= not hard

    n_ok = 0
    for k in mine:
        ov = dict(overrides)
        del ov[k]
        h = _hard(golden, current, ov)
        good = h == [k]
        n_ok += good
        if not good:
            print('   PER-KEY MISSED %s -> %s' % (k, h))
    print('2. PER-KEY: %d/%d waivers each turn RED with exactly their own key when removed'
          % (n_ok, len(mine)))
    ok &= n_ok == len(mine) and len(mine) > 0

    db = ArzDatabase.from_arz(Path(arz))
    m = {n.lower(): n for n in db.record_names()}
    want = []
    for rec, field, fn in PLANTS:
        r = m[rec.lower()]
        db.set_field(r, field, fn(db.get_fields(r)[field].values))
        want.append('field::%s::%s' % (r, field))
    tmp = tmpdir / ('golden_r266_negtest_%d.arz' % os.getpid())
    db.write_arz(tmp)
    try:
        h = _hard(golden, vmg.capture(str(tmp), text), overrides)
        rc = vmg.validate(str(tmp), text)
    finally:
        tmp.unlink()
    good = sorted(want) == h and rc == 1
    print('3. PLANT (unwaived changes on golden records): gate exit %d, keys %s -> %s'
          % (rc, h, 'RED (as required)' if good else 'MISSED'))
    ok &= good

    n4 = 0
    for k in mine:
        snap = copy.deepcopy(current)
        vmg.set_value_at(snap, k, _nudge(overrides[k]['approved_value']))
        h = _hard(golden, snap, overrides)
        good = h == [k]
        n4 += good
        if not good:
            print('   VALUE MISSED %s -> %s' % (k, h))
    print('4. VALUE: %d/%d waivers each turn RED with exactly their own key when the value is '
          'nudged off approved_value' % (n4, len(mine)))
    ok &= n4 == len(mine) and len(mine) > 0
    print('NEGTEST RESULT: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
