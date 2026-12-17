r"""GATE (build109, R-268 B): the Darklings link attack, switched on by
tools/patches/darklings_link_r268.py.

Will, 2026-12-16 (docs/WILL_RULINGS.md R-268, verbatim): "yes turn it on and make it so each
demon can cast it a bunch of times like 3-5 times max". The mana cost 21 and the reading of
"3-5 times max" as casts from a full pool are NAMED DEFAULTS of the orchestrator (R-268 1), not
Will's; they are pinned here as single constants so one answer from Will changes one constant.
Will, 2026-12-17 (question dialog, local/b109/WILL_ANSWERS_1217.md): question 1, his pick
"Every 12 s (Recommended)": the 12 s recharge (COOLDOWN_PIN) is his pick; the cost 21 stays the
orchestrator's named default, which the question stated to him and which he let stand for
testing. Question 2, his pick "Any range (Recommended)" ("At skill level 20 the demon can fire it
at any distance, like the lower levels."): tier 20 specialAttackRange is pinned to ['AnyRange'],
basis WILL (RANGE20_PIN).

Scope is exactly the 20 DEMONS (records\skills\stealth\drxpet\drx_shadowdemon_01..20.dbr, asserted
equal to drxdarklings.dbr spawnObjects); never a substring scan over the record names. Records
resolve from the mod arz first, then the base arz (K5 only); assets through the resolver that
gate_mastery_behaviour.Ctx.asset_ok uses (EngineArcResolver over the mod Resources plus TQAE, and
TQAE Audio for sounds). Never the SVAERA folder. K2, K4 and K5 read LINK and the Overflow
records from constants, never through a tier's skillName9: K1 alone judges the wiring.

  K1 WIRING   tiers 07..20: skillName9 == specialAttackSkillName == LINK and skillLevel9 == [t];
              no field on the 20 DEMONS names 'xxxdrx_demon_link_attack'; tiers 01..06 carry
              neither field.
  K2 BUDGET   LINK skillManaCost == COST_PIN (NAMED DEFAULT R-268 1), and for t = 7..20, with
              P = characterMana, both readings (c = cost[min(t, len) - 1] and c = cost[0]) and
              both factors (1.0 and 0.85, Dark Covenant's maximum cut): c > 0 and
              3 <= floor(P / (f c)) <= 5. The table is printed.
  K3 REGEN    the pets' own characterManaRegen / characterManaRegenModifier are [0.0] on all
              20; drx_petskill_cloak_01 ("Overflow") is initialSkillName and skillName3 on every
              tier and its buffSkillName is drx_demon_regen_buff.dbr; that buff's
              characterManaRegen (16) and characterManaRegenModifier (20) equal the build108
              arrays. Prints the regen per second and the refill per recharge per tier (flat x
              (1 + modifier / 100) at the tier's skillLevel3; past the end of an array the last
              value is held, an inference). This is the cadence disclosure: Overflow refills more
              than one cast per 12 s, so the attack recurs about every 12 s (ND-B2).
  K4 CADENCE  LINK skillCooldownTime == [12.0] (Will's pick 2026-12-17); specialAttackDelay [6.0]
              and specialAttackChance [100.0] on 07..20; tier 20 specialAttackRange ==
              ['AnyRange'] (basis WILL, 2026-12-17), absent on 07..19.
  K5 ASSETS   walked from the LINK constant: Class Skill_AttackSpellChaos; chaosBeamName is a
              ChaosBeam record whose Shader and Texture resolve; skillHitSound and
              skillSwipeSound are SoundPak records with no 'xxx' prefix and every soundNameN file
              resolves; targetFxPakName is an FxPak whose every particleEffectNames record
              resolves to a .pfx effectFile that resolves; skillUp/DownBitmapName resolve; every
              tier's mesh, baseTexture and unarmedSpellAttackAnim resolve.
  CONTROL     the shipped build108 arz (6c2f73e1) is RED on K1, K2 and K4 (tier 20 LongRange).

API   validate(arz_path, mod_resources=None, game_dir=None, require_assets=True) -> int
      K1..K4 always run; K5 runs when mod_resources and game_dir are given. When they are
      missing and require_assets is True it returns 2 with 'K5 unavailable' (the build wiring
      handles that); with require_assets False K5 is skipped and named as skipped.
USAGE
  py tools/gate_darklings_link.py <arz> <mod Resources dir> <TQAE dir>
  py tools/gate_darklings_link.py --negtest <patched arz> <mod Resources dir> <TQAE dir>
exit 0 = PASS, 1 = FAIL, 2 = usage / load error / K5 unavailable.
"""
import copy
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arz_patcher import ArzDatabase, DATA_TYPE_STRING   # noqa: E402

