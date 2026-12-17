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
            R-264 (the standard pet summon type) + BL-R263-DEBT-9 plants: the summon
            Class back to Skill_DefensiveGround, Class Skill_Passive (the vet's V7),
            templateName back to skill_defensiveground.tpl, petLimit removed, a petLimit
            level 0, petLimit stored as FLOAT, a placement-ring field re-added, a field
            Skill_SpawnPet.tpl does not declare, a time to live re-added on the
            PERMANENT golem, petBurstSpawn above petLimit, pet tier 1's controller
            pointed at a non-controller record (V8), the golem controller's Class
            changed, pet tier 1's attackSkillName removed (V12) or unresolvable, and two
            follower-leash values reverted to SVAERA's guard values.
            build108 plants (BL-R264-DEBT-14..17): the leash PursuitTime stored as FLOAT
            and TeleportToLeaderDistance stored as INT (same values), the base
            coredweller_01 controller pointed at the golem controller (golem-only), the
            summon's arz header back to Skill_DefensiveGround, skillCooldownTime removed
            and set to 0.5.
            EVERY plant (the 23 R-263 plants too, since build108) must go RED on its
            INTENDED offender text (the printed OFFENDER lines and the SystemExit text
            are matched), not merely on any SystemExit (BL-R263-DEBT-10 (b)).
  TEMPORARY the switch flipped in memory (RUNE_GOLEM_PERMANENT = False): re-running
            _create_rune_golem yields the temporary config (20 positive time-to-live
            entries, petLimit = petBurstSpawn [1 x5, 2 x15], the controller back to the
            snapshot's values) and the gate is GREEN; the time to live removed and the
            permanent leash planted are RED; flipping back and re-running restores the
            built db byte-for-byte at float32 (the watched records).

usage: py tools/debug/rg_panel_gate_negtest.py <built.arz> [<uber_soul_tags.txt>]
       (tags default: uber_soul_tags.txt beside the arz, as the build writes it)
exit 0 = all assertions held, 1 = a case behaved wrong, 2 = usage / input error.
"""
import contextlib
import copy
import io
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


def _raises_matching(fn, expect):
    """(raised, matched): matched = `expect` (case-insensitive) appears in what the check
    printed or in the SystemExit text, i.e. the plant tripped its INTENDED offender."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            fn()
        return False, False
    except SystemExit as e:
        text = (buf.getvalue() + '\n' + str(e)).lower()
        return True, expect.lower() in text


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
        return (rec, db._raw_records.get(rec), copy.deepcopy(db.get_fields(rec)),
                db._record_types.get(rec))

    def restore(s):
        rec, raw, fields, rtype = s
        db._raw_records[rec] = raw
        db._decoded_cache[rec] = fields
        db._record_types[rec] = rtype

    def gate():
        A._verify_runemaster_golem_button(db, tags)

    fails = []
    # ---- POSITIVE --------------------------------------------------------------
    if _raises(gate):
        print("RESULT: FAIL - the gate is RED on the unplanted built db (not the fixed build?)")
        return 1
    print("POSITIVE ok: the unplanted built db passes the extended golem gate")

    watch = [A._RG_TREE, A._RG_UI, A._RG_MENHIR_BASE, A._RG_PANE_XPACK2, A._RG_PANE_XPACK3,
             A._RG_SUMMON, A._RG_CONTROLLER]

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
              "connector / both panes / summon / golem controller (floats at float32), gate "
              "still GREEN")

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
    # every plant carries the offender text it must go RED on (BL-R263-DEBT-10 (b)): the
    # printed OFFENDER lines and the SystemExit text are matched, case-insensitive
    plants = [
        # the gate (_verify_runemaster_golem_button)
        ('gate: golem delisted (skillName26 removed)', [T], rm_(T, 'skillName26'), gate,
         'the golem is at slot(s) []'),
        ('gate: golem moved to slot 25 (renumber)', [T],
         seq(set_(T, 'skillName25', A._RG_SUMMON), rm_(T, 'skillName26')), gate,
         'the golem is at slot(s) [25]'),
        ('gate: existing slots 22/23 swapped (Menhir Wall renumbered)', [T],
         seq(set_(T, 'skillName22', A._RG_TREE_BASE_PIN[22]),
             set_(T, 'skillName23', A._RG_TREE_BASE_PIN[21])), gate,
         'skillName22 = '),
        ('gate: the Runemaster tree record missing', [T], delete_rec(T), gate,
         'import_runemaster_tree did not run'),
        ('gate: Skill23 back on row 4 (y 217)', [A._RG_UI], set_(A._RG_UI, 'bitmapPositionY', 217),
         gate, 'is drawn at (628,217)'),
        ('gate: golem skillTier 4 (off its row 5)', [A._RG_SUMMON],
         set_(A._RG_SUMMON, 'skillTier', 4), gate, 'golem skillTier=4 but its button row'),
        ('gate: spawnObjects truncated to 16 (< ultimate 20)', [A._RG_SUMMON],
         trunc(A._RG_SUMMON, 'spawnObjects', 16), gate, 'golem spawnObjects has 16 entries'),
        ('gate: skillManaCost truncated to 16', [A._RG_SUMMON],
         trunc(A._RG_SUMMON, 'skillManaCost', 16), gate, 'golem skillManaCost has 16 entries'),
        ('gate: pet tier 1 Class Monster', [pet1], set_(pet1, 'Class', 'Monster'), gate,
         "Class='Monster' != Pet"),
        ('gate: malepc01 skillTree11 -> SVAERA _drx tree', [MALE],
         set_(MALE, 'skillTree11', SVAERA_TREE), gate, MALE + ' skillTree11='),
        ('gate: Menhir Wall connector [2] reverted to middle', [A._RG_MENHIR_BASE],
         connector_middle, gate, 'menhirwall skillConnectionOn='),
        ('gate: Skill23 dropped from the xpack3 pane', [A._RG_PANE_XPACK3],
         drop_from_pane(A._RG_PANE_XPACK3, A._RG_UI_BTN), gate,
         A._RG_PANE_XPACK3 + ': Skill23 not in tabSkillButtons'),
        ('gate: xpack2 pane deleted', [A._RG_PANE_XPACK2], delete_rec(A._RG_PANE_XPACK2), gate,
         A._RG_PANE_XPACK2 + ': panectrl override MISSING'),
        ('gate: Skill23 points elsewhere', [A._RG_UI],
         set_(A._RG_UI, 'skillName', r'records\bogus\wrong.dbr'), gate, '!= golem summon'),
        ('gate: golem description tag not authored', [], lambda: None, g_tagless,
         'tag x2tagNewSkillRunesDescription001 is not authored'),
        ('gate: summon anim token unbound', [A._RG_SUMMON],
         set_(A._RG_SUMMON, 'skillSpecialAnimationName', 'NoSuchAnimR263'), gate,
         "'NoSuchAnimR263' is bound in no weapon row"),
        # the builder guards (_create_rune_golem 3a / 3b, import_runemaster_tree)
        ('builder: slot 26 occupied by another skill', watch,
         set_(T, 'skillName26', A._RG_TREE_BASE_PIN[21]), builder, 'skillName26 is already'),
        ('builder: a base slot drifted (skillName10 changed)', watch,
         set_(T, 'skillName10', r'records\bogus\drift.dbr'), builder, 'skillName10 = '),
        ('builder: Menhir Wall connector bar malformed (3 pieces)', watch, connector_short,
         builder, 'is not the vanilla [Bottom, middle, middle, Top] bar'),
        ('builder: the tree missing at golem time', watch, delete_rec(T), builder,
         'import_runemaster_tree did not run'),
        ('import: base_db absent and the tree missing', [T], delete_rec(T), import_only,
         'the base-game arz is REQUIRED'),
        ('import: a slot above 25 already present (golem at 27)', [T],
         seq(rm_(T, 'skillName26'), rm_(T, 'skillLevel26'),
             set_(T, 'skillName27', A._RG_SUMMON)), import_only,
         'unexpected slot(s) above 25: [27]'),
        ('import: a base slot drifted (skillName3 emptied)', [T],
         seq(rm_(T, 'skillName26'), rm_(T, 'skillLevel26'), set_(T, 'skillName3', '')),
         import_only, 'skillName3 = None'),
    ]
    # ---- R-264 (Skill_SpawnPet) + BL-R263-DEBT-9 plants: (label, recs, mutate, check,
    #      expected offender text) - matched against the printed OFFENDER lines --------
    S = A._RG_SUMMON
    C = A._RG_CONTROLLER

    def set_new(rec, field, value, dtype):
        return lambda: db.set_field(real(rec), field, value, dtype)

    def edit_list(rec, field, i, v):
        def run():
            vals = list(db.get_field_value(real(rec), field))
            vals[i] = v
            db.set_field(real(rec), field, vals)
        return run

    def dtype_float(rec, field):
        def run():
            for k, tf in db.get_fields(real(rec)).items():
                if k.split('###')[0] == field:
                    tf.dtype = A.DATA_TYPE_FLOAT
        return run

    def dtype_int(rec, field):
        def run():
            for k, tf in db.get_fields(real(rec)).items():
                if k.split('###')[0] == field:
                    tf.dtype = A.DATA_TYPE_INT
                    tf.values = [int(round(float(v))) for v in tf.values]
        return run

    def header(rec, rtype):
        def run():
            db._record_types[real(rec)] = rtype
        return run

    CD = r'records\skills\earth\pet\coredweller_01.dbr'      # base path, in the mod arz
    ttl20 = [round(19.0 + 6.0 * i / 19, 1) for i in range(20)]
    plants += [
        ('R-264 gate: summon Class back to Skill_DefensiveGround', [S],
         set_(S, 'Class', 'Skill_DefensiveGround'), gate, 'golem summon Class='),
        ('R-264 gate: summon Class Skill_Passive (V7)', [S],
         set_(S, 'Class', 'Skill_Passive'), gate, 'golem summon Class='),
        ('R-264 gate: templateName back to skill_defensiveground.tpl', [S],
         set_(S, 'templateName', r'database\templates\skill_defensiveground.tpl'), gate,
         'golem summon templateName='),
        ('R-264 gate: petLimit removed', [S], rm_(S, 'petLimit'), gate, 'has no petLimit'),
        ('R-264 gate: petLimit at skill level 10 = 0', [S], edit_list(S, 'petLimit', 9, 0),
         gate, 'every level must be >= 1'),
        ('R-264 gate: petLimit stored as FLOAT', [S], dtype_float(S, 'petLimit'), gate,
         'petlimit dtype'),
        ('R-264 gate: spawnObjectsNumberOfRings re-added', [S],
         set_new(S, 'spawnObjectsNumberOfRings', [1] * 5 + [2] * 15, A.DATA_TYPE_INT), gate,
         'DefensiveWall-only placement'),
        ('R-264 gate: a field Skill_SpawnPet.tpl does not declare (skillDeactivatedSound)',
         [S], set_new(S, 'skillDeactivatedSound',
                      r'Records\Sounds\SoundPak\Armor\StoneImpactPak.dbr',
                      A.DATA_TYPE_STRING), gate, 'does not declare'),
        ('R-264 gate: time to live re-added on the PERMANENT golem', [S],
         set_new(S, 'spawnObjectsTimeToLive', ttl20, A.DATA_TYPE_FLOAT), gate,
         'silently temporary'),
        ('R-264 gate: petBurstSpawn 2 above petLimit 1 at skill level 1', [S],
         edit_list(S, 'petBurstSpawn', 0, 2), gate, 'petBurstSpawn > petLimit'),
        ('R-264 gate: follower leash TeleportToLeaderDistance back to 1000', [C],
         set_(C, 'TeleportToLeaderDistance', 1000.0), gate, 'TeleportToLeaderDistance'),
        ('R-264 gate: follower leash RoamDistance back to 24', [C],
         set_(C, 'RoamDistance', 24.0), gate, 'RoamDistance'),
        ('DEBT-9 gate: pet tier 1 controller -> a non-controller record (V8)', [pet1],
         set_(pet1, 'controller', S), gate, 'want ControllerMonster'),
        ('DEBT-9 gate: the golem controller Class changed', [C],
         set_(C, 'Class', 'ControllerPlayer'), gate, 'want ControllerMonster'),
        ('DEBT-9 gate: pet tier 1 attackSkillName removed (V12)', [pet1],
         rm_(pet1, 'attackSkillName'), gate, 'no attackSkillName'),
        ('DEBT-9 gate: pet tier 1 attackSkillName unresolvable', [pet1],
         set_(pet1, 'attackSkillName', r'records\bogus\noattack.dbr'), gate,
         'attackSkillName'),
        # build108 buildgates: BL-R264-DEBT-14..17
        ('DEBT-14 gate: controller PursuitTime stored as FLOAT (same value)', [C],
         dtype_float(C, 'PursuitTime'), gate, 'PursuitTime dtype 1, want INT'),
        ('DEBT-14 gate: controller TeleportToLeaderDistance stored as INT 26', [C],
         dtype_int(C, 'TeleportToLeaderDistance'), gate,
         'TeleportToLeaderDistance dtype 0, want FLOAT'),
        ('DEBT-15 gate: base coredweller_01 controller -> the golem controller', [CD],
         set_(CD, 'controller', A._RG_CONTROLLER), gate,
         'named by non-golem record(s) [' + repr(CD + ' (controller)')),
        ('DEBT-16 gate: summon record header back to Skill_DefensiveGround', [S],
         header(S, 'Skill_DefensiveGround'), gate,
         "golem summon record header='Skill_DefensiveGround'"),
        ('DEBT-17 gate: summon skillCooldownTime removed', [S],
         rm_(S, 'skillCooldownTime'), gate, 'golem skillCooldownTime missing'),
        ('DEBT-17 gate: summon skillCooldownTime 0.5', [S],
         set_(S, 'skillCooldownTime', 0.5), gate, 'golem skillCooldownTime=[0.5]'),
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
    for plant in plants:
        label, recs, mutate, check = plant[:4]
        expect = plant[4] if len(plant) > 4 else None
        if expect is None:     # BL-R263-DEBT-10 (b): any SystemExit is not enough
            fails.append(f"NEG NO OFFENDER TEXT: {label} names no expected offender")
            continue
        saved = [snap(r) for r in recs]
        mutate()
        red, hit = _raises_matching(check, expect)
        for s in saved:
            restore(s)
        if red and hit:
            print(f"NEG ok   {label} -> SystemExit (RED as required, on its offender: "
                  f"{expect!r})")
        elif red:
            fails.append(f"NEG WRONG OFFENDER: {label} went RED but not on {expect!r}")
            print(f"NEG MISS {label} (RED on another offender, not {expect!r})")
        else:
            fails.append(f"NEG MISSED: {label} passed GREEN")
            print(f"NEG MISS {label}")
    if _raises(gate):
        fails.append("RESTORATION: the gate is RED after all plants were undone")
    else:
        print("RESTORATION ok: the unplanted db is GREEN again")

    # ---- TEMPORARY: the switch flipped in memory (Will's one-line way back) ------------
    n_temp = 0
    if not A.RUNE_GOLEM_PERMANENT:
        fails.append("SETUP: run this negtest with RUNE_GOLEM_PERMANENT = True (the build106 "
                     "named default); the built db is expected PERMANENT")
    else:
        keep = [snap(r) for r in watch]
        try:
            A.RUNE_GOLEM_PERMANENT = False
            try:
                A._create_rune_golem(db, dict(tags))
            except SystemExit as e:
                fails.append(f"TEMPORARY: _create_rune_golem raised with the switch False: {e}")
            ttl = [float(v) for v in (db.get_field_value(real(S), 'spawnObjectsTimeToLive')
                                      or [])]
            lim = list(db.get_field_value(real(S), 'petLimit') or [])
            bur = list(db.get_field_value(real(S), 'petBurstSpawn') or [])
            tele = db.get_field_value(real(C), 'TeleportToLeaderDistance')
            want = [1] * 5 + [2] * 15
            if not (len(ttl) == 20 and all(v > 0 for v in ttl) and abs(ttl[0] - 19.0) < 1e-3
                    and abs(ttl[-1] - 25.0) < 1e-3):
                fails.append(f"TEMPORARY: time to live {ttl}, want 20 positive 19.0..25.0")
            if lim != want or bur != want:
                fails.append(f"TEMPORARY: petLimit {lim} / petBurstSpawn {bur}, want {want}")
            if tele is None or abs(float(tele) - 1000.0) > 1e-3:
                fails.append(f"TEMPORARY: controller TeleportToLeaderDistance {tele}, want the "
                             f"snapshot's 1000.0 (controller untouched)")
            if _raises(gate):
                fails.append("TEMPORARY: the gate is RED on the temporary config")
            else:
                print("TEMPORARY ok: switch False -> 20 positive time-to-live entries "
                      "19.0..25.0, petLimit = petBurstSpawn [1 x5, 2 x15], controller = "
                      "snapshot (TeleportToLeaderDistance 1000), gate GREEN")
            temp_plants = [
                ('TEMPORARY gate: time to live removed', [S],
                 rm_(S, 'spawnObjectsTimeToLive'), 'is TEMPORARY'),
                ('TEMPORARY gate: time to live entry 5 = 0', [S],
                 edit_list(S, 'spawnObjectsTimeToLive', 4, 0.0), 'is TEMPORARY'),
                ('TEMPORARY gate: petBurstSpawn 2 above petLimit 1 at skill level 1', [S],
                 edit_list(S, 'petBurstSpawn', 0, 2), 'petBurstSpawn > petLimit'),
            ]
            for label, recs, mutate, expect in temp_plants:
                n_temp += 1
                saved = [snap(r) for r in recs]
                mutate()
                red, hit = _raises_matching(gate, expect)
                for s in saved:
                    restore(s)
                if red and hit:
                    print(f"NEG ok   {label} -> SystemExit (RED as required, on its "
                          f"offender: {expect!r})")
                else:
                    fails.append(f"NEG {'WRONG OFFENDER' if red else 'MISSED'}: {label}")
                    print(f"NEG MISS {label}")
        finally:
            A.RUNE_GOLEM_PERMANENT = True
        try:
            A._create_rune_golem(db, dict(tags))
        except SystemExit as e:
            fails.append(f"TEMPORARY->PERMANENT: re-run raised: {e}")
        back = {r: shape(r) for r in watch}
        for r in watch:
            if back[r] != before[r]:
                fails.append(f"TEMPORARY->PERMANENT: flipping back did not restore {r}")
        if _raises(gate):
            fails.append("TEMPORARY->PERMANENT: the gate is RED after flipping back")
        else:
            print("TEMPORARY->PERMANENT ok: switch back to True + re-run = the built db "
                  "(watched records equal at float32), gate GREEN")
        for s in keep:
            restore(s)

    print("=" * 60)
    if fails:
        for f in fails:
            print("  ASSERT FAILED:", f)
        print(f"RESULT: FAIL - {len(fails)} failure(s)")
        return 1
    n = len(plants) + n_temp
    print(f"RESULT: PASS - {n}/{n} plants RED ({len(plants)} on the PERMANENT built db, "
          f"{n_temp} with the switch flipped to TEMPORARY), baseline + idempotency + "
          f"restoration + TEMPORARY round trip GREEN")
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
