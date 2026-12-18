r"""tools/patches/recharge_r268.py - R-268 A: Heat Shield and Energy Shield recharge
90 s to 60 s, Dark Covenant 100 s to 80 s.

WILL'S ORDER (verbatim, 2026-12-16, question 1 "Recharges", R-268)
-------------------------------------------------------------------
He picked the option:
    "Fix the 3 outliers (Recommended)"
The option as offered to him read:
    "Heat Shield and Energy Shield go 90 to 60 s, Dark Covenant goes 100 to 80 s,
     matching the base game. The other 22 stay as they are."

WHAT THIS MODULE WRITES
-----------------------
The three player skills are drx WRAPPERS (Skill_BuffOther / Skill_BuffRadius) with no
recharge of their own. The recharge lives on the BUFF each wrapper names through
buffSkillName, as one FLOAT value (length 1, so the same at every level):

    records\skills\earth\drxheatshieldbuff.dbr    SkillBuff_PassiveShield   90 -> 60
    records\skills\storm\drxenergyshieldbuff.dbr  SkillBuff_PassiveShield   90 -> 60
    records\skills\spirit\drxdarkcovenantbuff.dbr SkillBuff_Passive        100 -> 80

Exactly these three fields move. The new value is written as a Python float onto the
EXISTING field with no dtype argument (dtype law), so the field stays dtype 1 length 1.
Named defaults of the orchestrator, not Will's words: ND-A1 (one flat value at every
level), ND-A2 (items and souls that grant these same player records get the shorter
recharge too; monster copies and dead duplicates are untouched), ND-A3 (a registry
module placed after 'recharge_display', pinned by tools/gate_recharge_r268.py).

Not touched: the wrappers, records\skills\storm\drxenergyshield_reflection.dbr (Energy
Resonance), the dead copies under records\skills\skills\ and records\skills\storm\backup\,
the non-drx heatshieldbuff / energyshieldbuff / darkcovenantbuff, and every monster copy.

BUILD ORDER (why this must run AFTER 'recharge_display')
--------------------------------------------------------
recharge_display removes SV's defensiveFear recharge stand-in on a buff class only while
it EQUALS the record's skillCooldownTime. SV's stand-ins on these three buffs are 90 / 90
/ 100. If this module ran first, the stand-ins would no longer equal the cooldown, they
would classify as UNDECIDED and the build would fail closed. So this module must run
after 'recharge_display'; apply() refuses to run while any non-zero defensiveFear is still
on one of the three buffs. The integrator places the REGISTRY line there.

Idempotent: a buff already at its new value is skipped (no write), so a second apply is a
no-op. Every check fails with a SystemExit naming the record and field.

CLI:
    py tools/patches/recharge_r268.py --selftest <arz>
    py tools/patches/recharge_r268.py --negtest <arz>
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/ on path

MODULE_NAME = ('R-268 A: Heat Shield / Energy Shield recharge 90 to 60 s, '
               'Dark Covenant 100 to 80 s (Will 2026-12-16)')

DTYPE_FLOAT = 1
_TOL = 1e-6

# (wrapper, buff, asserted buff Class, old, new)   # R-268 A, Will 2026-12-16
ROWS = (
    (r'records\skills\earth\drxheatshield.dbr', r'records\skills\earth\drxheatshieldbuff.dbr',
     'SkillBuff_PassiveShield', 90.0, 60.0),
    (r'records\skills\storm\drxenergyshield.dbr', r'records\skills\storm\drxenergyshieldbuff.dbr',
     'SkillBuff_PassiveShield', 90.0, 60.0),
    (r'records\skills\spirit\drxdarkcovenant.dbr', r'records\skills\spirit\drxdarkcovenantbuff.dbr',
     'SkillBuff_Passive', 100.0, 80.0),
)


def _norm(p):
    return str(p).strip().replace('/', '\\').lower()


def _name_map(db):
    """Lower-case name -> the db's own spelling, built once per call site."""
    return {_norm(n): n for n in db.record_names()}


def _resolve(nmap, path, what):
    real = nmap.get(_norm(path))
    if real is None:
        raise SystemExit('recharge_r268: %s %s is absent from the db (name map miss)'
                         % (what, path))
    return real


def _field(db, rec, field):
    """(key, TypedField) of a field on a record, or (None, None)."""
    fields = db.get_fields(rec) or {}
    for key, tf in fields.items():
        if key == field or key.split('###')[0] == field:
            return key, tf
    return None, None


