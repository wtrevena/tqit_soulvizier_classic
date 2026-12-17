"""recharge_display - b107 TEXT-LANE-1 (R-265/R-266): every player skill tooltip
prints its REAL recharge; item and soul stat lines print their real stats.

THE DEFECT (build105, bytes): SV 0.98i rewrote the text tag CooldownTime to a bare
' Recharge' (no number placeholder) and rewrote nine stat tags
(SkillCooldownReductionModifier, SkillManaCostReductionModifier, DefenseFear,
DefenseConvert, DefenseConfusion, DefenseTaunt, DamageDurationModifier
Defensive/OffensiveAbility) to read 'Recharge : X Seconds' and the like. SV's own
skills then carried a STAND-IN field equal to skillCooldownTime so the rewritten
tag printed the recharge:
    skillCooldownReductionModifier  attacks, summons            'Recharge : X Seconds'
    defensiveFear                   buffs, passives, charges     'Recharge : X Seconds'
    defensiveConvert                modifiers with a negative cd 'X Seconds to Recharge'
    defensiveConfusion              (Occult poison bomb mods)    '+X Seconds Recharge'
The mod retuned cooldowns without the stand-ins (8 stale numbers: Colossus Form,
Volcanic Orb, Meteor, Squall, Outsider, Death Ward, Phantasm, Rally), skills SV never
touched show no number at all (every Runemaster and Neidan cooldown skill), and the
rewritten tags mislabel real item and soul stats (Fox Spirit's Cunning -25% Energy
Cost prints 'Recharge : 25.0 Seconds').

THE FIX = SVAERA's route (soa restored the base wording AND removed every stand-in
from its twins; 54 of 54 non-golden tree carriers checked, buff records included):
  * TEXT half: tools/build_text_arc.py TEXT_BASE_RESTORE_TAGS stops emitting SV's
    overrides, so the base game's own CooldownTime '^a{%.1f0} Second(s) Recharge'
    and the base stat wording resolve (localized in every language).
  * RECORD half (this module): remove the stand-in field from every PLAYER-VISIBLE
    skill record outside Occult and Hunting (Will's hand tuning; the golden lane
    mirrors this rule there). After it the only recharge number a tooltip prints is
    skillCooldownTime itself, so it is the real cooldown by construction and stays
    right when another lane retunes a cooldown (Meteor 60 -> 40, R-266).

PLAYER-VISIBLE SCOPE: the skill trees of every mastery except Occult (5) and Hunting
(6) - read from the PC record's skillTreeN - plus their buffSkillName /
petSkillName closure, plus every skill an item or soul grants (itemSkillName,
augmentSkillName1..4, and skillName / buffSkillName / petSkillName on item classes)
plus that closure; minus the Occult/Hunting closure and minus every record the
golden snapshot captures. The base-game arz is loaded (cached) so base-only trees
(Neidan) and base items granting a mod-overridden skill are in scope; without it
apply() and verify() STOP the build (a mod-only scope would silently build a
different database).

REMOVAL RULE per stand-in field on an in-scope Skill* record of the mod db:
  * KEEP_LINEAGE: SVAERA's twin keeps the field -> keep (lineage).
  * active classes (not SkillBuff_*, not *Passive*, not Skill_Buff*): the field is
    display-only -> REMOVE.
  * buff / passive classes (where the field could also be a live stat): REMOVE only
    when the value equals the record's own skillCooldownTime (the SV stand-in
    signature) or the record is in LINEAGE_STALE (SV had it equal to the cooldown or
    SV itself mismatched, the mod retuned the cooldown, and SVAERA's twin lacks the
    field). Anything else is UNDECIDED: left in place by apply() but FAILS verify()
    (fail closed) until a person files it under KEEP_OVERRIDES (a real stat, with
    the reason) or LINEAGE_STALE (a stale stand-in, with the lineage evidence).
WATCHED FIELDS (verify only, nothing removed): SV also rewrote
SkillManaCostReductionModifier and DamageDurationModifier{Defensive,Offensive}Ability
to print 'Recharge :' / 'Cooldown :'. On an in-scope ACTIVE record (not a buff or
passive) a non-zero skillManaCostReductionModifier, or an offensiveSlow*AbilityModifier
equal to the record's cooldown, is the same stand-in by another field: UNDECIDED.
build105 and this lane carry none (the build is unchanged by the arm); it keeps a
future graft from reopening the defect class.
Never an item record, never an Occult/Hunting record, never a field ADDED.
Records no tooltip shows (monster skills, pet skills, unreferenced records) are
left untouched.

Way back (any single record): add it to KEEP_OVERRIDES with the reason. Whole fix:
drop the REGISTRY line and the TEXT_BASE_RESTORE_TAGS entries (they ship together).

verify() re-checks the invariant over the FINAL db: zero in-scope records carrying a
stand-in. Standalone twin + negative test: py tools/gate_recharge_display.py
"""
import os
import sys
from pathlib import Path

