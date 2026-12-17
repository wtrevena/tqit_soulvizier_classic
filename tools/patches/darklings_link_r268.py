r"""darklings_link_r268 - R-268 B: the Darklings link attack switched on (build109).

ORIGIN. Will, 2026-12-16, answer to question 2 (docs/WILL_RULINGS.md R-268, verbatim):
"yes turn it on and make it so each demon can cast it a bunch of times like 3-5 times max".
He named no mana cost and nothing else. Everything below that is not Will's words is a NAMED
DEFAULT of the orchestrator (R-268 1), never Will's decision.

Will, 2026-12-17, question dialog (local/b109/WILL_ANSWERS_1217.md, recorded under R-268):
  - question 1 (cadence), his pick "Every 12 s (Recommended)": the 12 s recharge as built is
    Will's pick. The mana cost 21 stays the orchestrator's NAMED DEFAULT: the question stated it
    to him ("As built it costs 21 mana and fires about every 12 seconds") and he let it stand for
    testing.
  - question 2 (skill level 20 range), his pick "Any range (Recommended)", option text "At skill
    level 20 the demon can fire it at any distance, like the lower levels.": tier 20's
    specialAttackRange goes from ['LongRange'] to ['AnyRange'].

VERIFIED STATE (build108 arz 6c2f73e1, asserted by apply() before any write):
  - the live demons are exactly records\skills\stealth\drxpet\drx_shadowdemon_01..20.dbr, the
    spawnObjects of records\skills\stealth\drxdarklings.dbr;
  - tiers 07..20 name SV's switched-off 'xxx' twin (no such record) in skillName9 (skillLevel9 =
    the tier), and in specialAttackSkillName on 07..19; tier 20's specialAttackSkillName already
    names the real record; specialAttackRange is ['LongRange'] on tier 20 only;
  - tiers 01..06 carry neither field (no Soulvizier version ever gave them the attack);
  - characterMana = 45 + 3(t-1); the pet records' own characterManaRegen and
    characterManaRegenModifier are [0.0];
  - the real record (LINK) is Skill_AttackSpellChaos with skillManaCost [80000.0] (one FLOAT
    value: SV's second off switch), skillCooldownTime [12.0], skillMaxLevel [20].

WHAT THIS MODULE CHANGES (29 fields on 15 records):
  1. skillName9 = LINK on tiers 07..20 (14 fields) and specialAttackSkillName = LINK on tiers
     07..19 (13 fields): SVAERA's route (NAMED DEFAULT ND-B3). No record is created at the
     'xxx' path and none is renamed (R-26). Existing STRING fields, no dtype passed.
  2. LINK skillManaCost [80000.0] -> [21.0] (NAMED DEFAULT ND-B1, R-268 1, cost): one value on
     the existing FLOAT field, no dtype passed, length stays 1.
  3. tier 20 specialAttackRange ['LongRange'] -> ['AnyRange'] (Will, 2026-12-17, question 2):
     the existing STRING field, no dtype passed. 'AnyRange' is the first entry of the engine
     template's picklist (Toolset Templates.arc, templatebase/monsterskillmanager.tpl:
     "AnyRange;ShortRange;MediumRange;LongRange", value ""), and base-game pets carry it (for
     example records\skills\hunting\pet\monsterlure_02.dbr specialAttackRange). Tiers 07..19
     keep NO specialAttackRange and are not given one; what the engine does with an absent
     field is the template default, not checked in game.

COST RATIONALE. For t = 7..20 the pools P_t run 63..102 (45 + 3(t-1)).
  - floor(63 / c) >= 3 needs c <= 21;
  - floor(102 / (0.85 c)) <= 5 needs c > 20 (Dark Covenant's maximum 15 percent cost cut).
  So 21 is the only whole number that gives 3..5 casts from a full pool at every tier at 0 and
  at 15 percent cost reduction. It is one value, so it holds whether the engine uses
  skillLevel9 or level 1 for a pet's special attack (not proven from Game.dll). Casts: 3 at
  T07..T13 and 4 at T14..T20; at the 15 percent cut, 3 at T07 and 5 at T20.
  CADENCE: "3-5 times max" is read as casts from the demon's own full pool (the orchestrator's
  reading, ND-B2). The demons regenerate mana through their own Overflow aura
  (drx_petskill_cloak_01 -> drx_demon_regen_buff, about 3.7 to 9.8 mana per second), which
  refills 44 to 118 mana per 12 s recharge, so no mana cost can stop the casts at 5: in a long
  fight the attack recurs about every 12 s. Will was told this on 2026-12-17 and picked
  "Every 12 s (Recommended)": the 12 s cadence is his pick; the cost 21 stays the
  orchestrator's named default, which he let stand for testing.

TOUCHED BY NOTHING HERE: tiers 01..06; specialAttackRange on tiers 07..19 (absent, asserted,
never given one); damage, decay, the 3 s sleep, the 12 s recharge,
delay 6, chance 100, skillLevel9; the Overflow aura; SV's 'xxx' sound switch-offs on
drx_1stboom_chain_synergy, drx_petskill_boom and drx_petskill_boom_display (ND-B7); the dead
duplicate tree records\skills\skills\stealth\drxpet\ (ND-B9; its own link record keeps 80000);
the drxbackup copies. Pet.tpl hazard: on pets only the skill fields skillName9 and
specialAttackSkillName are written, plus the one specialAttackRange value on tier 20 that Will
ordered on 2026-12-17.

WAY BACK: set COST = 80000.0, repoint the 27 fields to XXX and set tier 20 back to RANGE20_OLD
(or drop the REGISTRY line).

Contract: patches-registry module (MODULE_NAME + apply(db, tags) + verify(db, tags)); runs
directly after occult_hunting_r266. Standalone:
  py tools/patches/darklings_link_r268.py --selftest <arz>
  py tools/patches/darklings_link_r268.py --negtest <arz>
"""

