#!/usr/bin/env python3
r"""GATE (R-265 / R-266, build107 WIRING lane; audit LINEAGE-13): every mastery MODIFIER is
wired to the skill it is drawn with, and its effect has something to act on.

THE DEFECT CLASS
----------------
Three skills a player could put points into did nothing from build36 (or the first port) to
build105: Warfare Hamstring (bound to Ancestral Horn), Warfare Lasting Legacy (bound to Slam)
and Nature Sylvan Protection (bound to Earthbind, and no nymph pet carried its pet skill).
Every mastery gate stayed green, because none of them asks which skill a modifier modifies.

THE ENGINE RULE (the only modifier -> parent link; no field on either record names the other)
  A modifier binds to the nearest EARLIER non-modifier skill in its SkillTree's skillNameN
  order. Modifier classes: Skill_Modifier, Skill_ProjectileModifier, SkillSecondary_*.
  Calibration (--base-control, vanilla TQAE database.arz, all 11 mastery trees on the live
  AE panes): 107 of 107 modifiers are drawn in their order-parent's COLUMN on a HIGHER row,
  and the modifier names agree with the derived parent (listed by --base-control). The repo
  relied on the rule since b70 (tools/patches/mastery_sv_alignment.py); this gate measures it.

THE MODEL = tools/gate_mastery_live_panes.py's: records = mod arz OVER base arz; live panes =
the AE HUD skills windows; pane -> tree = the PC skillTreeK whose skillName1 is the pane's
mastery button skill (never by pane index).

THE ARMS
  B1 PIN        each modifier's slot-order parent == the PINNED intended parent
                (tools/mastery_modifier_parents.json, all 11 trees; Occult and Hunting pinned
                exactly as they are, read only). A new unpinned modifier, a pinned modifier gone,
                or a changed parent = FAIL on every pane, golden included (a tree order change
                is never a hand-tuning edit). Regenerate only with a reviewed before/after
                table (--diff), never to make a red build green.
  B2 COLUMN     a drawn modifier sits in its parent's column on a higher row.
  B3 PET_CARRY  a pet modifier's (petSkillName) parent spawns pets (spawnObjects) and every
                resolving pet tier lists that pet skill in a skillNameN (else the modifier has
                nothing to raise). Vanilla's one exception: Arc Discharge (16 of 20 wisps).
                Where a tier carries it: its skillLevelN is 0 when present (vanilla 420 of
                420: the modifier's points drive it), and a pet skill of a class vanilla
                always triggers (PET_TRIGGERED_CLASSES) is named by a specialAttackNSkillName
                on that tier (vanilla: every such tier; an untriggered attack is never cast),
                and that SAME slot N carries specialAttackNChance > 0 (BL-R265-WIRING-5: a
                trigger at chance 0, absent or unreadable never fires).
  B4 DEP_CHAIN  a modifier's in-tree skillDependancy is its own parent or another modifier of
                that same parent (vanilla 0 hits).
  B5 SHARED     no skill record sits in two player trees (vanilla, SV, SVAERA: 0). The trees
                are every skillTree1..12 that malepc01 and femalepc01 name (the 11 mastery
                trees and the quest reward tree), not only the drawn panes. NO exception:
                build110 takes the five Dream records out of the Spirit tree (Will 2026-12-17:
                yes take the five dream skills out of spirit), so a record listed in two trees
                FAILS by name, naming every tree and slot that holds it. The gate encodes no
                theory of which tree owns a shared record.
  B6 PATHS      (vet minor M1, BL-R266-INTEG-5) the PC records' skillTree1..12 (the 11
                mastery trees + the quest reward tree) and each tree's exact SET of skill
                record paths == the PIN (tools/mastery_tree_paths.json). A saved character
                keys its points by skill record path, so a path dropped from a tree, an
                unknown path added, a consistent rename (references repointed: no other gate
                sees it) or a tree moved to another skillTreeN slot = FAIL, naming the tree
                and the path, on every pane, golden included (like B1). Slot ORDER is not
                part of this pin (B1 and the layout gates own it). A deliberate change edits
                the pin under a ruling id (its 'about' and 'ruling_log'), never regenerates
                it to make a red build green.
EXCEPTIONS: a named, pinned list, one debt id per (arm, subject); a COLUMN exception also pins
the cell the button is drawn at today, so it covers that one drawing and no other. An
exception that does not fire is STALE = FAIL. Golden panes 5 (Occult) / 6 (Hunting): B2..B5 findings are reported and
never fail (Will's hand-tuning under the A7 freeze); B1 and B6 fail everywhere.

USAGE
  py tools/gate_mastery_binding.py <mod.arz> <game dir> [--table N]
  py tools/gate_mastery_binding.py --base-control <game dir>
  py tools/gate_mastery_binding.py --control <build105.arz> <game dir>
  py tools/gate_mastery_binding.py --negtest <fixed.arz> <game dir>
  py tools/gate_mastery_binding.py --diff <before.arz> <after.arz> <game dir>
  py tools/gate_mastery_binding.py --generate-pin <reviewed.arz> <game dir>
  py tools/gate_mastery_binding.py --tree-paths <mod.arz> <game dir>     (B6 alone; a report
       for any build, e.g. to prove an older build's tree path sets equal the pin)
exit 0 = PASS, 1 = FAIL, 2 = usage / load error. In the build battery: build_hook().
"""
import copy
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_mastery_live_panes import (Overlay, load_context, pc_trees, live_windows,   # noqa: E402
                                     _first, norm, _ROW_FROM_Y, _COL_FROM_X, MAX_PANES,
                                     GOLDEN_PANES, PC_RECORDS)

PIN_PATH = Path(__file__).resolve().parent / 'mastery_modifier_parents.json'
TREE_PIN_PATH = Path(__file__).resolve().parent / 'mastery_tree_paths.json'
PIN_EVERYWHERE = ('PIN', 'PATHS')     # arms that fail on the golden panes too
# B5 SHARED fails on the golden panes too: a record listed in two PC trees fails by name
# with no exception, even when every tree holding it is golden (vet m1, build110 dream).
FAIL_EVERYWHERE = PIN_EVERYWHERE + ('SHARED',)
_RULING_ID = re.compile(r'^R-\d+')    # BL-R266-INTEG-11 (b): a bare 'R-' is not a ruling id
MOD_CLASSES = ('Skill_Modifier', 'Skill_ProjectileModifier')
ARMS = ('PIN', 'COLUMN', 'PET_CARRY', 'DEP_CHAIN', 'SHARED', 'PATHS')
# B3: pet-skill classes that vanilla AE names in a specialAttackNSkillName on EVERY pet tier
# that carries them under a pet modifier (measured 2026-12-14 over all vanilla pet modifiers:
# 174 tiers, 0 untriggered). Passives, toggles, auras and secondaries run without a trigger.
PET_TRIGGERED_CLASSES = ('Skill_AttackProjectile', 'Skill_AttackProjectileAreaEffect',
                         'Skill_AttackProjectileBurst', 'Skill_AttackSpell', 'Skill_AttackWave',
                         'Skill_AttackWeapon', 'Skill_BuffRadius')