MODULE_NAME = "b107 recharge display: SV recharge stand-ins off player skills (R-266)"

STAND_IN_FIELDS = ('skillCooldownReductionModifier', 'defensiveFear',
                   'defensiveConvert', 'defensiveConfusion')

# Occult + Hunting: Will's hand tuning; their mirror is the golden lane's (GOLDEN-6).
GOLDEN_SLOTS = (5, 6)

# SVAERA's twin KEEPS the field: lineage says it is a real stat, so it stays.
KEEP_LINEAGE = {
    (r'records\skills\scroll skills\wrathshieldbuff.dbr', 'defensiveFear'):
        'SVAERA keeps defensiveFear 70 on its twin',
}

# Buff/passive records whose stand-in no longer equals the cooldown (the mod retuned
# the cooldown, or SV itself mismatched) while SVAERA's twin lacks the field.
LINEAGE_STALE = {
    (r'records\skills\defensive\drxcolossusform.dbr', 'defensiveFear'):
        'SV 360 == cd 360; mod cd 180; SVAERA twin lacks it',
    (r'records\skills\defensive\drxrallybuff.dbr', 'defensiveFear'):
        'SV 45 == cd 45; mod cd 30 (D11); SVAERA twin lacks it',
    (r'records\skills\spirit\drxdeathward.dbr', 'defensiveFear'):
        'SV 300 == cd 300; mod cd 180; SVAERA twin lacks it',
    (r'records\skills\item skills\orb_flashfreeze.dbr', 'skillCooldownReductionModifier'):
        'SV 18 vs cd 40 (SV copied Storm Ice Shard cd 18); SVAERA twin lacks it',
    (r'records\skills\item skills\stonehide_stoneformbuffself.dbr', 'defensiveFear'):
        'SV 120 vs cd 60; SVAERA twin lacks it',
}

# Way back for a single record: {(record, field): reason}. Empty = the named default.
KEEP_OVERRIDES = {}

# verify-only arms (see WATCHED FIELDS above): field -> 'any' (any non-zero value on an
# active record) or 'eqcd' (only a value equal to the record's own cooldown).
WATCHED_ACTIVE_FIELDS = {
    'skillManaCostReductionModifier': 'any',
    'offensiveSlowDefensiveAbilityModifier': 'eqcd',
    'offensiveSlowOffensiveAbilityModifier': 'eqcd',
}

_ITEM_CLASS_PREFIXES = ('Item', 'Armor', 'Weapon', 'Jewelry', 'LootRandomizer',
                        'OneShot', 'Quest')
_ITEM_SKILL_FIELDS = ('itemSkillName', 'augmentSkillName1', 'augmentSkillName2',
                      'augmentSkillName3', 'augmentSkillName4')
_ITEM_CLASS_SKILL_FIELDS = ('skillName', 'petSkillName', 'buffSkillName')
_SUB_FIELDS = ('buffSkillName', 'petSkillName')
_PC = r'records\xpack\creatures\pc\malepc01.dbr'

_BASE = {'state': 'unloaded', 'db': None, 'path': None}
_NO_BASE = ("recharge_display: the base-game database.arz was not found (set SVC_BASE_ARZ "
            "or see tools/check_build_inputs.py); without it base-only trees (Neidan) and "
            "base items are out of scope and the build would silently differ. Stopping.")


def _norm(p):
    return str(p).replace('/', '\\').lower().strip()


def _fields(db, rec):
    out = {}
    ff = db.get_fields(rec) if db is not None else None
    if not ff:
        return out
    for key, tf in ff.items():
        out.setdefault(key.split('###')[0], tf.values)
    return out


def _base_arz_path():
    env = os.environ.get('SVC_BASE_ARZ', '').strip()
    cands = []
    try:
        import check_build_inputs as cbi
        try:
            cands.append(cbi.resolve('base_arz', given=(env or None), verbose=False))
        except Exception:                       # noqa: BLE001 - fall through
            pass
    except ImportError:
        pass
    if env:
        cands.append(Path(env))
    cands.append(Path(r'C:\Program Files (x86)\Steam\steamapps\common'
                      r'\Titan Quest Anniversary Edition\Database\database.arz'))
    for c in cands:
        try:
            if c is not None and Path(c).is_file():
                return Path(c)
        except OSError:
            continue
    return None


