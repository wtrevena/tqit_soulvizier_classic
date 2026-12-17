"""GOLDEN FREEZE GUARD for the owner's hand-tuned masteries (A7, build29).

Occult (mastery UI slot 5) and Hunting (mastery UI slot 6) carry Will's manual
hand-tuning (STANDING RULE: never revert them; content changes need owner
sign-off). This tool freezes their COMPLETE observable state into a golden
snapshot (tools/occult_hunting_golden.json) and fail-loudly gates every build
against it:

  captured state (re-derived from the FINAL artifacts, not from build scripts):
    - every UI record under records\\ingameui\\player skills\\mastery {5,6}\\
      plus the xpack/xpack3 panectrl overrides: full field map + record_type
      (covers slot bindings, positions, button lists);
    - the TREE: each slot's skillName target skill record (full field map +
      record_type), plus one hop of buffSkillName/petSkillName sub-records
      (delegating classes keep their payload there);
    - the tree skillName LISTS per mastery (readable drift reports);
    - the effective Text state of every name/desc tag referenced by any
      captured record, plus the mastery-select screen tags
      (tagSkillName050/060, tagMasteryTitle/Brief/Description05/06): EVERY
      definition line, per text file, in order (the engine keeps the FIRST
      definition, so definition order is load-bearing - B-MASTERY-LABEL-1).

    - PET RECORDS (build108, BL-R266-GOLDEN-11): every pet record named by a
      spawnObjects* field of any captured record, pinned in the separate
      "pet_records" section (record_type + full field map; each field carries a
      basis label, metadata only). Pet records never feed "tags" or
      "masteries" (their tags are NOT pinned: a registered residual).

  drift policy (build108, BL-R266-GOLDEN-5): ANY difference vs the golden fails
  the build unless the drift key is listed in the golden's
  "owner_approved_overrides" object AND the current value EQUALS that entry's
  approved_value. Each entry is an OBJECT:
      {"approval": "<who approved it and why, citing Will's words or ruling>",
       "approved_value": <the value capture() records at that key, or null>,
       "absent": true            (only when the approved state is: field removed),
       "captured": "<build / artifact the value was taken from>",
       "basis": "WILL" | "NAMED_DEFAULT R-nnn n, pending Qk" | "UNCLASSIFIED, ..."}
  (basis is metadata only and approves nothing). Add an entry only after Will
  signs the change off, with the key printed in the failure output and the
  value printed after '->'. The old bare-STRING waiver (a key-only waiver that
  let ANY later value through) is REFUSED with a named message.

usage:
  generate  : py tools/validate_mastery_golden.py --generate <arz> <text.arc>
              --out <new json>   (REFUSES to overwrite an existing file: the
              golden holds Will's approvals and is never regenerated)
  validate  : py tools/validate_mastery_golden.py <arz> [<text.arc>]
              [--golden tools/occult_hunting_golden.json]
              (text.arc omitted -> tag checks are SKIPPED: the arz-build gate;
               the Text-build gate passes both)
  negtest   : py tools/validate_mastery_golden.py --negtest <arz> <text.arc> [<tmp dir>]
              (planted defects on scratch copies; exit 0 = every plant behaved)
exit codes: 0 = PASS, 1 = DRIFT (or golden missing / malformed in validate mode),
2 = usage/load error.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arz_patcher import ArzDatabase  # noqa: E402
from arc_patcher import ArcArchive   # noqa: E402

GOLDEN_DEFAULT = Path(__file__).resolve().parent / 'occult_hunting_golden.json'

MASTERIES = {'5': 'Occult', '6': 'Hunting'}

# UI record roots per mastery slot (lowercase, backslash convention).
_UI_DIR = 'records\\ingameui\\player skills\\mastery %s\\'
_PANE_OVERRIDES = ('records\\xpack\\ui\\skills\\mastery %s\\panectrl.dbr',
                   'records\\xpack3\\ui\\skills\\mastery %s\\panectrl.dbr')

# mastery-select screen tags (B-MASTERY-LABEL-1: duplicates are load-bearing).
_SELECT_TAGS = {
    '5': ('tagSkillName050', 'tagMasteryTitle05', 'tagMasteryBrief05',
          'tagMasteryDescription05'),
    '6': ('tagSkillName060', 'tagMasteryTitle06', 'tagMasteryBrief06',
          'tagMasteryDescription06'),
}

# skill fields whose targets are captured one hop deep (delegation payloads).
_SUBREF_FIELDS = ('buffSkillName', 'petSkillName')

# pet records: every value of a field starting with this prefix that names a
# .dbr is followed one hop into the "pet_records" section (BL-R266-GOLDEN-11).
_PET_FIELD_PREFIX = 'spawnObjects'

# BL-R266-GOLDEN-5: the old key-only string waiver is refused with this message.
_STRING_WAIVER_REFUSED = (
    "owner_approved_overrides[%r] is a bare STRING waiver. The string form waived ANY "
    "value at the key and is REFUSED since build108 (BL-R266-GOLDEN-5): make it an object "
    "{approval, approved_value (the value printed after '->' in the drift line, or null with "
    "absent: true for a removed field), captured, basis}.")

_NAMED_DEFAULT_PIN = (
    "this pin's basis is %r: a NAMED DEFAULT of the orchestrator, not Will's decision. A "
    "revert on Will's word is EXPECTED; the remedy is to update this pin in the "
    "pet_records section of %s IN THE SAME COMMIT as the revert. Pinning is not approval.")


def _norm(p):
    return str(p).replace('/', '\\').lower().strip()


def _field_map(db, rec):
    """record -> {fieldName: [dtype, [values as str/int/float]]} (### merged)."""
    out = {}
    ff = db.get_fields(rec)
    if not ff:
        return out
    for key, tf in ff.items():
        fname = key.split('###')[0]
        vals = []
        for v in tf.values:
            if isinstance(v, float):
                # stable, compact float representation
                vals.append(repr(round(v, 6)))
            else:
                vals.append(str(v))
        # merge multi-### fields by concatenation in encounter order
        if fname in out:
            out[fname][1].extend(vals)
        else:
            out[fname] = [int(tf.dtype), vals]
    return out


def _looks_like_tag(v):
    s = str(v).strip()
    return (s.lower().startswith('tag') and '\\' not in s and '/' not in s
            and '.' not in s and 3 < len(s) < 64 and ' ' not in s)


def capture(arz_path, text_path):
    db = ArzDatabase.from_arz(Path(arz_path))
    recmap = {_norm(n): n for n in db.record_names()}

    def resolve(p):
        return recmap.get(_norm(p))

    snap = {'masteries': {}, 'tags': {}, 'owner_approved_overrides': {}}
    all_tags = set()

    for slot, label in MASTERIES.items():
        ui_prefix = _UI_DIR % slot
        ui_recs = sorted(n for n in db.record_names()
                         if _norm(n).startswith(ui_prefix))
        for tmpl in _PANE_OVERRIDES:
            r = resolve(tmpl % slot)
            if r:
                ui_recs.append(r)

        records = {}
        tree = []
        skill_recs = []
        for rec in ui_recs:
            fm = _field_map(db, rec)
            records[rec] = {'record_type': db._record_types.get(rec, ''),
                            'fields': fm}
            base = _norm(rec).rsplit('\\', 1)[-1]
            if base.startswith('skill') or base == 'mastery.dbr':
                sn = fm.get('skillName')
                if sn and sn[1] and str(sn[1][0]).strip():
                    tree.append(str(sn[1][0]))
                    tgt = resolve(sn[1][0])
                    if tgt:
                        skill_recs.append(tgt)

        # the skill records themselves + 1 hop of delegation sub-records
        hop = []
        for srec in skill_recs:
            fm = _field_map(db, srec)
            records[srec] = {'record_type': db._record_types.get(srec, ''),
                             'fields': fm}
            for f in _SUBREF_FIELDS:
                v = fm.get(f)
                if v and v[1] and str(v[1][0]).strip():
                    sub = resolve(v[1][0])
                    if sub and sub not in records:
                        hop.append(sub)
        for sub in hop:
            records[sub] = {'record_type': db._record_types.get(sub, ''),
                            'fields': _field_map(db, sub)}

        # tags referenced by anything captured
        for rec, blob in records.items():
            for fname, (dt, vals) in blob['fields'].items():
                for v in vals:
                    if _looks_like_tag(v):
                        all_tags.add(str(v).strip())
        all_tags.update(_SELECT_TAGS[slot])

        snap['masteries'][slot] = {
            'label': label,
            'tree_skill_names': tree,
            'records': records,
        }

    # PET RECORDS (BL-R266-GOLDEN-11): follow spawnObjects* of every captured
    # record one hop. Kept OUT of all_tags / snap['tags'] / masteries[*]['records']
    # on purpose (critic M2: the B38 de-clobber and recharge_display read those).
    pets, dangling = {}, []
    for slot in MASTERIES:
        for rec, blob in sorted(snap['masteries'][slot]['records'].items()):
            for fname, (_dt, vals) in sorted(blob['fields'].items()):
                if not fname.startswith(_PET_FIELD_PREFIX):
                    continue
                for v in vals:
                    s = str(v).strip()
                    if not s.lower().endswith('.dbr'):
                        continue
                    tgt = resolve(s)
                    if tgt is None:
                        dangling.append((rec, fname, s))
                    elif tgt not in pets:
                        pets[tgt] = {'record_type': db._record_types.get(tgt, ''),
                                     'fields': _field_map(db, tgt)}
    snap['pet_records'] = {r: pets[r] for r in sorted(pets)}
    snap['pet_dangling'] = sorted(set(dangling))

    # Text state: EVERY definition of every captured tag, per file, in order.
    if text_path:
        defs = {t: [] for t in all_tags}
        want = {t.lower(): t for t in all_tags}
        arc = ArcArchive.from_file(Path(text_path))
        for entry in sorted((e for e in arc.entries if e.name), key=lambda e: e.name):
            if not entry.name.lower().endswith('.txt'):
                continue
            txt = arc.get_text(entry.name)
            if txt is None:
                continue
            # Capture [file, value] pairs in ENCOUNTER ORDER (the engine keeps
            # the FIRST definition, so order is load-bearing) - but NOT absolute
            # line numbers, which shift whenever unrelated tags are added above
            # and would false-positive the guard.
            for line in txt.splitlines():
                line = line.strip().lstrip('﻿')
                if not line or line.startswith('//') or '=' not in line:
                    continue
                k, _, val = line.partition('=')
                hit = want.get(k.strip().lower())
                if hit:
                    defs[hit].append([entry.name, val])
        snap['tags'] = {t: defs[t] for t in sorted(defs)}
    else:
        snap['tags'] = None
    return snap


def _diff(golden, current, check_tags):
    """Return list of (drift_key, human message)."""
    drifts = []
    for slot in MASTERIES:
        g = golden['masteries'].get(slot, {})
        c = current['masteries'].get(slot, {})
        label = g.get('label', slot)
        if g.get('tree_skill_names') != c.get('tree_skill_names'):
            drifts.append((f"tree::{slot}",
                           f"{label} tree skillName list changed:\n"
                           f"      golden : {g.get('tree_skill_names')}\n"
                           f"      current: {c.get('tree_skill_names')}"))
        grecs = g.get('records', {})
        crecs = c.get('records', {})
        for rec in sorted(set(grecs) | set(crecs)):
            if rec not in crecs:
                drifts.append((f"record::{rec}", f"{label}: record REMOVED: {rec}"))
                continue
            if rec not in grecs:
                drifts.append((f"record::{rec}", f"{label}: record ADDED: {rec}"))
                continue
            if grecs[rec].get('record_type') != crecs[rec].get('record_type'):
                drifts.append((f"rectype::{rec}",
                               f"{label}: record_type changed on {rec}: "
                               f"{grecs[rec].get('record_type')!r} -> "
                               f"{crecs[rec].get('record_type')!r}"))
            gf = grecs[rec].get('fields', {})
            cf = crecs[rec].get('fields', {})
            for fname in sorted(set(gf) | set(cf)):
                if gf.get(fname) != cf.get(fname):
                    drifts.append((f"field::{rec}::{fname}",
                                   f"{label}: {rec} :: {fname}: "
                                   f"{gf.get(fname)} -> {cf.get(fname)}"))
    # PET RECORDS (BL-R266-GOLDEN-11): only when the golden pins them (validate()
    # refuses a golden without the section, so this never runs unguarded).
    if golden.get('pet_records') is not None and current.get('pet_records') is not None:
        gp, cp = golden['pet_records'], current['pet_records']
        for rec in sorted(set(gp) | set(cp)):
            if rec not in cp:
                drifts.append((f"petrecord::{rec}", f"pet record REMOVED (no longer spawned or "
                                                    f"gone): {rec}"))
                continue
            if rec not in gp:
                drifts.append((f"petrecord::{rec}", f"pet record ADDED (newly spawned by an "
                                                    f"Occult/Hunting record): {rec}"))
                continue
            if gp[rec].get('record_type') != cp[rec].get('record_type'):
                drifts.append((f"petrecord::{rec}",
                               f"pet record_type changed on {rec}: "
                               f"{gp[rec].get('record_type')!r} -> {cp[rec].get('record_type')!r}"))
            gf, cf = gp[rec].get('fields', {}), cp[rec].get('fields', {})
            for fname in sorted(set(gf) | set(cf)):
                if gf.get(fname) != cf.get(fname):
                    drifts.append((f"petfield::{rec}::{fname}",
                                   f"pet {rec} :: {fname}: {gf.get(fname)} -> {cf.get(fname)}"))
        for rec, fname, path in current.get('pet_dangling') or []:
            drifts.append((f"petdangling::{rec}::{fname}::{path}",
                           f"DANGLING pet path: {rec} :: {fname} names {path}, which is not a "
                           f"record in the arz"))
    if check_tags and golden.get('tags') is not None and current.get('tags') is not None:
        gt, ct = golden['tags'], current['tags']
        for tag in sorted(set(gt) | set(ct)):
            if gt.get(tag) != ct.get(tag):
                drifts.append((f"tag::{tag}",
                               f"Text tag definitions changed for {tag}:\n"
                               f"      golden : {gt.get(tag)}\n"
                               f"      current: {ct.get(tag)}"))
    return drifts


def _find_record(snap, rec, section='masteries'):
    if section == 'pet_records':
        return (snap.get('pet_records') or {}).get(rec)
    for m in (snap.get('masteries') or {}).values():
        if rec in m.get('records', {}):
            return m['records'][rec]
    return None


def value_at(snap, key):
    """The value a drift key names in a snapshot (None = absent): field / petfield
    -> [dtype, values]; tag -> [[file, value], ...]; record / petrecord / rectype
    -> record_type; tree -> the tree skillName list. BL-R266-GOLDEN-5."""
    kind, _, rest = key.partition('::')
    if kind == 'tag':
        return (snap.get('tags') or {}).get(rest)
    if kind in ('field', 'petfield'):
        rec, _, fname = rest.rpartition('::')
        blob = _find_record(snap, rec, 'pet_records' if kind == 'petfield' else 'masteries')
        return None if blob is None else blob.get('fields', {}).get(fname)
    if kind in ('record', 'rectype', 'petrecord'):
        blob = _find_record(snap, rest, 'pet_records' if kind == 'petrecord' else 'masteries')
        return None if blob is None else blob.get('record_type')
    if kind == 'tree':
        return (snap.get('masteries') or {}).get(rest, {}).get('tree_skill_names')
    return None


def set_value_at(snap, key, value):
    """Write value at a field / petfield / tag key of a snapshot (None = remove).
    Used by the negtests to nudge a snapshot copy."""
    kind, _, rest = key.partition('::')
    if kind == 'tag':
        tags = snap.setdefault('tags', {})
        if value is None:
            tags.pop(rest, None)
        else:
            tags[rest] = value
        return
    if kind not in ('field', 'petfield'):
        raise ValueError('set_value_at: unsupported key kind %r' % kind)
    rec, _, fname = rest.rpartition('::')
    blob = _find_record(snap, rec, 'pet_records' if kind == 'petfield' else 'masteries')
    if blob is None:
        raise KeyError('set_value_at: record not in snapshot: %s' % rec)
    if value is None:
        blob['fields'].pop(fname, None)
    else:
        blob['fields'][fname] = value


def override_format_errors(overrides):
    """[message] for every entry that is not a well-formed approval object."""
    errs = []
    if not isinstance(overrides, dict):
        return ['owner_approved_overrides is not an object']
    for k, v in overrides.items():
        if isinstance(v, str):
            errs.append(_STRING_WAIVER_REFUSED % k)
        elif not isinstance(v, dict):
            errs.append('owner_approved_overrides[%r] is a %s, not an approval object'
                        % (k, type(v).__name__))
        else:
            miss = [m for m in ('approval', 'approved_value', 'captured', 'basis') if m not in v]
            if miss:
                errs.append('owner_approved_overrides[%r] is missing %s' % (k, ', '.join(miss)))
            elif not str(v['approval']).strip():
                errs.append('owner_approved_overrides[%r] has an empty approval text' % k)
            elif v.get('absent') and v['approved_value'] is not None:
                errs.append('owner_approved_overrides[%r] says absent but carries an '
                            'approved_value' % k)
            elif not v.get('absent') and v['approved_value'] is None:
                errs.append('owner_approved_overrides[%r] has approved_value null without '
                            'absent: true' % k)
    return errs


def is_waived(key, current_value, overrides):
    """True only when key carries an approval object AND current_value equals its
    approved_value (absent: true -> the key must be absent now). A bare string
    waiver is refused (raises ValueError with the named message). BL-R266-GOLDEN-5."""
    obj = (overrides or {}).get(key)
    if obj is None:
        return False
    if isinstance(obj, str):
        raise ValueError(_STRING_WAIVER_REFUSED % key)
    if not isinstance(obj, dict) or 'approved_value' not in obj:
        raise ValueError('owner_approved_overrides[%r] is not an approval object' % key)
    if obj.get('absent'):
        return current_value is None
    return current_value is not None and current_value == obj['approved_value']


def _pet_basis(golden, key):
    """The pinned basis of a petfield key, or None."""
    if not key.startswith('petfield::'):
        return None
    rec, _, fname = key[len('petfield::'):].rpartition('::')
    return ((golden.get('pet_records') or {}).get(rec, {}).get('field_basis') or {}).get(fname)


def validate(arz_path, text_path=None, golden_path=GOLDEN_DEFAULT):
    golden_path = Path(golden_path)
    print("=" * 72)
    print("OCCULT/HUNTING GOLDEN FREEZE GUARD (A7)")
    print(f"  arz    : {arz_path}")
    print(f"  text   : {text_path if text_path else '(none - tag checks SKIPPED)'}")
    print(f"  golden : {golden_path}")
    if not golden_path.exists():
        print("RESULT: FAIL - golden snapshot missing; generate it with --generate "
              "(a build must never silently run unguarded)")
        return 1
    golden = json.loads(golden_path.read_text(encoding='utf-8'))
    overrides = golden.get('owner_approved_overrides', {}) or {}
    errs = override_format_errors(overrides)
    if golden.get('pet_records') is None:
        errs.append('the golden has no pet_records section (BL-R266-GOLDEN-11): the Occult/'
                    'Hunting pets would run unguarded')
    if errs:
        for e in errs:
            print(f"  GOLDEN FORMAT ERROR: {e}")
        print(f"RESULT: FAIL - {len(errs)} malformed golden entr(y/ies) in {golden_path.name}")
        return 1
    current = capture(arz_path, text_path)
    drifts = _diff(golden, current, check_tags=bool(text_path))
    hard, waived, off_value = [], [], []
    for k, m in drifts:
        cur = value_at(current, k)
        if is_waived(k, cur, overrides):
            waived.append((k, m))
        else:
            hard.append((k, m))
            if k in overrides:
                off_value.append(k)
    for k, m in waived:
        print(f"  WAIVED drift (owner-approved '{overrides[k]['approval']}'): {k}")
    if hard:
        for k, m in hard:
            print(f"  GOLDEN DRIFT [{k}]\n      {m}")
            if k in off_value:
                print(f"      the key IS approved, but only at approved_value "
                      f"{overrides[k]['approved_value'] if not overrides[k].get('absent') else '(absent)'}"
                      f" (approval: '{overrides[k]['approval']}')")
            basis = _pet_basis(golden, k)
            if basis and basis.startswith('NAMED_DEFAULT'):
                print("      " + _NAMED_DEFAULT_PIN % (basis, golden_path.name))
        print(f"RESULT: FAIL - {len(hard)} unapproved drift(s) in the hand-tuned "
              f"Occult/Hunting state. Revert them, or get Will's sign-off and add "
              f"each key to owner_approved_overrides in {golden_path.name} as an "
              f"approval object whose approved_value is the new value.")
        return 1
    print(f"RESULT: PASS - Occult/Hunting golden state intact "
          f"({len(waived)} waived, {len(drifts) - len(hard) - len(waived)} other; "
          f"{len(current.get('pet_records') or {})} pet records pinned)")
    return 0


# --------------------------------------------------------------------------- negtest
_FLASH = r'records\skills\stealth\drxflashpowder.dbr'
_DEMON = r'records\skills\stealth\drxpet\drx_shadowdemon_%02d.dbr'
_STALKER = r'records\skills\stealth\drx_summon_shadow_stalker.dbr'
_STALKER_PET = r'records\skills\stealth\drxpet\drx_shadow_stalker_%02d.dbr'


def negtest(arz_path, text_path, tmp_dir=None, golden_path=GOLDEN_DEFAULT):
    """Planted defects on scratch copies (never the inputs, never the golden):
    each must give the stated result with the stated key."""
    import os
    import tempfile
    tmp_dir = Path(tmp_dir or tempfile.gettempdir())
    tmp_dir.mkdir(parents=True, exist_ok=True)
    golden = json.loads(Path(golden_path).read_text(encoding='utf-8'))
    overrides = golden['owner_approved_overrides']
    results = []

    def keys_of(arz, text):
        cur = capture(arz, text)
        return sorted(k for k, _m in _diff(golden, cur, check_tags=bool(text))
                      if not is_waived(k, value_at(cur, k), overrides))

    def record(label, ok, detail):
        results.append(ok)
        print('  NEG %-70s %s  %s' % (label, 'AS REQUIRED' if ok else 'MISSED', detail))

    rc0 = validate(arz_path, text_path, golden_path)
    record('control: the unplanted pair', rc0 == 0, 'exit %d' % rc0)

    db = ArzDatabase.from_arz(Path(arz_path))
    names = {_norm(n): n for n in db.record_names()}
    tmp = tmp_dir / ('golden_negtest_%d.arz' % os.getpid())

    def arz_plant(label, rec, field, value, want_keys, want_rc, want_text=None):
        r = names[_norm(rec)]
        old = list(db.get_fields(r)[field].values)
        db.set_field(r, field, value)           # existing field: no dtype (dtype law)
        try:
            db.write_arz(tmp)
            import io
            import contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = validate(str(tmp), None, golden_path)
            got = keys_of(str(tmp), None)
        finally:
            db.set_field(r, field, old)
            if tmp.exists():
                tmp.unlink()
        ok = rc == want_rc and got == sorted(want_keys) and (
            want_text is None or want_text in buf.getvalue())
        said = [ln.strip() for ln in buf.getvalue().splitlines()
                if want_text and want_text in ln]
        record(label, ok, 'exit %d, hard keys %s%s' % (rc, got, ('\n      printed: ' + said[0])
                                                         if said else ''))

    fk = 'field::%s::skillCooldownTime' % names[_norm(_FLASH)]
    arz_plant('GOLDEN-5: Flash Powder skillCooldownTime 7.0 (approved key, wrong value)',
              _FLASH, 'skillCooldownTime', [7.0], [fk], 1)
    arz_plant('GOLDEN-5: Flash Powder skillCooldownTime 6.0 (the approved value)',
              _FLASH, 'skillCooldownTime', [6.0], [], 0)
    d20, d12, d11 = (names[_norm(_DEMON % t)] for t in (20, 12, 11))
    arz_plant('GOLDEN-11: Darklings tier 20 characterLife 678 -> 705',
              _DEMON % 20, 'characterLife', [705.0], ['petfield::%s::characterLife' % d20], 1)
    arz_plant('GOLDEN-11: Darklings tier 12 skillName3 -> drx_petskill_boom.dbr',
              _DEMON % 12, 'skillName3', [r'records\skills\stealth\drxpet\drx_petskill_boom.dbr'],
              ['petfield::%s::skillName3' % d12], 1)
    arz_plant('GOLDEN-11: Darklings tier 11 skillLevel4 11 -> 10',
              _DEMON % 11, 'skillLevel4', [10], ['petfield::%s::skillLevel4' % d11], 1)
    arz_plant('GOLDEN-11: NAMED_DEFAULT pin (tier 20 handHitDamageMax) prints revert-expected',
              _DEMON % 20, 'handHitDamageMax', [71.0], ['petfield::%s::handHitDamageMax' % d20], 1,
              want_text='A revert on Will\'s word is EXPECTED')
    stalker = names[_norm(_STALKER)]
    s20 = names[_norm(_STALKER_PET % 20)]
    sp = list(db.get_fields(stalker)['spawnObjects'].values)
    bogus = r'records\skills\stealth\drxpet\drx_negtest_dangling_pet.dbr'
    arz_plant('GOLDEN-11: a dangling spawnObjects path is a named line, not a crash',
              _STALKER, 'spawnObjects', sp[:-1] + [bogus],
              ['field::%s::spawnObjects' % stalker, 'petrecord::%s' % s20,
               'petdangling::%s::spawnObjects::%s' % (stalker, bogus)], 1,
              want_text='DANGLING pet path')

    # Text plant: tagSVCTempestNAME changed in a scratch Text.arc
    arc = ArcArchive.from_file(Path(text_path))
    hit_file = None
    for e in arc.entries:
        if not e.name or not e.name.lower().endswith('.txt'):
            continue
        txt = arc.get_text(e.name)
        if txt and 'tagSVCTempestNAME=' in txt:
            arc.set_text(e.name, txt.replace('tagSVCTempestNAME=Tempest',
                                             'tagSVCTempestNAME=Tempest Planted', 1))
            hit_file = e.name
            break
    tarc = tmp_dir / ('golden_negtest_%d.arc' % os.getpid())
    try:
        arc.write(tarc)
        rc = validate(arz_path, str(tarc), golden_path)
        got = keys_of(arz_path, str(tarc))
    finally:
        if tarc.exists():
            tarc.unlink()
    record('GOLDEN-5: tagSVCTempestNAME changed in a scratch Text.arc (%s)' % hit_file,
           rc == 1 and got == ['tag::tagSVCTempestNAME'], 'exit %d, hard keys %s' % (rc, got))

    # a bare string waiver is refused with the named message
    g2 = json.loads(json.dumps(golden))
    k0 = next(iter(g2['owner_approved_overrides']))
    g2['owner_approved_overrides'][k0] = g2['owner_approved_overrides'][k0]['approval']
    gtmp = tmp_dir / ('golden_negtest_%d.json' % os.getpid())
    try:
        gtmp.write_text(json.dumps(g2), encoding='utf-8')
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = validate(arz_path, None, gtmp)
    finally:
        if gtmp.exists():
            gtmp.unlink()
    record('GOLDEN-5: a bare STRING waiver is refused by name', rc == 1
           and 'bare STRING waiver' in buf.getvalue() and repr(k0) in buf.getvalue(),
           'exit %d' % rc)

    # --generate onto an existing golden refuses. The scratch-copy plant runs FIRST, so a
    # regressed refusal is caught on a copy before the default path is ever touched; the
    # default-path plant then guards the tracked golden's md5 (a regression there would
    # overwrite Will's freeze record, so it must fail loudly, never pass silently).
    import hashlib
    import shutil
    gcopy = tmp_dir / ('golden_negtest_copy_%d.json' % os.getpid())
    try:
        shutil.copyfile(GOLDEN_DEFAULT, gcopy)
        md5_c0 = hashlib.md5(gcopy.read_bytes()).hexdigest()
        rc = main(['validate_mastery_golden.py', '--generate', arz_path, text_path,
                   '--out', str(gcopy)])
        md5_c1 = hashlib.md5(gcopy.read_bytes()).hexdigest()
    finally:
        if gcopy.exists():
            gcopy.unlink()
    record('GOLDEN-5: --generate --out <scratch copy of the golden> refuses',
           rc == 2 and md5_c0 == md5_c1, 'exit %d, copy md5 %s -> %s' % (rc, md5_c0, md5_c1))
    if rc != 2 or md5_c0 != md5_c1:
        print('  NEG SKIPPED the default-path --generate plant: the refusal regressed on '
              'the scratch copy, so running it on %s would overwrite the golden' % GOLDEN_DEFAULT)
        results.append(False)
    else:
        md5_0 = hashlib.md5(GOLDEN_DEFAULT.read_bytes()).hexdigest()
        rc = main(['validate_mastery_golden.py', '--generate', arz_path, text_path])
        md5_1 = hashlib.md5(GOLDEN_DEFAULT.read_bytes()).hexdigest()
        if md5_0 != md5_1:
            print('  NEG !!! %s CHANGED during the --generate plant (md5 %s -> %s): restore it '
                  'with git checkout -- tools/occult_hunting_golden.json' % (
                      GOLDEN_DEFAULT, md5_0, md5_1))
        record('GOLDEN-5: --generate onto the default golden path refuses (md5 unchanged)',
               rc == 2 and md5_0 == md5_1, 'exit %d, golden md5 %s -> %s' % (rc, md5_0, md5_1))

    n = sum(results)
    print('GOLDEN NEGTEST RESULT: %s - %d/%d' % ('PASS' if n == len(results) else 'FAIL',
                                                  n, len(results)))
    return 0 if n == len(results) else 1


def main(argv):
    args = [a for a in argv[1:]]
    if not args:
        print(__doc__)
        return 2
    out = GOLDEN_DEFAULT
    golden = GOLDEN_DEFAULT
    if '--out' in args:
        i = args.index('--out')
        out = Path(args[i + 1]); del args[i:i + 2]
    if '--golden' in args:
        i = args.index('--golden')
        golden = Path(args[i + 1]); del args[i:i + 2]
    if args and args[0] == '--negtest':
        if len(args) < 3:
            print("usage: --negtest <arz> <text.arc> [<tmp dir>]")
            return 2
        return negtest(args[1], args[2], args[3] if len(args) > 3 else None, golden)
    if args and args[0] == '--generate':
        if len(args) < 3:
            print("usage: --generate <arz> <text.arc> --out <new json>")
            return 2
        if Path(out).exists():
            # BL-R266-GOLDEN-5: a regenerated golden has an EMPTY owner_approved_overrides,
            # which would silently delete every approval Will gave.
            print(f"REFUSED: --generate will not overwrite {out}: the golden holds Will's "
                  f"approvals (owner_approved_overrides) and is never regenerated. Write a "
                  f"new file with --out <new path> and merge by hand under a ruling.")
            return 2
        snap = capture(args[1], args[2])
        snap.pop('pet_dangling', None)
        out.write_text(json.dumps(snap, indent=2, sort_keys=True) + '\n',
                       encoding='utf-8')
        n_rec = sum(len(m['records']) for m in snap['masteries'].values())
        n_tag = len(snap['tags'] or {})
        print(f"golden written: {out} ({n_rec} records, {n_tag} tags, "
              f"{len(snap['pet_records'])} pet records)")
        return 0
    arz = args[0]
    text = args[1] if len(args) > 1 else None
    return validate(arz, text, golden)


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