LINK = r'records\skills\stealth\drxpet\drx_demon_link_attack.dbr'
XXX_TOKEN = 'xxxdrx_demon_link_attack'
DARKLINGS = r'records\skills\stealth\drxdarklings.dbr'
DEMON = r'records\skills\stealth\drxpet\drx_shadowdemon_%02d.dbr'
DEMONS = tuple(DEMON % t for t in range(1, 21))
LINK_TIERS = tuple(range(7, 21))
OVERFLOW = r'records\skills\stealth\drxpet\drx_petskill_cloak_01.dbr'
OVERFLOW_BUFF = r'records\skills\stealth\drxpet\drx_demon_regen_buff.dbr'
DEAD_DEMON_13 = r'records\skills\skills\stealth\drxpet\drx_shadowdemon_13.dbr'

COST_PIN = [21.0]            # NAMED DEFAULT R-268 1 (darklings_link_r268.COST)
CAST_MIN, CAST_MAX = 3, 5    # Will: "3-5 times max"
COST_FACTORS = (1.0, 0.85)   # 0 and Dark Covenant's maximum 15 percent cost cut
COOLDOWN_PIN = [12.0]        # lineage recharge; Will 2026-12-17: "Every 12 s (Recommended)"
DELAY_PIN = [6.0]
CHANCE_PIN = [100.0]
RANGE20_PIN = ['AnyRange']   # basis WILL: 2026-12-17, his pick "Any range (Recommended)"
LINK_CLASS = 'Skill_AttackSpellChaos'
# build108 drx_demon_regen_buff arrays (float32 as decoded); K3 holds them
OVERFLOW_REGEN = (1.0, 1.2000000476837158, 1.399999976158142, 1.600000023841858,
                  1.7999999523162842, 2.0, 2.200000047683716, 2.4000000953674316,
                  2.5999999046325684, 2.799999952316284, 3.0, 3.200000047683716,
                  3.4000000953674316, 3.5999999046325684, 3.799999952316284, 4.0)
OVERFLOW_REGEN_MOD = (31.0, 37.0, 43.0, 49.0, 55.0, 61.0, 67.0, 73.0, 79.0, 85.0, 91.0, 97.0,
                      103.0, 109.0, 115.0, 121.0, 127.0, 133.0, 139.0, 145.0)
ARMS = ('K1', 'K2', 'K3', 'K4', 'K5')


def _norm(p):
    return str(p).replace('/', '\\').lower().strip()


def _s(v):
    return str(v[0]).strip() if v and str(v[0]).strip() else ''


class _Recs:
    """mod-first record lookup; base is consulted only when given (K5)."""

    def __init__(self, db, base=None):
        self.db, self.base = db, base
        self.mmap = {_norm(n): n for n in db.record_names()}
        self.bmap = {_norm(n): n for n in base.record_names()} if base is not None else {}

    def lookup(self, p):
        k = _norm(p)
        if k in self.mmap:
            return self.db, self.mmap[k]
        if k in self.bmap:
            return self.base, self.bmap[k]
        return None, None

    def fields(self, p):
        d, r = self.lookup(p)
        if not r:
            return None
        return {k.split('###')[0]: tf.values for k, tf in d.get_fields(r).items()}

    def typed(self, p):
        d, r = self.lookup(p)
        if not r:
            return None
        return {k.split('###')[0]: tf for k, tf in d.get_fields(r).items()}


def _casts(pool, cost, factor):
    return int(math.floor(pool / (factor * cost) + 1e-9))


def _floats(v):
    try:
        return [float(x) for x in v]
    except (TypeError, ValueError):
        return None