import copy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arz_patcher import DATA_TYPE_FLOAT, DATA_TYPE_INT, DATA_TYPE_STRING  # noqa: E402

MODULE_NAME = 'R-268 B: Darklings link attack switched on (Will 2026-12-16)'

LINK = r'records\skills\stealth\drxpet\drx_demon_link_attack.dbr'
XXX = r'records\skills\stealth\drxpet\xxxdrx_demon_link_attack.dbr'
DARKLINGS = r'records\skills\stealth\drxdarklings.dbr'
DEMON = r'records\skills\stealth\drxpet\drx_shadowdemon_%02d.dbr'
DEMONS = tuple(DEMON % t for t in range(1, 21))
LINK_TIERS = tuple(range(7, 21))           # tiers that carry the attack (ND-B4: not 01..06)
SPECIAL_TIERS = tuple(range(7, 20))        # tiers whose specialAttackSkillName is repointed
COST = 21.0                                # NAMED DEFAULT ND-B1 (R-268 1, cost); Will let it stand
COST_WAS = 80000.0                         # SV's off switch, every lineage
RANGE20_OLD = 'LongRange'                  # SV's tier 20 setting (build108)
RANGE20_NEW = 'AnyRange'                   # Will 2026-12-17: "Any range (Recommended)"
CAST_MIN, CAST_MAX = 3, 5                  # Will: "3-5 times max"
COST_FACTORS = (1.0, 0.85)                 # 0 and Dark Covenant's maximum 15 percent cut
POOL_BASE, POOL_STEP = 45.0, 3.0           # characterMana = 45 + 3(t-1), verified
LINK_CLASS = 'Skill_AttackSpellChaos'
_REGEN_FIELDS = ('characterManaRegen', 'characterManaRegenModifier')


def _norm(p):
    return str(p).replace('/', '\\').lower().strip()


class _Recs(object):
    """case-insensitive resolver (lower-case name map built once per call)."""

    def __init__(self, db):
        self.db = db
        self.m = {_norm(n): n for n in db.record_names()}

    def get(self, path, tag):
        r = self.m.get(_norm(path))
        if r is None:
            raise SystemExit('darklings_link_r268 %s: record missing: %s' % (tag, path))
        return r


def _tf(db, rec, field):
    """the TypedField of a field (base name match), or None."""
    for k, tf in (db.get_fields(rec) or {}).items():
        if k.split('###')[0] == field:
            return tf
    return None


def _vals(db, rec, field):
    tf = _tf(db, rec, field)
    return None if tf is None else list(tf.values)


def _str1(db, rec, field):
    v = _vals(db, rec, field)
    if not v:
        return None
    return str(v[0])


def casts(pool, cost, factor):
    """whole casts from a full pool at a cost cut to factor x cost (floor, tiny epsilon)."""
    return int(math.floor(pool / (factor * cost) + 1e-9))


