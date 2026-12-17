"""gate_recharge_display - b107 TEXT-LANE-1 (R-266) standalone gate: every recharge
number a player skill tooltip prints equals the record's real cooldown, and the
item / soul stat lines print their real stats.

The defect class (build105): SV 0.98i's text printed recharge through STAND-IN fields
(skillCooldownReductionModifier / defensiveFear / defensiveConvert / defensiveConfusion
== skillCooldownTime) and blanked the real line (CooldownTime = ' Recharge', no number).
The fix restores the base text (build_text_arc TEXT_BASE_RESTORE_TAGS) and removes the
stand-ins from player skills (tools/patches/recharge_display.py). This gate checks the
SHIPPED PAIR:

  T1  the mod Text.arc defines none of TEXT_BASE_RESTORE_TAGS; the base Text_EN defines
      each; the resolved CooldownTime has a number placeholder.
  T2  no restored tag resolves to an SV rewrite (FAILBOAT / 'Recharge :' / 'Cooldown :' /
      'Seconds to Recharge' / 'Seconds Recharge' / 'Health Reduction Resistance').
  D1  no player-visible skill outside Occult/Hunting carries a stand-in the
      recharge_display rule says must go (so the only recharge number printed is
      skillCooldownTime itself). FAIL CLOSED: a non-zero stand-in on a buff or
      passive that is neither its cooldown nor filed in KEEP_LINEAGE /
      KEEP_OVERRIDES / LINEAGE_STALE is UNDECIDED and reds the gate; so does a
      non-zero skillManaCostReductionModifier, or an offensiveSlow*AbilityModifier
      equal to the cooldown, on an active record (SV rewrote those tags too).
      build108 TEXT-10: on a buff or passive record, a non-zero
      skillManaCostReductionModifier equal to the record's own skillCooldownTime is a
      stand-in too (live_mana_standins; plant P11 in --negtest).

usage:
  py tools/gate_recharge_display.py [<arz>] [<Text.arc>] [--game <TQAE dir>] [--table]
  py tools/gate_recharge_display.py --negtest [<arz>] [<Text.arc>]
defaults: the worktree's local/build107/Database/SoulvizierClassic.arz and
local/build107/Resources/Text.arc when present, else work/SoulvizierClassic/...
exit 0 = PASS, 1 = FAIL, 2 = usage / load error.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from arz_patcher import ArzDatabase          # noqa: E402
from arc_patcher import ArcArchive           # noqa: E402
import build_text_arc as bta                 # noqa: E402
from patches import recharge_display as rd   # noqa: E402

GAME = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Titan Quest Anniversary Edition')
SV_MARKERS = ('FAILBOAT', 'Recharge :', 'Cooldown :', 'Seconds to Recharge',
              'Seconds Recharge', 'Health Reduction Resistance')

# Named tooltips the audit found wrong; printed by --table (values are read, never pinned:
# another lane may retune a cooldown, e.g. Meteor 60 -> 40 under R-266).
NAMED = (
    ('Earth Meteor', r'records\skills\earth\drxmeteor.dbr'),
    ('Earth Volcanic Orb', r'records\skills\earth\drxvolcanicorb.dbr'),
    ('Defense Colossus Form', r'records\skills\defensive\drxcolossusform.dbr'),
    ('Storm Squall', r'records\skills\storm\drxsquall.dbr'),
    ('Spirit Outsider', r'records\skills\spirit\drxoutsidersummons.dbr'),
    ('Spirit Death Ward', r'records\skills\spirit\drxdeathward.dbr'),
    ('Dream Phantasm', r'records\xpack\skills\dream\drxphantasm.dbr'),
    ('Defense Rally (buff)', r'records\skills\defensive\drxrallybuff.dbr'),
)


def _text_tags(arc_path):
    """{tag: value}, first definition wins (engine semantics)."""
    out = {}
    arc = ArcArchive.from_file(Path(arc_path))
    for e in arc.entries:
        n = getattr(e, 'name', '') or ''
        if not n.lower().endswith('.txt'):
            continue
        t = arc.get_text(n)
        for k, v in bta.extract_tags(t or '').items():
            out.setdefault(k, v)
    return out


def text_problems(mod_tags, base_tags):
    bad = []
    for k in bta.TEXT_BASE_RESTORE_TAGS:
        if k in mod_tags:
            bad.append(f"T1 {k}: defined in the mod Text.arc ({mod_tags[k]!r}); the base "
                       f"definition must resolve")
        if k not in base_tags:
            bad.append(f"T1 {k}: not defined in the base Text_EN.arc")
        val = mod_tags.get(k, base_tags.get(k, ''))
        hit = [m for m in SV_MARKERS if m in val]
        if hit:
            bad.append(f"T2 {k}: resolves to an SV rewrite {val!r} ({hit})")
    cd = mod_tags.get('CooldownTime', base_tags.get('CooldownTime', ''))
    if '{%' not in cd:
        bad.append(f"T1 CooldownTime resolves to {cd!r}: no number placeholder")
    return bad


def _fmt(cd_line, vals):
    vals = [float(x) for x in (vals or [])]
    if not vals:
        return '(no cooldown)'
    body = cd_line.replace('^a', '')
    shown = sorted(set(vals))
    one = lambda v: body.replace('{%.1f0}', f"{v:.1f}")   # noqa: E731
    return one(shown[0]) if len(shown) == 1 else f"{one(vals[0])} .. {one(vals[-1])}"


def table(db, base, mod_tags, base_tags):
    cd_line = mod_tags.get('CooldownTime', base_tags.get('CooldownTime', ''))
    print("  named tooltips (recharge line as printed, from skillCooldownTime):")
    for label, rec in NAMED:
        f = rd._fields(db, rec) if db.has_record(rec) else {}
        stand = {k: f[k] for k in rd.STAND_IN_FIELDS
                 if k in f and any(float(x) != 0 for x in f[k])}   # zero prints nothing
        print(f"    {label:24s} {_fmt(cd_line, f.get('skillCooldownTime')):40s} "
              f"stand-ins left: {stand or 'none'}")


def live_mana_standins(db, scope):
    """build108 BL-R266-TEXT-10, D1 arm: on a LIVE (buff / passive) class, a non-zero
    skillManaCostReductionModifier equal to the record's own skillCooldownTime is the
    SV stand-in signature by another field (SV rewrote SkillManaCostReductionModifier
    to print 'Recharge :'). recharge_display only watches that field on ACTIVE records,
    so this arm closes the buff / passive side. KEEP_OVERRIDES is honoured. Returns
    rows shaped like rd.problems(): (record, field, values, cd, why)."""
    fld = 'skillManaCostReductionModifier'
    out = []
    byk = {rd._norm(n): n for n in db.record_names()}
    for key in sorted(scope):
        rec = byk.get(key)
        if rec is None:
            continue                            # base-only record: never carries one
        f = rd._fields(db, rec)
        cls = (f.get('Class') or [''])[0]
        if not isinstance(cls, str) or not cls.startswith('Skill') or not rd._live_class(cls):
            continue
        vals = f.get(fld)
        try:
            if not vals or all(float(x) == 0 for x in vals):
                continue
        except (TypeError, ValueError):
            continue
        if (key, fld) in rd.KEEP_OVERRIDES:
            continue
        cd = f.get('skillCooldownTime')
        if rd._eq_cd(vals, cd):
            out.append((rec, fld, vals, cd,
                        'buff/passive skillManaCostReductionModifier equals its cooldown: '
                        'an SV recharge stand-in by another field (TEXT-10)'))
    return out


def d1_problems(db, base):
    """rd.problems() plus the TEXT-10 live-class arm, over ONE player scope."""
    scope, _oh, note = rd.player_scope(db, base)
    bad = [(r, f, v, c, why) for r, f, v, c, _cls, verdict, why in rd.classify(db, scope)
           if verdict in ('REMOVE', 'UNDECIDED')]
    return bad + live_mana_standins(db, scope), note


def run(arz, text_arc, game, show_table=False, db=None, base=None, mod_tags=None):
    db = db or ArzDatabase.from_arz(Path(arz))
    base = base if base is not None else rd.load_base(game / 'Database' / 'database.arz')
    if base is None:
        print(f"gate_recharge_display: base database.arz not found under {game}; "
              f"a mod-only scope is not a pass")
        return 2
    base_tags = _text_tags(game / 'Text' / 'Text_EN.arc')
    mod_tags = mod_tags if mod_tags is not None else _text_tags(text_arc)
    tp = text_problems(mod_tags, base_tags)
    dp, note = d1_problems(db, base)
    for line in tp:
        print("  FAIL " + line)
    for r, f, v, c, why in dp[:40]:
        print(f"  FAIL D1 [{r}] {f}={list(v)[:3]} cd={c and list(c)[:3]} ({why})")
    if show_table:
        table(db, base, mod_tags, base_tags)
    ok = not tp and not dp
    print(f"gate_recharge_display: {'PASS' if ok else 'FAIL'} (text problems {len(tp)}, "
          f"stand-ins left {len(dp)}; scope {note})")
    return 0 if ok else 1


def negtest(arz, text_arc, game):
    """Plant each defect class in memory; each plant must RED, the clean pair GREEN."""
    db = ArzDatabase.from_arz(Path(arz))
    base = rd.load_base(game / 'Database' / 'database.arz')
    clean_tags = _text_tags(text_arc)
    results = []

    def check(label, expect_fail, **kw):
        rc = run(arz, text_arc, game, db=db, base=base, **kw)
        good = (rc == 1) == expect_fail
        results.append((label, good))
        print(f"  NEGTEST {label}: {'RED' if rc else 'GREEN'} -> {'ok' if good else 'WRONG'}")

    check('baseline clean', False, mod_tags=clean_tags)
    meteor = r'records\skills\earth\drxmeteor.dbr'
    cd = rd._fields(db, meteor).get('skillCooldownTime')
    plants = [
        ('P1 Meteor stand-in == cd', meteor, 'skillCooldownReductionModifier', list(cd)),
        ('P2 Rally buff stale defensiveFear 45', r'records\skills\defensive\drxrallybuff.dbr',
         'defensiveFear', [45.0]),
        ('P3 soul skill stand-in', r'records\skills\soulskills\firefragmentnova.dbr',
         'skillCooldownReductionModifier', [8.0]),
        ('P4 buff-record stand-in == its cooldown (Heat Shield buff)',
         r'records\skills\earth\drxheatshieldbuff.dbr', 'defensiveFear',
         list(rd._fields(db, r'records\skills\earth\drxheatshieldbuff.dbr')
              .get('skillCooldownTime') or [90.0])),
        ('P8 item buff stale defensiveFear 45 (leadership_buff, cd 20)',
         r'records\skills\item skills\leadership_buff.dbr', 'defensiveFear', [45.0]),
        ('P9 Meteor stand-in through skillManaCostReductionModifier', meteor,
         'skillManaCostReductionModifier', list(cd)),
        ('P10 Meteor stand-in through offensiveSlowDefensiveAbilityModifier == cd', meteor,
         'offensiveSlowDefensiveAbilityModifier', list(cd)),
        # build108 TEXT-10: the live-class (buff / passive) arm for this field.
        ('P11 buff stand-in through skillManaCostReductionModifier == cd (Heat Shield buff)',
         r'records\skills\earth\drxheatshieldbuff.dbr', 'skillManaCostReductionModifier',
         list(rd._fields(db, r'records\skills\earth\drxheatshieldbuff.dbr')
              .get('skillCooldownTime') or [90.0])),
    ]
    for label, rec, fld, val in plants:
        if not db.has_record(rec):
            results.append((label + ' (record missing)', False))
            print(f"  NEGTEST {label}: record missing -> WRONG")
            continue
        had = rd._fields(db, rec).get(fld)
        db.set_field(rec, fld, [float(x) for x in val])
        check(label, True, mod_tags=clean_tags)
        if had is None:
            db.remove_field(rec, fld)
        else:
            db.set_field(rec, fld, had)
    for label, k, v in (('P5 CooldownTime bare Recharge', 'CooldownTime', ' Recharge'),
                        ('P6 DefenseFear SV rewrite', 'DefenseFear',
                         '^b^BRecharge : {%.1f0} Seconds'),
                        ('P7 FAILBOAT back', 'CharacterRunSpeed',
                         '{%+.0f0}% Movement Speed ^y(FAILBOAT)')):
        t = dict(clean_tags)
        t[k] = v
        check(label, True, mod_tags=t)
    # control: a stand-in on an Occult (golden) record is the golden lane's, not this gate's
    occ = r'records\skills\stealth\drx_scrap.dbr'
    had = rd._fields(db, occ).get('skillCooldownReductionModifier')
    db.set_field(occ, 'skillCooldownReductionModifier', [8.0])
    check('C1 Occult stand-in is out of scope (stays GREEN)', False, mod_tags=clean_tags)
    if had is None:
        db.remove_field(occ, 'skillCooldownReductionModifier')
    else:
        db.set_field(occ, 'skillCooldownReductionModifier', had)
    check('restoration clean', False, mod_tags=clean_tags)
    bad = [l for l, g in results if not g]
    print(f"gate_recharge_display --negtest: {'PASS' if not bad else 'FAIL'} "
          f"({len(results) - len(bad)}/{len(results)} as expected){' WRONG: ' + str(bad) if bad else ''}")
    return 0 if not bad else 1


def _default(rel_build, rel_work):
    wt = HERE.parent
    p = wt / rel_build
    return p if p.is_file() else wt / rel_work


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('arz', nargs='?')
    ap.add_argument('text', nargs='?')
    ap.add_argument('--game', default=str(GAME))
    ap.add_argument('--table', action='store_true')
    ap.add_argument('--negtest', action='store_true')
    a = ap.parse_args(argv)
    arz = Path(a.arz) if a.arz else _default('local/build107/Database/SoulvizierClassic.arz',
                                              'work/SoulvizierClassic/Database/SoulvizierClassic.arz')
    txt = Path(a.text) if a.text else _default('local/build107/Resources/Text.arc',
                                               'work/SoulvizierClassic/Resources/Text.arc')
    game = Path(a.game)
    for p in (arz, txt, game / 'Text' / 'Text_EN.arc'):
        if not p.is_file():
            print(f"gate_recharge_display: missing input {p}")
            return 2
    print(f"gate_recharge_display: arz {arz}\n  text {txt}\n  game {game}")
    if a.negtest:
        return negtest(arz, txt, game)
    return run(arz, txt, game, show_table=a.table)


if __name__ == '__main__':
    sys.exit(main())
