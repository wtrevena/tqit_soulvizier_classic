r"""gate_recharge_r268 - R-268 A standalone gate (build109): the three player recharges
Will ordered on 2026-12-16 ("Fix the 3 outliers (Recommended)": Heat Shield and Energy
Shield 90 to 60 s, Dark Covenant 100 to 80 s) are what the shipped arz carries.

Written by tools/patches/recharge_r268.py. Every arm reads its targets from R268_PINS,
never through a link, so a broken link trips only its own arm:

  R1 TREE    the pinned wrapper is among skillName1..N of its PC mastery tree, found by
             walking records\xpack\creatures\pc\malepc01.dbr skillTree3 / 4 / 8 to
             drxearthskilltree / drxstormskilltree / drxspiritskilltree.
  R2 LINK    the pinned wrapper's buffSkillName equals the pinned buff (normalised).
  R3 SHADOW  the pinned wrapper carries no non-zero skillCooldownTime.
  R4 PIN     the pinned buff's skillCooldownTime is present, dtype FLOAT, and EVERY
             element equals the pin (abs < 1e-6).

Needs no Resources, so it runs in every build layout.

usage:
  py tools/gate_recharge_r268.py <arz>
  py tools/gate_recharge_r268.py --negtest <build108 arz>
exit 0 = PASS, 1 = FAIL, 2 = usage or load error.

--negtest loads the given (build108) arz, first runs the CONTROL (the unmodified arz must
be RED on R4 with three findings and GREEN on R1..R3), then applies recharge_r268 in
memory, requires a GREEN run, and plants P1..P6 one at a time: each must turn exactly its
own arm RED and is restored afterwards.
"""
import copy
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from arz_patcher import ArzDatabase          # noqa: E402

PC = r'records\xpack\creatures\pc\malepc01.dbr'
DTYPE_FLOAT = 1
_TOL = 1e-6

# (mastery, PC skillTree field, expected tree record, wrapper, buff, pinned recharge)
R268_PINS = (  # R-268 A, Will 2026-12-16
    ('Earth', 'skillTree3', r'records\skills\earth\drxearthskilltree.dbr',
     r'records\skills\earth\drxheatshield.dbr', r'records\skills\earth\drxheatshieldbuff.dbr', 60.0),
    ('Storm', 'skillTree4', r'records\skills\storm\drxstormskilltree.dbr',
     r'records\skills\storm\drxenergyshield.dbr', r'records\skills\storm\drxenergyshieldbuff.dbr', 60.0),
    ('Spirit', 'skillTree8', r'records\skills\spirit\drxspiritskilltree.dbr',
     r'records\skills\spirit\drxdarkcovenant.dbr', r'records\skills\spirit\drxdarkcovenantbuff.dbr', 80.0),
)
ARMS = ('R1', 'R2', 'R3', 'R4')
_SKILLNAME = re.compile(r'^skillName\d+$')


def _norm(p):
    return str(p).strip().replace('/', '\\').lower()


def _field(db, rec, field):
    fields = db.get_fields(rec) if rec else None
    if not fields:
        return None
    for key, tf in fields.items():
        if key == field or key.split('###')[0] == field:
            return tf
    return None


def _first(db, rec, field):
    tf = _field(db, rec, field)
    return str(tf.values[0]) if tf is not None and tf.values else ''