def cast_table(pools, cost_vals):
    """[(tier, pool, reading, c, factor, casts)] for both readings and both factors.
    Readings: c = cost[min(t, len) - 1] (the pet's skillLevel9 = t) and c = cost[0] (level 1)."""
    rows = []
    for t in LINK_TIERS:
        p = pools[t]
        for reading, c in (('level t', cost_vals[min(t, len(cost_vals)) - 1]),
                           ('level 1', cost_vals[0])):
            for f in COST_FACTORS:
                n = casts(p, c, f) if c > 0 else None
                rows.append((t, p, reading, c, f, n))
    return rows


def budget_problems(pools, cost_vals):
    out = []
    if not cost_vals:
        return ['LINK skillManaCost is empty']
    for t, p, reading, c, f, n in cast_table(pools, cost_vals):
        if not c > 0:
            out.append('tier %d (%s): cost %r is not > 0' % (t, reading, c))
        elif not CAST_MIN <= n <= CAST_MAX:
            out.append('tier %d (%s, factor %.2f): pool %g / cost %g = %d casts, outside %d..%d'
                       % (t, reading, f, p, c, n, CAST_MIN, CAST_MAX))
    return out


# ------------------------------------------------------------------- apply ---
def _demons(db, R):
    """the 20 live demon records, asserted equal to drxdarklings.dbr spawnObjects."""
    dk = R.get(DARKLINGS, 'DEMONS')
    spawn = [_norm(s) for s in (_vals(db, dk, 'spawnObjects') or [])]
    if spawn != [_norm(d) for d in DEMONS]:
        raise SystemExit('darklings_link_r268 DEMONS: drxdarklings.dbr spawnObjects %r is not the '
                         '20 pinned drx_shadowdemon_01..20 paths (drift)' % (spawn,))
    return {t: R.get(DEMONS[t - 1], 'DEMONS') for t in range(1, 21)}


def _pools(db, demons):
    return {t: float((_vals(db, demons[t], 'characterMana') or [0.0])[0]) for t in demons}


def _prestate(db, R, demons, link):
    """'before' (build108, verified) or 'after' (exactly applied); anything else -> SystemExit."""
    errs = []
    # invariants that hold in both states
    if _str1(db, link, 'Class') != LINK_CLASS:
        errs.append('LINK Class %r' % _str1(db, link, 'Class'))
    for fld, want, dt in (('skillCooldownTime', [12.0], DATA_TYPE_FLOAT),
                          ('skillMaxLevel', [20], DATA_TYPE_INT)):
        tf = _tf(db, link, fld)
        if tf is None or list(tf.values) != want or tf.dtype != dt:
            errs.append('LINK %s %r' % (fld, None if tf is None else (tf.dtype, tf.values)))
    for t in range(1, 21):
        d = demons[t]
        pool = _vals(db, d, 'characterMana')
        if pool != [POOL_BASE + POOL_STEP * (t - 1)]:
            errs.append('tier %d characterMana %r, expected [%g]' % (t, pool,
                                                                     POOL_BASE + POOL_STEP * (t - 1)))
        for f in _REGEN_FIELDS:
            if _vals(db, d, f) != [0.0]:
                errs.append('tier %d %s %r, expected [0.0]' % (t, f, _vals(db, d, f)))
        if t < 7:
            for f in ('skillName9', 'specialAttackSkillName', 'specialAttackRange'):
                if _tf(db, d, f) is not None:
                    errs.append('tier %d carries %s (expected absent)' % (t, f))
            continue
        lv = _tf(db, d, 'skillLevel9')
        if lv is None or list(lv.values) != [t] or lv.dtype != DATA_TYPE_INT:
            errs.append('tier %d skillLevel9 %r, expected INT [%d]'
                        % (t, None if lv is None else (lv.dtype, lv.values), t))
        rng = _vals(db, d, 'specialAttackRange')
        if t == 20:
            rtf = _tf(db, d, 'specialAttackRange')
            if rtf is None or rtf.dtype != DATA_TYPE_STRING or \
                    rng not in ([RANGE20_OLD], [RANGE20_NEW]):
                errs.append('tier 20 specialAttackRange %r, expected one-value STRING [%r] '
                            '(build108) or [%r] (applied)'
                            % (None if rtf is None else (rtf.dtype, rng), RANGE20_OLD, RANGE20_NEW))
        if t < 20 and rng is not None:
            errs.append('tier %d carries specialAttackRange %r (expected absent)' % (t, rng))
        for f in ('skillName9', 'specialAttackSkillName'):
            tf = _tf(db, d, f)
            if tf is None or tf.dtype != DATA_TYPE_STRING or len(tf.values) != 1:
                errs.append('tier %d %s is not a one-value STRING field' % (t, f))
        if t == 20 and _norm(_str1(db, d, 'specialAttackSkillName')) != _norm(LINK):
            errs.append('tier 20 specialAttackSkillName %r, expected the real LINK'
                        % _str1(db, d, 'specialAttackSkillName'))
    if errs:
        raise SystemExit('darklings_link_r268: pre-state differs from build108 verified state:\n  '
                         + '\n  '.join(errs))
    # which state: every repointed field and the cost must agree
    cost = _tf(db, link, 'skillManaCost')
    if cost is None or cost.dtype != DATA_TYPE_FLOAT or len(cost.values) != 1:
        raise SystemExit('darklings_link_r268: LINK skillManaCost %r is not a one-value FLOAT'
                         % (None if cost is None else (cost.dtype, cost.values)))
    states = {'cost': 'before' if cost.values == [COST_WAS] else
              ('after' if cost.values == [COST] else 'other %r' % cost.values)}
    for t in LINK_TIERS:
        fields = ('skillName9', 'specialAttackSkillName') if t in SPECIAL_TIERS else ('skillName9',)
        for f in fields:
            v = _norm(_str1(db, demons[t], f))
            states['T%02d %s' % (t, f)] = ('before' if v == _norm(XXX) else
                                          ('after' if v == _norm(LINK) else 'other %r' % v))
    rng20 = _vals(db, demons[20], 'specialAttackRange')
    states['T20 specialAttackRange'] = ('before' if rng20 == [RANGE20_OLD] else
                                        ('after' if rng20 == [RANGE20_NEW] else
                                         'other %r' % (rng20,)))
    kinds = set(states.values())
    if kinds == {'before'}:
        return 'before'
    if kinds == {'after'}:
        return 'after'
    raise SystemExit('darklings_link_r268: mixed or unknown pre-state (neither build108 nor the '
                     'applied state): %s' % sorted((k, v) for k, v in states.items()
                                                   if v != 'before'))


