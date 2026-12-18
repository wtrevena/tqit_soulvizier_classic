r"""BL-AURA-RADIUS (b57) - widen friendly aura effect radii so a player's aura
BONUSES reach their PETS in battle (even when not adjacent) and reach ALLIED
PLAYERS on screen in MP.

Will-mandated (docs/BACKLOG.md BL-AURA-RADIUS, 2026-07-12, re-chased 2026-07-14
citing Shadow Link). Motivating case: Shadow Link (DRX cut its payload radius to
3.0) is a party aura almost nobody takes because its reach is tiny.

WHAT THIS MODULE DOES (round 2)
-------------------------------
Grows the RADIUS FIELD ONLY (`skillTargetRadius` / `targetRadius`) of every
player-facing FRIENDLY (non-offensive) aura to a screen-scale party radius, so the
buff actually reaches pets/allies. It NEVER touches damage/values/effects (design
discipline #3): the only mutation is the single radius float on the payload record.

"Friendly (non-offensive)" is enforced by TWO guards (see SCOPE below): a
DELIVERY-class guard AND a PAYLOAD-class guard. A friendly-LOOKING delivery
(`Skill_BuffRadius` / `Skill_BuffRadiusToggled`) whose `buffSkillName` payload is
actually an ENEMY debuf (payload Class `SkillBuff_Debuf*` / `SkillBuff_Contageous`,
or `debufSkill=1`) is HELD - because that payload's `skillTargetRadius` governs how
far its DAMAGE/DEBUF reaches, so widening it is a combat-power change (Will decides),
NOT a friendly-bonus reach. The round-1 delivery-class-only guard let 8 such debuf
payloads through (crushing vortex x3, earthquake, magebane, maddened-god aura,
haronomi liferot soul, ixion life-drain aura); round 2 holds them.

Data source: `tools/aura_radius_roster.json` (the b57 audit's machine roster -
every aura-class skill in the effective DB, template-classified, with grantor
attribution + full effect list). The plan is DERIVED from that roster + the LIVE
db at build time, so verify() is roster-derived (not a hardcoded list).

TARGET RADII (BL-AURA-RADIUS spec)
----------------------------------
  party auras (MASTERY / SOUL / ITEM grant, or a pet aura that ALSO has a
      player-facing grant)              -> PARTY_RADIUS = 36.0  (screen-scale 30-45u)
  pet-ONLY auras (cast only by a summonable pet, no player-facing grant)
                                        -> PET_RADIUS   = 18.0  (pet-combat 15-20u)
Only GROWS: an aura already at/above its target is left unchanged (never shrunk).

SCOPE / DISCIPLINE (what is HELD or DEFERRED, flagged for Will, NOT applied)
---------------------------------------------------------------------------
The mechanism (ground-truthed in the audit): a radius-buff payload applies to
EVERY friendly in radius - there is no self-only channel - so any NEGATIVE field
in a friendly-buff payload is an ally MALUS that widens onto pets/allies with the
radius. Widening an offensive-radius aura changes how many ENEMIES it hits. Both
are balance changes, so this round HOLDS them and flags them for Will's explicit
decision (BL-AURA-RADIUS balance note: "flag, do not nerf - Will decides"):
  - HOLD negative-payload friendly auras (ally malus would spread).
  - HOLD offensive-radius auras by DELIVERY class (Skill_BuffAttackRadius* /
    Skill_AttackBuffRadius: the radius sits on the attack skill itself; widening =
    combat-power change).
  - HOLD offensive-PAYLOAD auras (round-2 guard): a friendly-looking delivery
    (Skill_BuffRadius / Skill_BuffRadiusToggled) whose buffSkillName payload is an
    enemy debuf - payload Class SkillBuff_Debuf* / SkillBuff_Contageous, or
    debufSkill=1. Its offensive damage is stored POSITIVE (offensiveXxxMin), so the
    negative-detector never sees it, and the delivery class is friendly - yet the
    payload's skillTargetRadius is DAMAGE/DEBUF reach. Widening = combat-power
    change. (Caught 8 the round-1 delivery-class-only guard mis-widened.)
  - DEFER base-only auras: the aura record is not in the mod arz (base-game AE
    artifact/scroll/Neidan auras). Widening them needs an override-clone of the
    base record into the mod arz + the base arz wired into this module - an
    architectural change deferred to a Will-gated round 2.
  - DEFER field-creation (radius-0 self-buffs): a payload with NO radius field is
    a self-only buff (radius 0). ADDING a radius field converts it self->party
    scope - a bigger change than "increase the radius"; deferred + flagged. (E.g.
    Battle Standard's `defaultbuff` is intentionally radius-0; its aura component
    is the separate `triumphbuffradius` at radius 12.)
  - SKIP monster-only / unreferenced / indirect (not player-facing; widening
    would buff enemies or touch dead dev records).

WILL-MANDATED EXCEPTION - Shadow Link (`records\skills\stealth\drxbladehoning.dbr`,
Occult): its payload `drxbladehoningbuff.dbr` carries a NEGATIVE
`defensiveLife = -5/-8/-11/-14` (Vitality-Resistance reduction) that is aura-wide
by template (no self-only channel). Will explicitly named Shadow Link as THE case
to fix, so it IS widened (3.0 -> 36.0) despite the malus. The radius-only edit
cannot split the positive half (mana-regen / life-leech / pierce) from the
negative half by radius, and discipline #3 forbids touching the effect values, so
the -Vitality-Resist now reaches pets/MP allies within 36u alongside the bonuses.
This is called out in docs/reports/b57_aura_radius.md (WILL VETO) so Will can veto
if unintended.

HUNTING / OCCULT (Will's HAND-TUNED trees) - golden-freeze waivers
------------------------------------------------------------------
5 H/O auras are widened this round; 3 of their payloads are frozen in
tools/occult_hunting_golden.json (captured as buffSkillName one-hop payloads of
the Occult/Hunting tree skills). Their radius drift is owner-approved via
`owner_approved_overrides` approval OBJECTS {approval, approved_value, captured,
basis} (radius field only; nothing else on the record; a bare string waiver is
refused since build108, BL-R266-GOLDEN-5) at these keys:
    field::records\skills\hunting\drxartofthehuntbuff.dbr::skillTargetRadius   (15 -> 36)
    field::records\skills\hunting\drxcallofthehuntbuff.dbr::skillTargetRadius   (15 -> 36)
    field::records\skills\stealth\drxbladehoningbuff.dbr::skillTargetRadius     ( 3 -> 36)  [Shadow Link]
The other 2 H/O widened payloads (Occult pet buffs drx_demon_regen_buff.dbr and
skill_shadowformbuff.dbr) are NOT golden-captured, so they need no waiver. Study
Prey + Smoke Screen are the 2 H/O auras HELD this round (negative / offensive).

REGISTRY placement: runs late (after hunting_occult_improvements + boss_skill_fix,
before `visuals`), so a radius edit wins any collision over the aura payloads (none
observed - the collision gate confirms disjointness).

NAT-1 PLAYER/MONSTER SPLIT (build110 lane pets, audit 2026-12-17)
-----------------------------------------------------------------
Round 1 and 2 widened a shared payload whenever its roster row had ANY player-side
category and never asked whether monsters cast the very same record. Thirteen
payloads are cast by player pets (soul, item and mastery pets) AND by enemies that
a map or proxy spawns (harpy crones, heroes, uniques...), so the widening buffed
those enemies' allies at the party radius. For each of them (roster key
`nat1_splits`, pinned from a reference scan of the build109 candidate arz):
  - the ORIGINAL payload is no longer widened, so every monster caster keeps the
    Soulvizier 0.98i radius (`sv_radius`);
  - LATE (tools/patches/aura_radius_nat1.py, the registry slot just before
    'visuals', so every pet builder has run and the copies clone FINAL records)
    the player side gets its own copies at new paths under
    records\skills\svc_player_auras\ : one delivery copy per delivery the player
    pets use (its buffSkillName repointed at the payload copy) and one payload
    copy, widened exactly as the original was before (party radius);
  - every player-side Pet caster (`player_casters`) is repointed from the
    original delivery to its copy; the monster-only Pet minions (`monster_pets`)
    stay on the original. No existing record path is renamed or removed.
Records of the same class where the split is NOT clear-cut (a mastery tree slot,
an augmentSkillName, a base-game item or pet, Occult/Hunting data, or "monster"
casters that are player pets) are left unchanged and listed in
`nat1_held_for_will` with the facts.

GATE ARM A-AURA-MON (verify): every record this module leaves widened (the
widen plan plus the split payload copies) is scanned for monster-side casters
on the final db (creature -> skill chain up to 6 hops), read over the mod arz AND
the base-game database.arz (mod overrides base; the base comes from SVC_BASE_ARZ /
check_build_inputs, or --base-arz on the CLI, and is required). Monster side =
Monster/Boss-class records (and their engine subclasses) in either arz, plus Pet
records summoned ONLY through monster-side chains (no player tree, item, soul or
player pet reaches them; the Pandora box generator is ignored). Any caster not
pinned in `nat1_unspawned_monster_casters` (no map, quest or proxy spawns it, per
the sweep) on a record not in `nat1_held_for_will` FAILS the build. The split
pins are checked too: original payload at sv_radius, copies wired and widened,
every player caster on its copy, and no Pet record outside `monster_pets` left on
an original delivery. Run standalone: py tools/patches/aura_radius.py --verify <arz>;
negative test: py tools/patches/aura_radius.py --negtest <arz> [--base-arz <arz>].

verify() (post-finalization, fail-loud): every roster aura that this module widens
must be >= its target radius on the FINAL assembled db, else SystemExit lists every
offender. Re-derived from the roster, so a later module reverting a radius trips it.
"""
import json
from pathlib import Path