# (arm, subject lower) -> (debt id, why[, (x, y)]). Subject = the modifier record (B1..B4).
# B5 SHARED takes no exception (Will 2026-12-17: yes take the five dream skills out of spirit).
# The optional third item pins a COLUMN exception to the cell the
# button is drawn at: drawn anywhere else, the finding FAILS and the exception goes STALE.
EXCEPTIONS = {
    ('COLUMN', r'records\skills\warfare\drx_ancestralmod.dbr'):
        ('BL-R265-WIRING-1', "Lasting Legacy now modifies Ancestral Horn (R-265/R-266) but stays "
         "drawn at (328,31): the horn is on the top row (628,31), so vanilla's cell (directly "
         "above the horn) does not exist; which top-row cell is Will's call (WIRING-1 question).",
         (328, 31)),
    # build110 dream lane: the two cell-pinned COLUMN exceptions of BL-R266-LAYOUT-1 (the
    # Spirit-pane copies of Chaotic Resonance / Psionic Immolation) and the five B5 SHARED
    # exceptions of BL-R265-WIRING-2 are DELETED: the five Dream records left the Spirit tree
    # and pane (Will 2026-12-17: yes take the five dream skills out of spirit).
}

# Vanilla AE's own exception (--base-control only).
VANILLA_EXCEPTIONS = {
    ('PET_CARRY', r'records\xpack3\skills\allmasteries\storm_stormwisp_petmodifier_arcingchaos.dbr'):
        ('VANILLA', "Arc Discharge: vanilla AE lists its pet skill on 16 of 20 Storm Wisp tiers."),
}


def is_modifier(cls):
    c = str(cls or '')
    return c in MOD_CLASSES or c.startswith('SkillSecondary_')


# --------------------------------------------------------------------------- model
def model(ov):
    """-> list of pane dicts: pn, pane, tree, slots [(i, norm rec, raw rec, class)],
    pos {norm skill: (col, row, x, y)}, parent {norm mod: (slot, norm parent)}."""
    trees = pc_trees(ov)
    out, seen = [], set()
    for win in live_windows(ov):
        wf = ov.fields(win)
        for pn in range(1, MAX_PANES + 1):
            pane = _first(wf.get('skillCtrlPane%d' % pn))
            if not pane or (pn, norm(pane)) in seen:
                continue
            seen.add((pn, norm(pane)))
            pf = ov.fields(pane)
            if not pf:
                continue
            btns = list(pf.get('tabSkillButtons') or [])
            if not btns:
                continue
            tree = trees.get(norm(ov.f1(btns[0], 'skillName') or ''))
            tf = ov.fields(tree) if tree else None
            if not tf:
                continue
            pos = {}
            for b in btns:
                bf = ov.fields(b)
                sn = _first(bf.get('skillName')) if bf else None
                if sn:
                    x, y = _first(bf.get('bitmapPositionX')), _first(bf.get('bitmapPositionY'))
                    pos.setdefault(norm(sn), (_COL_FROM_X.get(x), _ROW_FROM_Y.get(y), x, y))
            slots = sorted((int(k[9:]), norm(_first(v)), _first(v), ov.f1(_first(v), 'Class'))
                           for k, v in tf.items()
                           if k.startswith('skillName') and k[9:].isdigit() and v
                           and str(_first(v)).strip())
            parent, cur = {}, None
            for i, s, _raw, cls in slots:
                if is_modifier(cls):
                    parent[s] = cur
                else:
                    cur = (i, s)
            out.append(dict(pn=pn, pane=pane, tree=tree, ntree=norm(tree), slots=slots,
                            pos=pos, parent=parent))
    return out


def derived_parents(panes):
    """{norm tree: {norm modifier: norm parent or ''}} over the live mastery trees."""
    out = {}
    for p in panes:
        out.setdefault(p['ntree'], {}).update(
            {m: (par[1] if par else '') for m, par in p['parent'].items()})
    return out


def load_pin(path=PIN_PATH):
    if not Path(path).is_file():
        raise SystemExit('gate_mastery_binding: pinned parent table missing: %s' % path)
    try:
        d = json.loads(Path(path).read_text(encoding='utf-8'))
        out = {}
        for tree, mod, par in d['bindings']:
            out.setdefault(norm(tree), {})[norm(mod)] = norm(par) if par else ''
    except (json.JSONDecodeError, KeyError, AttributeError, TypeError, ValueError) as e:
        raise SystemExit('gate_mastery_binding: RED [PIN] %s is malformed (%s: %s); the B1 '
                         'pinned parent table needs bindings [[tree, modifier, parent], ...]'
                         % (path, type(e).__name__, e))
    return out


def load_tree_pin(path=TREE_PIN_PATH):
    """-> {pc slot: (norm tree, frozenset of norm skill paths)} from the B6 pin. Every
    ruling_log entry must name a ruling id: the pin changes only under a ruling."""
    if not Path(path).is_file():
        raise SystemExit('gate_mastery_binding: pinned tree path table missing: %s' % path)
    # BL-R266-INTEG-11 (a): a malformed pin is a NAMED RED, never a traceback.
    try:
        d = json.loads(Path(path).read_text(encoding='utf-8'))
        log = d.get('ruling_log') or []
        bad = [e for e in log if not _RULING_ID.match(str(e.get('ruling', '')))]
        if not log or bad:
            raise SystemExit('gate_mastery_binding: RED [PATHS PIN] %s ruling_log is empty or has '
                             'an entry with no ruling id (R- followed by digits; got %s); the tree '
                             'path pin changes only under a ruling'
                             % (path, ', '.join(repr(e.get('ruling')) for e in bad) or 'no entry'))
        out = {}
        for t in d['trees']:
            out[int(t['pc_slot'])] = (norm(t['tree']), frozenset(norm(x) for x in t['skills']))
    except json.JSONDecodeError as e:
        raise SystemExit('gate_mastery_binding: RED [PATHS PIN] %s is not valid JSON (%s); the '
                         'B6 tree path pin cannot be read' % (path, e))
    except KeyError as e:
        raise SystemExit('gate_mastery_binding: RED [PATHS PIN] %s is missing the key %s; the '
                         'B6 tree path pin needs ruling_log and trees[pc_slot, tree, skills]'
                         % (path, e))
    except (AttributeError, TypeError, ValueError) as e:
        raise SystemExit('gate_mastery_binding: RED [PATHS PIN] %s has a malformed entry (%s: '
                         '%s); the B6 tree path pin cannot be read' % (path, type(e).__name__, e))
    return out


def tree_paths(ov):
    """-> ({pc slot: (norm tree, frozenset of norm skill paths)}, [disagreement messages])
    over skillTree1..12 of both PC records."""
    per_pc, msgs = [], []
    for pc in PC_RECORDS:
        m = {}
        for i in range(1, 13):
            t = ov.f1(pc, 'skillTree%d' % i)
            if not t or not str(t).strip():
                continue
            tf = ov.fields(t) or {}
            m[i] = (norm(t), frozenset(norm(_first(v)) for k, v in tf.items()
                                       if k.startswith('skillName') and k[9:].isdigit() and v
                                       and str(_first(v)).strip()))
        per_pc.append(m)
    if per_pc[0] != per_pc[1]:
        # BL-R266-INTEG-11 (c): name every differing skillTreeN slot
        diff_slots = sorted(i for i in set(per_pc[0]) | set(per_pc[1])
                            if per_pc[0].get(i) != per_pc[1].get(i))
        msgs.append('%s and %s carry different skill trees or tree path sets at %s'
                    % (_tail(PC_RECORDS[0]), _tail(PC_RECORDS[1]),
                       ', '.join('skillTree%d (%s vs %s)'
                                 % (i, _tail(per_pc[0][i][0]) if i in per_pc[0] else 'absent',
                                    _tail(per_pc[1][i][0]) if i in per_pc[1] else 'absent')
                                 for i in diff_slots)))
    return per_pc[0], msgs


TREE_PIN_RULE = ('a deliberate change edits tools/mastery_tree_paths.json under a ruling id '
                 '(ruling_log); never regenerate the pin to make a red build green')