def apply(db, tags=None):
    print('\n=== R-268 B: Darklings link attack (build109) ===')
    R = _Recs(db)
    demons = _demons(db, R)
    link = R.get(LINK, 'LINK')
    state = _prestate(db, R, demons, link)
    # (1) the cast bounds from the live pools, both readings and both factors
    pools = _pools(db, demons)
    bad = budget_problems(pools, [COST])
    if bad:
        raise SystemExit('darklings_link_r268: COST %g does not give %d..%d casts:\n  %s'
                         % (COST, CAST_MIN, CAST_MAX, '\n  '.join(bad)))
    if state == 'after':
        print('  already applied (idempotent no-op): 27 link fields name LINK, cost [%g], '
              'tier 20 range [%r]' % (COST, RANGE20_NEW))
        return
    # (2) repoint the existing STRING fields, no dtype
    written = []
    for t in LINK_TIERS:
        db.set_field(demons[t], 'skillName9', LINK)
        written.append((demons[t], 'skillName9', [LINK]))
        if t in SPECIAL_TIERS:
            db.set_field(demons[t], 'specialAttackSkillName', LINK)
            written.append((demons[t], 'specialAttackSkillName', [LINK]))
    # (3) the cost: a Python float onto the existing one-value FLOAT field, no dtype
    db.set_field(link, 'skillManaCost', float(COST))
    written.append((link, 'skillManaCost', [COST]))
    # (4) tier 20's range: the existing one-value STRING field, no dtype (Will 2026-12-17,
    #     "Any range (Recommended)"); tiers 07..19 stay without the field
    db.set_field(demons[20], 'specialAttackRange', RANGE20_NEW)
    written.append((demons[20], 'specialAttackRange', [RANGE20_NEW]))
    # (5) re-read every written field
    for rec, f, want in written:
        tf = _tf(db, rec, f)
        got = None if tf is None else list(tf.values)
        if got != want:
            raise SystemExit('darklings_link_r268: re-read %s %s = %r, expected %r'
                             % (rec, f, got, want))
    for t in LINK_TIERS:
        if _tf(db, demons[t], 'skillName9').dtype != DATA_TYPE_STRING:
            raise SystemExit('darklings_link_r268: tier %d skillName9 dtype changed' % t)
    if _tf(db, link, 'skillManaCost').dtype != DATA_TYPE_FLOAT:
        raise SystemExit('darklings_link_r268: LINK skillManaCost dtype changed')
    if _tf(db, demons[20], 'specialAttackRange').dtype != DATA_TYPE_STRING:
        raise SystemExit('darklings_link_r268: tier 20 specialAttackRange dtype changed')
    print('  link attack ON: skillName9 -> LINK on tiers 07..20 (14), specialAttackSkillName -> '
          'LINK on 07..19 (13); tier 20 range [%r] -> [%r] (Will 2026-12-17)'
          % (RANGE20_OLD, RANGE20_NEW))
    print('  LINK skillManaCost [%g] -> [%g] (NAMED DEFAULT R-268 1); casts from a full pool: '
          'T07 %d, T13 %d, T14 %d, T20 %d; at -15%%: T07 %d, T20 %d' % (
              COST_WAS, COST, casts(pools[7], COST, 1.0), casts(pools[13], COST, 1.0),
              casts(pools[14], COST, 1.0), casts(pools[20], COST, 1.0),
              casts(pools[7], COST, 0.85), casts(pools[20], COST, 0.85)))
    print('=== R-268 B: done (%d fields written) ===\n' % len(written))