def load_base(base_arz=None):
    """The base-game arz (cached). None = not found (callers announce mod-only)."""
    if _BASE['state'] == 'unloaded' or (base_arz and _BASE['path'] != Path(base_arz)):
        path = Path(base_arz) if base_arz else _base_arz_path()
        if path is None or not path.is_file():
            _BASE.update(state='missing', db=None, path=None)
        else:
            from arz_patcher import ArzDatabase
            # TEXT-11-ARGV5: name the file and where it came from (the build exports its
            # argument 5 as SVC_BASE_ARZ before any patch runs)
            env = os.environ.get('SVC_BASE_ARZ', '').strip()
            if base_arz:
                src = 'the caller'
            elif env and _norm(Path(env)) == _norm(path):
                src = 'SVC_BASE_ARZ'
            else:
                src = 'check_build_inputs / the Steam default (SVC_BASE_ARZ %s)' % (
                    'unset' if not env else 'set to another path')
            print('  recharge_display: base arz %s (from %s)' % (path, src))
            _BASE.update(state='ok', db=ArzDatabase.from_arz(path), path=path)
    return _BASE['db']


class _Union:
    """mod db over base db, lowercase record keys (the runtime resolution order)."""

    def __init__(self, db, base):
        self.db, self.base = db, base
        self.mod = {_norm(n): n for n in db.record_names()}
        self.bas = {_norm(n): n for n in base.record_names()} if base is not None else {}

    def f(self, key):
        key = _norm(key)
        if key in self.mod:
            return _fields(self.db, self.mod[key])
        if key in self.bas:
            return _fields(self.base, self.bas[key])
        return {}

    def has(self, key):
        key = _norm(key)
        return key in self.mod or key in self.bas


def _closure(u, start):
    seen = set(start)
    todo = sorted(start)
    while todo:
        nxt = []
        for r in todo:
            f = u.f(r)
            for k in _SUB_FIELDS:
                for v in f.get(k, []):
                    if isinstance(v, str) and v and u.has(v) and _norm(v) not in seen:
                        seen.add(_norm(v))
                        nxt.append(_norm(v))
        todo = sorted(nxt)
    return seen


def _golden_records():
    import json
    path = Path(__file__).resolve().parent.parent / 'occult_hunting_golden.json'
    g = json.loads(path.read_text(encoding='utf-8'))
    out = set()
    for m in g['masteries'].values():
        out |= {_norm(r) for r in m['records']}
    return out


def player_scope(db, base=None):
    """(in-scope record keys, Occult/Hunting keys, note). Lowercase keys."""
    u = _Union(db, base)
    pc = u.f(_PC)
    tree_skills, oh_roots = set(), set()
    for k, v in pc.items():
        if not k.lower().startswith('skilltree') or not v or not v[0]:
            continue
        slot = int(k[9:])
        tree = u.f(v[0])
        for fk, fv in tree.items():
            if fk.startswith('skillName') and fv and isinstance(fv[0], str) and u.has(fv[0]):
                (oh_roots if slot in GOLDEN_SLOTS else tree_skills).add(_norm(fv[0]))
    oh = _closure(u, oh_roots)
    trees = _closure(u, tree_skills)
    granted = set()
    names = list(u.mod.items()) + [(k, n) for k, n in u.bas.items() if k not in u.mod]
    for key, _name in names:
        if '\\item' not in key and 'item\\' not in key and 'items\\' not in key:
            # item / relic / charm / soul records all live under an ...item... folder;
            # the cheap name filter keeps the base scan to the item records.
            continue
        f = u.f(key)
        cls = (f.get('Class') or [''])[0]
        flds = list(_ITEM_SKILL_FIELDS)
        if isinstance(cls, str) and cls.startswith(_ITEM_CLASS_PREFIXES):
            flds += list(_ITEM_CLASS_SKILL_FIELDS)
        for fk in flds:
            for v in f.get(fk, []):
                if isinstance(v, str) and v.lower().endswith('.dbr') and u.has(v):
                    granted.add(_norm(v))
    scope = (trees | _closure(u, granted)) - oh - _golden_records()
    note = ('mod+base' if base is not None else
            'MOD-ONLY (base arz not found: base-only trees and base items are NOT in '
            'scope this run - this line is the downgrade, not a pass)')
    return scope, oh, note


def _live_class(cls):
    return cls.startswith('SkillBuff') or 'Passive' in cls or cls.startswith('Skill_Buff')


def _eq_cd(vals, cd):
    try:
        v = [float(x) for x in vals]
        c = [float(x) for x in (cd or [])]
    except (TypeError, ValueError):
        return False
    if not c:
        return False
    if len(v) == 1:
        return len(set(c)) == 1 and abs(v[0] - c[0]) < 1e-4
    return len(v) == len(c) and all(abs(a - b) < 1e-4 for a, b in zip(v, c))