MODULE_NAME = "Aura radius widening (BL-AURA-RADIUS)"

# ── policy ──────────────────────────────────────────────────────────────────
PARTY_RADIUS = 36.0      # screen-scale (spec: 30-45u) - reaches allies on screen
PET_RADIUS = 18.0        # pet-combat range (spec: 15-20u)

_RADIUS_FIELDS = ('skillTargetRadius', 'targetRadius')
_DATA_TYPE_FLOAT = 1

# Offensive-radius DELIVERY classes: the radius sits on the attack skill itself and
# is projected onto ENEMIES, so widening is a combat-power change (HOLD - Will decides).
_OFFENSIVE_CLASSES = {
    'Skill_BuffAttackRadiusToggled',
    'Skill_BuffAttackRadiusDuration',
    'Skill_AttackBuffRadius',
}

# Offensive PAYLOAD classes: the buffSkillName payload deals damage/debuf to ENEMIES,
# so its skillTargetRadius is OFFENSIVE reach. These reach the widen path via a
# FRIENDLY-looking delivery (Skill_BuffRadius / Skill_BuffRadiusToggled) whose payload
# is actually a debuf: the offensive fields are stored positive (offensiveXxxMin) so
# the negative-detector misses them, and the delivery class is not in _OFFENSIVE_CLASSES.
# Held as combat-power changes (Will decides). Prefix catches Debuf / DebufFreeze /
# DebufTrap; the exact set catches Contageous.
_OFFENSIVE_PAYLOAD_PREFIX = 'SkillBuff_Debuf'
_OFFENSIVE_PAYLOAD_EXACT = {'SkillBuff_Contageous'}

