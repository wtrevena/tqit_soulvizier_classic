"""tooltip_desc_fixes - b107 TEXT lane (R-265/R-266): three skills whose tooltip text
says something the record does not, repointed onto their OWN description tags.

  TEXT-LANE-8  Defense Rend Armor (drxbatter_rendarmor): skillTargetNumber is 2 / 3 / 4
               over 16 levels; the shared vanilla tagSkillDescription134 says 'three'.
  TEXT-LANE-9  Spirit Ravages of Time + Necrosis (drxdeathchillaura_*): both modify
               Insidious Miasma (tree slot 5) but are drawn in another column and their
               texts name no parent.

The shared tags (tagSkillDescription134 / 036 are used by other records; tagNecrosisDESC
stays SV's) are never edited: each record is repointed (skillBaseDescription only, the
R-41 re-point-over-edit-a-shared-tag preference) onto a mod-owned tag whose string lives
in tools/build_text_arc.py TEXT_FIX_TAGS. Fail-loud on an unexpected current value.
Way back: drop the REGISTRY line (the records fall back to the shared tags).
"""

MODULE_NAME = "b107 tooltip description fixes (Rend Armor, Ravages of Time, Necrosis)"

# record -> (expected current skillBaseDescription, new mod-owned tag)
REPOINTS = {
    r'records\skills\defensive\drxbatter_rendarmor.dbr':
        ('tagSkillDescription134', 'tagSVCRendArmorDESC'),
    r'records\skills\spirit\drxdeathchillaura_ravagesoftime.dbr':
        ('tagSkillDescription036', 'tagSVCRavagesOfTimeDESC'),
    r'records\skills\spirit\drxdeathchillaura_necrosis.dbr':
        ('tagNecrosisDESC', 'tagSVCNecrosisDESC'),
}


def _cur(db, rec):
    v = db.get_field_value(rec, 'skillBaseDescription')
    return v[0] if isinstance(v, list) and v else v


def apply(db, tags):
    print("\n=== b107 tooltip description fixes ===")
    for rec, (old, new) in REPOINTS.items():
        if not db.has_record(rec):
            raise SystemExit(f"tooltip_desc_fixes: record missing: {rec}")
        cur = _cur(db, rec)
        if cur == new:
            print(f"  {rec}: already {new} (idempotent no-op)")
            continue
        if cur != old:
            raise SystemExit(f"tooltip_desc_fixes: {rec} skillBaseDescription is "
                             f"{cur!r}, expected {old!r}; refusing to overwrite")
        db.set_field(rec, 'skillBaseDescription', new)   # existing STRING field: no dtype
        print(f"  {rec.rsplit(chr(92), 1)[-1]}: skillBaseDescription {old} -> {new}")


def verify(db, tags):
    bad = [(r, _cur(db, r), new) for r, (_o, new) in REPOINTS.items()
           if _cur(db, r) != new]
    if bad:
        raise SystemExit(f"tooltip_desc_fixes gate FAILED: {bad}")
    print(f"  tooltip_desc_fixes OK: {len(REPOINTS)} records on their own tags")