# ------------------------------------------------------------------ verify ---
def problems(db):
    """every R-268 B invariant on the FINAL db -> list of strings (empty = OK). Scope is exactly
    the 20 DEMONS (never a substring scan over db.record_names())."""
    out = []
    m = {_norm(n): n for n in db.record_names()}
    dk = m.get(_norm(DARKLINGS))
    spawn = [_norm(s) for s in (_vals(db, dk, 'spawnObjects') or [])] if dk else []
    if spawn != [_norm(d) for d in DEMONS]:
        out.append('drxdarklings.dbr spawnObjects is not the 20 pinned demon paths')
    demons = {}
    for t in range(1, 21):
        d = m.get(_norm(DEMONS[t - 1]))
        if not d:
            out.append('demon tier %d missing' % t)
        else:
            demons[t] = d
    link = m.get(_norm(LINK))
    if not link:
        out.append('LINK record missing: %s' % LINK)
    elif _str1(db, link, 'Class') != LINK_CLASS:
        out.append('LINK Class %r, expected %s' % (_str1(db, link, 'Class'), LINK_CLASS))
    if len(demons) != 20 or not link:
        return out
    for t in range(1, 21):
        d = demons[t]
        for k, tf in (db.get_fields(d) or {}).items():
            for v in tf.values:
                if isinstance(v, str) and 'xxxdrx_demon_link_attack' in v.lower():
                    out.append('tier %d %s names the switched-off xxx link: %r'
                               % (t, k.split('###')[0], v))
        for f in _REGEN_FIELDS:
            tf = _tf(db, d, f)
            if tf is None or list(tf.values) != [0.0] or tf.dtype != DATA_TYPE_FLOAT:
                out.append('tier %d %s %r, expected FLOAT [0.0]'
                           % (t, f, None if tf is None else (tf.dtype, tf.values)))
        if t < 7:
            for f in ('skillName9', 'specialAttackSkillName'):
                if _tf(db, d, f) is not None:
                    out.append('tier %d carries %s (ND-B4: tiers 01..06 have no link attack)'
                               % (t, f))
            continue
        for f in ('skillName9', 'specialAttackSkillName'):
            tf = _tf(db, d, f)
            if tf is None or tf.dtype != DATA_TYPE_STRING or len(tf.values) != 1 \
                    or _norm(tf.values[0]) != _norm(LINK):
                out.append('tier %d %s %r, expected STRING [LINK]'
                           % (t, f, None if tf is None else (tf.dtype, tf.values)))
        lv = _tf(db, d, 'skillLevel9')
        if lv is None or list(lv.values) != [t] or lv.dtype != DATA_TYPE_INT:
            out.append('tier %d skillLevel9 %r, expected INT [%d]'
                       % (t, None if lv is None else (lv.dtype, lv.values), t))
        rng = _vals(db, d, 'specialAttackRange')
        if t == 20 and rng != [RANGE20_NEW]:
            out.append('tier 20 specialAttackRange %r, expected [%r] (Will 2026-12-17)'
                       % (rng, RANGE20_NEW))
        if t < 20 and rng is not None:
            out.append('tier %d specialAttackRange %r, expected absent' % (t, rng))
    cost = _tf(db, link, 'skillManaCost')
    if cost is None or cost.dtype != DATA_TYPE_FLOAT:
        out.append('LINK skillManaCost %r is not FLOAT'
                   % (None if cost is None else (cost.dtype, cost.values)))
    else:
        try:
            cv = [float(x) for x in cost.values]
        except (TypeError, ValueError):
            cv = []
            out.append('LINK skillManaCost %r is not numeric' % (cost.values,))
        if cv:
            out.extend(budget_problems(_pools(db, demons), cv))
    return out