# Will-mandated negative-aura exception (widen despite its ally malus).
_SHADOWLINK = {r'records\skills\stealth\drxbladehoning.dbr'}

_ROSTER = Path(__file__).resolve().parents[1] / 'aura_radius_roster.json'


def _norm(p):
    return str(p).replace('/', '\\').lower().strip()


def _load_roster():
    if not _ROSTER.is_file():
        raise SystemExit(
            "aura_radius: roster missing (%s) - regenerate with "
            "`py tools/audit_aura_radius.py` (the module is roster-derived)" % _ROSTER)
    try:
        return json.loads(_ROSTER.read_text(encoding='utf-8'))['rows']
    except Exception as e:  # noqa: BLE001
        raise SystemExit("aura_radius: roster unreadable (%s): %r" % (_ROSTER, e))


def _load_nat1():
    """The NAT-1 split pins (roster top-level keys). Fail loud when absent: a roster
    regenerated by tools/audit_aura_radius.py must carry these keys forward, or the
    module would silently widen enemy auras again."""
    try:
        doc = json.loads(_ROSTER.read_text(encoding='utf-8'))
    except Exception as e:  # noqa: BLE001
        raise SystemExit("aura_radius: roster unreadable (%s): %r" % (_ROSTER, e))
    missing = [k for k in ('nat1_splits', 'nat1_held_for_will',
                           'nat1_unspawned_monster_casters') if k not in doc]
    if missing:
        raise SystemExit("aura_radius: roster %s lacks the NAT-1 keys %s (carry them "
                         "forward when regenerating the roster)" % (_ROSTER, missing))
    return {'splits': doc['nat1_splits']['splits'],
            'copy_dir': doc['nat1_splits']['copy_dir'],
            'held': {_norm(k): v for k, v in doc['nat1_held_for_will'].items()
                     if not k.startswith('_')},
            'unspawned': {_norm(k): {_norm(x) for x in v}
                          for k, v in doc['nat1_unspawned_monster_casters'].items()
                          if not k.startswith('_')}}


def _copy_path(copy_dir, original):
    stem = original.replace('/', '\\').split('\\')[-1][:-4]
    return '%s\\%s_player.dbr' % (copy_dir, stem)


def _player_facing(row):
    return any(c in row['category'] for c in ('MASTERY', 'SOUL', 'ITEM', 'PET'))


def _pet_only(row):
    cats = set(row['category'])
    return 'PET' in cats and not ({'MASTERY', 'SOUL', 'ITEM'} & cats)


def _target(row):
    return PET_RADIUS if _pet_only(row) else PARTY_RADIUS


def _decision(row):
    """Row-level (roster-only) decision: widen | hold-neg | hold-off | skip.

    'widen' is PROVISIONAL: build_plan applies a second, live-db payload-offensive
    guard (_payload_offensive) after resolving the record it would edit, and can
    still route a 'widen' row to hold_off when that payload is an enemy debuf. The
    full policy = module docstring + this function + that guard."""
    if not _player_facing(row):
        return 'skip'
    if _norm(row['norm']) in _SHADOWLINK:
        return 'widen'                     # Will-mandated exception (negative aura)
    if row['effects_negative']:
        return 'hold-neg'                  # ally malus would spread
    if row['cls'] in _OFFENSIVE_CLASSES:
        return 'hold-off'                  # combat-power change (offensive delivery)
    return 'widen'


def _radius_field(db, canon):
    """(field_name, dtype, current_max) for the record's existing radius field,
    or (None, None, None) if it has no explicit radius field (radius 0)."""
    ff = db.get_fields(canon)
    if not ff:
        return None, None, None
    for key, tf in ff.items():
        fname = key.split('###')[0]
        if fname in _RADIUS_FIELDS:
            vals = [float(v) for v in tf.values if isinstance(v, (int, float))]
            return fname, int(tf.dtype), (max(vals) if vals else 0.0)
    return None, None, None