def _nonzero(tf):
    if tf is None:
        return False
    for v in tf.values:
        try:
            if abs(float(v)) > _TOL:
                return True
        except (TypeError, ValueError):
            if str(v).strip():
                return True
    return False


def _str(db, rec, field):
    _k, tf = _field(db, rec, field)
    if tf is None or not tf.values:
        return ''
    return str(tf.values[0])


def _check_row(db, nmap, wrapper, buff, cls, old, new, phase):
    """Shared per-row checks. Returns (resolved_buff, current cooldown values)."""
    rbuff = _resolve(nmap, buff, 'buff')
    rwrap = _resolve(nmap, wrapper, 'wrapper')
    got_cls = _str(db, rbuff, 'Class')
    if got_cls != cls:
        raise SystemExit('recharge_r268 %s: %s Class is %r, expected %r'
                         % (phase, rbuff, got_cls, cls))
    link = _str(db, rwrap, 'buffSkillName')
    if _norm(link) != _norm(buff):
        raise SystemExit('recharge_r268 %s: %s buffSkillName is %r, expected %s'
                         % (phase, rwrap, link, buff))
    _k, wcd = _field(db, rwrap, 'skillCooldownTime')
    if _nonzero(wcd):
        raise SystemExit('recharge_r268 %s: wrapper %s carries its own skillCooldownTime %r '
                         '(a shadow recharge)' % (phase, rwrap, wcd.values))
    _k, cd = _field(db, rbuff, 'skillCooldownTime')
    if cd is None:
        raise SystemExit('recharge_r268 %s: %s has no skillCooldownTime' % (phase, rbuff))
    if cd.dtype != DTYPE_FLOAT:
        raise SystemExit('recharge_r268 %s: %s skillCooldownTime dtype is %r, expected %d (FLOAT)'
                         % (phase, rbuff, cd.dtype, DTYPE_FLOAT))
    if len(cd.values) != 1:
        raise SystemExit('recharge_r268 %s: %s skillCooldownTime has length %d (%r), expected 1'
                         % (phase, rbuff, len(cd.values), cd.values))
    _k, fear = _field(db, rbuff, 'defensiveFear')
    if _nonzero(fear):
        raise SystemExit(
            'recharge_r268 %s: %s still carries defensiveFear %r. recharge_display has not '
            'run yet: it removes that recharge stand-in only while it equals the cooldown, so '
            'this module must be placed AFTER recharge_display in REGISTRY.'
            % (phase, rbuff, fear.values))
    return rbuff, list(cd.values)


def apply(db, tags):
    nmap = _name_map(db)
    plan = []
    # Check every row before writing any (no half-applied state on a failure).
    for wrapper, buff, cls, old, new in ROWS:
        rbuff, vals = _check_row(db, nmap, wrapper, buff, cls, old, new, 'apply')
        cur = float(vals[0])
        if abs(cur - new) < _TOL:
            plan.append((rbuff, cur, new, False))
        elif abs(cur - old) < _TOL:
            plan.append((rbuff, cur, new, True))
        else:
            raise SystemExit('recharge_r268 apply: %s skillCooldownTime is %r, expected %r '
                             '(pre-state) or %r (already applied)' % (rbuff, vals, [old], [new]))
    for rbuff, cur, new, write in plan:
        if write:
            db.set_field(rbuff, 'skillCooldownTime', float(new))
            _k, tf = _field(db, rbuff, 'skillCooldownTime')
            if tf is None or tf.dtype != DTYPE_FLOAT or list(tf.values) != [float(new)]:
                raise SystemExit('recharge_r268 apply: re-read of %s skillCooldownTime gave %r '
                                 '(dtype %r), expected [%r] dtype %d'
                                 % (rbuff, None if tf is None else tf.values,
                                    None if tf is None else tf.dtype, new, DTYPE_FLOAT))
            print('    recharge_r268: %s skillCooldownTime %.1f -> %.1f'
                  % (rbuff, cur, new))
        else:
            print('    recharge_r268: %s skillCooldownTime already %.1f (no-op)'
                  % (rbuff, new))