def classify(db, scope):
    """[(record, field, values, cd, cls, verdict, reason)] for every non-zero stand-in
    field on an in-scope Skill* record of the MOD db. verdict REMOVE or KEEP."""
    out = []
    byk = {_norm(n): n for n in db.record_names()}
    for key in sorted(scope):
        rec = byk.get(key)
        if rec is None:
            continue                            # base-only record: never carries one
        f = _fields(db, rec)
        cls = (f.get('Class') or [''])[0]
        if not isinstance(cls, str) or not cls.startswith('Skill'):
            continue
        cd = f.get('skillCooldownTime')
        for fld in STAND_IN_FIELDS:
            vals = f.get(fld)
            try:
                if not vals or all(float(x) == 0 for x in vals):
                    continue
            except (TypeError, ValueError):
                continue
            k = (key, fld)
            if k in KEEP_OVERRIDES:
                out.append((rec, fld, vals, cd, cls, 'KEEP', 'override: ' + KEEP_OVERRIDES[k]))
            elif k in KEEP_LINEAGE:
                out.append((rec, fld, vals, cd, cls, 'KEEP', KEEP_LINEAGE[k]))
            elif not _live_class(cls):
                out.append((rec, fld, vals, cd, cls, 'REMOVE', 'active class: display-only'))
            elif _eq_cd(vals, cd):
                out.append((rec, fld, vals, cd, cls, 'REMOVE', 'equals its cooldown'))
            elif k in LINEAGE_STALE:
                out.append((rec, fld, vals, cd, cls, 'REMOVE', LINEAGE_STALE[k]))
            else:
                out.append((rec, fld, vals, cd, cls, 'UNDECIDED',
                            'buff/passive, non-zero and not its cooldown: file it under '
                            'KEEP_OVERRIDES (real stat) or LINEAGE_STALE (stale stand-in)'))
        if _live_class(cls):
            continue
        for fld, mode in WATCHED_ACTIVE_FIELDS.items():
            vals = f.get(fld)
            try:
                if not vals or all(float(x) == 0 for x in vals):
                    continue
            except (TypeError, ValueError):
                continue
            if (key, fld) in KEEP_OVERRIDES:
                out.append((rec, fld, vals, cd, cls, 'KEEP',
                            'override: ' + KEEP_OVERRIDES[(key, fld)]))
            elif mode == 'any' or _eq_cd(vals, cd):
                out.append((rec, fld, vals, cd, cls, 'UNDECIDED',
                            f'watched field on an active record ({mode}): an SV-style '
                            f'stand-in by another field'))
    return out


def apply(db, tags):
    print("\n=== b107 recharge display: SV recharge stand-ins off player skills ===")
    base = load_base()
    if base is None:
        raise SystemExit(_NO_BASE)
    scope, oh, note = player_scope(db, base)
    print(f"  scope: {len(scope)} player-visible skill records ({note}); "
          f"{len(oh)} Occult/Hunting records excluded (golden lane)")
    rows = classify(db, scope)
    removed = 0
    for rec, fld, vals, cd, cls, verdict, why in rows:
        if verdict == 'REMOVE':
            if db.remove_field(rec, fld):
                removed += 1
        elif verdict == 'UNDECIDED':
            print(f"  UNDECIDED {rec} {fld}={vals[:3]} cd={cd and cd[:3]} ({why}); "
                  f"left in place, verify() will fail")
        else:
            print(f"  KEEP {rec} {fld}={vals[:3]} cd={cd and cd[:3]} ({why})")
    recs = len({r[0] for r in rows if r[5] == 'REMOVE'})
    print(f"  removed {removed} stand-in field(s) from {recs} record(s); "
          f"recharge now prints from skillCooldownTime via the base CooldownTime")


def problems(db, base=None):
    """[(record, field, values, cd, why)] = in-scope stand-ins still present that the
    rule says must go. Empty = the invariant holds."""
    scope, _oh, note = player_scope(db, base)
    bad = [(r, f, v, c, why) for r, f, v, c, cls, verdict, why in classify(db, scope)
           if verdict in ('REMOVE', 'UNDECIDED')]
    return bad, note


def verify(db, tags):
    print("\n=== Gate b107: recharge display (no SV stand-in on a player skill) ===")
    base = load_base()
    if base is None:
        raise SystemExit(_NO_BASE)
    bad, note = problems(db, base)
    for r, f, v, c, why in bad[:40]:
        print(f"  STAND-IN [{r}] {f}={v[:3]} cd={c and c[:3]} ({why})")
    if bad:
        raise SystemExit(
            f"recharge display gate FAILED: {len(bad)} player-visible skill field(s) "
            f"still carry an SV recharge stand-in; with the base CooldownTime restored "
            f"they print as a stray stat line. Remove them in "
            f"tools/patches/recharge_display.py (or KEEP_OVERRIDES with a reason).")
    print(f"  OK: 0 stand-ins on player-visible skills ({note})")