def check(db):
    """-> (findings dict arm -> [messages], values dict mastery -> buff values)."""
    nmap = {_norm(n): n for n in db.record_names()}
    find = {a: [] for a in ARMS}
    vals = {}
    pc = nmap.get(_norm(PC))
    for mastery, tree_field, tree_exp, wrap, buff, pin in R268_PINS:
        rwrap = nmap.get(_norm(wrap))
        rbuff = nmap.get(_norm(buff))
        # R1 TREE
        if pc is None:
            find['R1'].append('%s: PC record %s missing' % (mastery, PC))
        else:
            tree = _first(db, pc, tree_field)
            rtree = nmap.get(_norm(tree))
            if _norm(tree) != _norm(tree_exp) or rtree is None:
                find['R1'].append('%s: %s %s is %r, expected %s (resolving)'
                                  % (mastery, PC, tree_field, tree, tree_exp))
            else:
                names = {_norm(tf.values[0]) for k, tf in db.get_fields(rtree).items()
                         if _SKILLNAME.match(k.split('###')[0]) and tf.values}
                if _norm(wrap) not in names:
                    find['R1'].append('%s: wrapper %s is not among skillName1..N of %s'
                                      % (mastery, wrap, rtree))
        # R2 LINK
        if rwrap is None:
            find['R2'].append('%s: wrapper %s missing' % (mastery, wrap))
        else:
            link = _first(db, rwrap, 'buffSkillName')
            if _norm(link) != _norm(buff):
                find['R2'].append('%s: %s buffSkillName is %r, expected %s'
                                  % (mastery, wrap, link, buff))
        # R3 SHADOW
        if rwrap is None:
            find['R3'].append('%s: wrapper %s missing' % (mastery, wrap))
        else:
            tf = _field(db, rwrap, 'skillCooldownTime')
            if tf is not None and any(abs(float(v)) > _TOL for v in tf.values):
                find['R3'].append('%s: wrapper %s carries its own skillCooldownTime %r'
                                  % (mastery, wrap, tf.values))
        # R4 PIN
        tf = _field(db, rbuff, 'skillCooldownTime') if rbuff else None
        vals[mastery] = None if tf is None else list(tf.values)
        if rbuff is None:
            find['R4'].append('%s: buff %s missing' % (mastery, buff))
        elif tf is None or not tf.values:
            find['R4'].append('%s: %s has no skillCooldownTime' % (mastery, buff))
        elif tf.dtype != DTYPE_FLOAT:
            find['R4'].append('%s: %s skillCooldownTime dtype %r, expected FLOAT'
                              % (mastery, buff, tf.dtype))
        elif not all(abs(float(v) - pin) < _TOL for v in tf.values):
            find['R4'].append('%s: %s skillCooldownTime %r != %s (R-268 A)'
                              % (mastery, buff, tf.values, pin))
    return find, vals


def _report(find, vals):
    for mastery, *_r, pin in R268_PINS:
        print('  %-6s recharge %r (pin %.1f)' % (mastery, vals.get(mastery), pin))
    for a in ARMS:
        if find[a]:
            for m in find[a]:
                print('  FAIL %s %s' % (a, m))
        else:
            print('  PASS %s' % a)
    red = [a for a in ARMS if find[a]]
    print('gate_recharge_r268: %s' % ('FAIL (%s)' % ', '.join(red) if red else 'PASS (4 arms)'))
    return 1 if red else 0


def validate(arz_path, mod_resources=None, game_dir=None, db=None):
    """0 PASS, 1 FAIL, 2 usage or load error. mod_resources / game_dir are accepted for a
    uniform runner signature and are not needed."""
    if db is None:
        try:
            db = ArzDatabase.from_arz(Path(arz_path))
        except Exception as e:  # noqa: BLE001
            print('gate_recharge_r268: cannot load %s: %s' % (arz_path, e))
            return 2
    print('gate_recharge_r268 (R-268 A) on %s' % arz_path)
    find, vals = check(db)
    return _report(find, vals)


