"""MASTERY SPEED FIELDS GATE (build109; Will's report of 2026-12-17).

Will's words while playing build108: "there is something wrong with the earth mastery it
gives one base movement speed and it is doubling the movement speed". Cause: the Earth
mastery record (records\\skills\\earth\\drxearthmastery.dbr) carried its approved PERCENT
bonuses (+12% run speed, +20% cast speed at mastery level 40; docs/MASTERY_AUDIT_2026-07-09.md
section 3 Wave 1, Earth item 5) in the FLAT creature fields characterRunSpeed and
characterSpellCastSpeed. tools/build_svc_database.py apply_mastery_wave1_boosts now writes
the same ladders to characterRunSpeedModifier and characterSpellCastSpeedModifier.

SCOPE: every record a player can reach through the skill trees of
records\\xpack\\creatures\\pc\\malepc01.dbr and femalepc01.dbr: skillTree1..12 of each PC
record, each tree record itself, every skillNameN of each tree (skillName1 is the mastery
record), and, transitively, every record those name through buffSkillName and
petSkillName. Records are read from the mod arz; with a TQAE dir given, a name the mod
arz does not carry is read from the base game arz. A scoped name that resolves nowhere is
listed (UNRESOLVED) and is not judged.

ARMS
  F1 NO FLAT SPEED ON PLAYER SKILLS  no record in scope carries a non-zero value in
     characterRunSpeed, characterSpellCastSpeed, characterAttackSpeed or
     characterTotalSpeed. These are creature scalars and flat amounts; a player bonus
     belongs in the matching ...Modifier percent field. A value an upstream ships on
     purpose goes in EXCEPTIONS (record, field) -> (values, reason); an exception that no
     longer matches the record is itself a FAIL (STALE).
  F2 EARTH PIN  on drxearthmastery, characterRunSpeedModifier equals the 40 pinned values
     0.3 .. 12.0 and characterSpellCastSpeedModifier the 40 pinned values 0.5 .. 20.0,
     compared as float32 bytes, dtype FLOAT. F2 reads only the two percent fields; F1
     alone judges the flat fields.

CONTROL: the unmodified build108 arz (6c2f73e1) is RED on F1 (the two Earth flat fields)
and on F2.

usage:
  validate : py tools/gate_mastery_speed_fields.py <arz> [<TQAE dir>]
  negtest  : py tools/gate_mastery_speed_fields.py --negtest <arz>
             (<arz> = a build with the fix; plants are made in memory and restored)
  control  : py tools/gate_mastery_speed_fields.py --control <build108 arz>
             (exit 0 iff RED on F1 with exactly the two Earth flat fields, and on F2)
exit codes: 0 = PASS, 1 = FAIL, 2 = usage or load error.
"""
import copy
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arz_patcher import ArzDatabase, DATA_TYPE_FLOAT  # noqa: E402

PC_RECORDS = (r'records\xpack\creatures\pc\malepc01.dbr',
              r'records\xpack\creatures\pc\femalepc01.dbr')
EARTH = r'records\skills\earth\drxearthmastery.dbr'
FLAT_FIELDS = ('characterRunSpeed', 'characterSpellCastSpeed', 'characterAttackSpeed',
               'characterTotalSpeed')
LINK_FIELDS = ('buffSkillName', 'petSkillName')
EARTH_PIN = {
    'characterRunSpeedModifier': [round(0.3 * (i + 1), 1) for i in range(40)],
    'characterSpellCastSpeedModifier': [round(0.5 * (i + 1), 1) for i in range(40)],
}
ARMS = ('F1', 'F2')

# (record lowercased, field) -> (exact values, reason). Empty: the build109 scan found no
# in-scope record with a non-zero flat speed field once the Earth fix is in.
EXCEPTIONS = {}


def _norm(p):
    return str(p).replace('/', '\\').lower().strip()


def _f32(x):
    return struct.pack('<f', float(x))


def _first_str(tf):
    if tf is None or not tf.values:
        return ''
    return str(tf.values[0]).strip()


def _field(ff, name):
    for k, tf in ff.items():
        if k == name or k.split('###')[0] == name:
            return tf
    return None


class _Src:
    """mod-first lookup; the base game arz only when given."""

    def __init__(self, db, base=None):
        self.db, self.base = db, base
        self.mmap = {_norm(n): n for n in db.record_names()}
        self.bmap = {_norm(n): n for n in base.record_names()} if base else {}

    def fields(self, rec):
        k = _norm(rec)
        if k in self.mmap:
            return self.db.get_fields(self.mmap[k])
        if k in self.bmap:
            return self.base.get_fields(self.bmap[k])
        return None