def _payload_offensive(db, canon):
    """(is_offensive, class, reason) for the record we would actually edit.

    True when the edited (payload) record is ENEMY-facing, so its skillTargetRadius
    is OFFENSIVE reach - widening it enlarges damage/debuf reach, a combat-power
    change the mandate HOLDs. Detected two ways because a friendly-looking delivery
    (Skill_BuffRadius / Toggled) can carry a debuf payload whose offensive fields are
    stored positive (invisible to the negative detector):
      1. payload Class is SkillBuff_Debuf* / SkillBuff_Contageous, or
      2. payload carries debufSkill=1 (engine flag = this buff debuffs its target).
    Read live from the FINAL db (the record actually being edited), so it is robust
    to a stale roster and stays true in verify() as well as apply()."""
    cls = db._record_types.get(canon, '')
    if cls.startswith(_OFFENSIVE_PAYLOAD_PREFIX) or cls in _OFFENSIVE_PAYLOAD_EXACT:
        return True, cls, 'payload Class %s' % cls
    ff = db.get_fields(canon)
    if ff:
        for key, tf in ff.items():
            if key.split('###')[0] == 'debufSkill' and tf.values:
                try:
                    if int(tf.values[0]) == 1:
                        return True, cls, 'payload debufSkill=1 (%s)' % (cls or '?')
                except (TypeError, ValueError):
                    pass
    return False, cls, ''


def build_plan(db):
    """Derive the round-1 plan from the roster + the LIVE db. Deterministic,
    read-only. Returns dict with 'widen' (list of edit dicts) + the held/deferred/
    skipped tallies (rows) for reporting."""
    rows = _load_roster()
    dbmap = {_norm(n): n for n in db.record_names()}
    plan = {'widen': [], 'defer_base': [], 'defer_fieldadd': [],
            'hold_neg': [], 'hold_off': [], 'skip': 0, 'split': []}
    split_buffs = {_norm(sp['buff']): sp for sp in _load_nat1()['splits']}
    seen_split = set()
    for row in rows:
        d = _decision(row)
        if d == 'skip':
            plan['skip'] += 1
            continue
        if d == 'hold-neg':
            plan['hold_neg'].append(row)
            continue
        if d == 'hold-off':
            row['_hold_reason'] = 'offensive delivery class %s' % row['cls']
            plan['hold_off'].append(row)
            continue
        # widen: resolve the record whose radius field we grow. Radius lives on
        # the delivery record itself for 'self' source, else on the buffSkillName
        # payload the audit examined (effect_record). A default-0/template row has
        # no radius field YET, but the record it WOULD live on is that same record,
        # so base-only vs field-creation is classified the same way as a real one.
        src = row['radius_source']
        edit = _norm(row['norm']) if src == 'self' else _norm(row['effect_record'])
        canon = dbmap.get(edit)
        if canon is None:                  # aura record not in the mod arz (base-only)
            plan['defer_base'].append(row)
            continue
        fname, dtype, cur = _radius_field(db, canon)
        if fname is None:                  # in the mod arz but has NO radius field
            plan['defer_fieldadd'].append(row)   # field-creation (self->party scope)
            continue
        # ROUND-2 payload-offensive guard: a friendly-looking delivery whose payload
        # is an enemy debuf (SkillBuff_Debuf* / debufSkill=1). Its skillTargetRadius
        # is DAMAGE/DEBUF reach, so widening = combat-power change -> HOLD (Will
        # decides). Checked on the LIVE record we would edit, after canon resolution.
        if _norm(canon) in split_buffs:    # NAT-1: player-side copy, original stays
            if _norm(canon) not in seen_split:
                seen_split.add(_norm(canon))
                plan['split'].append({'row': row, 'spec': split_buffs[_norm(canon)],
                                      'field': fname, 'dtype': dtype, 'old': cur,
                                      'target': _target(row)})
            continue
        off, edit_cls, why = _payload_offensive(db, canon)
        if off:
            row['_hold_reason'] = why
            row['_edit_record'] = canon
            plan['hold_off'].append(row)
            continue
        plan['widen'].append({
            'delivery': row['norm'], 'edit': canon, 'field': fname, 'dtype': dtype,
            'old': cur, 'target': _target(row), 'ho': row['hunting_occult'],
            'display': row['display'], 'cat': row['category'], 'cls': row['cls'],
            'negative': bool(row['effects_negative']),
        })
    return plan


def _str_refs(db, rec):
    """[(field_key, index, normalized value)] for every .dbr string on rec."""
    out = []
    for key, tf in (db.get_fields(rec) or {}).items():
        if int(tf.dtype) != 2:
            continue
        for i, v in enumerate(tf.values):
            if isinstance(v, str) and v.lower().endswith('.dbr'):
                out.append((key, i, _norm(v)))
    return out