def _near_list(a, b, eps=1e-5):
    return a is not None and len(a) == len(b) and all(abs(x - y) <= eps for x, y in zip(a, b))


# ---------------------------------------------------------------- arms ---
def _demons(R, out):
    dk = R.fields(DARKLINGS)
    spawn = [_norm(s) for s in (dk or {}).get('spawnObjects', [])]
    if spawn != [_norm(d) for d in DEMONS]:
        out.append('drxdarklings.dbr spawnObjects %r is not the 20 pinned demon paths' % (spawn,))
    dm = {}
    for t in range(1, 21):
        f = R.typed(DEMONS[t - 1])
        if f is None:
            out.append('demon tier %d missing' % t)
        else:
            dm[t] = f
    return dm


def k1(R, dm, verbose):
    out = []
    for t, f in sorted(dm.items()):
        for k, tf in f.items():
            for v in tf.values:
                if isinstance(v, str) and XXX_TOKEN in v.lower():
                    out.append('tier %d %s names the switched-off xxx link %r' % (t, k, v))
        if t < 7:
            for fld in ('skillName9', 'specialAttackSkillName'):
                if fld in f:
                    out.append('tier %d carries %s (ND-B4: 01..06 have no link attack)' % (t, fld))
            continue
        for fld in ('skillName9', 'specialAttackSkillName'):
            tf = f.get(fld)
            if tf is None or tf.dtype != DATA_TYPE_STRING or _norm(_s(tf.values)) != _norm(LINK):
                out.append('tier %d %s = %r, expected LINK' % (
                    t, fld, None if tf is None else tf.values))
        lv = f.get('skillLevel9')
        if lv is None or list(lv.values) != [t]:
            out.append('tier %d skillLevel9 %r, expected [%d]' % (
                t, None if lv is None else lv.values, t))
    if verbose:
        print('  K1 wiring: tiers 07..20 skillName9 / specialAttackSkillName / skillLevel9 checked; '
              '%d finding(s)' % len(out))
    return out


def k2(R, dm, verbose):
    out = []
    lf = R.fields(LINK)
    if lf is None:
        return ['LINK record missing']
    cost = _floats(lf.get('skillManaCost') or [])
    if not cost:
        return ['LINK skillManaCost missing or not numeric: %r' % (lf.get('skillManaCost'),)]
    if not _near_list(cost, COST_PIN):
        out.append('LINK skillManaCost %r != pin %r (NAMED DEFAULT R-268 1)' % (cost, COST_PIN))
    rows = []
    for t in LINK_TIERS:
        if t not in dm:
            continue
        p = _floats(dm[t]['characterMana'].values if 'characterMana' in dm[t] else [])
        if not p:
            out.append('tier %d characterMana missing' % t)
            continue
        p = p[0]
        row = [t, p]
        for reading, c in (('level t', cost[min(t, len(cost)) - 1]), ('level 1', cost[0])):
            for fac in COST_FACTORS:
                if not c > 0:
                    out.append('tier %d (%s): cost %r is not > 0' % (t, reading, c))
                    row.append(None)
                    continue
                n = _casts(p, c, fac)
                row.append(n)
                if not CAST_MIN <= n <= CAST_MAX:
                    out.append('tier %d (%s, factor %.2f): %g / %g = %d casts, outside %d..%d'
                               % (t, reading, fac, p, fac * c, n, CAST_MIN, CAST_MAX))
        rows.append(row)
    if verbose:
        print('  K2 budget: cost %r; casts from a full pool (floor(P / (f c)))' % (cost,))
        print('      tier  pool  lvl-t f1.00  lvl-t f0.85  lvl-1 f1.00  lvl-1 f0.85')
        for r in rows:
            print('      T%02d  %5.0f  %11s  %11s  %11s  %11s' % tuple(r[:2] + [str(x) for x in r[2:]]))
    return out