def scope(src):
    """(sorted list of in-scope record keys, sorted list of unresolved names)."""
    seen, unresolved, todo = set(), set(), []

    def add(name):
        k = _norm(name)
        if k and k not in seen:
            seen.add(k)
            todo.append(k)

    for pc in PC_RECORDS:
        pf = src.fields(pc)
        if pf is None:
            raise SystemExit('speed fields gate: PC record missing: %s' % pc)
        for t in range(1, 13):
            tp = _first_str(_field(pf, 'skillTree%d' % t))
            if not tp:
                continue
            add(tp)
            tf = src.fields(tp)
            if tf is None:
                continue
            for s in range(1, 81):
                sp = _first_str(_field(tf, 'skillName%d' % s))
                if sp:
                    add(sp)
    i = 0
    while i < len(todo):
        k = todo[i]
        i += 1
        ff = src.fields(k)
        if ff is None:
            unresolved.add(k)
            continue
        for lf in LINK_FIELDS:
            v = _first_str(_field(ff, lf))
            if v:
                add(v)
    return sorted(seen - unresolved), sorted(unresolved)


def check(src):
    recs, unresolved = scope(src)
    out = {a: [] for a in ARMS}
    out['stale'] = []
    out['n'] = len(recs)
    out['unresolved'] = unresolved
    used = set()
    for k in recs:
        ff = src.fields(k)
        for fld in FLAT_FIELDS:
            tf = _field(ff, fld)
            if tf is None or not tf.values:
                continue
            nz = [v for v in tf.values if isinstance(v, (int, float)) and float(v) != 0.0]
            if not nz:
                continue
            ex = EXCEPTIONS.get((k, fld))
            if ex is not None and [_f32(x) for x in ex[0]] == [_f32(x) for x in tf.values]:
                used.add((k, fld))
                continue
            out['F1'].append('%s carries a non-zero FLAT %s (%d values, first %s, max %s); '
                             'a player bonus belongs in %sModifier'
                             % (k, fld, len(tf.values), tf.values[0], max(nz), fld))
    for e in EXCEPTIONS:
        if e not in used:
            out['stale'].append('STALE exception %s %s :: %s' % (e[0], e[1], EXCEPTIONS[e][1]))
    ef = src.fields(EARTH)
    if ef is None:
        out['F2'].append('%s missing' % EARTH)
    else:
        for fld, pin in EARTH_PIN.items():
            tf = _field(ef, fld)
            if tf is None:
                out['F2'].append('drxearthmastery %s absent (pin: 40 values %s..%s)'
                                 % (fld, pin[0], pin[-1]))
                continue
            if tf.dtype != DATA_TYPE_FLOAT:
                out['F2'].append('drxearthmastery %s dtype %d, expected FLOAT (%d)'
                                 % (fld, tf.dtype, DATA_TYPE_FLOAT))
            if len(tf.values) != len(pin):
                out['F2'].append('drxearthmastery %s has %d values, pin has %d'
                                 % (fld, len(tf.values), len(pin)))
            bad = [i for i in range(min(len(pin), len(tf.values)))
                   if _f32(tf.values[i]) != _f32(pin[i])]
            if bad:
                out['F2'].append('drxearthmastery %s differs from the pin at level(s) %s '
                                 '(first: %s, pin %s)'
                                 % (fld, [i + 1 for i in bad][:8], tf.values[bad[0]],
                                    pin[bad[0]]))
    return out


def _report(r):
    print('  scope: %d records in the player skill trees (malepc01 + femalepc01), '
          '%d unresolved name(s)%s' % (r['n'], len(r['unresolved']),
                                       (': ' + ', '.join(r['unresolved'])) if r['unresolved'] else ''))
    for a in ARMS:
        if r[a]:
            for m in r[a]:
                print('  %s FAIL %s' % (a, m))
        else:
            print('  %s PASS' % a)
    for m in r['stale']:
        print('  F1 FAIL %s' % m)


def _red(r):
    return {a for a in ARMS if r[a]} | ({'F1'} if r['stale'] else set())


def _load(arz_path):
    return ArzDatabase.from_arz(Path(arz_path))


def validate(arz_path, mod_resources=None, game_dir=None, db=None):
    print('=' * 72)
    print('MASTERY SPEED FIELDS GATE (build109: no flat speed on player skills; Earth percent pin)')
    try:
        db = db or _load(arz_path)
        base = None
        if game_dir:
            bp = Path(game_dir) / 'Database' / 'database.arz'
            if bp.is_file():
                base = ArzDatabase.from_arz(bp)
        r = check(_Src(db, base))
    except (OSError, ValueError, SystemExit) as e:
        print('speed fields gate RESULT: ERROR (%s)' % e)
        return 2
    _report(r)
    red = _red(r)
    if red:
        print('speed fields gate RESULT: FAIL (%s)' % ', '.join(sorted(red)))
        return 1
    print('speed fields gate RESULT: PASS (F1 F2; %d records in scope, %d exception(s))'
          % (r['n'], len(EXCEPTIONS)))
    return 0