def run_paths(ov, tree_pin, pn_of):
    """B6 PATHS: the live PC tree path sets against the pin. -> [Finding]."""
    F = []
    got, msgs = tree_paths(ov)
    for msg in msgs:
        F.append(Finding('PATHS', 0, PC_RECORDS[1], msg))
    pin_slot = {t: i for i, (t, _s) in tree_pin.items()}
    for i, (t, paths) in sorted(got.items()):
        pn = pn_of.get(t, 0)
        if t not in pin_slot:
            F.append(Finding('PATHS', pn, t, 'skillTree%d %s is not a pinned tree (%s)'
                             % (i, _tail(t), TREE_PIN_RULE)))
            continue
        if pin_slot[t] != i:
            F.append(Finding('PATHS', pn, t, 'tree %s sits at skillTree%d, pinned at skillTree%d '
                             '(%s)' % (_tail(t), i, pin_slot[t], TREE_PIN_RULE)))
        want = tree_pin[pin_slot[t]][1]
        gone, new = sorted(want - paths), sorted(paths - want)
        hint = (' - possible RENAME (gone: %s; new: %s)' % (', '.join(_tail(x) for x in gone),
                                                          ', '.join(_tail(x) for x in new))
                if gone and new else '')
        for x in gone:
            F.append(Finding('PATHS', pn, x, 'skillTree%d %s: pinned skill path %s is GONE from '
                             'the tree; a saved character with points in it would strand them%s '
                             '(%s)' % (i, _tail(t), x, hint, TREE_PIN_RULE)))
        for x in new:
            F.append(Finding('PATHS', pn, x, 'skillTree%d %s: unknown skill path %s is in the '
                             'tree (not pinned)%s (%s)' % (i, _tail(t), x, hint, TREE_PIN_RULE)))
    live = {t for t, _s in got.values()}
    for i, (t, _s) in sorted(tree_pin.items()):
        if t not in live:
            F.append(Finding('PATHS', 0, t, 'pinned tree %s (skillTree%d) is not on the PC '
                             'records (%s)' % (_tail(t), i, TREE_PIN_RULE)))
    # BL-R266-INTEG-11 (d): every pinned path (tree and skill) resolves to a record in the
    # mod-over-base database. gate_unlock_alignment only checks the skillName of DRAWN buttons,
    # so an undrawn tree slot (the quest reward tree has no pane) was covered by no gate.
    for i, (t, skills) in sorted(tree_pin.items()):
        pn = pn_of.get(t, 0)
        for x in [t] + sorted(skills):
            if ov.fields(x) is None:
                F.append(Finding('PATHS', pn, x, 'skillTree%d %s: pinned path %s does not '
                                 'resolve to a record (a DANGLING pin entry; register it, never '
                                 'edit it silently)' % (i, _tail(t), x)))
    return F


# --------------------------------------------------------------------------- arms
class Finding:
    __slots__ = ('arm', 'pn', 'subject', 'msg', 'cell')

    def __init__(self, arm, pn, subject, msg, cell=None):
        self.arm, self.pn, self.subject, self.msg = arm, pn, norm(subject), msg
        self.cell = cell     # (x, y) of the drawn modifier, COLUMN findings only

    def key(self):
        return (self.arm, self.subject)


def _tail(s):
    return str(s).rsplit('\\', 1)[-1]


def _chance_pos(vals):
    """True when a specialAttackNChance field value is a number above 0 (absent, empty or
    unreadable counts as not firing)."""
    v = _first(vals)
    try:
        return v not in (None, '') and float(v) > 0
    except (TypeError, ValueError):
        return False


