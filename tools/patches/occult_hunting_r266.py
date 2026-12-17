"""occult_hunting_r266 - R-266 golden-lane fixes inside Will's hand-tuned Occult + Hunting (build107).

ORIGIN. Will, 2026-12-14 (docs/WILL_RULINGS.md R-266, verbatim): "for dark invigoration add
it so staff and thrown are not excluded." and "improve the darklinngs damage scaling and stat
spike issue fix that." plus "fix all the issues you found [...] yes you can do the safe batch
and you can also do the risky batches". R-266's reading lifts the Occult/Hunting freeze for the
build105 audit's findings in these two masteries and for those two orders, and for nothing
else: every golden-captured field this module changes carries an `owner_approved_overrides`
approval OBJECT {approval, approved_value, captured, basis} in
tools/occult_hunting_golden.json whose approval cites R-266 (a bare string waiver is
refused since build108, BL-R266-GOLDEN-5).

WHAT THIS MODULE CHANGES (every edit asserts the build105 value first, fail-loud):

  GOLDEN-1  Dark Invigoration (records\\skills\\stealth\\drxopenwound.dbr, Skill_Modifier bound
            by tree order to Shadow Link): its weapon gate listed Axe/Mace/Sword/Spear/Bow only,
            while its tooltip says "(All Weapons)". Staff 0 -> 1 and RangedOneHand 0 -> 1 (Will's
            order). The engine's gate is an OR over both equipped hands against the listed types
            (tools/patches/weapon_gate_truth.py, Game.dll IsQualifyingWeapons), so a staff or a
            thrown weapon now qualifies. Shape precedent in the same tree: Envenom Weapon
            (drxenvenomweapon) lists all seven types. Shadow Link's buff (drxbladehoningbuff)
            lists no weapon at all (no restriction), so nothing upstream still excludes them.
            Way back: the two flags to 0.

  GOLDEN-2  Darklings pets (records\\skills\\stealth\\drxpet\\drx_shadowdemon_01..20.dbr, Pet.tpl;
            stat, skill and special-attack VALUES of existing fields only, no dtype passed,
            never an equipment or loot field):
            (a) tier 13 characterIntelligence 161 -> 61 (60 / 161 / 62: an SV typo carried
                byte-identical through SV 0.4.1, 0.9, 0.98i and SVAERA);
            (b) NAMED DEFAULT tier 5 characterAttackSpeed 1.35 -> 1.39 (the midpoint of its
                neighbours 1.38 / 1.40; the only dip in the ladder);
            (c) SUPERSEDED BY R-268 B (build109): switched on by darklings_link_r268; the demons
                regenerate mana through their Overflow aura; the 0 regen claim was the pet
                record's own field. The build107 text follows as history:
                WITHDRAWN (round 1 vet, MAJOR-1): the link attack is NOT repointed. Tiers 7..19
                name SV's switched-off 'xxx' twin (no such record), but the real
                drx_demon_link_attack.dbr costs 80000 mana in this build and in every lineage
                (SV 0.4.1, 0.98i, SVAERA) while the demons carry 45..102 mana and 0 regen, so a
                repoint could never fire. Tier 20 already names the real record (it ships that
                way and never fires). Enabling it needs an invented mana cost: Will's call,
                registered as a debt in the lane report. No link field is touched.
            (d) NAMED DEFAULT damage scaling: DARKLINGS_HAND_DAMAGE (below), the lineage ladder
                times a linear ramp 1.00 (tier 1, unchanged) -> 1.20 (tier 20), rounded, strictly
                monotone. Will's tuning of the death blast and the pet limit
                (hunting_occult_improvements H5) is NOT touched.
            problems() also holds every other Darklings stat ladder (life, Str, Dex, Int, mana,
            attack speed, the armor, cloak, boom-display, boom and chain-synergy skill levels)
            non-decreasing with bounded steps (tier 1 attack speed may not exceed tier 2's), the
            dtype of every field this module writes and of every laddered field, and the added
            death soundpak's wav. Still not caught (lane report debt): an edit to an unwritten
            field that stays under the step bound (e.g. tier 20 life 678 -> 705).
  GOLDEN-3  The Darklings' deathSound1 names records\\skills\\stealth\\drxpet\\
            drx_demon_death_soundpak.dbr, which never existed; SV's own soundpak sits one
            folder deeper (drx_pet_fx\\, identical in SV 0.4.1, 0.9, 0.98i and SVAERA) and is
            referenced by nothing. A bare record is added at the missing path carrying the
            lineage record's fields (so no pet record changes; Pet.tpl hazard respected).
  GOLDEN-4  Hunting Tempest (drxspear_tempest) drew Gouge's icon (GougeUp01/Down01, SV 0.98i's
            live record). Repointed to the Tempest pair DRXtextures\\skill icons\\hunting\\
            tempestup.tex / tempestdown.tex that SV 0.4.1, SV 0.9, SVAERA and SV 0.98i's own
            spare copies of this record use; both ship in the mod's DRXtextures.arc.
  GOLDEN-5  Hunting Flayer (drxtempest_expose) had no skillDownBitmapName (BL-R262-DEBT-3).
            Set to DRXtextures\\skill icons\\hunting\\tempest_synergydown.tex: SV 0.4.1's and SV
            0.9's own down icon for this record, the pair of the up icon it already uses, shipped
            in DRXtextures.arc. (SVAERA's _DRX_Textures speartempest pair ships in no mod arc.)

NOT CHANGED HERE (see local/lane107/golden/REPORT.md): the Darklings link attack (2c above;
superseded by R-268 B (build109): switched on by darklings_link_r268; the demons regenerate mana
through their Overflow aura; the 0 regen claim was the pet record's own field), the
stalker's PlagueFX01 aura (no lineage
record at that path), the lildude SpitFire clip (missing in every arc, vanilla's own fire
sprites name the same clip), the Darklings / Dark Aperture icons (they ARE the SV 0.4.1 icons).

Contract: patches-registry module (MODULE_NAME + apply(db, tags) + verify(db, tags)). Runs
after hunting_occult_improvements (it reads Will's tuned values as its baseline). Negative test:
py tools/patches/occult_hunting_r266.py --negtest <built.arz>
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arz_patcher import DATA_TYPE_BOOL, DATA_TYPE_FLOAT, DATA_TYPE_STRING  # noqa: E402

MODULE_NAME = "R-266 Occult/Hunting golden fixes (Dark Invigoration, Darklings, Hunting icons)"

# ---------------------------------------------------------------- GOLDEN-1 ---
_DARK_INVIG = r'records\skills\stealth\drxopenwound.dbr'
_SHADOW_LINK_BUFF = r'records\skills\stealth\drxbladehoningbuff.dbr'
_DARK_INVIG_ADD = ('Staff', 'RangedOneHand')                 # 0 -> 1 (Will's order)
_DARK_INVIG_KEEP = ('Axe', 'Mace', 'Sword', 'Spear', 'Bow')   # stay 1
_WEAPON_FLAGS = _DARK_INVIG_KEEP + _DARK_INVIG_ADD

# ---------------------------------------------------------------- GOLDEN-2 ---
_DEMON = r'records\skills\stealth\drxpet\drx_shadowdemon_%02d.dbr'
_INT_SPIKE = (13, 161.0, 61.0)                  # (tier, build105, fixed); neighbours 60 / 62
_ASPD_DIP = (5, 1.35, 1.39)                     # NAMED DEFAULT midpoint of 1.38 / 1.40
# Darklings stat ladders held by problems(): (field, first tier checked). Each must never fall
# and never step by more than _STEP_FACTOR x its own median step (catches a re-planted spike or
# a typo such as the tier-13 Intelligence 161). Attack speed starts at tier 2 (SV's tier 1 is
# 1.10 then tier 2 jumps to 1.36: lineage, listed for Will, not a defect this module repairs).
_LADDERS = (('characterLife', 1), ('characterStrength', 1), ('characterDexterity', 1),
            ('characterIntelligence', 1), ('characterMana', 1), ('characterAttackSpeed', 2),
            ('skillLevel2', 1), ('skillLevel3', 1), ('skillLevel4', 1), ('skillLevel7', 1),
            ('skillLevel8', 1))
_STEP_FACTOR = 2.0
# The build105 dtype of every laddered field, pinned on all 20 tiers (1 = FLOAT, 0 = INT).
_LADDER_DTYPES = {'characterLife': 1, 'characterStrength': 1, 'characterDexterity': 1,
                  'characterIntelligence': 1, 'characterMana': 1, 'characterAttackSpeed': 1,
                  'skillLevel2': 0, 'skillLevel3': 0, 'skillLevel4': 0, 'skillLevel7': 0,
                  'skillLevel8': 0}

# NAMED DEFAULT (Will's single retune point for the Darklings' melee damage). Per tier 1..20:
# (handHitDamageMin, handHitDamageMax). Derived as the lineage ladder (_WAS, below) times a
# linear ramp 1.00 at tier 1 -> 1.20 at tier 20, rounded, then forced strictly increasing.
# Way back: set this equal to _DARKLINGS_HAND_DAMAGE_WAS.
DARKLINGS_HAND_DAMAGE = (
    (3, 5), (4, 8), (6, 10), (7, 12), (8, 16), (9, 19), (12, 21), (13, 25), (14, 27), (15, 31),
    (18, 33), (19, 38), (21, 43), (24, 47), (29, 52), (31, 57), (35, 62), (39, 68), (44, 76),
    (52, 85),
)
_DARKLINGS_HAND_DAMAGE_WAS = (      # SV 0.4.1 = 0.9 = 0.98i = SVAERA = build105
    (3, 5), (4, 8), (6, 10), (7, 12), (8, 15), (9, 18), (11, 20), (12, 23), (13, 25), (14, 28),
    (16, 30), (17, 34), (19, 38), (21, 41), (25, 45), (27, 49), (30, 53), (33, 58), (37, 64),
    (43, 71),
)

# ---------------------------------------------------------------- GOLDEN-3 ---
_DEATH_SOUND = r'records\skills\stealth\drxpet\drx_demon_death_soundpak.dbr'           # missing
_DEATH_SOUND_SV = r'records\skills\stealth\drxpet\drx_pet_fx\drx_demon_death_soundpak.dbr'
_DEATH_SOUND_WAV = 'drxsounds\\demon_death_sound_01.wav'

# -------------------------------------------------------------- GOLDEN-4/5 ---
_TEMPEST = r'records\skills\hunting\drxspear_tempest.dbr'
_TEMPEST_ICONS = (
    ('skillUpBitmapName', 'InGameUI\\Icons\\Skills\\Hunting\\GougeUp01.tex',
     'DRXtextures\\skill icons\\hunting\\tempestup.tex'),
    ('skillDownBitmapName', 'InGameUI\\Icons\\Skills\\Hunting\\GougeDown01.tex',
     'DRXtextures\\skill icons\\hunting\\tempestdown.tex'),
)
_FLAYER = r'records\skills\hunting\drxtempest_expose.dbr'
_FLAYER_UP = 'DRXtextures\\skill icons\\hunting\\tempest_synergyup.tex'
_FLAYER_DOWN = 'DRXtextures\\skill icons\\hunting\\tempest_synergydown.tex'


def _norm(p):
    return str(p).replace('/', '\\').lower()


class _Recs(object):
    """case-insensitive record resolver built once per call (51k names)."""

    def __init__(self, db):
        self.db = db
        self.m = {_norm(n): n for n in db.record_names()}

    def get(self, path, tag):
        r = self.m.get(_norm(path))
        if r is None:
            raise SystemExit('occult_hunting_r266 %s: record missing: %s' % (tag, path))
        return r


def _one(db, rec, field):
    v = db.get_field_value(rec, field)
    if isinstance(v, list):
        return v[0] if len(v) == 1 else v
    return v


def _near(a, b, eps=0.005):
    try:
        return abs(float(a) - float(b)) <= eps
    except (TypeError, ValueError):
        return False


def _has_field(db, rec, field):
    ff = db.get_fields(rec) or {}
    return any(k.split('###')[0] == field for k in ff)


# ------------------------------------------------------------------- apply ---
def _golden1(db, R):
    rec = R.get(_DARK_INVIG, 'GOLDEN-1')
    for f in _DARK_INVIG_KEEP:
        if _one(db, rec, f) != 1:
            raise SystemExit('occult_hunting_r266 GOLDEN-1: %s %s=%r, expected 1 (drift)'
                             % (rec, f, _one(db, rec, f)))
    for f in _DARK_INVIG_ADD:
        if not _has_field(db, rec, f) or _one(db, rec, f) != 0:
            raise SystemExit('occult_hunting_r266 GOLDEN-1: %s %s=%r, expected an existing 0 '
                             '(drift)' % (rec, f, _one(db, rec, f)))
    buff = R.get(_SHADOW_LINK_BUFF, 'GOLDEN-1')
    gate = [f for f in _WEAPON_FLAGS + ('Shield', 'Magical') if _one(db, buff, f) not in (None, 0)]
    if gate:
        raise SystemExit('occult_hunting_r266 GOLDEN-1: Shadow Link buff %s now restricts weapons '
                         '%s; Dark Invigoration could still be excluded - revisit' % (buff, gate))
    for f in _DARK_INVIG_ADD:
        db.set_field(rec, f, 1)          # existing BOOL field: no dtype
    print('  GOLDEN-1 Dark Invigoration: Staff 0->1, RangedOneHand 0->1 (all 7 weapon types; '
          'Shadow Link buff unrestricted)')


def _golden2(db, R):
    demons = {t: R.get(_DEMON % t, 'GOLDEN-2') for t in range(1, 21)}
    # (a) the tier-13 Intelligence spike
    t, was, new = _INT_SPIKE
    cur = [_one(db, demons[i], 'characterIntelligence') for i in (t - 1, t, t + 1)]
    if not (_near(cur[0], 60) and _near(cur[1], was) and _near(cur[2], 62)):
        raise SystemExit('occult_hunting_r266 GOLDEN-2a: tiers 12/13/14 Intelligence %r, expected '
                         '60/161/62 (drift)' % (cur,))
    db.set_field(demons[t], 'characterIntelligence', new)
    # (b) the tier-5 attack-speed dip
    t, was, new = _ASPD_DIP
    cur = [_one(db, demons[i], 'characterAttackSpeed') for i in (t - 1, t, t + 1)]
    if not (_near(cur[0], 1.38) and _near(cur[1], was) and _near(cur[2], 1.40)):
        raise SystemExit('occult_hunting_r266 GOLDEN-2b: tiers 4/5/6 attack speed %r, expected '
                         '1.38/1.35/1.40 (drift)' % (cur,))
    db.set_field(demons[t], 'characterAttackSpeed', new)
    # (c) link attack: not touched here; switched on by darklings_link_r268 (R-268 B)
    # (d) the damage curve (NAMED DEFAULT)
    _check_curve(DARKLINGS_HAND_DAMAGE)
    for i in range(1, 21):
        rec = demons[i]
        wmin, wmax = _DARKLINGS_HAND_DAMAGE_WAS[i - 1]
        cmin, cmax = _one(db, rec, 'handHitDamageMin'), _one(db, rec, 'handHitDamageMax')
        if not (_near(cmin, wmin) and _near(cmax, wmax)):
            raise SystemExit('occult_hunting_r266 GOLDEN-2d: tier %d hand damage %r-%r, expected '
                             '%r-%r (drift)' % (i, cmin, cmax, wmin, wmax))
        nmin, nmax = DARKLINGS_HAND_DAMAGE[i - 1]
        db.set_field(rec, 'handHitDamageMin', float(nmin))   # existing FLOAT fields: no dtype
        db.set_field(rec, 'handHitDamageMax', float(nmax))
    print('  GOLDEN-2 Darklings: tier13 Int 161->61; tier5 attack speed 1.35->1.39; link attack '
          'not touched here (darklings_link_r268, R-268 B); hand damage tier1 %d-%d (kept) .. '
          'tier16 %d-%d -> '
          '%d-%d .. tier20 %d-%d -> %d-%d' % (
              DARKLINGS_HAND_DAMAGE[0][0], DARKLINGS_HAND_DAMAGE[0][1],
              _DARKLINGS_HAND_DAMAGE_WAS[15][0], _DARKLINGS_HAND_DAMAGE_WAS[15][1],
              DARKLINGS_HAND_DAMAGE[15][0], DARKLINGS_HAND_DAMAGE[15][1],
              _DARKLINGS_HAND_DAMAGE_WAS[19][0], _DARKLINGS_HAND_DAMAGE_WAS[19][1],
              DARKLINGS_HAND_DAMAGE[19][0], DARKLINGS_HAND_DAMAGE[19][1]))


def _check_curve(table):
    if len(table) != 20:
        raise SystemExit('occult_hunting_r266: DARKLINGS_HAND_DAMAGE needs 20 tiers, has %d'
                         % len(table))
    for i, (lo, hi) in enumerate(table):
        if not (0 < lo < hi):
            raise SystemExit('occult_hunting_r266: tier %d damage %r-%r is not 0 < min < max'
                             % (i + 1, lo, hi))
        if i and not (lo > table[i - 1][0] and hi > table[i - 1][1]):
            raise SystemExit('occult_hunting_r266: DARKLINGS_HAND_DAMAGE not strictly increasing '
                             'at tier %d' % (i + 1))


def _golden3(db, R):
    from apply_svc_patches import _ensure_record   # monolith idiom (tools/ is on sys.path)
    if _norm(_DEATH_SOUND) in R.m:
        raise SystemExit('occult_hunting_r266 GOLDEN-3: %s already exists (drift)' % _DEATH_SOUND)
    src = R.get(_DEATH_SOUND_SV, 'GOLDEN-3')
    if _norm(_one(db, src, 'soundName1')) != _norm(_DEATH_SOUND_WAV):
        raise SystemExit('occult_hunting_r266 GOLDEN-3: lineage soundpak soundName1=%r (drift)'
                         % _one(db, src, 'soundName1'))
    refs = 0
    for t in range(1, 21):
        if _norm(_one(db, R.get(_DEMON % t, 'GOLDEN-3'), 'deathSound1')) != _norm(_DEATH_SOUND):
            raise SystemExit('occult_hunting_r266 GOLDEN-3: tier %d deathSound1 no longer names the '
                             'missing soundpak (drift)' % t)
        refs += 1
    _ensure_record(db, _DEATH_SOUND, db._record_types.get(src))
    for key, tf in (db.get_fields(src) or {}).items():
        # a NEW record: every field carries its lineage dtype explicitly
        db.set_field(_DEATH_SOUND, key.split('###')[0], list(tf.values), tf.dtype)
    R.m[_norm(_DEATH_SOUND)] = _DEATH_SOUND
    print('  GOLDEN-3 death sound: added %s (%d fields, SV lineage soundpak %s) for the %d '
          'Darklings tiers' % (_DEATH_SOUND, len(db.get_fields(src)), _DEATH_SOUND_SV, refs))


def _golden45(db, R):
    rec = R.get(_TEMPEST, 'GOLDEN-4')
    for f, was, new in _TEMPEST_ICONS:
        if _norm(_one(db, rec, f)) != _norm(was):
            raise SystemExit('occult_hunting_r266 GOLDEN-4: %s %s=%r, expected %r (drift)'
                             % (rec, f, _one(db, rec, f), was))
        db.set_field(rec, f, new)                    # existing STRING field: no dtype
    fl = R.get(_FLAYER, 'GOLDEN-5')
    if _norm(_one(db, fl, 'skillUpBitmapName')) != _norm(_FLAYER_UP):
        raise SystemExit('occult_hunting_r266 GOLDEN-5: Flayer up icon %r (drift)'
                         % _one(db, fl, 'skillUpBitmapName'))
    if _has_field(db, fl, 'skillDownBitmapName'):
        if _one(db, fl, 'skillDownBitmapName') not in ('', None):
            raise SystemExit('occult_hunting_r266 GOLDEN-5: Flayer already has a down icon %r'
                             % _one(db, fl, 'skillDownBitmapName'))
        db.set_field(fl, 'skillDownBitmapName', _FLAYER_DOWN)
    else:
        db.set_field(fl, 'skillDownBitmapName', _FLAYER_DOWN, DATA_TYPE_STRING)  # NEW field
    print('  GOLDEN-4 Tempest icons: GougeUp01/Down01 -> DRXtextures tempestup/tempestdown; '
          'GOLDEN-5 Flayer down icon -> tempest_synergydown (BL-R262-DEBT-3)')


def apply(db, tags=None):
    print("\n=== R-266 golden lane: Occult/Hunting fixes (build107) ===")
    R = _Recs(db)
    _golden1(db, R)
    _golden2(db, R)
    _golden3(db, R)
    _golden45(db, R)
    print("=== R-266 golden lane: done ===\n")


# ------------------------------------------------------------------ verify ---
def problems(db):
    """Every R-266 golden-lane invariant on the FINAL db -> list of strings (empty = OK)."""
    R = _Recs(db)
    out = []

    def g(path):
        return R.m.get(_norm(path))

    def dt(rec, field, want, label):
        # the dtype of a field this module writes (a waiver is per key, so the gate pins it here)
        got = _dtype(db, rec, field)
        if got != want:
            out.append('%s %s dtype %r, expected %r' % (label, field, got, want))

    rec = g(_DARK_INVIG)
    if not rec:
        out.append('Dark Invigoration record missing')
    else:
        bad = [f for f in _WEAPON_FLAGS if _one(db, rec, f) != 1]
        if bad:
            out.append('Dark Invigoration weapon flags not all 1: %s' % bad)
        for f in _WEAPON_FLAGS:
            dt(rec, f, DATA_TYPE_BOOL, 'Dark Invigoration')
    demons = {}
    for t in range(1, 21):
        d = g(_DEMON % t)
        if not d:
            out.append('Darklings tier %d missing' % t)
            continue
        demons[t] = d
        lo, hi = DARKLINGS_HAND_DAMAGE[t - 1]
        if not (_near(_one(db, d, 'handHitDamageMin'), lo) and _near(_one(db, d, 'handHitDamageMax'), hi)):
            out.append('Darklings tier %d hand damage %r-%r != table %d-%d' % (
                t, _one(db, d, 'handHitDamageMin'), _one(db, d, 'handHitDamageMax'), lo, hi))
        for f in ('handHitDamageMin', 'handHitDamageMax', 'characterIntelligence',
                  'characterAttackSpeed'):
            dt(d, f, DATA_TYPE_FLOAT, 'Darklings tier %d' % t)
        for f, want in _LADDER_DTYPES.items():
            dt(d, f, want, 'Darklings tier %d' % t)
        if _norm(_one(db, d, 'deathSound1')) not in R.m:
            out.append('Darklings tier %d deathSound1 does not resolve' % t)
    if len(demons) == 20:
        for field, first in _LADDERS:
            out.extend(_ladder_problems(field, [(t, _one(db, demons[t], field))
                                                for t in range(first, 21)]))
        # tier 1 sits outside the attack-speed step bound (lineage 1.10 -> 1.36) but may not
        # exceed tier 2
        try:
            if float(_one(db, demons[1], 'characterAttackSpeed')) > \
                    float(_one(db, demons[2], 'characterAttackSpeed')) + 1e-6:
                out.append('Darklings tier 1 characterAttackSpeed exceeds tier 2')
        except (TypeError, ValueError):
            out.append('Darklings tier 1/2 characterAttackSpeed is not a number')
    sp = g(_DEATH_SOUND)
    if sp and _norm(_one(db, sp, 'soundName1')) != _norm(_DEATH_SOUND_WAV):
        # the lineage wav, which ships in DRXsounds.arc (checked from the bytes at build107)
        out.append('Darklings death soundpak soundName1=%r, expected %r'
                   % (_one(db, sp, 'soundName1'), _DEATH_SOUND_WAV))
    t = g(_TEMPEST)
    if t:
        for f, _was, new in _TEMPEST_ICONS:
            if _norm(_one(db, t, f)) != _norm(new):
                out.append('Tempest %s=%r' % (f, _one(db, t, f)))
            dt(t, f, DATA_TYPE_STRING, 'Tempest')
    fl = g(_FLAYER)
    if fl and _norm(_one(db, fl, 'skillDownBitmapName')) != _norm(_FLAYER_DOWN):
        out.append('Flayer skillDownBitmapName=%r' % _one(db, fl, 'skillDownBitmapName'))
    if fl:
        dt(fl, 'skillDownBitmapName', DATA_TYPE_STRING, 'Flayer')
    return out


def _dtype(db, rec, field):
    for k, tf in (db.get_fields(rec) or {}).items():
        if k.split('###')[0] == field:
            return tf.dtype
    return None


def _ladder_problems(field, pairs):
    """pairs = [(tier, value)]: never falls, never steps by more than _STEP_FACTOR x the median
    step of the ladder itself (so a spike or a 10x plant on any one tier goes RED)."""
    try:
        vals = [(t, float(v)) for t, v in pairs]
    except (TypeError, ValueError):
        return ['Darklings %s ladder has a non-number: %r' % (field, pairs)]
    steps = [(t2, b - a) for (_t1, a), (t2, b) in zip(vals, vals[1:])]
    if not steps:
        return []
    srt = sorted(s for _t, s in steps)
    median = srt[len(srt) // 2]
    bound = _STEP_FACTOR * max(median, 0.0) + 1e-6
    out = []
    for t, s in steps:
        if s < -1e-6:
            out.append('Darklings %s falls into tier %d (%+g)' % (field, t, s))
        elif s > bound:
            out.append('Darklings %s jumps into tier %d (%+g > bound %g)' % (field, t, s, bound))
    return out


def verify(db, tags=None):
    p = problems(db)
    if p:
        raise SystemExit('occult_hunting_r266 verify FAIL:\n  ' + '\n  '.join(p))
    print('  occult_hunting_r266 verify OK (Dark Invigoration 7 weapon types; Darklings damage '
          'table, %d stat ladders and death sound; Tempest + Flayer icons; dtypes)' % len(_LADDERS))


# ----------------------------------------------------------------- negtest ---
def _negtest(arz_path):
    """Plant each defect class on the FIXED arz in memory: every plant must turn problems() RED;
    the unplanted arz must be GREEN. Exit 0 = PASS."""
    from pathlib import Path
    from arz_patcher import ArzDatabase
    db = ArzDatabase.from_arz(Path(arz_path))
    R = _Recs(db)
    base = problems(db)
    print('baseline (unplanted): %s' % ('GREEN' if not base else 'RED %s' % base))
    ok = not base

    def plant(label, rec, field, val, dtype=None):
        r = R.get(rec, 'negtest')
        ff = db.get_fields(r)
        key = next(k for k in ff if k.split('###')[0] == field)
        old, old_dt = list(ff[key].values), ff[key].dtype
        if callable(val):
            val = val(old[0])
        ff[key].values = [val]
        if dtype is not None:
            ff[key].dtype = dtype
        red = bool(problems(db))
        ff[key].values, ff[key].dtype = old, old_dt
        print('  NEG %-62s %s' % (label, 'RED (as required)' if red else 'MISSED'))
        return red

    from arz_patcher import DATA_TYPE_INT
    plants = [
        ('Dark Invigoration Staff back to 0', _DARK_INVIG, 'Staff', 0),
        ('Dark Invigoration RangedOneHand back to 0', _DARK_INVIG, 'RangedOneHand', 0),
        ('Dark Invigoration Staff dtype BOOL -> INT (value 1)', _DARK_INVIG, 'Staff', 1,
         DATA_TYPE_INT),
        ('tier 13 Intelligence spike 161 re-planted', _DEMON % 13, 'characterIntelligence', 161.0),
        ('tier 5 attack speed dip 1.35 re-planted', _DEMON % 5, 'characterAttackSpeed', 1.35),
        ('tier 16 hand damage max back to 49', _DEMON % 16, 'handHitDamageMax', 49.0),
        ('tier 16 hand damage max dtype FLOAT -> INT', _DEMON % 16, 'handHitDamageMax', 57,
         DATA_TYPE_INT),
        ('tier 10 characterLife x10', _DEMON % 10, 'characterLife', lambda v: v * 10),
        ('tier 11 characterStrength x10', _DEMON % 11, 'characterStrength', lambda v: v * 10),
        ('tier 15 characterDexterity x10', _DEMON % 15, 'characterDexterity', lambda v: v * 10),
        ('tier 8 characterMana falls to 1', _DEMON % 8, 'characterMana', 1.0),
        ('tier 12 armor skillLevel2 x10', _DEMON % 12, 'skillLevel2', lambda v: v * 10),
        ('tier 10 boom skillLevel7 -> 100', _DEMON % 10, 'skillLevel7', 100),
        ('tier 12 cloak skillLevel3 -> 60', _DEMON % 12, 'skillLevel3', 60),
        ('tier 6 skillLevel4 falls to 1', _DEMON % 6, 'skillLevel4', 1),
        ('tier 14 skillLevel8 -> 80', _DEMON % 14, 'skillLevel8', 80),
        ('tier 1 attack speed 1.10 -> 2.50', _DEMON % 1, 'characterAttackSpeed', 2.5),
        ('tier 9 characterLife dtype FLOAT -> INT', _DEMON % 9, 'characterLife', 337,
         DATA_TYPE_INT),
        ('tier 9 skillLevel2 dtype INT -> FLOAT', _DEMON % 9, 'skillLevel2', 76.0,
         DATA_TYPE_FLOAT),
        ('tier 3 deathSound1 to a missing record', _DEMON % 3, 'deathSound1', _DEATH_SOUND + 'x'),
        ('death soundpak soundName1 to a missing wav', _DEATH_SOUND, 'soundName1',
         'drxsounds\\demon_death_sound_99.wav'),
        ('Tempest up icon back to Gouge', _TEMPEST, 'skillUpBitmapName', _TEMPEST_ICONS[0][1]),
        ('Flayer down icon emptied', _FLAYER, 'skillDownBitmapName', ''),
    ]
    n = sum(plant(*p) for p in plants)
    rest = problems(db)
    print('restoration (unplanted re-run): %s' % ('GREEN' if not rest else 'RED'))
    good = ok and n == len(plants) and not rest
    print('NEGTEST RESULT: %s - %d/%d plants RED' % ('PASS' if good else 'FAIL', n, len(plants)))
    return 0 if good else 1


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--negtest':
        raise SystemExit(_negtest(sys.argv[2]))
    print('usage: py tools/patches/occult_hunting_r266.py --negtest <built.arz>')
    raise SystemExit(2)