def verify(db, tags=None):
    p = problems(db)
    if p:
        raise SystemExit('darklings_link_r268 verify FAIL:\n  ' + '\n  '.join(p))
    print('  darklings_link_r268 verify OK (tiers 07..20 wired to LINK, 01..06 without, tier 20 '
          'range %s, cost gives %d..%d casts at both readings and both factors)'
          % (RANGE20_NEW, CAST_MIN, CAST_MAX))


# --------------------------------------------------------------- __main__ ---
def _load(arz_path):
    from pathlib import Path
    from arz_patcher import ArzDatabase
    return ArzDatabase.from_arz(Path(arz_path))


def _selftest(arz_path):
    db = _load(arz_path)
    apply(db)
    verify(db)
    snap = {r: copy.deepcopy(db.get_fields(r)) for r in
            [n for n in db.record_names() if _norm(n) in {_norm(x) for x in DEMONS + (LINK,)}]}
    apply(db)                                      # second apply: must be a no-op
    same = all([(k, tf.dtype, tf.values) for k, tf in db.get_fields(r).items()] ==
               [(k, tf.dtype, tf.values) for k, tf in snap[r].items()] for r in snap)
    verify(db)
    print('SELFTEST RESULT: %s (apply + verify, second apply no-op: %s)'
          % ('PASS' if same else 'FAIL', same))
    return 0 if same else 1


def _negtest(arz_path):
    """each plant must make verify() SystemExit; the GREEN plant (a dead duplicate) must not."""
    db = _load(arz_path)
    apply(db)
    R = _Recs(db)
    ok = True
    try:
        verify(db)
        print('negtest baseline: GREEN')
    except SystemExit as e:
        print('negtest baseline: RED %s' % e)
        ok = False

    def plant(rec, field, val, new_field_dtype=None):
        r = R.get(rec, 'negtest')
        saved = copy.deepcopy(db.get_fields(r))
        tf = _tf(db, r, field)
        if tf is None:
            db.set_field(r, field, val, new_field_dtype)      # a NEW field, explicit dtype
        else:
            tf.values = list(val) if isinstance(val, list) else [val]
        return r, saved

    plants = [
        ('cost back to [80000.0]', LINK, 'skillManaCost', [80000.0], None, True),
        ('tier 13 skillName9 back to XXX', DEMON % 13, 'skillName9', XXX, None, True),
        ('tier 10 specialAttackSkillName = drx_petskill_boom.dbr', DEMON % 10,
         'specialAttackSkillName', r'records\skills\stealth\drxpet\drx_petskill_boom.dbr', None,
         True),
        ('tier 20 specialAttackRange back to LongRange', DEMON % 20, 'specialAttackRange',
         RANGE20_OLD, None, True),
        ('GREEN: dead duplicate skills\\skills\\...\\drx_shadowdemon_13 skillName9 = XXX',
         r'records\skills\skills\stealth\drxpet\drx_shadowdemon_13.dbr', 'skillName9', XXX,
         DATA_TYPE_STRING, False),
    ]
    for label, rec, field, val, ndt, want_red in plants:
        r, saved = plant(rec, field, val, ndt)
        try:
            verify(db)
            red = False
        except SystemExit:
            red = True
        db._decoded_cache[r] = saved
        good = red == want_red
        ok = ok and good
        print('  NEG %-72s %s (%s)' % (label, 'RED' if red else 'GREEN',
                                       'as required' if good else 'WRONG'))
    try:
        verify(db)
        print('negtest restoration: GREEN')
    except SystemExit as e:
        print('negtest restoration: RED %s' % e)
        ok = False
    print('NEGTEST RESULT: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--selftest':
        raise SystemExit(_selftest(sys.argv[2]))
    if len(sys.argv) == 3 and sys.argv[1] == '--negtest':
        raise SystemExit(_negtest(sys.argv[2]))
    print('usage: py tools/patches/darklings_link_r268.py --selftest|--negtest <arz>')
    raise SystemExit(2)