def run(ov, pin=None, tree_pin=None):
    panes = model(ov)
    F = []
    # B6 PATHS (checked first: a renamed or dropped path is the save-stranding class)
    if tree_pin is not None:
        F.extend(run_paths(ov, tree_pin, {p['ntree']: p['pn'] for p in panes}))
    # B1 PIN
    if pin is not None:
        got = derived_parents(panes)
        pn_of = {p['ntree']: p['pn'] for p in panes}
        for tree, mods in got.items():
            want = pin.get(tree)
            if want is None:
                F.append(Finding('PIN', pn_of[tree], tree, 'tree %s is not pinned' % tree))
                continue
            for m, par in mods.items():
                if m not in want:
                    F.append(Finding('PIN', pn_of[tree], m, '%s: new modifier %s (binds to %s) '
                                     'is not pinned' % (_tail(tree), _tail(m), _tail(par))))
                elif want[m] != par:
                    F.append(Finding('PIN', pn_of[tree], m, '%s: %s binds to %s, pinned parent '
                                     'is %s' % (_tail(tree), _tail(m), _tail(par) or '(none)',
                                                _tail(want[m]))))
            for m in want:
                if m not in mods:
                    F.append(Finding('PIN', pn_of[tree], m, '%s: pinned modifier %s is no longer '
                                     'a modifier of this tree' % (_tail(tree), _tail(m))))
        for tree in pin:
            if tree not in got:
                F.append(Finding('PIN', 0, tree, 'pinned tree %s is not a live mastery tree'
                                 % tree))
    # B2..B4 per pane
    for p in panes:
        pn, pos = p['pn'], p['pos']
        slot_of = {s: i for i, s, _r, _c in p['slots']}
        for i, m, raw, cls in p['slots']:
            if m not in p['parent']:
                continue
            par = p['parent'][m]
            pm = pos.get(m)
            if par is None:
                F.append(Finding('COLUMN', pn, m, 'slot %d %s has no earlier non-modifier slot'
                                 % (i, _tail(m))))
                continue
            pp = pos.get(par[1])
            # B2 COLUMN
            if pm is not None:
                if pp is None:
                    F.append(Finding('COLUMN', pn, m, 'slot %d %s is drawn at (%s,%s) but its '
                                     'parent %s (slot %d) is not drawn'
                                     % (i, _tail(m), pm[2], pm[3], _tail(par[1]), par[0]),
                                     (pm[2], pm[3])))
                elif pm[0] != pp[0] or pm[0] is None or (pm[1] or 0) <= (pp[1] or 0):
                    F.append(Finding('COLUMN', pn, m, 'slot %d %s drawn at (%s,%s) c%s r%s, but it '
                                     'modifies slot %d %s drawn at (%s,%s) c%s r%s (vanilla: same '
                                     'column, higher row)'
                                     % (i, _tail(m), pm[2], pm[3], pm[0], pm[1], par[0],
                                        _tail(par[1]), pp[2], pp[3], pp[0], pp[1]),
                                     (pm[2], pm[3])))
            mf = ov.fields(raw) or {}
            # B3 PET_CARRY
            ps = _first(mf.get('petSkillName'))
            if ps:
                pets = []
                for r in (ov.fields(par[1]) or {}).get('spawnObjects') or []:
                    if r and norm(r) not in pets:
                        pets.append(norm(r))
                if not pets:
                    F.append(Finding('PET_CARRY', pn, m, '%s raises pet skill %s, but its parent '
                                     '%s (slot %d) spawns no pets' % (_tail(m), _tail(ps),
                                                                      _tail(par[1]), par[0])))
                else:
                    miss, n = [], 0
                    lvl, untrig, zero = [], [], []
                    pcls = str(ov.f1(ps, 'Class') or '')
                    for pet in pets:
                        pf = ov.fields(pet)
                        if pf is None:
                            continue
                        n += 1
                        ks = [k[9:] for k, v in pf.items() if k.startswith('skillName')
                              and k[9:].isdigit() and v and norm(_first(v)) == norm(ps)]
                        if not ks:
                            miss.append(_tail(pet))
                            continue
                        for j in ks:
                            lv = _first(pf.get('skillLevel' + j))
                            try:
                                nz = lv not in (None, '') and float(lv) != 0
                            except (TypeError, ValueError):
                                nz = True
                            if nz:
                                lvl.append('%s skillLevel%s=%s' % (_tail(pet), j, lv))
                        if pcls in PET_TRIGGERED_CLASSES:
                            # BL-R265-WIRING-5: the trigger counts only when the SAME slot N
                            # fires: specialAttackNChance > 0 (a slot at chance 0 never casts).
                            trig = [k[13:-9] for k, v in pf.items()
                                    if k.startswith('specialAttack') and k.endswith('SkillName')
                                    and v and norm(_first(v)) == norm(ps)]
                            if not trig:
                                untrig.append(_tail(pet))
                            elif not any(_chance_pos(pf.get('specialAttack%sChance' % j))
                                         for j in trig):
                                zero.append('%s %s' % (_tail(pet), ', '.join(
                                    'specialAttack%sChance=%s'
                                    % (j, _first(pf.get('specialAttack%sChance' % j)))
                                    for j in sorted(trig))))
                    if miss:
                        F.append(Finding('PET_CARRY', pn, m, '%s raises pet skill %s, but %d of %d '
                                         'pet tiers of %s do not list it (%s)'
                                         % (_tail(m), _tail(ps), len(miss), n, _tail(par[1]),
                                            ', '.join(miss[:4]) + (' ...' if len(miss) > 4 else ''))))
                    if lvl:
                        F.append(Finding('PET_CARRY', pn, m, '%s raises pet skill %s, but %d pet '
                                         'tier slot(s) of %s carry it at a nonzero own level '
                                         '(vanilla: 0, the modifier points drive it): %s'
                                         % (_tail(m), _tail(ps), len(lvl), _tail(par[1]),
                                            ', '.join(lvl[:4]) + (' ...' if len(lvl) > 4 else ''))))
                    if untrig:
                        F.append(Finding('PET_CARRY', pn, m, '%s raises pet skill %s (%s), but %d of '
                                         '%d pet tiers of %s carry it with no '
                                         'specialAttackNSkillName trigger, so the pet never casts '
                                         'it (%s)' % (_tail(m), _tail(ps), pcls, len(untrig), n,
                                                      _tail(par[1]), ', '.join(untrig[:4])
                                                      + (' ...' if len(untrig) > 4 else ''))))
                    if zero:
                        F.append(Finding('PET_CARRY', pn, m, '%s raises pet skill %s (%s), but %d of '
                                         '%d pet tiers of %s trigger it only from a '
                                         'specialAttackN slot whose specialAttackNChance is not '
                                         'above 0, so the pet never casts it (%s)'
                                         % (_tail(m), _tail(ps), pcls, len(zero), n,
                                            _tail(par[1]), '; '.join(zero[:4])
                                            + (' ...' if len(zero) > 4 else ''))))
            # B4 DEP_CHAIN
            dep = norm(_first(mf.get('skillDependancy')) or '')
            if dep and dep in slot_of:
                dpar = p['parent'].get(dep)
                if not (dep == par[1] or (dpar is not None and dpar[1] == par[1])):
                    F.append(Finding('DEP_CHAIN', pn, m, '%s (modifies %s) requires %s (slot %d), '
                                     'which is outside its chain'
                                     % (_tail(m), _tail(par[1]), _tail(dep), slot_of[dep])))
    # B5 SHARED: over every tree the PC records name (skillTree1..12 of malepc01 and
    # femalepc01), drawn or not; a tree with no live pane reports as pane 0. No exception.
    pn_of = {p['ntree']: p['pn'] for p in panes}
    where = defaultdict(dict)          # norm record -> {norm tree: (pane, skillTreeK, slot)}
    for pc in PC_RECORDS:
        for k in range(1, 13):
            t = ov.f1(pc, 'skillTree%d' % k)
            if not t or not str(t).strip():
                continue
            nt = norm(t)
            for key, v in (ov.fields(t) or {}).items():
                if key.startswith('skillName') and key[9:].isdigit() and v \
                        and str(_first(v)).strip():
                    where[norm(_first(v))].setdefault(nt, (pn_of.get(nt, 0), k, int(key[9:])))
    for s, held in sorted(where.items()):
        if len(held) > 1:
            lst = sorted((pn, k, t, i) for t, (pn, k, i) in held.items())
            pns = sorted({pn for pn, _k, _t, _i in lst})
            golden_only = all(pn in GOLDEN_PANES for pn in pns)
            F.append(Finding('SHARED', pns[0] if golden_only else min(
                pn for pn in pns if pn not in GOLDEN_PANES), s,
                '%s sits in %d player trees: %s (a record may be listed in ONE tree only)'
                % (s, len(lst), ', '.join('skillTree%d %s slot %d (pane %d)'
                                          % (k, _tail(t), i, pn) for pn, k, t, i in lst))))
    return F, panes


def classify(findings, exceptions):
    failing, reported, excepted, fired = [], [], [], set()
    for f in findings:
        e = exceptions.get(f.key())
        if e is not None and (len(e) < 3 or e[2] == f.cell):
            fired.add(f.key())
            excepted.append(f)
        elif f.arm not in FAIL_EVERYWHERE and f.pn in GOLDEN_PANES:
            reported.append(f)
        else:
            failing.append(f)
    stale = [k for k in exceptions if k not in fired]
    return failing, reported, excepted, stale


def report(findings, exceptions, label):
    failing, reported, excepted, stale = classify(findings, exceptions)
    print('=' * 78)
    print('MASTERY BINDING GATE (R-265/R-266) - %s' % label)
    for f in sorted(failing, key=lambda f: (f.pn, f.arm, f.subject)):
        print('  FAIL  pane %-2d [%s] %s' % (f.pn, f.arm, f.msg))
    for f in sorted(excepted, key=lambda f: (f.pn, f.arm)):
        d, why = exceptions[f.key()][:2]
        print('  EXCEPTED pane %-2d [%s] %s -> %s: %s' % (f.pn, f.arm, f.msg, d, why))
    for f in sorted(reported, key=lambda f: (f.pn, f.arm)):
        print('  GOLDEN-REPORT (%s) pane %-2d [%s] %s' % (GOLDEN_PANES[f.pn], f.pn, f.arm, f.msg))
    for k in stale:
        print('  FAIL  [STALE_EXCEPTION] %s %s no longer fires%s - remove it and close %s'
              % (k[0], k[1], ' at its pinned cell %s' % (exceptions[k][2],)
                 if len(exceptions[k]) > 2 else '', exceptions[k][0]))
    ok = not failing and not stale
    print('RESULT: %s - %d failing, %d excepted, %d golden reported, %d stale'
          % ('PASS' if ok else 'FAIL', len(failing), len(excepted), len(reported), len(stale)))
    return (0 if ok else 1), failing, stale


def binding_rows(panes):
    rows = []
    for p in sorted(panes, key=lambda p: p['pn']):
        for i, m, raw, cls in p['slots']:
            if m in p['parent']:
                par = p['parent'][m]
                rows.append((p['pn'], p['ntree'], i, m, par[0] if par else None,
                             par[1] if par else ''))
    return rows


def print_table(panes, pn):
    for p in panes:
        if p['pn'] != pn:
            continue
        print('\n  BINDING TABLE pane %d %s: slot record class | drawn | modifies' % (pn, p['tree']))
        for i, s, raw, cls in p['slots']:
            pos = p['pos'].get(s)
            cell = '(%s,%s) c%s r%s' % (pos[2], pos[3], pos[0], pos[1]) if pos else 'not drawn'
            par = p['parent'].get(s, 'base')
            pt = '-' if par == 'base' else ('%d %s' % (par[0], _tail(par[1])) if par else '(none)')
            print('   %2d %-44s %-32s %-20s %s' % (i, _tail(s), cls, cell, pt))