def _apply_split(db, e, nat1):
    """NAT-1: give the player side its own delivery + payload copies, repoint the
    player casters, leave the original (monster side, Soulvizier radius) alone."""
    sp = e['spec']
    dbmap = {_norm(n): n for n in db.record_names()}
    buff = dbmap.get(_norm(sp['buff']))
    if buff is None:
        raise SystemExit("aura_radius NAT-1: split payload missing: %s" % sp['buff'])
    pbuff = _copy_path(nat1['copy_dir'], sp['buff'])
    if _norm(pbuff) in dbmap:
        raise SystemExit("aura_radius NAT-1: copy path already taken: %s" % pbuff)
    db.clone_record(buff, pbuff)
    val = float(e['target']) if e['dtype'] == _DATA_TYPE_FLOAT else int(e['target'])
    db.set_field(pbuff, e['field'], val)          # existing field: dtype kept
    print("    [SPLIT] %-60s %s %g kept for monsters; player copy %s -> %g"
          % (buff, e['field'], e['old'], pbuff, e['target']))
    dmap = {}
    for d in sp['player_deliveries']:
        dc = dbmap.get(_norm(d))
        if dc is None:
            raise SystemExit("aura_radius NAT-1: delivery missing: %s" % d)
        if _norm(db.get_field_value(dc, 'buffSkillName') or '') != _norm(buff):
            raise SystemExit("aura_radius NAT-1: %s buffSkillName is %r, expected %s"
                             % (dc, db.get_field_value(dc, 'buffSkillName'), buff))
        pd = _copy_path(nat1['copy_dir'], d)
        if _norm(pd) in dbmap:
            raise SystemExit("aura_radius NAT-1: copy path already taken: %s" % pd)
        db.clone_record(dc, pd)
        db.set_field(pd, 'buffSkillName', pbuff)   # existing string field
        dmap[_norm(d)] = pd
    n = 0
    for pet, field, d in sp['player_casters']:
        pc = dbmap.get(_norm(pet))
        if pc is None:
            raise SystemExit("aura_radius NAT-1: player caster missing: %s" % pet)
        if db._record_types.get(pc) != 'Pet':
            raise SystemExit("aura_radius NAT-1: player caster %s is Class %r, not Pet"
                             % (pc, db._record_types.get(pc)))
        hit = False
        for key, i, v in _str_refs(db, pc):
            if key.split('###')[0] == field and v == _norm(d):
                vals = list(db.get_fields(pc)[key].values)
                vals[i] = dmap[_norm(d)]
                db.set_field(pc, key, vals)        # existing string field (exact key)
                hit = True
        if not hit:
            raise SystemExit("aura_radius NAT-1: %s.%s does not name %s"
                             % (pc, field, d))
        n += 1
    print("            %d delivery copy(ies), %d player caster field(s) repointed"
          % (len(dmap), n))


def apply(db, tags):
    plan = build_plan(db)
    w = plan['widen']
    print("  [aura_radius] plan: widen %d, split %d (NAT-1), hold %d neg + %d off, "
          "defer %d base-only + %d field-add, skip %d non-player"
          % (len(w), len(plan['split']), len(plan['hold_neg']), len(plan['hold_off']),
             len(plan['defer_base']), len(plan['defer_fieldadd']), plan['skip']))
    changed = kept = 0
    for e in sorted(w, key=lambda x: x['edit']):
        if e['old'] >= e['target'] - 1e-6:
            kept += 1                      # already reaches; never shrink
            continue
        val = float(e['target']) if e['dtype'] == _DATA_TYPE_FLOAT else int(e['target'])
        db.set_field(e['edit'], e['field'], val)
        changed += 1
        print("    [SET] %-62s %-16s %g -> %g%s%s"
              % (e['edit'], e['field'], e['old'], e['target'],
                 '  [H/O]' if e['ho'] else '',
                 '  [NEG-aura widened per Will]' if e['negative'] else ''))
    print("  [aura_radius] %d record(s) widened (radius field only), %d already>=target; "
          "%d NAT-1 split payload(s) left at their Soulvizier radius here (the player "
          "copies are made by the late module aura_radius_nat1)"
          % (changed, kept, len(plan['split'])))


def apply_nat1_split(db):
    """NAT-1 split, run LATE by tools/patches/aura_radius_nat1.py (registry slot just
    before 'visuals'): some player pets (e.g. toxeus_hunt_1..3, built by
    r247_boss_forms) do not exist yet when this module runs, and the copies must clone
    the FINAL original delivery and payload."""
    plan = build_plan(db)
    nat1 = _load_nat1()
    for e in sorted(plan['split'], key=lambda x: _norm(x['spec']['buff'])):
        _apply_split(db, e, nat1)
    print("  [aura_radius_nat1] %d NAT-1 split(s) done" % len(plan['split']))


# Monster-side creature classes (lowercase): Monster and its engine subclasses
# (SpiritHost, the named boss classes, turrets and barriers), plus records that carry
# no Class and inherit Monster.tpl (their class reads as the template path).
_MONSTER_SIDE = {'monster', 'boss', 'spirithost', 'hades', 'cerberus', 'typhon',
                 'typhonstatue', 'megalesios', 'megalesiosconduit', 'ormenos',
                 'turret', 'dynamicbarrier', r'database\templates\monster.tpl'}

# Records that summon pets but are NOT a player caster (named default: the Pandora box
# monster generator, an artifact that spawns monster banners; R-pets default 6).
_NOT_PLAYER_GENERATORS = {r'records\drxitem\eggs\zzz_pandorasbox.dbr'}

# Classes that never sit on a creature -> skill or skill -> pet chain (scenery, sound,
# loot tables, spawn proxies); skipped when indexing references, for speed only.
_SCAN_SKIP_PREFIXES = ('Decoration', 'SoundPak', 'SoundObject', 'AmbientSession',
                       'MusicSession', 'EventMusicSession', 'Tile', 'TerrainType',
                       'BoundingVolume', 'FxPak', 'FxMesh', 'EffectEntity',
                       'LootItemTable', 'LootMasterTable', 'LootRandomizer', 'Proxy')

_REF_MEMO = {}                  # (id(db), record) -> (raw bytes object, refs)
_BASE_DB = {'path': None}       # CLI override of the base arz (--base-arz)


