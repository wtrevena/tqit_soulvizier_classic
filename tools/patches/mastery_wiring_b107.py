r"""build107 WIRING lane (R-265 / R-266): the record half of the three dead mastery skills.

The tree-ORDER half lives where the order is produced (tools/build_svc_database.py:
`_tree_insert_slot`, Patch 11.D for Hamstring, `_GRAFT_SKILLS` / `_GRAFT_INSERT_AFTER` for
Lasting Legacy and Sylvan Protection). The engine binds a modifier to the nearest EARLIER
non-modifier slot of its SkillTree (proven over all 107 vanilla AE modifiers by
tools/gate_mastery_binding.py), so after the reorder:

  * Hamstring        (drxhamstring, Warfare 15)            modifies Onslaught,
  * Lasting Legacy   (drx_ancestralmod, Warfare 27)        modifies Ancestral Horn,
  * Sylvan Protection (drx_nymph_petmodifier_rootwave, Nature 21) modifies the Sylvan Nymph.

This module adds what the order alone cannot:

  A. CONNECTOR JUNCTIONS (drawing). A bar tile under a drawn skill is a Connect tile; a plain
     Middle tile there draws a line that runs behind the node (vanilla: 0 such cases).
       drxonslaught.dbr           skillConnectionOn/Off[3] (row 4 = Hamstring at (428,217))
       drxsylvannymphsummons.dbr  skillConnectionOn/Off[2] (row 6 = Sylvan Protection at
                                  (528,93), the cell _GRAFT_SKILLS now draws it on)
     Index k of a bar is row (parent row + k). Only that one index changes on each record;
     the folder and case of the record's own Connect tiles are kept.

  B. NYMPH PET SKILL (behaviour). A pet modifier raises the level of its petSkillName on the
     pet, so the pet must CARRY that skill. Vanilla AE SylvanNymph_01..20 and SVAERA
     sylvannymph_01..20 list the root wave at skillName5 (level 0) plus a specialAttack3
     trigger; the mod's 20 nymph tiers listed neither, so even a correctly bound Sylvan
     Protection had nothing to raise. Added on every tier (Pet.tpl SKILL fields only - the
     Pet.tpl hazard covers equipment / loot fields, none touched; new fields carry their
     dtype explicitly, no existing field is rewritten):
       skillName5              = drx_nymph_petskill_rootwave.dbr  (skillLevel5 = 0 already
                                 present on all 20 tiers, the vanilla shape)
       specialAttack3SkillName = the same record
       specialAttack3Chance    = 50.0
       specialAttack3Delay     = 10.0 - 0.25 * (tier - 1)   (10.0 .. 5.25)
       specialAttack3Range     = MediumRange
     Values = SVAERA sylvannymph_NN byte-for-byte (and vanilla AE SylvanNymph_NN, which
     agrees on every tier); read from both arzs 2026-12-14.

WAY BACK (one patch): drop this module from REGISTRY, and restore the old tree slots in
tools/build_svc_database.py (Patch 11.D slot 26, _GRAFT_SKILLS 27/28/29 and 27 at (328,155),
no _GRAFT_INSERT_AFTER entry).

Contract: patches-registry module - MODULE_NAME + apply(db, tags) + verify(db, tags).
Writes no Text tag. Disjoint from every other REGISTRY module's records.

verify() also pins the DTYPE of the five fields B adds and of the existing skillLevel5 (vet
minor M2, BL-R266-INTEG-6: a value compare alone passes 50 == 50.0, so an INT flip of
specialAttack3Chance stayed GREEN). Negtest (planted defects on a built arz, in memory):
    py tools/patches/mastery_wiring_b107.py --negtest <SoulvizierClassic.arz>
"""

MODULE_NAME = ("build107 mastery WIRING (R-265/R-266): Onslaught + Sylvan Nymph bar junctions, "
               "Sylvan Nymph pets carry the root wave")

_DT_INT = 0
_DT_FLOAT = 1
_DT_STR = 2

_BAR_ON = "InGameUI\\Icons\\Skills\\SkillBars\\SkillBarConnectOn01.tex"
_BAR_OFF = "InGameUI\\Icons\\Skills\\SkillBars\\SkillBarConnectOff01.tex"

# (record, bar index, the skill drawn there, the tile it replaces)
_JUNCTIONS = [
    ("records\\skills\\warfare\\drxonslaught.dbr", 3, "Hamstring (428,217) row 4"),
    ("records\\skills\\nature\\drxsylvannymphsummons.dbr", 2, "Sylvan Protection (528,93) row 6"),
]