def k3(R, dm, verbose):
    out = []
    for t, f in sorted(dm.items()):
        for fld in ('characterManaRegen', 'characterManaRegenModifier'):
            if fld not in f or _floats(f[fld].values) != [0.0]:
                out.append('tier %d pet %s %r, expected [0.0]' % (
                    t, fld, None if fld not in f else f[fld].values))
        for fld in ('initialSkillName', 'skillName3'):
            if fld not in f or _norm(_s(f[fld].values)) != _norm(OVERFLOW):
                out.append('tier %d %s is not Overflow (drx_petskill_cloak_01)' % (t, fld))
    ov = R.fields(OVERFLOW)
    if ov is None or _norm(_s(ov.get('buffSkillName', []))) != _norm(OVERFLOW_BUFF):
        out.append('Overflow buffSkillName is not drx_demon_regen_buff.dbr: %r'
                   % (None if ov is None else ov.get('buffSkillName'),))
    bf = R.fields(OVERFLOW_BUFF)
    if bf is None:
        out.append('Overflow buff record missing')
        return out
    regen = _floats(bf.get('characterManaRegen', []))
    rmod = _floats(bf.get('characterManaRegenModifier', []))
    if not _near_list(regen, OVERFLOW_REGEN):
        out.append('Overflow buff characterManaRegen %r != build108 pin' % (regen,))
    if not _near_list(rmod, OVERFLOW_REGEN_MOD):
        out.append('Overflow buff characterManaRegenModifier %r != build108 pin' % (rmod,))
    if verbose and regen and rmod:
        lf = R.fields(LINK) or {}
        cd = (_floats(lf.get('skillCooldownTime', [])) or [0.0])[0]
        print('  K3 regen and cadence (Overflow at the tier\'s skillLevel3; flat x (1 + mod/100); '
              'last array value held past its end, an inference); recharge %g s' % cd)
        print('      tier  level  flat/s  mod%%   regen/s  refill per %g s' % cd)
        for t in LINK_TIERS:
            if t not in dm or 'skillLevel3' not in dm[t]:
                continue
            lv = int(dm[t]['skillLevel3'].values[0])
            fl = regen[min(lv, len(regen)) - 1]
            md = rmod[min(lv, len(rmod)) - 1]
            rps = fl * (1.0 + md / 100.0)
            print('      T%02d  %5d  %6.2f  %4.0f  %8.2f  %8.0f' % (t, lv, fl, md, rps, rps * cd))
    return out


def k4(R, dm, verbose):
    out = []
    lf = R.fields(LINK)
    if lf is None:
        return ['LINK record missing']
    if _floats(lf.get('skillCooldownTime', [])) != COOLDOWN_PIN:
        out.append('LINK skillCooldownTime %r != %r' % (lf.get('skillCooldownTime'), COOLDOWN_PIN))
    for t in LINK_TIERS:
        f = dm.get(t)
        if f is None:
            continue
        if 'specialAttackDelay' not in f or _floats(f['specialAttackDelay'].values) != DELAY_PIN:
            out.append('tier %d specialAttackDelay %r != %r' % (
                t, f['specialAttackDelay'].values if 'specialAttackDelay' in f else None, DELAY_PIN))
        if 'specialAttackChance' not in f or _floats(f['specialAttackChance'].values) != CHANCE_PIN:
            out.append('tier %d specialAttackChance %r != %r' % (
                t, f['specialAttackChance'].values if 'specialAttackChance' in f else None,
                CHANCE_PIN))
        rng = list(f['specialAttackRange'].values) if 'specialAttackRange' in f else None
        if t == 20 and rng != RANGE20_PIN:
            out.append('tier 20 specialAttackRange %r != %r' % (rng, RANGE20_PIN))
        if t < 20 and rng is not None:
            out.append('tier %d specialAttackRange %r, expected absent' % (t, rng))
    if verbose:
        print('  K4 cadence: recharge %r, delay %r, chance %r, tier 20 range %r'
              % (COOLDOWN_PIN, DELAY_PIN, CHANCE_PIN, RANGE20_PIN))
    return out


