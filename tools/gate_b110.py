r"""gate_b110 - build110 artifact gate (push gate 6/6 and the standalone battery).

WHY: the five push gates of build109 all PASS on the build109 arz that sat in work and
dist when build110 was integrated. A ship-prep that forgot to stage, or staged the wrong
file, would pass gates 1/6..5/6 and upload build109 bytes under a build110 note. This
runner checks the ARTIFACT for the three build110 changes and is RED on build109
(--control). It is not called inside the build: the build already runs binding B5
SHARED (gate_mastery_binding.build_hook), aura_radius.verify() (registry verify hook)
and the Storm Wisp expect() lines (tools/build_svc_database.py).

ARMS (one RESULT line; every finding names its record):
  D  R-269, Will's message 9 of 2026-12-17 ("yes take the five dream skills out of
     spirit"); written independently of gate_mastery_binding:
     D1 no record path is held by more than one of the skillTree1..12 records that
        records\xpack\creatures\pc\malepc01.dbr and femalepc01.dbr name (trees the mod
        arz lacks are read from the base game when the TQAE dir is given, else they
        are named as not read).
     D2 records\skills\spirit\drxspiritskilltree.dbr names none of the five Dream
        records in any skillNameN.
     D3 none of the three Spirit pane records (xpack3, ingameui, xpack mastery 7
        panectrl.dbr) lists a button whose skillName is one of the five, and the button
        records records\ingameui\player skills\mastery 7\skill25..skill29.dbr do not
        exist.
  N  R-270 NAT-1: tools/patches/aura_radius.py verify(), the same function the
     registry calls in the build (A-AURA, the NAT-1 split pins and the A-AURA-MON arm
     over the mod arz plus the TQAE base arz). With the TQAE dir the base arz is
     <TQAE>\Database\database.arz, as `--verify ... --base-arz` does; without it
     aura_radius finds the base itself (SVC_BASE_ARZ, check_build_inputs) or stops.
     N2 every NAT-1 player copy under records\svc_player_auras\ (payload and delivery) is
        a field-for-field twin of its original (key, dtype, values, order, class), except
        skillTargetRadius on a payload copy and buffSkillName on a delivery copy. This keeps
        the three C-RES-DBR-1 whitelist entries of the copies honest (their dangling sound
        refs are the originals' Soulvizier refs, inherited byte for byte).
  W  R-270 STORM-1, the Storm Wisp resist passive
     records\skills\storm\pet\stormwisp_resists_passive.dbr:
     W1 it exists and its class is Skill_Passive.
     W2 every field name on it is in the allowlist WISP_KEEP (copied from
        tools/build_svc_database.py line 2952 at a577e9f, feat/b110-wisp-aura).
     W3 the five resists (defensiveFreeze, defensiveStun, defensiveFire,
        defensiveLightning, defensiveCold) are exactly [35.0].
     W4 isPetDisplayable is present and 0, and every numeric field other than the five
        resists, skillMaxLevel and skillUltimateLevel is zero.
     W5 each of records\skills\storm\pet\stormwisp_01..20.dbr names it in a skillNameN
        with skillLevelN [1].
     W6 the donor records\skills\spirit\drxpet\drxpet_skills\
        bonepet_passive_attributes.dbr still carries a non-zero offensivePhysicalMin
        (the donor was copied, not edited).

API   validate(arz, game_dir=None) -> int   0 PASS, 1 FAIL, 2 usage or load error.

usage:
  py tools/gate_b110.py <arz> [<TQAE dir>]
  py tools/gate_b110.py --negtest <arz> [<TQAE dir>]
        <arz> must be GREEN on every arm (a build110 arz). In memory, on deep copies of
        the planted records, restored after each plant: baseline GREEN; each plant RED
        on its own arm alone with a message naming the planted record; GREEN again at
        the end. Exit 0 iff all hold.
  py tools/gate_b110.py --control <build109 arz> [<TQAE dir>]
        exit 0 iff RED on D, N and W, all three (the wrong-staging proof).
"""
import copy
import os
import struct
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
for _p in (str(_TOOLS), str(_TOOLS / 'patches')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from arz_patcher import ArzDatabase  # noqa: E402

ARMS = ('D', 'N', 'W')
PC_RECORDS = (r'records\xpack\creatures\pc\malepc01.dbr',
              r'records\xpack\creatures\pc\femalepc01.dbr')
SPIRIT_TREE = r'records\skills\spirit\drxspiritskilltree.dbr'
FIVE_DREAM = (r'records\xpack\skills\dream\drxsandsofsleep.dbr',
              r'records\xpack\skills\dream\drxsandsofsleep_troubleddreams.dbr',
              r'records\xpack\skills\dream\drxdistortionwave.dbr',
              r'records\xpack\skills\dream\drxdistortionwave_chaoticresonance.dbr',
              r'records\xpack\skills\dream\drxdistortionwave_psionicimmolation.dbr')
SPIRIT_PANES = (r'records\xpack3\ui\skills\mastery 7\panectrl.dbr',
                r'records\ingameui\player skills\mastery 7\panectrl.dbr',
                r'records\xpack\ui\skills\mastery 7\panectrl.dbr')
RETIRED_BUTTONS = tuple(r'records\ingameui\player skills\mastery 7\skill%02d.dbr' % i
                        for i in range(25, 30))
WISP = r'records\skills\storm\pet\stormwisp_resists_passive.dbr'
WISP_TIERS = tuple(r'records\skills\storm\pet\stormwisp_%02d.dbr' % i for i in range(1, 21))
WISP_DONOR = r'records\skills\spirit\drxpet\drxpet_skills\bonepet_passive_attributes.dbr'
WISP_RESISTS = ('defensiveFreeze', 'defensiveStun', 'defensiveFire',
                'defensiveLightning', 'defensiveCold')
# copied from tools/build_svc_database.py line 2952 at a577e9f (feat/b110-wisp-aura)
WISP_KEEP = {'templateName', 'Class', 'skillMaxLevel', 'skillUltimateLevel',
             'FileDescription', 'isPetDisplayable'} | set(WISP_RESISTS)
NUMERIC = (0, 1, 3)          # INT, FLOAT, BOOL dtypes of arz_patcher


def _norm(p):
    return str(p).replace('/', '\\').strip().lower()


class _View:
    """Case-insensitive record lookup over the mod arz, with the base arz under it
    (only for the D1 tree records, which the mod may take from the base game)."""

    def __init__(self, db, base=None):
        self.db, self.base = db, base
        self.mod = {_norm(n): n for n in db.record_names()}
        self.bas = {_norm(n): n for n in base.record_names()} if base is not None else {}

    def has(self, rec):
        return _norm(rec) in self.mod

    def fields(self, rec, allow_base=False):
        n = self.mod.get(_norm(rec))
        if n is not None:
            return self.db.get_fields(n)
        if allow_base and self.base is not None:
            b = self.bas.get(_norm(rec))
            if b is not None:
                return self.base.get_fields(b)
        return None

    def cls(self, rec):
        n = self.mod.get(_norm(rec))
        return None if n is None else self.db._record_types.get(n)


def _fval(ff, name):
    for k, tf in ff.items():
        if k.split('###')[0] == name:
            return list(tf.values)
    return None


def _slots(ff, prefix):
    """{N: [values]} of the fields prefixN (N an integer)."""
    out = {}
    for k, tf in ff.items():
        f = k.split('###')[0]
        if f.startswith(prefix) and f[len(prefix):].isdigit():
            out[int(f[len(prefix):])] = list(tf.values)
    return out


def check_d(v):
    out = []
    five = {_norm(x) for x in FIVE_DREAM}
    # D1
    trees = []
    for pc in PC_RECORDS:
        ff = v.fields(pc)
        if ff is None:
            out.append('D1: player record %s is missing' % pc)
            continue
        for i in range(1, 13):
            t = _fval(ff, 'skillTree%d' % i)
            if t and t[0] and _norm(t[0]) not in [_norm(x) for x in trees]:
                trees.append(t[0])
    holders = {}
    unread = []
    for t in trees:
        tf = v.fields(t, allow_base=True)
        if tf is None:
            unread.append(t)
            continue
        for slot, vals in sorted(_slots(tf, 'skillName').items()):
            for val in vals:
                if isinstance(val, str) and val.strip():
                    holders.setdefault(_norm(val), []).append('%s slot %d' % (t, slot))
    for rec, where in sorted(holders.items()):
        trees_of = {w.rsplit(' slot ', 1)[0].lower() for w in where}
        if len(trees_of) > 1:
            out.append('D1: %s is held by %d player trees: %s'
                       % (rec, len(trees_of), '; '.join(where)))
    if unread:
        print('  D1 note: tree record(s) not read (not in the mod arz, no TQAE dir or not '
              'in the base arz): %s' % ', '.join(unread))
    # D2
    sff = v.fields(SPIRIT_TREE)
    if sff is None:
        out.append('D2: %s is missing' % SPIRIT_TREE)
    else:
        for slot, vals in sorted(_slots(sff, 'skillName').items()):
            for val in vals:
                if isinstance(val, str) and _norm(val) in five:
                    out.append('D2: %s skillName%d names %s' % (SPIRIT_TREE, slot, val))
    # D3
    for pane in SPIRIT_PANES:
        pff = v.fields(pane)
        if pff is None:
            out.append('D3: Spirit pane %s is missing' % pane)
            continue
        for b in _fval(pff, 'tabSkillButtons') or []:
            if not isinstance(b, str) or not b.strip():
                continue
            if _norm(b) in {_norm(x) for x in RETIRED_BUTTONS}:
                out.append('D3: %s lists the retired button %s' % (pane, b))
            bff = v.fields(b)
            if bff is None:
                continue
            sk = _fval(bff, 'skillName') or []
            if any(isinstance(s, str) and _norm(s) in five for s in sk):
                out.append('D3: %s lists button %s whose skillName is %s' % (pane, b, sk[0]))
    for b in RETIRED_BUTTONS:
        if v.has(b):
            out.append('D3: retired Spirit button record %s exists' % b)
    return out


def check_w(v):
    out = []
    ff = v.fields(WISP)
    if ff is None:
        return ['W1: %s is missing' % WISP]
    c = v.cls(WISP)
    if c != 'Skill_Passive':
        out.append('W1: %s class is %r, not Skill_Passive' % (WISP, c))
    for k, tf in ff.items():
        f = k.split('###')[0]
        if f not in WISP_KEEP:
            out.append('W2: %s carries %s = %s, outside the allowlist' % (WISP, f, tf.values))
    for r in WISP_RESISTS:
        val = _fval(ff, r)
        if val is None or [float(x) for x in val] != [35.0]:
            out.append('W3: %s %s is %s, not [35.0]' % (WISP, r, val))
    disp = _fval(ff, 'isPetDisplayable')
    if disp is None or any(x for x in disp):
        out.append('W4: %s isPetDisplayable is %s, not [0]' % (WISP, disp))
    for k, tf in ff.items():
        f = k.split('###')[0]
        if f in WISP_RESISTS or f in ('skillMaxLevel', 'skillUltimateLevel', 'isPetDisplayable'):
            continue
        if int(tf.dtype) in NUMERIC and any(x for x in tf.values):
            out.append('W4: %s %s is non-zero: %s' % (WISP, f, tf.values))
    for tier in WISP_TIERS:
        tff = v.fields(tier)
        if tff is None:
            out.append('W5: wisp tier %s is missing' % tier)
            continue
        names, levels = _slots(tff, 'skillName'), _slots(tff, 'skillLevel')
        ok = any(vals and isinstance(vals[0], str) and _norm(vals[0]) == _norm(WISP)
                 and levels.get(n) == [1] for n, vals in names.items())
        if not ok:
            out.append('W5: wisp tier %s does not name %s in a skillNameN with skillLevelN [1]'
                       % (tier, WISP))
    dff = v.fields(WISP_DONOR)
    dval = None if dff is None else _fval(dff, 'offensivePhysicalMin')
    if not dval or not any(dval):
        out.append('W6: donor %s offensivePhysicalMin is %s (expected non-zero: the donor is '
                   'copied, never edited)' % (WISP_DONOR, dval))
    return out


def _aura():
    import aura_radius
    return aura_radius


def _twin(v, copy, orig, skip):
    """N2: the copy equals the original field for field (key, dtype, values, order) and
    in class, except the one field named in skip."""
    cf, of = v.fields(copy), v.fields(orig)
    if cf is None or of is None:
        return ['N2: %s or its original %s is missing' % (copy, orig)]
    ck = [(k, int(t.dtype), list(t.values)) for k, t in cf.items() if k.split('###')[0] != skip]
    ok = [(k, int(t.dtype), list(t.values)) for k, t in of.items() if k.split('###')[0] != skip]
    out = []
    if v.cls(copy) != v.cls(orig):
        out.append('N2: %s class %r differs from its original %s (%r)'
                   % (copy, v.cls(copy), orig, v.cls(orig)))
    if ck != ok:
        extra = sorted({x[0] for x in ck} ^ {x[0] for x in ok})
        diff = sorted(a[0] for a, b in zip(ck, ok) if a != b)
        out.append('N2: %s is not a field-for-field twin of %s apart from %s (fields only in '
                   'one: %s; differing: %s)' % (copy, orig, skip, extra[:6], diff[:6]))
    return out


def check_n(db, game_dir, view=None):
    """N1: aura_radius.verify(). N2: every NAT-1 player copy under the copy folder is a
    field-for-field twin of its original (payload: all but skillTargetRadius; delivery: all
    but buffSkillName). N2 is what makes the three C-RES-DBR-1 whitelist entries of the
    copies safe: a copy can only carry the dangling SV sound refs its original carries."""
    ar = _aura()
    if game_dir:
        ar._BASE_DB['path'] = str(Path(game_dir) / 'Database' / 'database.arz')
    out = []
    try:
        ar.verify(db, {})
    except SystemExit as e:
        out += ['N: ' + line for line in str(e).splitlines() if line.strip()]
    v = view or _View(db)
    nat1 = ar._load_nat1()
    for sp in nat1['splits']:
        pc = ar._copy_path(nat1['copy_dir'], sp['buff'])
        if v.has(pc):
            out += _twin(v, pc, sp['buff'], 'skillTargetRadius')
        for d in sp['player_deliveries']:
            dc = ar._copy_path(nat1['copy_dir'], d)
            if v.has(dc):
                out += _twin(v, dc, d, 'buffSkillName')
    return out


def _base(game_dir):
    if not game_dir:
        return None
    ar = _aura()
    ar._BASE_DB['path'] = str(Path(game_dir) / 'Database' / 'database.arz')
    import recharge_display
    return recharge_display.load_base(ar._BASE_DB['path'])


def check(db, game_dir=None, base=None, view=None):
    v = view or _View(db, base)
    return {'D': check_d(v), 'N': check_n(db, game_dir, v), 'W': check_w(v)}


def _report(res):
    for a in ARMS:
        print('  %s %s (%d finding(s))' % (a, 'RED' if res[a] else 'GREEN', len(res[a])))
        for f in res[a][:30]:
            print('      %s' % f)
        if len(res[a]) > 30:
            print('      ... %d more' % (len(res[a]) - 30))
    return [a for a in ARMS if res[a]]


def _load(arz):
    return ArzDatabase.from_arz(Path(arz))


def validate(arz, game_dir=None):
    print('=' * 72)
    print('BUILD110 GATE (R-269 Dream out of Spirit D, R-270 NAT-1 N, R-270 Storm Wisp W)')
    print('  arz      :', arz)
    print('  TQAE dir :', game_dir or '(not given)')
    try:
        db = _load(arz)
        base = _base(game_dir)
    except (OSError, ValueError, struct.error) as e:
        print('  load error: %s' % e)
        print('gate_b110 RESULT: FAIL (load error)')
        return 2
    red = _report(check(db, game_dir, base))
    if red:
        print('gate_b110 RESULT: FAIL (RED arm(s): %s)' % ', '.join(red))
        return 1
    print('gate_b110 RESULT: PASS (D D1..D3, N N1 aura_radius verify + N2 copy twins, W W1..W6)')
    return 0


def control(arz, game_dir=None):
    print('=' * 72)
    print('BUILD110 GATE control (expects a build109 arz: RED on D, N and W)')
    db = _load(arz)
    base = _base(game_dir)
    red = _report(check(db, game_dir, base))
    ok = red == list(ARMS)
    print('gate_b110 CONTROL RESULT: %s (RED arms %s; expected all of %s)'
          % ('PASS' if ok else 'FAIL', red, list(ARMS)))
    return 0 if ok else 1


def negtest(arz, game_dir=None):
    print('=' * 72)
    print('BUILD110 GATE negtest (in memory, deep copies, restored after each plant)')
    db = _load(arz)
    base = _base(game_dir)
    view = _View(db, base)
    real = lambda r: view.mod[_norm(r)]  # noqa: E731
    results = []

    def run(label, arm, rec, plant):
        """plant(fields) mutates the decoded fields of rec in place on a deep copy;
        the original decoded fields are put back afterwards."""
        name = real(rec)
        saved = copy.deepcopy(db.get_fields(name))
        work = copy.deepcopy(saved)
        plant(work)
        db._decoded_cache[name] = work
        try:
            res = check(db, game_dir, base, view)
        finally:
            db._decoded_cache[name] = saved
        red = [a for a in ARMS if res[a]]
        named = any(_norm(rec).split('\\')[-1] in f.lower() for f in res.get(arm, []))
        ok = red == [arm] and named
        print('  [%s] %-70s RED %s, names %s: %s'
              % ('PASS' if ok else 'FAIL', label, red, rec.split('\\')[-1], named))
        for f in res.get(arm, [])[:3]:
            print('        %s' % f[:220])
        results.append(ok)

    def setf(field, value, dtype=None):
        def p(ff):
            for k in ff:
                if k.split('###')[0] == field:
                    ff[k].values = list(value)
                    return
            from arz_patcher import TypedField
            ff[field] = TypedField(dtype, list(value))
        return p

    base_res = check(db, game_dir, base, view)
    base_red = _report(base_res)
    print('  baseline: %s' % ('GREEN' if not base_red else 'RED %s' % base_red))
    if base_red:
        print('gate_b110 NEGTEST RESULT: FAIL (the baseline arz is not GREEN on every arm)')
        return 1
    # D
    sff = db.get_fields(real(SPIRIT_TREE))
    free = max(_slots(sff, 'skillName')) + 1
    run('D: Sands of Sleep back into Spirit skillName%d' % free, 'D', SPIRIT_TREE,
        setf('skillName%d' % free, [FIVE_DREAM[0]], 2))
    run('D: a Spirit button (skill01) repointed at Distortion Wave', 'D',
        r'records\ingameui\player skills\mastery 7\skill01.dbr',
        setf('skillName', [FIVE_DREAM[2]], 2))
    # N
    ar = _aura()
    nat1 = ar._load_nat1()
    sp = [x for x in nat1['splits'] if _norm(x['buff']).endswith('damage_lightningbonusbuff.dbr')][0]
    run('N: split monster buff damage_lightningbonusbuff radius back to 36.0', 'N', sp['buff'],
        setf('skillTargetRadius', [36.0], 1))
    run('N: a dangling sound ref added to a player copy (N2 twin)', 'N',
        ar._copy_path(nat1['copy_dir'], sp['buff']),
        setf('skillActivatedSound', [r'records\sounds\soundpak\spells\svc_planted_missing.dbr'], 2))
    # W
    run('W: offensivePhysicalMin [7.5] added to the wisp passive', 'W', WISP,
        setf('offensivePhysicalMin', [7.5], 1))
    run('W: isPetDisplayable 1 on the wisp passive', 'W', WISP, setf('isPetDisplayable', [1]))
    run('W: defensiveFire 40.0 on the wisp passive', 'W', WISP, setf('defensiveFire', [40.0]))

    def unwire(ff):
        names = _slots(ff, 'skillName')
        n = [k for k, vals in names.items() if vals and _norm(vals[0]) == _norm(WISP)][0]
        for k in ff:
            if k.split('###')[0] == 'skillName%d' % n:
                ff[k].values = ['']
    run('W: wisp tier stormwisp_07 unwired', 'W', WISP_TIERS[6], unwire)
    run('W: donor offensivePhysicalMin zeroed', 'W', WISP_DONOR,
        lambda ff: [setattr(ff[k], 'values', [0.0] * len(ff[k].values))
                    for k in ff if k.split('###')[0] == 'offensivePhysicalMin'])
    final = check(db, game_dir, base, view)
    fred = [a for a in ARMS if final[a]]
    print('  final state after restores: %s' % ('GREEN' if not fred else 'RED %s' % fred))
    ok = all(results) and not fred
    print('gate_b110 NEGTEST RESULT: %s (%d/%d plants RED on their own arm alone, naming the '
          'record; baseline and final GREEN)' % ('PASS' if ok else 'FAIL', sum(results),
                                                  len(results)))
    return 0 if ok else 1


def main(argv):
    a = list(argv[1:])
    if a and a[0] in ('--negtest', '--control') and len(a) in (2, 3):
        fn = negtest if a[0] == '--negtest' else control
        return fn(a[1], a[2] if len(a) == 3 else None)
    if len(a) in (1, 2) and not any(x.startswith('--') for x in a):
        return validate(a[0], a[1] if len(a) == 2 else None)
    print(__doc__)
    return 2


if __name__ == '__main__':
    os.environ.setdefault('PYTHONIOENCODING', 'utf-8')
    raise SystemExit(main(sys.argv))