# --------------------------------------------------------------------------- entry points
def validate(arz_path, game_dir, base_arz=None, table=None, exceptions=None, label=None,
             pin_path=PIN_PATH, tree_pin_path=TREE_PIN_PATH):
    ov = load_context(arz_path, game_dir, base_arz=base_arz)
    F, panes = run(ov, load_pin(pin_path), load_tree_pin(tree_pin_path))
    rc, _, _ = report(F, EXCEPTIONS if exceptions is None else exceptions, label or str(arz_path))
    for pn in (table or []):
        print_table(panes, pn)
    sys.stdout.flush()
    return rc


def build_hook(output_path, base_path, game_dir, gate_unavailable):
    """The build battery's one-line hook: run on the written arz, raise SystemExit on FAIL;
    report unavailable (never PASS) without the base arz."""
    if not (game_dir and Path(game_dir).is_dir() and base_path):
        gate_unavailable('R-265 mastery binding',
                         'needs the base-game database.arz (argv[5]) and its game dir',
                         'pass the base-game database.arz as argv[5]')
        return
    if validate(str(output_path), str(game_dir), base_arz=str(base_path)) != 0:
        raise SystemExit("R-265 mastery binding gate FAILED on the written .arz; a modifier is "
                         "bound by tree order to a skill it is not drawn with, its pets do not "
                         "carry its pet skill, a tree order moved, or a tree's skill path set "
                         "changed (B6: %s; see tools/gate_mastery_binding.py)" % TREE_PIN_RULE)


def base_control(game_dir):
    ov = load_context(None, game_dir)
    F, panes = run(ov, None)
    rc, _, _ = report(F, VANILLA_EXCEPTIONS, 'BASE CONTROL vanilla TQAE (B2..B5, no pin)')
    n = sum(len(p['parent']) for p in panes)
    agree, other = 0, []
    for p in panes:
        for m, par in p['parent'].items():
            mt, pt = _tail(m).lower(), _tail(par[1]).lower() if par else ''
            stem = mt.split('_', 1)[0]
            if pt.startswith(stem) or stem.startswith(pt[:-4]):
                agree += 1
            else:
                other.append('%s -> %s' % (_tail(m), _tail(par[1]) if par else '(none)'))
    print('LINEAGE: %d of %d vanilla modifiers share their name stem with the derived parent; '
          'the rest, by eye:' % (agree, n))
    for o in other:
        print('   ', o)
    print('BASE-CONTROL RESULT: %s (%d modifiers over %d live trees)'
          % ('PASS - vanilla is GREEN' if rc == 0 else 'FAIL - the rule is wrong', n, len(panes)))
    return rc


# build105 `8317da99`: the three dead skills, splash's lock and Hamstring's cross-chain lock.
# B6 PATHS added nothing here until build110: build105's 12 tree path sets and skillTree slots
# equalled the pin (measured 2026-12-15); since the build110 dream lane the pin's Spirit tree
# lacks the five Dream paths build105 still lists there (pinned below).
CONTROL_SIGNATURE = {
    ('PIN', r'records\skills\warfare\drxhamstring.dbr'),
    ('PIN', r'records\skills\warfare\drx_ancestralmod.dbr'),
    ('PIN', r'records\skills\nature\drx_nymph_petmodifier_rootwave.dbr'),
    ('COLUMN', r'records\skills\warfare\drxhamstring.dbr'),
    ('COLUMN', r'records\skills\nature\drx_nymph_petmodifier_rootwave.dbr'),
    ('PET_CARRY', r'records\skills\nature\drx_nymph_petmodifier_rootwave.dbr'),
    ('DEP_CHAIN', r'records\skills\warfare\drxhamstring.dbr'),
    ('DEP_CHAIN', r'records\xpack4\skills\neidan\splash.dbr'),
    ('STALE', r'records\skills\warfare\drx_ancestralmod.dbr'),
    # build107 integration: build105 draws Ravages of Time / Necrosis in column 4 (b77; the
    # layout lane's LAYOUT-1 finding, no longer excepted).
    ('COLUMN', r'records\skills\spirit\drxdeathchillaura_ravagesoftime.dbr'),
    ('COLUMN', r'records\skills\spirit\drxdeathchillaura_necrosis.dbr'),
    # build110 dream lane: build105 lists the five Dream records in the Spirit tree too, and
    # B5 SHARED has no exception any more (Will 2026-12-17: yes take the five dream skills out
    # of spirit), so all five FAIL there. (The two STALE LAYOUT-1 COLUMN exceptions are gone.)
    # The B6 pin no longer lists them in the Spirit tree (PATHS, five unknown paths) and the
    # B1 pin no longer binds the three Dream modifiers in the Spirit tree (PIN, three).
    ('SHARED', r'records\xpack\skills\dream\drxsandsofsleep.dbr'),
    ('SHARED', r'records\xpack\skills\dream\drxsandsofsleep_troubleddreams.dbr'),
    ('SHARED', r'records\xpack\skills\dream\drxdistortionwave.dbr'),
    ('SHARED', r'records\xpack\skills\dream\drxdistortionwave_chaoticresonance.dbr'),
    ('SHARED', r'records\xpack\skills\dream\drxdistortionwave_psionicimmolation.dbr'),
    ('PATHS', r'records\xpack\skills\dream\drxsandsofsleep.dbr'),
    ('PATHS', r'records\xpack\skills\dream\drxsandsofsleep_troubleddreams.dbr'),
    ('PATHS', r'records\xpack\skills\dream\drxdistortionwave.dbr'),
    ('PATHS', r'records\xpack\skills\dream\drxdistortionwave_chaoticresonance.dbr'),
    ('PATHS', r'records\xpack\skills\dream\drxdistortionwave_psionicimmolation.dbr'),
    ('PIN', r'records\xpack\skills\dream\drxsandsofsleep_troubleddreams.dbr'),
    ('PIN', r'records\xpack\skills\dream\drxdistortionwave_chaoticresonance.dbr'),
    ('PIN', r'records\xpack\skills\dream\drxdistortionwave_psionicimmolation.dbr'),
}


def control(arz_path, game_dir):
    ov = load_context(arz_path, game_dir)
    F, panes = run(ov, load_pin(), load_tree_pin())
    rc, failing, stale = report(F, EXCEPTIONS, 'CONTROL (build105) %s' % arz_path)
    got = {f.key() for f in failing} | {('STALE', k[1]) for k in stale}
    for s in sorted(CONTROL_SIGNATURE - got):
        print('  MISSING from gate output:', s)
    for s in sorted(got - CONTROL_SIGNATURE):
        print('  UNEXPECTED in gate output:', s)
    ok = rc == 1 and got == CONTROL_SIGNATURE
    print('CONTROL RESULT: %s' % ('PASS - RED with exactly the pinned build105 signature (%d)'
                                  % len(CONTROL_SIGNATURE) if ok else 'FAIL'))
    return 0 if ok else 1