def _rec_refs(db, n):
    """((field, normalized .dbr value), ...) for record n. Uses the db's decoded
    cache when the record was touched (so in-memory plants are seen); otherwise
    decodes the raw bytes WITHOUT caching them and memoizes on the bytes object."""
    cache = getattr(db, '_decoded_cache', None) or {}
    ff = cache.get(n)
    if ff is None:
        raw = db._raw_records.get(n)
        if raw is None:
            return ()
        key = (id(db), n)
        m = _REF_MEMO.get(key)
        if m is not None and m[0] is raw[1]:
            return m[1]
        ff = db._decode_fields(raw[1])
        refs = _refs_of(ff)
        _REF_MEMO[key] = (raw[1], refs)
        return refs
    return _refs_of(ff)


def _refs_of(ff):
    out = []
    for key, tf in ff.items():
        if int(tf.dtype) != 2:
            continue
        for v in tf.values:
            if isinstance(v, str) and v.lower().endswith('.dbr'):
                out.append((key.split('###')[0], _norm(v)))
    return tuple(out)


def _load_base_db():
    """The base-game (TQAE) database.arz, through recharge_display's cached loader
    (check_build_inputs 'base_arz' -> $SVC_BASE_ARZ -> the Steam default). The
    A-AURA-MON arm needs it: base-game Monster records cast mod records too. Missing
    base = named hard failure (the build already requires it)."""
    try:
        from . import recharge_display as _RD
    except ImportError:          # standalone: tools/patches is sys.path[0]
        import recharge_display as _RD
    base = _RD.load_base(_BASE_DB['path'])
    if base is None:
        raise SystemExit("aura_radius verify: the base-game database.arz was not found "
                         "(set SVC_BASE_ARZ, pass --base-arz, or see "
                         "tools/check_build_inputs.py). The A-AURA-MON arm scans base-game "
                         "Monster records as casters and cannot run without it.")
    return base


def _union_index(db, base):
    """recs {norm: class} over base + mod (mod overrides base, the runtime order) and
    refs_into {norm target: {norm referrer}} over every record that can sit on a
    caster chain."""
    recs = {}
    owner = {}
    for d in (base, db):
        if d is None:
            continue
        types = d._record_types
        for n in d.record_names():
            k = _norm(n)
            recs[k] = types.get(n) or ''
            owner[k] = (d, n)
    refs_into = {}
    for k, (d, n) in owner.items():
        if recs[k].startswith(_SCAN_SKIP_PREFIXES):
            continue
        for _f, v in _rec_refs(d, n):
            refs_into.setdefault(v, set()).add(k)
    return recs, refs_into


def _is_hop(cls):
    return cls == '' or cls.startswith('Skill')


def _monster_only_pets(recs, refs_into):
    """Pet records summoned ONLY from the monster side: walking back from the pet
    through Skill* / classless records (up to 6 hops), every non-skill referrer is a
    Monster/Boss record or another monster-only pet (least fixpoint), and there is at
    least one. A player tree, item, soul, player pet or any other referrer makes the
    pet player side. The Pandora generator is ignored on both sides."""
    terms = {}
    for p, cls in recs.items():
        if cls != 'Pet':
            continue
        found, seen, frontier = set(), {p}, [p]
        for _ in range(6):
            nxt = []
            for c in frontier:
                for s in refs_into.get(c, ()):
                    if s in seen:
                        continue
                    seen.add(s)
                    if _is_hop(recs.get(s, '')):
                        nxt.append(s)
                    elif s not in _NOT_PLAYER_GENERATORS:
                        found.add(s)
            frontier = nxt
            if not frontier:
                break
        if found:
            terms[p] = found
    mon = set()
    changed = True
    while changed:
        changed = False
        for p, found in terms.items():
            if p in mon:
                continue
            if all(recs.get(t, '').lower() in _MONSTER_SIDE or t in mon for t in found):
                mon.add(p)
                changed = True
    return mon


def _monster_casters(db, targets, base=None):
    """{target_norm: {caster_norm}} - monster-side records that cast each target
    through a creature -> skill chain (any .dbr string field, up to 6 hops of Skill* /
    classless records), read on mod + base (mod overrides base). Monster side =
    Class Monster or Boss, in the mod OR the base game, plus Pet records summoned
    only from the monster side (_monster_only_pets)."""
    recs, refs_into = _union_index(db, base)
    mon_pets = _monster_only_pets(recs, refs_into)
    out = {}
    for t in targets:
        found = set()
        seen = {_norm(t)}
        frontier = [_norm(t)]
        for _ in range(6):
            nxt = []
            for c in frontier:
                for s in refs_into.get(c, ()):
                    if s in seen:
                        continue
                    seen.add(s)
                    cls = recs.get(s, '')
                    if cls.lower() in _MONSTER_SIDE or s in mon_pets:
                        found.add(s)
                    elif _is_hop(cls):
                        nxt.append(s)
            frontier = nxt
            if not frontier:
                break
        out[_norm(t)] = found
    return out