_MODIFIER = "records\\skills\\nature\\drx_nymph_petmodifier_rootwave.dbr"
_PET = "records\\skills\\nature\\pet\\sylvannymph_%02d.dbr"
_TIERS = range(1, 21)
_SLOT = 5   # vanilla + SVAERA skillName5


def _delay(tier):
    return 10.0 - 0.25 * (tier - 1)


def _first(v):
    return (v[0] if v else None) if isinstance(v, list) else v


def _resolve(db, rec):
    if db.has_record(rec):
        return rec
    low = rec.lower().replace('/', '\\')
    for n in db.record_names():
        if n.lower().replace('/', '\\') == low:
            return n
    raise SystemExit("mastery_wiring_b107: expected record missing: %s" % rec)


def _list(db, rec, field):
    v = db.get_field_value(rec, field)
    if v is None:
        return None
    return list(v) if isinstance(v, list) else [v]


def _pet_skill(db):
    ps = _first(db.get_field_value(_resolve(db, _MODIFIER), "petSkillName"))
    if not ps:
        raise SystemExit("mastery_wiring_b107: %s has no petSkillName" % _MODIFIER)
    _resolve(db, ps)
    return ps


def apply(db, tags):
    print("\n=== mastery_wiring_b107 (R-265/R-266): junctions + nymph root wave ===")
    # A. junction tiles
    for rec, k, what in _JUNCTIONS:
        r = _resolve(db, rec)
        for field, tile in (("skillConnectionOn", _BAR_ON), ("skillConnectionOff", _BAR_OFF)):
            bar = _list(db, r, field)
            if not bar or len(bar) <= k:
                raise SystemExit("mastery_wiring_b107: %s %s has no tile %d" % (rec, field, k))
            if "skillbarmiddle" not in str(bar[k]).lower():
                raise SystemExit("mastery_wiring_b107: %s %s[%d] is %r, expected a Middle tile "
                                 "(the bar changed)" % (rec, field, k, bar[k]))
            bar[k] = tile
            db.set_field(r, field, bar)          # existing field: dtype kept
        print("  [bar] %s [%d] Middle -> Connect (%s)" % (rec.rsplit('\\', 1)[-1], k, what))

    # B. the nymph pets carry the Sylvan Protection pet skill
    ps = _pet_skill(db)
    for t in _TIERS:
        r = _resolve(db, _PET % t)
        tpl = str(_first(db.get_field_value(r, "templateName")) or "").lower()
        if not tpl.endswith("pet.tpl"):
            raise SystemExit("mastery_wiring_b107: %s template %r is not Pet.tpl" % (r, tpl))
        if _first(db.get_field_value(r, "skillName%d" % _SLOT)):
            raise SystemExit("mastery_wiring_b107: %s skillName%d already set" % (r, _SLOT))
        lv = db.get_field_value(r, "skillLevel%d" % _SLOT)
        if lv is None or int(_first(lv) or 0) != 0:
            raise SystemExit("mastery_wiring_b107: %s skillLevel%d is %r, expected 0"
                             % (r, _SLOT, lv))
        for f in ("specialAttack3SkillName", "specialAttack3Chance", "specialAttack3Delay",
                  "specialAttack3Range"):
            if db.get_field_value(r, f) is not None:
                raise SystemExit("mastery_wiring_b107: %s already has %s" % (r, f))
        db.set_field(r, "skillName%d" % _SLOT, ps, _DT_STR)
        db.set_field(r, "specialAttack3SkillName", ps, _DT_STR)
        db.set_field(r, "specialAttack3Chance", 50.0, _DT_FLOAT)
        db.set_field(r, "specialAttack3Delay", _delay(t), _DT_FLOAT)
        db.set_field(r, "specialAttack3Range", "MediumRange", _DT_STR)
    print("  [pet] sylvannymph_01..20: skillName5 + specialAttack3 = %s (chance 50, delay "
          "10.0..5.25, MediumRange; SVAERA / vanilla shape)" % ps.rsplit('\\', 1)[-1])


# The dtype of every field B writes (apply passes these explicitly) and of the existing
# skillLevel5 it relies on (INT on all 20 tiers, measured on the build107 arz 6c2f73e1).
_WANT_DTYPE = {"skillName%d" % _SLOT: _DT_STR, "specialAttack3SkillName": _DT_STR,
               "specialAttack3Chance": _DT_FLOAT, "specialAttack3Delay": _DT_FLOAT,
               "specialAttack3Range": _DT_STR, "skillLevel%d" % _SLOT: _DT_INT}