def k5(ctx, dm, verbose):
    """ctx = gate_mastery_behaviour.Ctx (mod UNION base + asset_ok)."""
    out = []
    lf = ctx.fields(LINK)
    if lf is None:
        return ['LINK record missing']
    if _s(lf.get('Class', [])) != LINK_CLASS:
        out.append('LINK Class %r, expected %s' % (_s(lf.get('Class', [])), LINK_CLASS))
    beam = _s(lf.get('chaosBeamName', []))
    bf = ctx.fields(beam) if beam else None
    if bf is None:
        out.append('chaosBeamName %r does not resolve to a record' % beam)
    else:
        if _s(bf.get('Class', [])) != 'ChaosBeam':
            out.append('chaosBeamName %s Class %r, expected ChaosBeam' % (beam, _s(bf.get('Class', []))))
        for fld in ('Shader', 'Texture'):
            a = _s(bf.get(fld, []))
            if not a or not ctx.asset_ok(a):
                out.append('chaos beam %s %s %r does not resolve' % (beam, fld, a))
    for fld in ('skillHitSound', 'skillSwipeSound'):
        sp = _s(lf.get(fld, []))
        base = _norm(sp).split('\\')[-1]
        if not sp:
            out.append('LINK %s is empty' % fld)
            continue
        if _norm(sp).startswith('xxx') or base.startswith('xxx'):
            out.append('LINK %s %r carries the xxx switch-off prefix' % (fld, sp))
        sf = ctx.fields(sp)
        if sf is None:
            out.append('LINK %s %r does not resolve to a record' % (fld, sp))
            continue
        if _s(sf.get('Class', [])) != 'SoundPak':
            out.append('LINK %s %s Class %r, expected SoundPak' % (fld, sp, _s(sf.get('Class', []))))
        names = [(k, _s(v)) for k, v in sorted(sf.items())
                 if k.startswith('soundName') and k[9:].isdigit() and _s(v)]
        if not names:
            out.append('LINK %s %s names no sound file' % (fld, sp))
        for k, w in names:
            if not ctx.asset_ok(w):
                out.append('LINK %s %s %s %r does not resolve' % (fld, sp, k, w))
    pak = _s(lf.get('targetFxPakName', []))
    pf = ctx.fields(pak) if pak else None
    if pf is None:
        out.append('targetFxPakName %r does not resolve to a record' % pak)
    else:
        if _s(pf.get('Class', [])) != 'FxPak':
            out.append('targetFxPakName %s Class %r, expected FxPak' % (pak, _s(pf.get('Class', []))))
        effs = [str(e).strip() for e in pf.get('particleEffectNames', []) if str(e).strip()]
        if not effs:
            out.append('FxPak %s names no particle effect' % pak)
        for e in effs:
            ef = ctx.fields(e)
            if ef is None:
                out.append('FxPak %s effect %r does not resolve to a record' % (pak, e))
                continue
            pfx = _s(ef.get('effectFile', []))
            if not pfx.lower().endswith('.pfx') or not ctx.asset_ok(pfx):
                out.append('effect %s effectFile %r does not resolve to a .pfx' % (e, pfx))
    for fld in ('skillUpBitmapName', 'skillDownBitmapName'):
        a = _s(lf.get(fld, []))
        if not a or not ctx.asset_ok(a):
            out.append('LINK %s %r does not resolve' % (fld, a))
    for t, f in sorted(dm.items()):
        for fld in ('mesh', 'baseTexture', 'unarmedSpellAttackAnim'):
            a = _s(f[fld].values) if fld in f else ''
            if not a or not ctx.asset_ok(a):
                out.append('tier %d %s %r does not resolve' % (t, fld, a))
    if verbose:
        print('  K5 assets: link beam, 2 sound packs, FxPak chain, 2 icons, 20 tiers x '
              '(mesh, texture, spell anim) walked; %d finding(s)' % len(out))
    return out


def evaluate(db, ctx=None, verbose=True):
    """{arm: [findings]}; K5 only when ctx (a gate_mastery_behaviour.Ctx) is given."""
    R = _Recs(db)
    pre = []
    dm = _demons(R, pre)
    res = {'K1': pre + k1(R, dm, verbose), 'K2': k2(R, dm, verbose), 'K3': k3(R, dm, verbose),
           'K4': k4(R, dm, verbose)}
    if ctx is not None:
        res['K5'] = k5(ctx, dm, verbose)
    return res


def _ctx(db, mod_resources, game_dir):
    from gate_mastery_behaviour import Ctx
    base = ArzDatabase.from_arz(Path(game_dir) / 'Database' / 'database.arz')
    return Ctx(db, base, mod_resources, game_dir)