def diff(before_arz, after_arz, game_dir):
    """Before/after binding table over every modifier of the 11 live trees; prints the rows
    whose parent changed. exit 0 always (a report)."""
    base = load_context(None, game_dir).layers[-1][1]
    rows = {}
    for lab, arz in (('before', before_arz), ('after', after_arz)):
        ov = load_context(arz, game_dir, base_db=base)
        for pn, tree, i, m, pi, par in binding_rows(model(ov)):
            rows.setdefault((tree, m), {})[lab] = (pn, i, pi, par)
    changed = 0
    print('BINDING DIFF %s -> %s: %d (tree, modifier) rows' % (before_arz, after_arz, len(rows)))
    print('  pane | modifier | before: slot -> parent slot parent | after: slot -> parent slot '
          'parent | SAME/CHANGED')
    for k in sorted(rows, key=lambda k: (rows[k].get('after', rows[k].get('before'))[0],
                                         rows[k].get('after', rows[k].get('before'))[1])):
        b, a = rows[k].get('before'), rows[k].get('after')
        same = b is not None and a is not None and b[3] == a[3]
        changed += 0 if same else 1
        fmt = lambda r: ('%2d -> %2s %s' % (r[1], r[2], _tail(r[3]))) if r else 'ABSENT'
        print('  %2s | %-44s | %-48s | %-48s | %s'
              % ((a or b)[0], _tail(k[1]), fmt(b), fmt(a), 'SAME' if same else 'CHANGED'))
    print('BINDING DIFF: %d of %d modifier parents changed' % (changed, len(rows)))
    return 0


def tree_paths_report(arz_path, game_dir):
    """B6 alone on any build (no other arm). exit 0 = the build's tree path sets equal the pin."""
    ov = load_context(arz_path, game_dir)
    F = run_paths(ov, load_tree_pin(), {p['ntree']: p['pn'] for p in model(ov)})
    got, _ = tree_paths(ov)
    for f in F:
        print('  FAIL  pane %-2d [PATHS] %s' % (f.pn, f.msg))
    print('TREE PATHS %s: %d trees, %d skill paths -> %s (%d findings)'
          % (arz_path, len(got), sum(len(s) for _t, s in got.values()),
             'EQUAL TO THE PIN' if not F else 'DIFFERS FROM THE PIN', len(F)))
    return 0 if not F else 1


def generate_pin(arz_path, game_dir, path=PIN_PATH):
    ov = load_context(arz_path, game_dir)
    got = derived_parents(model(ov))
    rows = sorted([t, m, p] for t, mods in got.items() for m, p in mods.items())
    Path(path).write_text(json.dumps({
        'about': 'R-265/R-266 pinned modifier -> parent bindings (tools/gate_mastery_binding.py '
                 'B1). Derived by SkillTree order from the build107 wiring-lane arz after a '
                 'reviewed before/after table vs build105 (exactly 3 rows differ: Hamstring -> '
                 'Onslaught, Lasting Legacy -> Ancestral Horn, Sylvan Protection -> Sylvan Nymph). '
                 'Occult and Hunting rows are pinned as they are (read only). Never regenerate '
                 'to make a red build green.',
        'bindings': rows}, indent=1) + '\n', encoding='utf-8')
    print('wrote %s (%d bindings over %d trees)' % (path, len(rows), len(got)))
    return 0