def _nat1_problems(db, plan, nat1, base=None):
    """Every NAT-1 split pin and the A-AURA-MON arm; returns a list of strings."""
    bad = []
    dbmap = {_norm(n): n for n in db.record_names()}
    split_by_buff = {_norm(e['spec']['buff']): e for e in plan['split']}
    widened = {}                                  # norm -> label for the monster arm
    for e in plan['widen']:
        widened[_norm(e['edit'])] = e['display']
    for sp in nat1['splits']:
        b = _norm(sp['buff'])
        e = split_by_buff.get(b)
        if e is None:
            bad.append("NAT-1 split payload %s is not routed to a split by the plan "
                       "(roster row missing or reclassified)" % sp['buff'])
            continue
        want = sp['sv_radius']
        cur = [float(v) for v in (db.get_fields(dbmap[b]).get(e['field']).values
                                  if db.get_fields(dbmap[b]).get(e['field']) else [])]
        if cur != [float(want)]:
            bad.append("NAT-1 monster payload %s %s = %s, expected the Soulvizier "
                       "radius [%g]" % (sp['buff'], e['field'], cur, want))
        pb = _norm(_copy_path(nat1['copy_dir'], sp['buff']))
        if pb not in dbmap:
            bad.append("NAT-1 player payload copy missing: %s" % pb)
            continue
        f, _dt, pcur = _radius_field(db, dbmap[pb])
        if f is None or pcur < e['target'] - 1e-6:
            bad.append("NAT-1 player payload copy %s radius %s < target %g"
                       % (pb, pcur, e['target']))
        widened[pb] = 'NAT-1 copy of %s' % sp['buff']
        dels = {_norm(d): _norm(_copy_path(nat1['copy_dir'], d))
                for d in sp['player_deliveries']}
        for d, pd in dels.items():
            if pd not in dbmap:
                bad.append("NAT-1 delivery copy missing: %s" % pd)
            elif _norm(db.get_field_value(dbmap[pd], 'buffSkillName') or '') != pb:
                bad.append("NAT-1 delivery copy %s buffSkillName = %r, expected %s"
                           % (pd, db.get_field_value(dbmap[pd], 'buffSkillName'), pb))
            if _norm(db.get_field_value(dbmap.get(d, d), 'buffSkillName') or '') != b:
                bad.append("NAT-1 original delivery %s no longer names %s"
                           % (d, sp['buff']))
        for pet, field, d in sp['player_casters']:
            pc = dbmap.get(_norm(pet))
            if pc is None:
                bad.append("NAT-1 player caster missing: %s" % pet)
                continue
            vals = [v for k, _i, v in _str_refs(db, pc) if k.split('###')[0] == field]
            if dels.get(_norm(d)) not in vals or _norm(d) in vals:
                bad.append("NAT-1 player caster %s.%s = %s, expected %s"
                           % (pet, field, vals, dels.get(_norm(d))))
        allowed = {(_norm(m[0]), m[1]) for m in sp['monster_pets']}
        origs = {_norm(d) for d in sp['deliveries_all']}
        for n in db.record_names():
            if db._record_types.get(n) != 'Pet':
                continue
            for k, _i, v in _str_refs(db, n):
                if v in origs and (_norm(n), k.split('###')[0]) not in allowed:
                    bad.append("NAT-1 Pet %s.%s still names the monster-side %s "
                               "(repoint it to the player copy or pin it in "
                               "monster_pets)" % (n, k.split('###')[0], v))
    casters = _monster_casters(db, sorted(widened), base)
    for t in sorted(widened):
        if t in nat1['held']:
            continue
        extra = sorted(casters.get(t, set()) - nat1['unspawned'].get(t, set()))
        if extra:
            bad.append("A-AURA-MON: widened %s [%s] is cast by %d monster-side "
                       "record(s) (Monster/Boss in mod or base, or a monster-only Pet) "
                       "not pinned as unspawned: %s"
                       % (t, widened[t], len(extra), extra[:6]))
    return bad


def verify(db, tags):
    """Fail-loud: every roster aura this module widens must be >= its target radius
    on the FINAL assembled db. Re-derived from the roster (build_plan re-reads the
    live radius into 'old'), so a reverted/planted-small radius trips it. Then the
    NAT-1 pins and the A-AURA-MON arm (see the module docstring)."""
    plan = build_plan(db)
    nat1 = _load_nat1()
    offenders = []
    for e in plan['widen']:
        if e['old'] < e['target'] - 1e-6:
            offenders.append(e)
    if offenders:
        lines = ["aura_radius verify FAIL (A-AURA): %d widened aura(s) below target "
                 "radius on the final db:" % len(offenders)]
        for e in sorted(offenders, key=lambda x: x['edit']):
            lines.append("  %-62s %-16s = %g  (< target %g)  [%s]"
                         % (e['edit'], e['field'], e['old'], e['target'], e['display']))
        raise SystemExit("\n".join(lines))
    bad = _nat1_problems(db, plan, nat1, _load_base_db())
    if bad:
        raise SystemExit("aura_radius verify FAIL (NAT-1 / A-AURA-MON): %d problem(s):\n  %s"
                         % (len(bad), "\n  ".join(bad)))
    print("  [aura_radius] verify OK: %d widened aura(s) all >= target radius "
          "(party %g / pet %g); %d NAT-1 split(s) pinned; no unpinned monster caster "
          "on a widened record (%d held for Will)"
          % (len(plan['widen']), PARTY_RADIUS, PET_RADIUS, len(plan['split']),
             len(nat1['held'])))