def control(arz_path):
    print('=' * 72)
    print('MASTERY SPEED FIELDS GATE control (expects build108: RED on F1 two Earth fields + F2)')
    r = check(_Src(_load(arz_path)))
    _report(r)
    f1 = r['F1']
    ok = (_red(r) == {'F1', 'F2'} and len(f1) == 2 and not r['stale']
          and any('drxearthmastery' in m and 'FLAT characterRunSpeed ' in m for m in f1)
          and any('drxearthmastery' in m and 'FLAT characterSpellCastSpeed ' in m for m in f1))
    print('CONTROL RESULT: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


def negtest(arz_path, tmp_dir=None):
    print('=' * 72)
    print('MASTERY SPEED FIELDS GATE negtest (in memory)')
    db = _load(arz_path)
    src = _Src(db)
    base = check(src)
    if _red(base):
        _report(base)
        print('NEGTEST RESULT: FAIL - the gate is not GREEN on %s before planting' % arz_path)
        return 1
    recs, _ = scope(src)

    def recname(k):
        return src.mmap[_norm(k)]

    # a Warfare tree skill (not the mastery) for plant 3
    wtree = None
    pf = src.fields(PC_RECORDS[0])
    for t in range(1, 13):
        tp = _first_str(_field(pf, 'skillTree%d' % t))
        if 'warfare' in _norm(tp):
            wtree = tp
            break
    wskill = _first_str(_field(src.fields(wtree), 'skillName2')) if wtree else ''
    RAT = r'records\skills\monster skills\defense\ratman_blink.dbr'
    if not wskill or _norm(wskill) not in src.mmap or _norm(RAT) not in src.mmap:
        print('NEGTEST RESULT: FAIL - plant targets missing (warfare skill %r, %s)' % (wskill, RAT))
        return 1
    if _norm(RAT) in recs:
        print('NEGTEST RESULT: FAIL - %s is in scope; the GREEN plant proves nothing' % RAT)
        return 1
    rat_tf = _field(db.get_fields(recname(RAT)), 'characterRunSpeed')
    if rat_tf is None or not any(float(v) for v in rat_tf.values):
        print('NEGTEST RESULT: FAIL - %s has no non-zero characterRunSpeed to stand on' % RAT)
        return 1

    def tf(rec, fld):
        return _field(db.get_fields(recname(rec)), fld)

    def p_run():
        tf(EARTH, 'characterRunSpeed').values = [round(0.3 * (i + 1), 1) for i in range(40)]

    def p_cast():
        tf(EARTH, 'characterSpellCastSpeed').values = [round(0.5 * (i + 1), 1) for i in range(40)]

    def p_atk():
        db.set_field(recname(wskill), 'characterAttackSpeed', [25.0])

    def p_rm10():
        tf(EARTH, 'characterRunSpeedModifier').values[10] += 1.0

    def p_cm39():
        t = tf(EARTH, 'characterSpellCastSpeedModifier')
        t.values = t.values[:39]

    def p_rat():
        db.set_field(recname(RAT), 'characterRunSpeed', [600.0, 700.0])

    ws = _norm(wskill).rsplit('\\', 1)[-1].replace('.dbr', '')
    plants = [
        ('(1) Earth characterRunSpeed put back to the 40 flat values', [EARTH], p_run, {'F1'},
         ('drxearthmastery', 'FLAT characterRunSpeed ')),
        ('(2) Earth characterSpellCastSpeed put back', [EARTH], p_cast, {'F1'},
         ('drxearthmastery', 'FLAT characterSpellCastSpeed ')),
        ('(3) flat characterAttackSpeed [25.0] on Warfare skill %s' % ws, [wskill], p_atk,
         {'F1'}, (ws, 'FLAT characterAttackSpeed ')),
        ('(4) Earth characterRunSpeedModifier[10] + 1', [EARTH], p_rm10, {'F2'},
         ('characterRunSpeedModifier', 'level(s) [11]')),
        ('(5) Earth characterSpellCastSpeedModifier cut to 39 values', [EARTH], p_cm39, {'F2'},
         ('characterSpellCastSpeedModifier', 'has 39 values')),
        ('(6) GREEN: flat characterRunSpeed on ratman_blink (outside the trees)', [RAT], p_rat,
         set(), ()),
    ]
    ok = True
    for label, rlist, plant, want, needles in plants:
        backup = {r: copy.deepcopy(db.get_fields(recname(r))) for r in rlist}
        plant()
        r = check(src)
        red = _red(r)
        msgs = ' | '.join(r['F1'] + r['F2'] + r['stale'])
        named = all(n in msgs for n in needles)
        good = red == want and named
        print('  %s %s -> %s%s' % ('OK  ' if good else 'BAD ', label,
                                   ','.join(sorted(red)) or 'GREEN',
                                   '' if named else ' (message does not name the defect)'))
        if not good:
            _report(r)
            ok = False
        for rr, ff in backup.items():
            live = db.get_fields(recname(rr))
            live.clear()
            live.update(ff)
        after = check(src)
        if _red(after):
            print('  BAD  restore after %s left the gate RED' % label)
            _report(after)
            ok = False
    print('NEGTEST RESULT: %s' % ('PASS (6 plants, each on its own arm, restored)' if ok else 'FAIL'))
    return 0 if ok else 1


def main(argv):
    a = list(argv[1:])
    if len(a) == 2 and a[0] == '--negtest':
        return negtest(a[1])
    if len(a) == 2 and a[0] == '--control':
        return control(a[1])
    if len(a) in (1, 2) and not a[0].startswith('--'):
        return validate(a[0], None, a[1] if len(a) == 2 else None)
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