def validate(arz_path, mod_resources=None, game_dir=None, require_assets=True):
    print('=' * 72)
    print('DARKLINGS LINK GATE (R-268 B: wiring, budget, regen + cadence, cadence pins, assets)')
    try:
        db = ArzDatabase.from_arz(Path(arz_path))
    except Exception as e:     # noqa: BLE001
        print('RESULT: FAIL - cannot load %s: %s' % (arz_path, e))
        return 2
    have_assets = bool(mod_resources) and bool(game_dir)
    ctx = _ctx(db, mod_resources, game_dir) if have_assets else None
    res = evaluate(db, ctx)
    red = [(a, m) for a in ARMS for m in res.get(a, [])]
    for a, m in red:
        print('  %s FAIL %s' % (a, m))
    arms_red = sorted({a for a, _m in red})
    if red:
        print('RESULT: FAIL (%d finding(s); arms RED: %s)' % (len(red), ', '.join(arms_red)))
        return 1
    if not have_assets:
        if require_assets:
            print('RESULT: K5 unavailable (no mod Resources / TQAE dir given); K1..K4 GREEN')
            return 2
        print('RESULT: PASS (K1..K4; K5 SKIPPED: no Resources given, require_assets=False)')
        return 0
    print('RESULT: PASS (5 arms)')
    return 0