def negtest(arz_path, game_dir):
    ov = load_context(arz_path, game_dir)
    pin = load_pin()
    tpin = load_tree_pin()
    WAR = r'records\skills\warfare\drxwarfareskilltree.dbr'
    NAT = r'records\skills\nature\drxnatureskilltree.dbr'
    DEF = r'records\skills\defensive\drxdefensiveskilltree.dbr'
    OCC = r'records\skills\stealth\drxstealthskilltree.dbr'
    HAM_BTN = r'records\ingameui\player skills\mastery 1\skill25.dbr'
    NYMPH07 = r'records\skills\nature\pet\sylvannymph_07.dbr'
    SPLASH = r'records\xpack4\skills\neidan\splash.dbr'
    HAM = r'records\skills\warfare\drxhamstring.dbr'
    LL = r'records\skills\warfare\drx_ancestralmod.dbr'
    LL_BTN = r'records\ingameui\player skills\mastery 1\skill28.dbr'
    RW = r'records\skills\nature\drx_nymph_petmodifier_rootwave.dbr'
    RWP = r'records\skills\nature\drx_nymph_petskill_rootwave.dbr'
    NYMPH20 = r'records\skills\nature\pet\sylvannymph_20.dbr'
    WARHORN = r'records\skills\warfare\drxwarhorn.dbr'
    WARHORN2 = r'records\skills\warfare\drxwarhorn_renamed.dbr'
    QRT = r'records\quests\rewards\questrewardskilltree.dbr'
    UNKNOWN = r'records\skills\nature\drx_negtest_unknown.dbr'
    SPI = r'records\skills\spirit\drxspiritskilltree.dbr'
    SANDS = r'records\xpack\skills\dream\drxsandsofsleep.dbr'

    def pf(rec):
        f = ov.fields(rec)
        if f is None:
            raise SystemExit('negtest: %s does not resolve' % rec)
        return copy.deepcopy(f)

    def names(tf):
        return {int(k[9:]): _first(v) for k, v in tf.items()
                if k.startswith('skillName') and k[9:].isdigit() and v and _first(v)}

    def m_order(tree, order):
        """re-write the given tree slots in the given record-tail order (the build105 order)."""
        def m(p):
            f = p.setdefault(norm(tree), pf(tree))
            by_tail = {_tail(v).lower(): v for v in names(f).values()}
            for i, t in sorted(order.items()):
                f['skillName%d' % i] = [by_tail[t]]
        return m

    def m_field(rec, field, val):
        def m(p):
            f = p.setdefault(norm(rec), pf(rec))
            if val is None:
                f.pop(field, None)
            else:
                f[field] = [val]
        return m

    def m_untrigger(p):  # every nymph tier keeps the root wave but loses its trigger
        for t in range(1, 21):
            NY = r'records\skills\nature\pet\sylvannymph_%02d.dbr' % t
            f = p.setdefault(norm(NY), pf(NY))
            for k in [k for k, v in f.items() if k.startswith('specialAttack')
                      and k.endswith('SkillName') and v and norm(_first(v)) == norm(RWP)]:
                f.pop(k)

    def m_ocount(p):     # Occult: move the last modifier one slot up past its parent (swap)
        f = p.setdefault(norm(OCC), pf(OCC))
        nm = names(f)
        for i in sorted(nm, reverse=True):
            if is_modifier(ov.f1(nm[i], 'Class')) and i - 1 in nm and \
                    not is_modifier(ov.f1(nm[i - 1], 'Class')):
                f['skillName%d' % i], f['skillName%d' % (i - 1)] = [nm[i - 1]], [nm[i]]
                return
        raise SystemExit('negtest: no Occult modifier directly after its parent')

    def m_rename(tree, old, new):
        """B6: a CONSISTENT rename (the vet's rename_warhorn): the record moves to a new path
        and every reference the gates read is repointed (tree slot, the pane's buttons, any
        skillDependancy in the tree), so only the path set changes."""
        def m(p):
            f = p.setdefault(norm(tree), pf(tree))
            for k, v in names(f).items():
                if norm(v) == norm(old):
                    f['skillName%d' % k] = [new]
            p[norm(new)] = pf(old)
            p[norm(old)] = None
            for pane in model(ov):
                for b in list((ov.fields(pane['pane']) or {}).get('tabSkillButtons') or []):
                    if norm(ov.f1(b, 'skillName') or '') == norm(old):
                        bf = p.setdefault(norm(b), pf(b))
                        bf['skillName'] = [new]
            for v in names(ov.fields(tree)).values():
                if norm(v) != norm(old) and norm(ov.f1(v, 'skillDependancy') or '') == norm(old):
                    sf = p.setdefault(norm(v), pf(v))
                    sf['skillDependancy'] = [new]
        return m

    def m_drop(tree, rec):
        """B6: the tree slot holding rec is emptied (the record itself still exists)."""
        def m(p):
            f = p.setdefault(norm(tree), pf(tree))
            for k, v in names(f).items():
                if norm(v) == norm(rec):
                    f.pop('skillName%d' % k)
        return m

    def m_drop_last(tree):
        def m(p):
            f = p.setdefault(norm(tree), pf(tree))
            f.pop('skillName%d' % max(names(f)))
        return m

    def m_add_unknown(p):   # a new record (a copy of the mastery skill) appended to Nature
        f = p.setdefault(norm(NAT), pf(NAT))
        nm = names(f)
        f['skillName%d' % (max(nm) + 1)] = [UNKNOWN]
        p[norm(UNKNOWN)] = pf(nm[1])

    def m_swap_slots(p):    # Nature and Spirit swap skillTreeN slots on both PCs
        for pc in PC_RECORDS:
            f = p.setdefault(norm(pc), pf(pc))
            f['skillTree7'], f['skillTree8'] = f['skillTree8'], f['skillTree7']

    # build105 Warfare order of slots 15..29 and Nature order of slots 21..27
    W105 = {15: 'drxwarhorn.dbr', 16: 'drxbattlerage.dbr', 17: 'drxbattlerage_crushingblow.dbr',
            18: 'drxbattlerage_counterattack.dbr', 19: 'drxbattlestandard.dbr',
            20: 'drxbattlestandard_petmodifier_glory.dbr',
            21: 'drxbattlestandard_petmodifier_triumph.dbr', 22: 'drxonslaught_hamstring.dbr',
            23: 'drxwarhorn_doomhorn.dbr', 24: 'drxweapontraining.dbr',
            25: 'drxancestralhorn.dbr', 26: 'drxhamstring.dbr', 27: 'drx_clubslam.dbr',
            28: 'drx_clubslam_fissure.dbr', 29: 'drx_ancestralmod.dbr'}
    N105 = {21: 'drxnaturesblessing.dbr', 22: 'drxnaturesblessing_treeskin.dbr',
            23: 'drxsprite_summons.dbr', 24: 'drxrenewal.dbr', 25: 'drxforceofnature.dbr',
            26: 'drx_earthbind.dbr', 27: 'drx_nymph_petmodifier_rootwave.dbr'}
    plants = [
        ('Warfare back to the build105 order (Hamstring 26, Lasting Legacy 29)',
         m_order(WAR, W105), {('PIN', norm(HAM)), ('PIN', norm(LL)), ('COLUMN', norm(HAM))}, {}),
        ('Nature back to the build105 order (Sylvan Protection 27)', m_order(NAT, N105),
         {('PIN', norm(RW)), ('COLUMN', norm(RW)), ('PET_CARRY', norm(RW))}, {}),
        ('sylvannymph_07 drops the root wave (skillName5)', m_field(NYMPH07, 'skillName5', None),
         {('PET_CARRY', norm(RW))}, {}),
        ('all 20 nymph tiers lose the root wave trigger (specialAttack3SkillName)', m_untrigger,
         {('PET_CARRY', norm(RW))}, {}),
        ('sylvannymph_20 carries the root wave at its own level 3 (skillLevel5)',
         m_field(NYMPH20, 'skillLevel5', 3), {('PET_CARRY', norm(RW))}, {}),
        ('Lasting Legacy button moved to (128,403): its cell-pinned exception does not cover it',
         lambda p: (m_field(LL_BTN, 'bitmapPositionX', 128)(p),
                    m_field(LL_BTN, 'bitmapPositionY', 403)(p)),
         {('COLUMN', norm(LL)), ('STALE', norm(LL))}, {}),
        ('splash requires Shen Pao again (Wave 2 dependency)',
         m_field(SPLASH, 'skillDependancy', r'records\xpack4\skills\neidan\shenpao.dbr'),
         {('DEP_CHAIN', norm(SPLASH))}, {}),
        ('Hamstring button moved to column 3 (x 328)', m_field(HAM_BTN, 'bitmapPositionX', 328),
         {('COLUMN', norm(HAM))}, {}),
        ('Hamstring button moved below Onslaught row (y 403 -> same row)',
         m_field(HAM_BTN, 'bitmapPositionY', 403), {('COLUMN', norm(HAM))}, {}),
        ('Onslaught record shared into the Defense tree (skillName40)',
         m_field(DEF, 'skillName40', r'records\skills\warfare\drxonslaught.dbr'),
         {('SHARED', r'records\skills\warfare\drxonslaught.dbr')}, {}),
        ('Sands of Sleep planted back into the Spirit tree (skillName26)',
         m_field(SPI, 'skillName26', SANDS), {('SHARED', norm(SANDS))}, {}),
        ('Occult tree order changed (golden tree: PIN still fails)', m_ocount, {('PIN', None)}, {}),
        ('a planted stale exception', lambda p: None, {('STALE', None)},
         {('COLUMN', r'records\skills\warfare\drxwarhorn_doomhorn.dbr'): ('BL-NEGTEST', 'stale')}),
        # B6 PATHS (vet minor M1): the save-stranding class every other gate passed
        ('War Horn renamed consistently (references repointed, the vet plant rename_warhorn)',
         m_rename(WAR, WARHORN, WARHORN2), {('PATHS', norm(WARHORN)), ('PATHS', norm(WARHORN2))},
         {}),
        ('War Horn dropped from the Warfare tree', m_drop(WAR, WARHORN),
         {('PATHS', norm(WARHORN))}, {}),
        ('quest reward tree drops its last skill (a tree with no pane)', m_drop_last(QRT),
         {('PATHS', None)}, {}),
        ('an unknown skill path added to the Nature tree', m_add_unknown,
         {('PATHS', norm(UNKNOWN))}, {}),
        ('Nature and Spirit swap skillTree7 / skillTree8 on both PCs', m_swap_slots,
         {('PATHS', norm(NAT))}, {}),
    ]
    F0, _ = run(ov, pin, tpin)
    rc0, _, _ = report(F0, EXCEPTIONS, 'NEGTEST baseline (unplanted) %s' % arz_path)
    results = []
    for label, mutate, want, extra in plants:
        patch = {}
        mutate(patch)
        exc = dict(EXCEPTIONS)
        exc.update(extra)
        fs, _ = run(ov.with_patch(patch), pin, tpin)
        failing, _, _, stale = classify(fs, exc)
        got = {f.key() for f in failing} | {('STALE', k[1]) for k in stale}
        hit = all(any(g[0] == w[0] and (w[1] is None or g[1] == w[1]) for g in got)
                  for w in want)
        results.append(bool(got) and hit)
        print('  NEG %-66s %s  %s' % (label, 'RED (as required)' if got and hit else 'MISSED',
                                      sorted(got)[:6]))
    # build108 plants whose finding MESSAGE must name the defect (BL-R265-WIRING-5,
    # BL-R266-INTEG-11 (c) and (d)): (label, mutate, wanted key, words the message must hold).
    NYMPH10 = r'records\skills\nature\pet\sylvannymph_10.dbr'
    n10 = ov.fields(NYMPH10) or {}
    if norm(_first(n10.get('specialAttack3SkillName')) or '') != norm(RWP) or \
            not _chance_pos(n10.get('specialAttack3Chance')):
        raise SystemExit('negtest: sylvannymph_10 slot 3 is no longer the root wave at a chance '
                         'above 0; re-measure the WIRING-5 plant')
    # build110 dream lane: the B5 plant must go RED on the SHARED arm ALONE (exactly that key)
    # once the B6 pin also lists the planted path, and its message must name the record and
    # both trees with their slots. Will 2026-12-17: yes take the five dream skills out of spirit
    spi_slot = next(i for i, (t, _s) in tpin.items() if t == norm(SPI))
    tpin_plant = dict(tpin)
    tpin_plant[spi_slot] = (tpin[spi_slot][0], tpin[spi_slot][1] | {norm(SANDS)})
    patch = {}
    m_field(SPI, 'skillName26', SANDS)(patch)
    fs, _ = run(ov.with_patch(patch), pin, tpin_plant)
    failing, _, _, stale = classify(fs, EXCEPTIONS)
    got = {f.key() for f in failing} | {('STALE', k[1]) for k in stale}
    msgs = [f.msg for f in failing if f.key() == ('SHARED', norm(SANDS))]
    words = (norm(SANDS), 'drxspiritskilltree.dbr slot 26', 'drxdreamskilltree.dbr slot')
    hit = got == {('SHARED', norm(SANDS))} and any(all(w in m_ for w in words) for m_ in msgs)
    results.append(hit)
    print('  NEG %-66s %s  %s' % ('B5: Sands of Sleep in Spirit slot 26, SHARED arm alone',
                                  'RED (as required)' if hit else 'MISSED',
                                  msgs[0] if msgs else sorted(got)[:4]))
    # vet m1: a GOLDEN-ONLY pair (an Occult record planted into the Hunting tree, B6 pin
    # patched to match) must also go RED on ('SHARED', <record>) alone, never GOLDEN-REPORT.
    occ_slot = next(i for i, (t, _s) in tpin.items() if 'stealth' in t)
    hun_slot = next(i for i, (t, _s) in tpin.items() if 'hunting' in t)
    occ_rec = sorted(tpin[occ_slot][1])[0]
    hun_tree = tpin[hun_slot][0]
    hun_f = ov.fields(hun_tree) or {}
    free = max([int(k[9:]) for k in hun_f if k.startswith('skillName') and k[9:].isdigit()]
               + [0]) + 1
    tpin_g = dict(tpin)
    tpin_g[hun_slot] = (tpin[hun_slot][0], tpin[hun_slot][1] | {occ_rec})
    patch = {}
    m_field(hun_tree, 'skillName%d' % free, occ_rec)(patch)
    fs, _ = run(ov.with_patch(patch), pin, tpin_g)
    failing, reported, _, stale = classify(fs, EXCEPTIONS)
    got = {f.key() for f in failing} | {('STALE', k[1]) for k in stale}
    hit = got == {('SHARED', occ_rec)} and not any(f.arm == 'SHARED' for f in reported)
    results.append(hit)
    print('  NEG %-66s %s  %s' % ('B5: Occult record in the Hunting tree (golden pair), SHARED alone',
                                  'RED (as required)' if hit else 'MISSED', sorted(got)[:4]))
    msg_plants = [
        ('WIRING-5: sylvannymph_10 specialAttack3Chance 0 (the root wave trigger never fires)',
         m_field(NYMPH10, 'specialAttack3Chance', 0), ('PET_CARRY', norm(RW)),
         ('sylvannymph_10', 'specialAttack3Chance=0', 'drx_nymph_petskill_rootwave')),
        ('INTEG-11 (d): pinned War Horn path no longer resolves (record gone, tree unchanged)',
         lambda p: p.__setitem__(norm(WARHORN), None), ('PATHS', norm(WARHORN)),
         ('skillTree', 'does not resolve', 'drxwarhorn.dbr')),
        ('INTEG-11 (c): War Horn dropped names its skillTreeN slot',
         m_drop(WAR, WARHORN), ('PATHS', norm(WARHORN)), ('skillTree%d' % next(
             i for i, (t, _s) in tpin.items() if t == norm(WAR)), 'GONE')),
    ]
    for label, mutate, want, words in msg_plants:
        patch = {}
        mutate(patch)
        fs, _ = run(ov.with_patch(patch), pin, tpin)
        failing, _, _, _stale = classify(fs, EXCEPTIONS)
        msgs = [f.msg for f in failing if f.key() == want]
        hit = any(all(w in m_ for w in words) for m_ in msgs)
        results.append(hit)
        print('  NEG %-66s %s  %s' % (label, 'RED (as required)' if hit else 'MISSED',
                                      (msgs[0] if msgs else sorted(f.key() for f in failing)[:4])))
    # build108 BL-R266-INTEG-11 (a)/(b) and a dangling pin entry: scratch copies of the B6 pin
    # file must each give a NAMED RED, never a traceback and never a GREEN.
    import tempfile
    good = json.loads(TREE_PIN_PATH.read_text(encoding='utf-8'))
    bare = copy.deepcopy(good)
    bare['ruling_log'][-1]['ruling'] = 'R-'
    notrees = copy.deepcopy(good)
    del notrees['trees']
    dangling = copy.deepcopy(good)
    dang_path = r'records\skills\warfare\drx_negtest_dangling_pin.dbr'
    dangling['trees'][0]['skills'].append(dang_path)
    pin_plants = [
        ('INTEG-11 (a): empty pin file', '', 'not valid JSON'),
        ('INTEG-11 (a): pin without the trees key', json.dumps(notrees), "missing the key 'trees'"),
        ("INTEG-11 (b): a bare 'R-' ruling id", json.dumps(bare), "got 'R-'"),
        ('INTEG-11 (d): a dangling pinned path in the pin file', json.dumps(dangling),
         'does not resolve'),
    ]
    with tempfile.TemporaryDirectory(prefix='b108_binding_pin_') as td:
        for label, text, want_words in pin_plants:
            pth = Path(td) / 'mastery_tree_paths.json'
            pth.write_text(text, encoding='utf-8')
            try:
                tp = load_tree_pin(pth)
            except SystemExit as e:
                m_ = str(e.code)
                hit = 'RED [PATHS PIN]' in m_ and want_words in m_
            else:
                fs, _ = run(ov, pin, tp)
                failing = classify(fs, EXCEPTIONS)[0]
                m_ = next((f.msg for f in failing if f.key() == ('PATHS', norm(dang_path))
                           and want_words in f.msg), '')
                hit = bool(m_)
            results.append(hit)
            print('  NEG %-66s %s  %s' % (label, 'RED (as required)' if hit else 'MISSED',
                                          m_[:150]))
    n_all = len(plants) + 2 + len(msg_plants) + len(pin_plants)   # +2: the two explicit B5 plants
    Fr, _ = run(ov, pin, tpin)
    rcr = 0 if not any(classify(Fr, EXCEPTIONS)[i] for i in (0, 3)) else 1
    n = sum(results)
    ok = rc0 == 0 and n == n_all and rcr == 0
    print('NEGTEST RESULT: %s - %d/%d plants RED, baseline %s, restoration %s'
          % ('PASS' if ok else 'FAIL', n, n_all, 'GREEN' if rc0 == 0 else 'RED',
             'GREEN' if rcr == 0 else 'RED'))
    return 0 if ok else 1


def main(argv):
    args = list(argv[1:])
    table = []
    if '--table' in args:
        i = args.index('--table')
        table = [int(args[i + 1])]
        del args[i:i + 2]
    try:
        if args[:1] == ['--base-control'] and len(args) == 2:
            return base_control(args[1])
        if args[:1] == ['--control'] and len(args) == 3:
            return control(args[1], args[2])
        if args[:1] == ['--negtest'] and len(args) == 3:
            return negtest(args[1], args[2])
        if args[:1] == ['--diff'] and len(args) == 4:
            return diff(args[1], args[2], args[3])
        if args[:1] == ['--tree-paths'] and len(args) == 3:
            return tree_paths_report(args[1], args[2])
        if args[:1] == ['--generate-pin'] and len(args) == 3:
            return generate_pin(args[1], args[2])
        if len(args) == 2 and not args[0].startswith('--'):
            return validate(args[0], args[1], table=table)
    except FileNotFoundError as e:
        print('gate_mastery_binding: load error: %s' % e)
        return 2
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
