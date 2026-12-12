r"""Rune Golem gate negtest (build36 round-2 A8, rewritten for R-263 / BL-R262-DEBT-2).

Runs WITHOUT a full DB build, against a BUILT arz that carries the golem (the fixed
build). Exercises _verify_runemaster_golem_button (the in-build fail-loud gate), the
_create_rune_golem tree-slot / connector guards and build_svc_database.
import_runemaster_tree on that db:

  POSITIVE  the unplanted built db passes the gate; re-running _create_rune_golem on it
            is idempotent (tree, button, connector unchanged) and still passes.
  NEGATIVE  every plant below must make the gate (or the builder guard) raise
            SystemExit; each plant is undone before the next (restoration re-checked):
            the golem delisted from the tree (skillName26 removed), the golem moved to
            slot 25 (renumber), an existing slot renumbered, the tree record missing,
            the button back on row 4 (y 217), the golem's skillTier off its row,
            spawnObjects / skillManaCost truncated below skillUltimateLevel, a pet that
            is not Class Pet, PC skillTree11 swapped to SVAERA's _drx tree, Menhir
            Wall's connector [2] reverted to middle, Skill23 dropped from the xpack3
            pane, the xpack2 pane deleted, the button mis-pointed, a golem tag
            missing, the summon anim token unbound; builder guards: slot 26 occupied
            by another skill, a base slot drifted, a malformed connector bar, the tree
            missing at golem time, the import with slot 27 present.

usage: py tools/debug/rg_panel_gate_negtest.py <built.arz> [<uber_soul_tags.txt>]
       (tags default: uber_soul_tags.txt beside the arz, as the build writes it)
exit 0 = all assertions held, 1 = a case behaved wrong, 2 = usage / input error.
"""
import copy
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from arz_patcher import ArzDatabase  # noqa: E402
import apply_svc_patches as A  # noqa: E402

SVAERA_TREE = r'records\xpack2\skills\runemaster\_drx_runemaster_skilltree.dbr'
MALE = r'records\xpack\creatures\pc\malepc01.dbr'


def _load_tags(path):
    tags = {}
    for line in Path(path).read_text(encoding='utf-8').split('\n'):
        line = line.rstrip('\r')
        if line and '=' in line:
            k, _, v = line.partition('=')
            tags.setdefault(k.strip(), v)
    return tags