# ----------------------------------------------------------------- negtest ---
def negtest(arz_path, mod_resources, game_dir):
    db = ArzDatabase.from_arz(Path(arz_path))
    ctx = _ctx(db, mod_resources, game_dir)
    mm = {_norm(n): n for n in db.record_names()}
    bm = ctx.bmap

    def tf(d, r, field):
        for k, v in d.get_fields(r).items():
            if k.split('###')[0] == field:
                return v
        return None

    def setv(field, val, dt=None):
        def f(d, r):
            t = tf(d, r, field)
            if t is None:
                if dt is None:
                    raise SystemExit('negtest: %s has no %s and no dtype was given' % (r, field))
                d.set_field(r, field, val, dt)        # a NEW field on a scratch plant
            else:
                t.values = list(val) if isinstance(val, list) else [val]
        return f

    def xxx_prefix(field):
        def f(d, r):
            t = tf(d, r, field)
            parts = str(t.values[0]).split('\\')
            parts[-1] = 'xxx' + parts[-1]
            t.values = ['\\'.join(parts)]
        return f

    def regen0(d, r):
        t = tf(d, r, 'characterManaRegen')
        t.values = [1.5] + list(t.values[1:])

    xxx = r'records\skills\stealth\drxpet\xxxdrx_demon_link_attack.dbr'
    boom = r'records\skills\stealth\drxpet\drx_petskill_boom.dbr'
    per_level = [11.0, 12.0, 12.0, 13.0, 14.0, 15.0, 15.0, 16.0, 17.0, 18.0, 18.0, 19.0, 20.0,
                 21.0, 21.0, 22.0, 23.0, 24.0, 24.0, 25.0]
    plants = [
        (1, 'K2', 'cost [80000.0]', LINK, setv('skillManaCost', [80000.0])),
        (2, 'K2', 'cost [10.0]', LINK, setv('skillManaCost', [10.0])),
        (3, 'K2', 'cost [40.0]', LINK, setv('skillManaCost', [40.0])),
        (4, 'K2', 'cost [20.0] (T20 gets 6 at the cut)', LINK, setv('skillManaCost', [20.0])),
        (5, 'K2', 'cost per-level floor(pool/4) array (level-1 reading T20 = 9)', LINK,
         setv('skillManaCost', per_level)),
        (6, 'K2', 'T13 characterMana [30.0]', DEMON % 13, setv('characterMana', [30.0])),
        (7, 'K1', 'T13 skillName9 = XXX', DEMON % 13, setv('skillName9', xxx)),
        (8, 'K1', 'T20 specialAttackSkillName = drx_petskill_boom.dbr', DEMON % 20,
         setv('specialAttackSkillName', boom)),
        (9, 'K3', 'T10 characterManaRegen [1.0]', DEMON % 10, setv('characterManaRegen', [1.0])),
        (10, 'K3', 'drx_demon_regen_buff characterManaRegen[0] = 1.5', OVERFLOW_BUFF, regen0),
        (11, 'K4', 'LINK skillCooldownTime [6.0]', LINK, setv('skillCooldownTime', [6.0])),
        (12, 'K4', "T20 specialAttackRange back to ['LongRange']", DEMON % 20,
         setv('specialAttackRange', ['LongRange'])),
        (13, 'K4', "specialAttackRange ['LongRange'] added on T10 (new field)", DEMON % 10,
         setv('specialAttackRange', ['LongRange'], DATA_TYPE_STRING)),
        (14, 'K5', 'LINK chaosBeamName -> a missing record', LINK,
         setv('chaosBeamName', r'records\effects\monsterfx\nosuch_chaosbeam_r268.dbr')),
        (15, 'K5', '(base) 343_nexusimpact_fx01 effectFile -> a missing .pfx',
         ('base', r'records\effects\spirit\343_nexusimpact_fx01.dbr'),
         setv('effectFile', 'Effects\\Spirit\\nosuch_r268.pfx')),
        (16, 'K5', '(mod) lifedraincastpak soundName1 -> a missing .wav',
         r'records\sounds\soundpak\spells\spirit\lifedraincastpak.dbr',
         setv('soundName1', 'Sounds\\Spells\\Spirit\\NoSuchCast_r268.wav')),
        (17, 'K5', "LINK skillHitSound given the 'xxx' prefix", LINK, xxx_prefix('skillHitSound')),
        (18, 'K5', 'T07 unarmedSpellAttackAnim -> a missing .anm', DEMON % 7,
         setv('unarmedSpellAttackAnim', 'Creatures/Monster/Eurynomus/ANM/NoSuch_r268.anm')),
        (19, None, 'GREEN: dead skills\\skills\\...\\drx_shadowdemon_13 skillName9 = XXX',
         DEAD_DEMON_13, setv('skillName9', xxx, DATA_TYPE_STRING)),
    ]
    BOUND_PLANTS = (1, 2, 3, 4, 5)
    ok = True
    res = evaluate(db, ctx, verbose=False)
    red = {a: m for a, m in res.items() if m}
    if red:
        print('NEGTEST: the UNPLANTED build is not GREEN: %s' % red)
        ok = False
    else:
        print('NEGTEST clean run: GREEN')
    for n, arm, what, target, plant in plants:
        if isinstance(target, tuple):
            d, r = ctx.base, bm.get(_norm(target[1]))
        else:
            d, r = db, mm.get(_norm(target))
        if not r:
            raise SystemExit('negtest: plant %d target %r not found' % (n, target))
        saved = copy.deepcopy(d.get_fields(r))
        plant(d, r)
        res = evaluate(db, ctx, verbose=False)
        d._decoded_cache[r] = saved
        hit = [a for a in ARMS if res.get(a)]
        if arm is None:
            good = not hit
            verdict = 'GREEN' if good else 'NOT-GREEN %s' % hit
        else:
            good = hit == [arm]
            verdict = 'RED' if good else 'WRONG ARMS %s' % hit
            if good and n in BOUND_PLANTS:
                # the cost pin alone must not carry a cost plant: the cast bound fires too
                bound = [m for m in res[arm] if 'casts, outside' in m]
                good = bool(bound)
                verdict = ('RED (pin + cast bound: %s)' % bound[0]) if good else \
                    'RED ON THE PIN ONLY (cast bound missed)'
        ok = ok and good
        print('NEGTEST %2d %-4s %-66s -> %s' % (n, arm or '-', what, verdict))
        if arm and res.get(arm):
            print('            first hit: %s' % res[arm][0])
    res = evaluate(db, ctx, verbose=False)
    if any(res.values()):
        print('NEGTEST: plants did not restore cleanly: %s' % {a: m for a, m in res.items() if m})
        ok = False
    else:
        print('NEGTEST restoration: GREEN')
    print('NEGTEST RESULT: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


def main(argv):
    args = list(argv[1:])
    neg = '--negtest' in args
    args = [a for a in args if a != '--negtest']
    if len(args) != 3:
        print(__doc__)
        return 2
    if neg:
        return negtest(*args)
    return validate(*args)


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