def _dtype(db, rec, field):
    for k, tf in (db.get_fields(rec) or {}).items():
        if k.split('###')[0] == field:
            return tf.dtype
    return None


def verify(db, tags):
    """Re-assert A and B on the finalized db (a later writer must not undo them)."""
    bad = []
    for rec, k, what in _JUNCTIONS:
        r = _resolve(db, rec)
        for field, tile in (("skillConnectionOn", _BAR_ON), ("skillConnectionOff", _BAR_OFF)):
            bar = _list(db, r, field) or []
            if len(bar) <= k or bar[k] != tile:
                bad.append("%s %s[%d] != %s" % (rec, field, k, tile))
    ps = _pet_skill(db)
    for t in _TIERS:
        r = _resolve(db, _PET % t)
        want = {"skillName%d" % _SLOT: ps, "specialAttack3SkillName": ps,
                "specialAttack3Chance": 50.0, "specialAttack3Delay": _delay(t),
                "specialAttack3Range": "MediumRange", "skillLevel%d" % _SLOT: 0}
        for f, v in want.items():
            got = _first(db.get_field_value(r, f))
            if got != v:
                bad.append("%s %s=%r want %r" % (r, f, got, v))
        for f, dt in _WANT_DTYPE.items():
            got = _dtype(db, r, f)
            if got != dt:
                bad.append("%s %s dtype %r want %r" % (r, f, got, dt))
    if bad:
        for b in bad:
            print("  FAIL:", b)
        raise SystemExit("mastery_wiring_b107.verify: %d defect(s)" % len(bad))
    print("  mastery_wiring_b107.verify OK: 2 junctions, 20 nymph tiers carry %s"
          % ps.rsplit('\\', 1)[-1])


# ----------------------------------------------------------------- negtest ---
def _negtest(arz_path):
    """Plant each defect class on the built arz in memory: verify() must go RED on every plant
    and stay GREEN unplanted and after restoration. Exit 0 = PASS."""
    import os
    import sys
    from pathlib import Path
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from arz_patcher import ArzDatabase

    db = ArzDatabase.from_arz(Path(arz_path))

    def red():
        try:
            verify(db, None)
        except SystemExit:
            return True
        return False

    base = red()
    print('baseline (unplanted): %s' % ('RED' if base else 'GREEN'))

    def plant(label, tier, field, val, dtype=None):
        r = _resolve(db, _PET % tier)
        ff = db.get_fields(r)
        key = next(k for k in ff if k.split('###')[0] == field)
        old, old_dt = list(ff[key].values), ff[key].dtype
        ff[key].values = [val]
        if dtype is not None:
            ff[key].dtype = dtype
        hit = red()
        ff[key].values, ff[key].dtype = old, old_dt
        print('  NEG %-62s %s' % (label, 'RED (as required)' if hit else 'MISSED'))
        return hit

    ps = _pet_skill(db)
    plants = [
        # the integration vet's plant dtype_nymph_chance_int (M2)
        ('tier 10 specialAttack3Chance dtype FLOAT -> INT (value 50)', 10,
         'specialAttack3Chance', 50, _DT_INT),
        ('tier 1 specialAttack3Delay dtype FLOAT -> INT (value 10)', 1,
         'specialAttack3Delay', 10, _DT_INT),
        ('tier 20 skillName5 dtype STRING -> INT', 20, 'skillName%d' % _SLOT, ps, _DT_INT),
        ('tier 7 skillLevel5 dtype INT -> FLOAT (value 0.0)', 7, 'skillLevel%d' % _SLOT, 0.0,
         _DT_FLOAT),
        # the integration vet's plant nymph10_chance0 (BL-R265-WIRING-5: only this verify sees it)
        ('tier 10 specialAttack3Chance 0', 10, 'specialAttack3Chance', 0.0),
        ('tier 5 specialAttack3Range ShortRange', 5, 'specialAttack3Range', 'ShortRange'),
    ]
    n = sum(plant(*p) for p in plants)
    rest = red()
    print('restoration (unplanted re-run): %s' % ('RED' if rest else 'GREEN'))
    good = not base and n == len(plants) and not rest
    print('NEGTEST RESULT: %s - %d/%d plants RED' % ('PASS' if good else 'FAIL', n, len(plants)))
    return 0 if good else 1


if __name__ == '__main__':
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == '--negtest':
        raise SystemExit(_negtest(sys.argv[2]))
    print('usage: py tools/patches/mastery_wiring_b107.py --negtest <SoulvizierClassic.arz>')
    raise SystemExit(2)