def _raises(fn):
    try:
        fn()
        return False
    except SystemExit:
        return True


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    arz = Path(argv[1])
    tpath = Path(argv[2]) if len(argv) > 2 else arz.parent / 'uber_soul_tags.txt'
    if not arz.is_file() or not tpath.is_file():
        print(f"usage error: need the built arz and its uber_soul_tags.txt ({arz}, {tpath})")
        return 2
    db = ArzDatabase.from_arz(arz)
    tags = _load_tags(tpath)
    names = {A._rg_norm(n): n for n in db.record_names()}

    def real(p):
        r = names.get(A._rg_norm(p))
        if r is None:
            raise SystemExit(f"negtest input error: {p} is not in {arz} (is this the FIXED "
                             f"build?)")
        return r

    def snap(rec):
        rec = real(rec)
        return (rec, db._raw_records.get(rec), copy.deepcopy(db.get_fields(rec)))

    def restore(s):
        rec, raw, fields = s
        db._raw_records[rec] = raw
        db._decoded_cache[rec] = fields

    def gate():
        A._verify_runemaster_golem_button(db, tags)

    fails = []
    # ---- POSITIVE --------------------------------------------------------------
    if _raises(gate):
        print("RESULT: FAIL - the gate is RED on the unplanted built db (not the fixed build?)")
        return 1
    print("POSITIVE ok: the unplanted built db passes the extended golem gate")

    watch = [A._RG_TREE, A._RG_UI, A._RG_MENHIR_BASE, A._RG_PANE_XPACK2, A._RG_PANE_XPACK3,
             A._RG_SUMMON]

    def shape(r):
        # the bytes the writer would emit: floats compared at float32 (a re-run writes the
        # python literal 0.2, the decoded arz holds float32 0.20000000298...; same bytes)
        out = {}
        for k, tf in db.get_fields(real(r)).items():
            vals = list(tf.values)
            if tf.dtype == 1:
                vals = [struct.unpack('<f', struct.pack('<f', float(v)))[0] for v in vals]
            out[k] = (tf.dtype, vals)
        return out

    before = {r: shape(r) for r in watch}
    keep = [snap(r) for r in watch]
    try:
        A._create_rune_golem(db, dict(tags))
    except SystemExit as e:
        fails.append(f"IDEMPOTENCY: re-running _create_rune_golem on the built db raised: {e}")
    after = {r: shape(r) for r in watch}
    for r in watch:
        if before[r] != after[r]:
            fails.append(f"IDEMPOTENCY: re-running _create_rune_golem changed {r}")
    if _raises(gate):
        fails.append("IDEMPOTENCY: the gate is RED after a re-run of _create_rune_golem")
    for s in keep:
        restore(s)
    if not fails:
        print("IDEMPOTENCY ok: _create_rune_golem re-run = no change to tree / button / "
              "connector / both panes / summon (floats at float32), gate still GREEN")

    # ---- NEGATIVE plants: (label, records to snapshot, mutate, check) --------------
    def set_(rec, field, value):
        return lambda: db.set_field(real(rec), field, value)

    def rm_(rec, field):
        return lambda: db.remove_field(real(rec), field)

    def seq(*fs):
        def run():
            for f in fs:
                f()
        return run

    def trunc(rec, field, n):
        def run():
            v = db.get_field_value(real(rec), field)
            db.set_field(real(rec), field, list(v)[:n])
        return run

    def drop_from_pane(pane, btn):
        def run():
            bl = [b for b in db.get_field_value(real(pane), 'tabSkillButtons')
                  if A._rg_norm(b) != A._rg_norm(btn)]
            db.set_field(real(pane), 'tabSkillButtons', bl)
        return run

    def delete_rec(rec):
        def run():
            r = real(rec)
            del db._raw_records[r]
            db._decoded_cache.pop(r, None)
        return run

    def connector_middle():
        v = list(db.get_field_value(real(A._RG_MENHIR_BASE), 'skillConnectionOn'))
        v[2] = r'InGameUI\icons\skills\skillbars\skillbarmiddleon01.tex'
        db.set_field(real(A._RG_MENHIR_BASE), 'skillConnectionOn', v)

    def connector_short():
        v = list(db.get_field_value(real(A._RG_MENHIR_BASE), 'skillConnectionOff'))
        db.set_field(real(A._RG_MENHIR_BASE), 'skillConnectionOff', v[:3])

    pet1 = db.get_field_value(real(A._RG_SUMMON), 'spawnObjects')[0]
    tags_missing = dict(tags)
    tags_missing.pop('x2tagNewSkillRunesDescription001', None)
    g_tagless = lambda: A._verify_runemaster_golem_button(db, tags_missing)  # noqa: E731
    builder = lambda: A._create_rune_golem(db, dict(tags))  # noqa: E731

    def import_only():
        import build_svc_database as B
        B.import_runemaster_tree(db, None)

    T = A._RG_TREE
    plants = [
        # the gate (_verify_runemaster_golem_button)
        ('gate: golem delisted (skillName26 removed)', [T], rm_(T, 'skillName26'), gate),
        ('gate: golem moved to slot 25 (renumber)', [T],
         seq(set_(T, 'skillName25', A._RG_SUMMON), rm_(T, 'skillName26')), gate),
        ('gate: existing slots 22/23 swapped (Menhir Wall renumbered)', [T],
         seq(set_(T, 'skillName22', A._RG_TREE_BASE_PIN[22]),
             set_(T, 'skillName23', A._RG_TREE_BASE_PIN[21])), gate),
        ('gate: the Runemaster tree record missing', [T], delete_rec(T), gate),
        ('gate: Skill23 back on row 4 (y 217)', [A._RG_UI], set_(A._RG_UI, 'bitmapPositionY', 217), gate),
        ('gate: golem skillTier 4 (off its row 5)', [A._RG_SUMMON], set_(A._RG_SUMMON, 'skillTier', 4), gate),
        ('gate: spawnObjects truncated to 16 (< ultimate 20)', [A._RG_SUMMON],
         trunc(A._RG_SUMMON, 'spawnObjects', 16), gate),
        ('gate: skillManaCost truncated to 16', [A._RG_SUMMON], trunc(A._RG_SUMMON, 'skillManaCost', 16), gate),
        ('gate: pet tier 1 Class Monster', [pet1], set_(pet1, 'Class', 'Monster'), gate),
        ('gate: malepc01 skillTree11 -> SVAERA _drx tree', [MALE], set_(MALE, 'skillTree11', SVAERA_TREE), gate),
        ('gate: Menhir Wall connector [2] reverted to middle', [A._RG_MENHIR_BASE], connector_middle, gate),
        ('gate: Skill23 dropped from the xpack3 pane', [A._RG_PANE_XPACK3],
         drop_from_pane(A._RG_PANE_XPACK3, A._RG_UI_BTN), gate),
        ('gate: xpack2 pane deleted', [A._RG_PANE_XPACK2], delete_rec(A._RG_PANE_XPACK2), gate),
        ('gate: Skill23 points elsewhere', [A._RG_UI], set_(A._RG_UI, 'skillName', r'records\bogus\wrong.dbr'), gate),
        ('gate: golem description tag not authored', [], lambda: None, g_tagless),
        ('gate: summon anim token unbound', [A._RG_SUMMON],
         set_(A._RG_SUMMON, 'skillSpecialAnimationName', 'NoSuchAnimR263'), gate),
        # the builder guards (_create_rune_golem 3a / 3b, import_runemaster_tree)
        ('builder: slot 26 occupied by another skill', watch,
         set_(T, 'skillName26', A._RG_TREE_BASE_PIN[21]), builder),
        ('builder: a base slot drifted (skillName10 changed)', watch,
         set_(T, 'skillName10', r'records\bogus\drift.dbr'), builder),
        ('builder: Menhir Wall connector bar malformed (3 pieces)', watch, connector_short, builder),
        ('builder: the tree missing at golem time', watch, delete_rec(T), builder),
        ('import: base_db absent and the tree missing', [T], delete_rec(T), import_only),
        ('import: a slot above 25 already present (golem at 27)', [T],
         seq(rm_(T, 'skillName26'), rm_(T, 'skillLevel26'),
             set_(T, 'skillName27', A._RG_SUMMON)), import_only),
        ('import: a base slot drifted (skillName3 emptied)', [T],
         seq(rm_(T, 'skillName26'), rm_(T, 'skillLevel26'), set_(T, 'skillName3', '')),
         import_only),
    ]
    # positive control for the import guard: the tree as imported (slots 1..25 only)
    s = snap(T)
    db.remove_field(real(T), 'skillName26')
    db.remove_field(real(T), 'skillLevel26')
    if _raises(import_only):
        fails.append("IMPORT POSITIVE: import_runemaster_tree raised on the pristine 25-slot "
                     "tree")
    else:
        print("IMPORT POSITIVE ok: import_runemaster_tree accepts the pristine 25-slot tree")
    restore(s)
    for label, recs, mutate, check in plants:
        saved = [snap(r) for r in recs]
        mutate()
        red = _raises(check)
        for s in saved:
            restore(s)
        if red:
            print(f"NEG ok   {label} -> SystemExit (RED as required)")
        else:
            fails.append(f"NEG MISSED: {label} passed GREEN")
            print(f"NEG MISS {label}")
    if _raises(gate):
        fails.append("RESTORATION: the gate is RED after all plants were undone")
    else:
        print("RESTORATION ok: the unplanted db is GREEN again")

    print("=" * 60)
    if fails:
        for f in fails:
            print("  ASSERT FAILED:", f)
        print(f"RESULT: FAIL - {len(fails)} failure(s)")
        return 1
    print(f"RESULT: PASS - {len(plants)}/{len(plants)} plants RED, baseline + idempotency + "
          f"restoration GREEN")
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