def negtest(arz_path):
    try:
        db = ArzDatabase.from_arz(Path(arz_path))
    except Exception as e:  # noqa: BLE001
        print('gate_recharge_r268 --negtest: cannot load %s: %s' % (arz_path, e))
        return 2
    rows = []

    def red_arms(find):
        return [a for a in ARMS if find[a]]

    # CONTROL on the unmodified arz: RED on R4 with three findings, GREEN on R1..R3.
    find, _v = check(db)
    ok = red_arms(find) == ['R4'] and len(find['R4']) == 3
    rows.append(('CONTROL unmodified arz: RED on R4 x3 only', ok,
                 '%s R4=%d' % (red_arms(find), len(find['R4']))))

    from patches import recharge_r268 as mod
    mod.apply(db, {})
    find, _v = check(db)
    rows.append(('after apply: GREEN', not red_arms(find), str(red_arms(find))))

    nmap = {_norm(n): n for n in db.record_names()}
    hsw = nmap[_norm(R268_PINS[0][3])]
    hsb = nmap[_norm(R268_PINS[0][4])]
    esb = nmap[_norm(R268_PINS[1][4])]
    dcw = nmap[_norm(R268_PINS[2][3])]
    dcb = nmap[_norm(R268_PINS[2][4])]
    etree = nmap[_norm(R268_PINS[0][2])]

    def snap(rec):
        return copy.deepcopy([(k, tf.dtype, list(tf.values))
                              for k, tf in db.get_fields(rec).items()])

    def setter(rec, field, value):
        return lambda: db.set_field(rec, field, value)

    def restorer(rec, field, saved_values):
        return lambda: db.set_field(rec, field, saved_values)

    etree_key = None
    for k in db.get_fields(etree):
        if k.split('###')[0] == 'skillName12':
            etree_key = k
    e12 = list(db.get_fields(etree)[etree_key].values)

    plants = (
        ('P1', 'Heat Shield buff [90.0]', 'R4', hsb,
         setter(hsb, 'skillCooldownTime', 90.0), restorer(hsb, 'skillCooldownTime', [60.0])),
        ('P2', 'Energy Shield buff [60.0]*15 + [90.0]', 'R4', esb,
         setter(esb, 'skillCooldownTime', [60.0] * 15 + [90.0]),
         restorer(esb, 'skillCooldownTime', [60.0])),
        ('P3', 'Dark Covenant buff [100.0]', 'R4', dcb,
         setter(dcb, 'skillCooldownTime', 100.0), restorer(dcb, 'skillCooldownTime', [80.0])),
        ('P4', 'Dark Covenant wrapper buffSkillName -> non-drx darkcovenantbuff (cd 80)', 'R2',
         dcw, setter(dcw, 'buffSkillName', r'records\skills\spirit\darkcovenantbuff.dbr'),
         restorer(dcw, 'buffSkillName', [_first(db, dcw, 'buffSkillName')])),
        # P5: the field is NEW on the wrapper, so an explicit dtype is allowed here.
        ('P5', 'shadow skillCooldownTime [90.0] on the Heat Shield wrapper', 'R3', hsw,
         lambda: db.set_field(hsw, 'skillCooldownTime', [90.0], dtype=DTYPE_FLOAT),
         lambda: db.remove_field(hsw, 'skillCooldownTime')),
        ('P6', r'Earth tree skillName12 -> records\skills\skills\earth\drxheatshield.dbr', 'R1',
         etree, setter(etree, 'skillName12', r'records\skills\skills\earth\drxheatshield.dbr'),
         restorer(etree, 'skillName12', e12)),
    )
    # Law 8: each planted defect's message must name the defect. Matched case-insensitively.
    expect = {
        'P1': 'drxheatshieldbuff',
        'P2': 'drxenergyshieldbuff',
        'P3': 'drxdarkcovenantbuff',
        'P4': 'buffSkillName',
        'P5': 'drxheatshield.dbr carries its own skillCooldownTime',
        'P6': 'not among skillName1..N',
    }
    for pid, label, arm, rec, mutate, restore in plants:
        s0 = snap(rec)
        mutate()
        find, _v = check(db)
        red = red_arms(find)
        msg = '; '.join(find[arm])
        restore()
        restored = snap(rec) == s0
        named = expect[pid].lower() in msg.lower()
        ok = red == [arm] and restored and named
        rows.append(('%s %s: RED on %s only, message names %r' % (pid, label, arm, expect[pid]),
                     ok, 'red=%s restored=%s named=%s msg=%s' % (red, restored, named, msg)))

    find, _v = check(db)
    rows.append(('unplanted run after restores: GREEN', not red_arms(find),
                 str(red_arms(find))))

    print('\ngate_recharge_r268 --negtest:')
    for label, ok, detail in rows:
        print('  [%s] %s  (%s)' % ('PASS' if ok else 'FAIL', label, detail))
    allok = all(ok for _l, ok, _d in rows)
    print('  -> %s (%d/%d)' % ('PASS' if allok else 'FAIL',
                               sum(1 for _l, ok, _d in rows if ok), len(rows)))
    return 0 if allok else 1


def main(argv):
    args = list(argv[1:])
    if args and args[0] == '--negtest':
        if len(args) != 2:
            print(__doc__)
            return 2
        return negtest(args[1])
    if len(args) != 1 or args[0].startswith('--'):
        print(__doc__)
        return 2
    return validate(args[0])


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
