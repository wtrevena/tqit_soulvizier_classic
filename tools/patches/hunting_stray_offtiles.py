"""hunting_stray_offtiles - GOLDEN-6b: the 4 Hunting stray single Off connector tiles (build107, R-266).

THE DEFECT (audit STRUCTURE-11, the Hunting part). build_svc_database.py Phase 2 "Inject display
fields into stubs" copies DISPLAY_FIELDS (which include skillConnectionOff) into tree stubs that
lack display fields, and _get_field returns values[0] only, so each stub got the FIRST Off tile
of its buff's line and no On line. Vanilla AE has 0 such records; SV 0.98i carries neither field
on these four drawn records (each is a Skill_BuffRadiusToggled / buff stub holding Class +
buffSkillName). The layout lane fixes the 14 non-golden records at the builder and leaves these
four Hunting records byte-identical (golden); this module removes the stray tile here, returning
each record to SV 0.98i's (and vanilla's) no-bar shape. Their buff records keep their full lines.

Rule: remove skillConnectionOff where skillConnectionOn is absent or empty and Off is ONE tile.
Already absent (a builder fix reached it) = no-op, reported. Any other shape = fail-loud.
Way back: drop this module.
"""

MODULE_NAME = "GOLDEN-6b Hunting stray single Off connector tiles (STRUCTURE-11)"

RECORDS = (
    r'records\skills\hunting\drxartofthehunt.dbr',
    r'records\skills\hunting\drxcallofthehunt.dbr',
    r'records\skills\hunting\drxensnare.dbr',
    r'records\skills\hunting\drxstudyprey.dbr',
)
_STRAY = r'InGameUI\Icons\Skills\SkillBars\SkillBarBottomOff01.tex'


def _norm(p):
    return str(p).replace('/', '\\').lower()


def _vals(db, rec, field):
    for k, tf in (db.get_fields(rec) or {}).items():
        if k.split('###')[0] == field:
            return [v for v in tf.values]
    return None


def apply(db, tags=None):
    print("\n=== GOLDEN-6b: Hunting stray Off tiles ===")
    m = {_norm(n): n for n in db.record_names()}
    removed = 0
    for path in RECORDS:
        rec = m.get(_norm(path))
        if rec is None:
            raise SystemExit('hunting_stray_offtiles: record missing %s' % path)
        on = [v for v in (_vals(db, rec, 'skillConnectionOn') or []) if str(v).strip()]
        off = _vals(db, rec, 'skillConnectionOff')
        if off is None:
            print('  %s: no skillConnectionOff (already clean) - no-op' % rec)
            continue
        if on or len(off) != 1 or _norm(off[0]) != _norm(_STRAY):
            raise SystemExit('hunting_stray_offtiles: %s On=%r Off=%r is not the stray single-tile '
                             'shape (drift)' % (rec, on, off))
        db.remove_field(rec, 'skillConnectionOff')
        removed += 1
        print('  %s: removed the stray single Off tile %s' % (rec, off[0]))
    print('=== GOLDEN-6b: %d stray tile(s) removed ===\n' % removed)


def verify(db, tags=None):
    m = {_norm(n): n for n in db.record_names()}
    bad = []
    for path in RECORDS:
        rec = m.get(_norm(path))
        on = [v for v in (_vals(db, rec, 'skillConnectionOn') or []) if str(v).strip()] if rec else []
        off = _vals(db, rec, 'skillConnectionOff') if rec else None
        if rec is None or (off and not on):
            bad.append('%s On=%r Off=%r' % (path, on, off))
    if bad:
        raise SystemExit('hunting_stray_offtiles verify FAIL:\n  ' + '\n  '.join(bad))
    print('  hunting_stray_offtiles verify OK (4 Hunting drawn records carry no Off-only line)')