def verify(db, tags):
    nmap = _name_map(db)
    out = []
    for wrapper, buff, cls, old, new in ROWS:
        rbuff, vals = _check_row(db, nmap, wrapper, buff, cls, old, new, 'verify')
        if abs(float(vals[0]) - new) >= _TOL:
            raise SystemExit('recharge_r268 verify: %s skillCooldownTime is %r, expected [%r] '
                             '(R-268 A)' % (rbuff, vals, new))
        out.append('%s=%.1f' % (rbuff.split('\\')[-1], new))
    print('  recharge_r268.verify OK: %s (length 1, dtype FLOAT); wrapper links intact; '
          'no wrapper recharge; no defensiveFear stand-in.' % ', '.join(out))


# CLI ------------------------------------------------------------------------
def _load(arz):
    from arz_patcher import ArzDatabase
    return ArzDatabase.from_arz(Path(arz))


def _selftest(arz):
    db = _load(arz)
    apply(db, {})
    verify(db, {})
    before = {b: copy.deepcopy(_field(db, b, 'skillCooldownTime')[1].values)
              for _w, b, _c, _o, _n in ROWS}
    mod_before = set(db._modified)
    apply(db, {})   # second apply: must be a no-op
    verify(db, {})
    after = {b: _field(db, b, 'skillCooldownTime')[1].values for _w, b, _c, _o, _n in ROWS}
    ok = before == after and set(db._modified) == mod_before
    print('recharge_r268 selftest: %s (second apply no-op: %s; modified records %d)'
          % ('PASS' if ok else 'FAIL', ok, len(db._modified)))
    return 0 if ok else 1


def _negtest(arz):
    """Plant each regression this change can ship; verify() must SystemExit on every
    plant, pass on the control, and every plant is restored."""
    db = _load(arz)
    apply(db, {})
    results = []

    def snap(rec):
        return copy.deepcopy(list((k, tf.dtype, list(tf.values))
                                  for k, tf in db.get_fields(rec).items()))

    def check(label, expect_fail, rec, mutate, restore):
        s0 = snap(rec)
        mutate()
        try:
            verify(db, {})
            failed = False
        except SystemExit as e:
            failed = True
            print('      (verify said: %s)' % e)
        restore()
        restored = snap(rec) == s0
        results.append((label, expect_fail, failed,
                        failed == expect_fail and restored, restored))

    nmap = _name_map(db)
    hsb = _resolve(nmap, ROWS[0][1], 'buff')
    esb = _resolve(nmap, ROWS[1][1], 'buff')
    dcw = _resolve(nmap, ROWS[2][0], 'wrapper')
    dcb_link = _str(db, dcw, 'buffSkillName')

    check('control: the R-268 state passes', False, hsb, lambda: None, lambda: None)
    check('Heat Shield buff back to [90.0]', True, hsb,
          lambda: db.set_field(hsb, 'skillCooldownTime', 90.0),
          lambda: db.set_field(hsb, 'skillCooldownTime', 60.0))
    check('Energy Shield buff as a 16-entry array', True, esb,
          lambda: db.set_field(esb, 'skillCooldownTime', [60.0] * 16),
          lambda: db.set_field(esb, 'skillCooldownTime', 60.0))
    check('Dark Covenant wrapper re-pointed at the non-drx buff', True, dcw,
          lambda: db.set_field(dcw, 'buffSkillName',
                               r'records\skills\spirit\darkcovenantbuff.dbr'),
          lambda: db.set_field(dcw, 'buffSkillName', dcb_link))

    print('\nrecharge_r268 _negtest:')
    for label, expect_fail, failed, ok, restored in results:
        print('  [%s] %-56s expected=%s got=%s restored=%s'
              % ('PASS' if ok else 'FAIL', label,
                 'REJECT' if expect_fail else 'ACCEPT',
                 'REJECT' if failed else 'ACCEPT', restored))
    allok = all(r[3] for r in results)
    try:
        verify(db, {})
        final = True
    except SystemExit:
        final = False
    allok = allok and final
    print('  final state verifies after restores: %s' % final)
    print('  -> %s (%d/%d)' % ('PASS' if allok else 'FAIL',
                               sum(1 for r in results if r[3]), len(results)))
    return 0 if allok else 1


if __name__ == '__main__':
    args = sys.argv[1:]
    for flag, fn in (('--selftest', _selftest), ('--negtest', _negtest)):
        if flag in args:
            i = args.index(flag)
            if len(args) <= i + 1:
                print('usage: py tools/patches/recharge_r268.py %s <arz>' % flag)
                raise SystemExit(2)
            raise SystemExit(fn(args[i + 1]))
    print(__doc__)