def _cli_load(path):
    import sys as _sys
    tools = str(Path(__file__).resolve().parents[1])
    if tools not in _sys.path:
        _sys.path.insert(0, tools)
    from arz_patcher import ArzDatabase
    return ArzDatabase.from_arz(Path(path))


def _cli_verify(path):
    db = _cli_load(path)
    try:
        verify(db, {})
    except SystemExit as e:
        print(e)
        print('aura_radius --verify: FAIL')
        return 1
    print('aura_radius --verify: PASS')
    return 0


def _negtest(path):
    """Plants on a built arz (in memory); each must be REJECTED by verify()."""
    db = _cli_load(path)
    nat1 = _load_nat1()
    dbmap = {_norm(n): n for n in db.record_names()}
    sp = [x for x in nat1['splits']
          if _norm(x['buff']).endswith('damage_lightningbonusbuff.dbr')][0]
    buff = dbmap[_norm(sp['buff'])]
    pdel = _copy_path(nat1['copy_dir'], sp['player_deliveries'][0])
    pbuff = _copy_path(nat1['copy_dir'], sp['buff'])
    crone = dbmap[_norm(r'records\creature\monster\harpy\am_crone_06.dbr')]
    sprite = dbmap[_norm(r'records\skills\nature\drxpet\sprite01.dbr')]
    soulaura = r'records\skills\soulskills\harpy_lightningaura.dbr'
    results = []

    def check(label, expect_fail, rec, field, value, on=None, needle=None):
        """Plant value on rec.field of `on` (default: the mod db), run verify, restore.
        With needle, a rejection counts only when the verify message names it (so the
        plant is proven to trip the intended arm, not another pin)."""
        d = db if on is None else on
        old = d.get_field_value(rec, field)
        had = old is not None
        if value is None:
            d.remove_field(rec, field)
        else:
            d.set_field(rec, field, value)
        try:
            verify(db, {})
            failed = False
        except SystemExit as e:
            msg = str(e)
            failed = needle is None or all(x in msg for x in needle)
            print('      (verify said: %s)' % msg.splitlines()[-1][:200])
        if had:
            d.set_field(rec, field, old)
        else:
            d.remove_field(rec, field)
        results.append((label, expect_fail, failed))

    check('control: the built state passes', False, crone, 'FileDescription',
          db.get_field_value(crone, 'FileDescription'))
    check('monster payload widened back to 36 (the NAT-1 defect)', True,
          buff, 'skillTargetRadius', 36.0)
    check('spawnable harpy crone casts the widened player copy (new arm)', True,
          crone, 'buffSelfSkillName', pdel)
    check('spawnable harpy crone casts a widened soul aura (new arm)', True,
          crone, 'buffSelfSkillName', soulaura)
    check('sprite01 left on the monster-side delivery', True, sprite, 'skillName1',
          sp['player_deliveries'][0])
    check('player payload copy back at the Soulvizier radius', True,
          pbuff, 'skillTargetRadius', 6.0)
    # m2 plants (A-AURA-MON over the base game and monster-only Pet minions).
    base = _load_base_db()
    bmon = sorted(n for n in base.record_names()
                  if (base._record_types.get(n) or '') == 'Monster'
                  and _norm(n) not in dbmap
                  and _norm(n).startswith('records\\creature\\monster\\'))[0]
    check('base-game Monster %s casts the widened player copy (new arm)'
          % bmon.split('\\')[-1], True, bmon, 'buffSelfSkillName', pdel, on=base,
          needle=('A-AURA-MON: widened', bmon.split('\\')[-1].lower()))
    banner = dbmap[_norm(r'records\skills\monster skills\summoning_pets\pets'
                         r'\battlestandard_01.dbr')]
    check('monster-only summoned Pet battlestandard_01 casts the widened player copy '
          '(new arm)', True, banner, 'buffSelfSkillName', pdel,
          needle=('A-AURA-MON: widened', 'battlestandard_01.dbr'))
    print('\naura_radius _negtest:')
    ok = True
    for label, expect_fail, failed in results:
        good = failed == expect_fail
        ok = ok and good
        print('  [%s] %-62s expected=%s got=%s' % ('PASS' if good else 'FAIL', label,
              'REJECT' if expect_fail else 'ACCEPT', 'REJECT' if failed else 'ACCEPT'))
    try:
        verify(db, {})
        final = True
    except SystemExit:
        final = False
    ok = ok and final
    print('  final state verifies after restores: %s' % final)
    print('  -> %s (%d/%d)' % ('PASS' if ok else 'FAIL',
                               sum(1 for r in results if r[1] == r[2]), len(results)))
    return 0 if ok else 1


if __name__ == '__main__':
    import sys as _sys
    _args = _sys.argv[1:]
    if '--base-arz' in _args:
        _j = _args.index('--base-arz')
        if len(_args) <= _j + 1:
            print('usage: --base-arz <TQAE database.arz>')
            raise SystemExit(2)
        _BASE_DB['path'] = _args[_j + 1]
        del _args[_j:_j + 2]
    for _flag, _fn in (('--verify', _cli_verify), ('--negtest', _negtest)):
        if _flag in _args:
            _i = _args.index(_flag)
            if len(_args) <= _i + 1:
                print('usage: py tools/patches/aura_radius.py %s <arz>' % _flag)
                raise SystemExit(2)
            raise SystemExit(_fn(_args[_i + 1]))
    print(__doc__)
