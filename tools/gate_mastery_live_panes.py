#!/usr/bin/env python3
r"""GATE (R-262, BL-W1122-1): every node the game DRAWS in a mastery skill tree is a real,
named, pictured, SELECTABLE skill - judged on the pane the engine actually loads.

THE DEFECT CLASS
----------------
Will, 2026-11-22: "there are issues with the dream mastery especially the level 40 skills
including lucid dream and a circle one to the right of it that is missing a name and picture,
it is unselectable." A node that renders as an empty frame (no name, no picture, no point
button) is a SkillButton whose skill the character's skill TREE does not carry, or whose
skill / name tag / icon does not resolve. The engine draws the frame from the button record
and everything else (icon, tooltip, the + button) from the TREE skill, so a button whose
skill is not in the tree is a dead frame on screen.

WHY TWENTY OTHER MASTERY GATES WERE GREEN THROUGH IT
--------------------------------------------------
Every mastery tool in this repo read the panes the MOD writes (`records\ingameui\player
skills\mastery N\` for 1-8 and `records\xpack\ui\skills\mastery 9\` for Dream). The AE HUD
does not read those. Measured by byte decode on build103 `eca50cdf` + the TQAE base arz:

    records\xpack3\ui\hud\hud_x3.dbr (and hud_x3_new.dbr) :: hudSkillsWindow
      -> records\xpack4\ui\skills\skillswindow.dbr   (base; "MUST be used in X3")
           :: skillCtrlPaneN -> records\xpack3\ui\skills\mastery N\panectrl.dbr

For masteries 1-8 the mod has always overridden that xpack3 pane (fix_mastery_panel_buttons).
For Dream (pane 9) it never did, so the BASE game's Ragnarok-era Dream pane was the live one:
20 SV buttons plus two Ragnarok buttons (`skill+1` Psionic Beam, `skill+2` Dream Image) whose
skills live in vanilla's DreamSkillTree, not ours - and the mod's own skill21..25 buttons were
never drawn at all. The base layer can SHADOW the mod; a gate that reads only the mod arz,
or only the pane the mod writes, cannot see that.

THE MODEL (this gate)
---------------------
  * records: the mod arz OVER the base-game arz, case-insensitive (the engine's runtime model).
  * live windows: every `hudSkillsWindow` named by the AE HUD records (hud_x3, hud_x3_new),
    plus `records\xpack3\ui\skills\skillswindow.dbr` (panes 1-10, same panes). The IT-era
    windows (`records\xpack\ui\...`, `records\ingameui\...`) are NOT drawn on AE and are out
    of scope (the IT Runemaster pane omits two Ragnarok rune skills by vanilla design).
  * pane -> tree: the pane's FIRST button (the mastery button) names the mastery skill; the
    tree is the PC `skillTreeK` (malepc01 + femalepc01) whose `skillName1` is that skill.
    Never by pane index (vanilla pane 7 is Spirit = skillTree8).
  * text: the tag universe the player's game resolves (the mod Text.arc standalone, or the
    build's own text sources in the build) UNION the base-game Text_EN.arc. Exact-case keys.
  * icons: the engine archive rule (validate_render_chain.EngineArcResolver): `<Arc>\inner`
    in the mod Resources then base Resources; `XPackN\<Arc>\inner` only in
    `<game>\Resources\XPackN\<Arc>.arc`. NEVER a basename fallback.

THE INVARIANTS (per live button, then per tree)
  L1 BUTTON_RECORD    the button record resolves.
  L2 SKILL_EMPTY / SKILL_RECORD   the button names a skill and that record resolves.
  L3 NOT_IN_TREE      the skill is in that mastery's tree (else: a blank, unselectable frame).
  L4 NAME_EMPTY / NAME_UNRESOLVED   the display name is set and its tag resolves; for a pet
                      modifier / toggled aura the name lives on petSkillName / buffSkillName
                      (followed recursively, the vanilla shape). DESC_UNRESOLVED: a set
                      description tag that does not resolve (the tooltip body).
  L5 ICON             skillUpBitmapName AND skillDownBitmapName resolve (same display source).
  L6 DUPCELL          no two buttons share one (bitmapPositionX, bitmapPositionY) cell (the
                      Lucid Dream defect: a dead Ragnarok frame stacked on its cell).
     DUPSKILL         no two buttons on one pane draw the same skill.
  L7 HIDDEN_TREE_SKILL  every tree skill that some SkillButton record (anywhere, mod or base)
                      intends to draw has a live button on its pane. A tree skill no button
                      anywhere draws is internal (Neidan deathbomb_*, Runemaster mp_taunt).
  L8 DEP_HIDDEN       a skillDependancy that lands INSIDE the tree is itself on a live button
                      (else the dependent skill is visible but locked forever - Psionic Burn).
                      Dependencies OUTSIDE the tree are info only (vanilla points some at
                      weapon-pool skills).
  L9 TIER_ROW         (R-263) the row a button is drawn on (y 403..31 = rows 1..7, lit at
                      mastery 1/4/10/16/24/32/40) equals the skill's own non-zero skillTier
                      (the level at which it accepts a point); a button off the row lattice
                      with a tier is a finding too. When the skill has NO skillTier of its own
                      (a pet modifier / toggled aura), the tier is read through petSkillName /
                      buffSkillName (the ALT arm). The Rune Golem was drawn on row 4 with
                      skillTier 5 (lit at 16, refusing points until 24); gate_unlock_alignment
                      reads panes 1-9 only, so nothing saw it. Vanilla AE: 0 findings.
  BL-R262-DEBT-8 (build108), the four blind spots closed (0 hits on build107 6c2f73e1 and on
  vanilla AE when added):
  L14 POSITION_MISSING  a button without bitmapPositionX or bitmapPositionY (the engine has
                      no cell to draw it on).
  L15 OFF_LATTICE_OVERLAP  a button off the (x, y) cell lattice (x 128..628 step 100, y 403..31
                      step 62) whose 40 x 40 box overlaps another button's box. 40 x 40 is the
                      measured size of the skill button frame (InGameUI\SkillButtonBorder*01.tex,
                      base InGameUI.arc), the box is anchored at (x, y). The mastery button at
                      (29, 459) is off the lattice by design and overlaps nothing. Two buttons
                      on the SAME cell stay L6 DUPCELL.
  L16 NAME_TEXT_EMPTY  the display name tag resolves (L4) but its text is empty or only
                      whitespace: a nameless node.
  L17 MAXLEVEL        the skill's skillMaxLevel, read from the skill or (when it carries none)
                      recursively through petSkillName / buffSkillName (5 vanilla pet
                      modifiers keep it two levels down), is missing or below 1: a node that
                      can never take a point.
  Structural: PANE_MISSING / NO_TREE (a live pane or its tree does not resolve) always fail.
  L10..L13, L9b (build107 LAYOUT-5): the DRAWING arms (modifier column, connector lines read
                      from the buff / pet record, duplicate pictures, recursive tier) live in
                      tools/gate_mastery_layout.py with their own exceptions, negtest and
                      controls; validate() runs them on every build through its hook.

EXCEPTIONS: a named, pinned list (`EXCEPTIONS`), one BL debt id per (pane, kind, subject),
never a silent skip. Golden panes 5 (Occult) and 6 (Hunting) are Will's hand-tuning under the
A7 freeze: their findings are REPORTED and never fail (a fix there is Will's call). An exception
that no longer fires is itself RED (STALE_EXCEPTION), so the list cannot rot.

USAGE
  py tools/gate_mastery_live_panes.py <mod.arz> <mod Text.arc> <mod Resources dir> <game dir>
      [--table N]           also print pane N's node table (e.g. --table 9 for Dream)
  py tools/gate_mastery_live_panes.py --control <pre-fix.arz> <Text.arc> <Resources> <game>
      [--sig build103|build104]
      exit 0 iff the gate is RED with EXACTLY the pinned signature (default build103 =
      the Dream findings + the Rune Golem pair; build104 = the Rune Golem pair alone)
  py tools/gate_mastery_live_panes.py --base-control <game dir>
      the vanilla TQAE database.arz alone (no mod, no exceptions) must be GREEN
  py tools/gate_mastery_live_panes.py --negtest <fixed.arz> <Text.arc> <Resources> <game>
      in-memory plants on the fixed build; every plant must go RED, the unplanted run GREEN
exit 0 = PASS, 1 = FAIL, 2 = usage / load error.
"""
import copy
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arz_patcher import ArzDatabase              # noqa: E402
from arc_patcher import ArcArchive               # noqa: E402
from validate_render_chain import EngineArcResolver   # noqa: E402

HUD_RECORDS = (r'records\xpack3\ui\hud\hud_x3.dbr', r'records\xpack3\ui\hud\hud_x3_new.dbr')
EXTRA_WINDOWS = (r'records\xpack3\ui\skills\skillswindow.dbr',)
PC_RECORDS = (r'records\xpack\creatures\pc\malepc01.dbr', r'records\xpack\creatures\pc\femalepc01.dbr')
GOLDEN_PANES = {5: 'Occult', 6: 'Hunting'}
MAX_PANES = 12

# kinds that never fail (information only)
INFO_KINDS = {'info_DEP_OUTSIDE_TREE'}

# (pane record lower, kind, subject lower) -> (debt id, why). Pane = the LIVE pane record.
# Subject: the skill record for skill kinds; '<skill>:<field>' for ICON; the button record
# for BUTTON_RECORD / SKILL_EMPTY; 'x,y' for DUPCELL.
EXCEPTIONS = {
    # BL-R262-DEBT-3 (Hunting Flayer had no skillDownBitmapName) DISCHARGED by R-266 / build107:
    # tools/patches/occult_hunting_r266.py GOLDEN-5 sets SV 0.4.1 / 0.9's tempest_synergydown.tex.
    # BL-R263-DEBT-5 (Nature Sylvan Protection drawn on row 5, its pet skill tier 6) DISCHARGED by
    # R-265 / build107: the wiring lane draws it on row 6 (528,93) (tools/build_svc_database.py
    # _GRAFT_SKILLS, verified by tools/patches/mastery_wiring_b107.py); see _SYLVAN_SIG below.
}

_GOLEM = r'records\xpack2\skills\runemaster\_drx_runegolem.dbr'
# The pinned FAILING signatures for --control (--sig picks one).
#   build103 `eca50cdf`: the R-262 Dream findings + the Rune Golem pair.
#   build104 `c034c271`: the Rune Golem pair alone (R-263: drawn but in no tree slot, and
#                        drawn on row 4 while its skillTier is 5).
_GOLEM_SIG = {
    ('10', 'NOT_IN_TREE', _GOLEM),
    ('10', 'TIER_ROW', _GOLEM),
}
CONTROL_SIGNATURE = {
    ('9', 'NOT_IN_TREE', r'records\xpack3\skills\allmasteries\dream_psionictouch_staffbeammod.dbr'),
    ('9', 'NOT_IN_TREE', r'records\xpack3\skills\allmasteries\dream_summoncopy.dbr'),
    ('9', 'DUPCELL', '228,31'),
    ('9', 'HIDDEN_TREE_SKILL', r'records\xpack\skills\dream\drxpsionictouch_multihit.dbr'),
    ('9', 'HIDDEN_TREE_SKILL', r'records\xpack\skills\dream\drxspellbreaker.dbr'),
    ('9', 'HIDDEN_TREE_SKILL', r'records\xpack\skills\dream\drxspellbreaker_spellshock.dbr'),
    ('9', 'HIDDEN_TREE_SKILL', r'records\xpack\skills\dream\drxsandsofsleep_troubleddreams.dbr'),
    ('9', 'HIDDEN_TREE_SKILL', r'records\xpack\skills\dream\drx_summoncopy.dbr'),
    ('9', 'DEP_HIDDEN', r'records\xpack\skills\dream\drxpsionictouch_psionicburn.dbr'),
} | _GOLEM_SIG
# R-265/R-266 (build107): the BL-R263-DEBT-5 exception is retired (Sylvan Protection drawn on
# row 6 = its pet skill's tier), so every build up to build105 `8317da99` also shows its row-5
# TIER_ROW finding; build105 shows that alone.
_SYLVAN_SIG = {('8', 'TIER_ROW', r'records\skills\nature\drx_nymph_petmodifier_rootwave.dbr')}
CONTROL_SIGNATURES = {'build103': CONTROL_SIGNATURE | _SYLVAN_SIG,
                      'build104': set(_GOLEM_SIG) | _SYLVAN_SIG, 'build105': set(_SYLVAN_SIG)}

_ROW_FROM_Y = {403: 1, 341: 2, 279: 3, 217: 4, 155: 5, 93: 6, 31: 7}
_COL_FROM_X = {128: 1, 228: 2, 328: 3, 428: 4, 528: 5, 628: 6}
_TIER_THRESHOLD = {1: 1, 2: 4, 3: 10, 4: 16, 5: 24, 6: 32, 7: 40}
# L15: the measured skill button frame (InGameUI\SkillButtonBorder*01.tex is 40 x 40 px)
_BUTTON_BOX = 40


def norm(s):
    return str(s).replace('/', '\\').lower().strip()


def _first(v):
    if isinstance(v, list):
        return v[0] if v else None
    return v


# --------------------------------------------------------------------------- records
class Overlay:
    """Mod arz over base arz (highest priority first), case-insensitive, with an optional
    in-memory PATCH layer (norm path -> fields dict, or None = record deleted) for negtests."""

    def __init__(self, layers, patch=None):
        self.layers = layers
        self.idx = [{norm(n): n for n in db.record_names()} for _, db in layers]
        self.patch = patch or {}
        self._cache = {}

    def with_patch(self, patch):
        o = Overlay.__new__(Overlay)
        o.layers, o.idx, o.patch = self.layers, self.idx, patch
        o._cache = {k: v for k, v in self._cache.items() if k not in patch}
        return o

    def where(self, rec):
        if not rec:
            return None
        k = norm(rec)
        if k in self.patch:
            return None if self.patch[k] is None else 'patch'
        for (lab, _), ix in zip(self.layers, self.idx):
            if k in ix:
                return lab
        return None

    def fields(self, rec):
        if not rec:
            return None
        k = norm(rec)
        if k in self.patch:
            p = self.patch[k]
            return None if p is None else copy.deepcopy(p)
        if k in self._cache:
            return self._cache[k]
        out = None
        for (lab, db), ix in zip(self.layers, self.idx):
            if k in ix:
                out = {}
                for key, tf in db.get_fields(ix[k]).items():
                    out[key.split('###')[0]] = list(tf.values) if tf.values is not None else []
                break
        self._cache[k] = out
        return out

    def f1(self, rec, field):
        fs = self.fields(rec)
        if not fs:
            return None
        return _first(fs.get(field))

    def all_names(self):
        seen = set()
        for k in set(self.patch):
            if self.patch[k] is not None:
                seen.add(k)
        for ix in self.idx:
            seen.update(ix)
        return seen


# --------------------------------------------------------------------------- text
def _arc_tag_keys(arc_path, into):
    arc = ArcArchive.from_file(Path(arc_path))
    for e in arc.entries:
        nm = getattr(e, 'name', '') or ''
        if not nm.lower().endswith('.txt'):
            continue
        txt = arc.get_text(nm)
        if not txt:
            continue
        for line in txt.split('\n'):
            line = line.strip('\r').strip()
            if not line or line.startswith('//') or '=' not in line:
                continue
            k, _, v = line.partition('=')
            into.setdefault(k.strip(), v.strip())
    return into


def base_text_en(game_dir):
    p = Path(game_dir) / 'Text' / 'Text_EN.arc'
    if not p.is_file():
        raise SystemExit(f"gate_mastery_live_panes: base Text_EN.arc not found at {p}")
    return p


def tags_standalone(text_arc, game_dir):
    """The player's tag universe: the mod Text.arc (first definition wins, as the engine
    keeps the first) over the base-game Text_EN.arc."""
    tags = {}
    if text_arc:
        _arc_tag_keys(text_arc, tags)
    _arc_tag_keys(base_text_en(game_dir), tags)
    return tags


def tags_for_build(sv_text_arc, uber_tags_path, game_dir):
    """In-build tag universe (Text.arc is built AFTER the arz): the same sources
    build_text_arc.py assembles modstrings.txt from - the SV 0.98i Text_EN.arc, the
    build_text_arc fix/quest dicts and uber_soul_tags.txt - UNION the base Text_EN.arc.
    A slight over-approximation (every SV .txt entry, de-clobbered tags still resolve from
    base); the standalone run on the shipped Text.arc is the exact check."""
    tags = {}
    import build_text_arc as _bta
    for d in (_bta.OCCULT_FIX_TAGS, _bta.TEXT_FIX_TAGS, _bta.QUEST_INTEGRATION_TAGS):
        for k, v in d.items():
            tags.setdefault(k, v)
    _arc_tag_keys(sv_text_arc, tags)
    if uber_tags_path and Path(uber_tags_path).is_file():
        for line in Path(uber_tags_path).read_text(encoding='utf-8').split('\n'):
            line = line.strip()
            if line and '=' in line:
                k, _, v = line.partition('=')
                tags.setdefault(k.strip(), v)
    _arc_tag_keys(base_text_en(game_dir), tags)
    return tags


# --------------------------------------------------------------------------- model
def live_windows(ov):
    out = []
    for hud in HUD_RECORDS:
        if not ov.where(hud):
            raise SystemExit(f"gate_mastery_live_panes: AE HUD record {hud} does not resolve - "
                             f"the live-window model is broken; fix the gate, do not skip it")
        w = ov.f1(hud, 'hudSkillsWindow')
        if not w or not ov.where(w):
            raise SystemExit(f"gate_mastery_live_panes: {hud}::hudSkillsWindow={w!r} does not "
                             f"resolve")
        if norm(w) not in [norm(x) for x in out]:
            out.append(w)
    for w in EXTRA_WINDOWS:
        if ov.where(w) and norm(w) not in [norm(x) for x in out]:
            out.append(w)
    return out


def pc_trees(ov):
    """{norm(skillName1): tree record} over skillTree1..12 of BOTH PC records; the two PCs
    must agree (a divergence is a structural finding)."""
    maps = []
    for pc in PC_RECORDS:
        if not ov.where(pc):
            raise SystemExit(f"gate_mastery_live_panes: PC record {pc} does not resolve")
        m = {}
        for i in range(1, 13):
            t = ov.f1(pc, 'skillTree%d' % i)
            if t and ov.where(t):
                s1 = ov.f1(t, 'skillName1')
                if s1:
                    m[norm(s1)] = t
        maps.append(m)
    if {k: norm(v) for k, v in maps[0].items()} != {k: norm(v) for k, v in maps[1].items()}:
        raise SystemExit("gate_mastery_live_panes: malepc01 and femalepc01 carry different "
                         "skill trees - structural, fix before trusting any pane verdict")
    return maps[0]


def intended_visible(ov):
    """Every skill some SkillButton record (mod or base) points at = meant to be drawn."""
    out = set()
    for k in ov.all_names():
        if not (('\\ui\\' in k or 'ingameui' in k) and k.endswith('.dbr')):
            continue
        f = ov.fields(k)
        if not f:
            continue
        tpl = norm(_first(f.get('templateName')) or '')
        if not tpl.endswith('skillbutton.tpl'):
            continue
        sn = _first(f.get('skillName'))
        if sn:
            out.add(norm(sn))
    return out


def display_source(ov, sf, depth=0):
    """The record whose name / icon the engine shows: the skill itself, else (pet modifier,
    toggled aura) petSkillName -> buffSkillName, recursively - the vanilla shape."""
    if _first(sf.get('skillDisplayName')) or depth > 4:
        return sf
    for via in ('petSkillName', 'buffSkillName'):
        r = _first(sf.get(via))
        if r and ov.fields(r):
            return display_source(ov, ov.fields(r), depth + 1)
    return sf


def deep_max_level(ov, sf, depth=0):
    """(skillMaxLevel, chain): the skill's own value, else the first one found along
    petSkillName / buffSkillName, recursively (depth <= 5). (None, []) when none is set."""
    v = _first(sf.get('skillMaxLevel'))
    if v is not None:
        return v, []
    if depth > 5:
        return None, []
    for via in ('petSkillName', 'buffSkillName'):
        r = _first(sf.get(via))
        rf = ov.fields(r) if r else None
        if not rf:
            continue
        v, chain = deep_max_level(ov, rf, depth + 1)
        if v is not None:
            return v, [r] + chain
    return None, []


def _tree_slots(tf):
    out = {}
    for k, v in tf.items():
        if k.startswith('skillName') and k[9:].isdigit() and v and str(v[0]).strip():
            out.setdefault(norm(v[0]), int(k[9:]))
    return out


class Finding:
    __slots__ = ('pane_no', 'pane', 'kind', 'subject', 'msg', 'windows')

    def __init__(self, pane_no, pane, kind, subject, msg):
        self.pane_no, self.pane, self.kind = pane_no, pane, kind
        self.subject, self.msg, self.windows = subject, msg, set()

    def key(self):
        return (norm(self.pane), self.kind, norm(self.subject))


def run(ov, tags, resolver, intended=None):
    """Return (findings list, per-pane node rows {pane_no: [row dicts]})."""
    found = {}
    rows = {}

    def F(pn, pane, kind, subject, msg, win):
        f = Finding(pn, pane, kind, subject, msg)
        k = f.key()
        if k not in found:
            found[k] = f
        found[k].windows.add(win)

    def icon_ok(p):
        if not p:
            return False, 'empty'
        if resolver is None:
            return True, 'not checked'
        return resolver.resolve(p)

    trees = pc_trees(ov)
    if intended is None:
        intended = intended_visible(ov)
    for win in live_windows(ov):
        wf = ov.fields(win)
        _wp = str(win).replace('/', '\\').split('\\')
        wl = (_wp[1] if len(_wp) > 2 else str(win)).lower()   # e.g. 'xpack4'
        for pn in range(1, MAX_PANES + 1):
            pane = _first(wf.get('skillCtrlPane%d' % pn))
            if not pane:
                continue
            pf = ov.fields(pane)
            if pf is None:
                F(pn, pane, 'PANE_MISSING', pane, 'live pane record does not resolve', wl)
                continue
            btns = list(pf.get('tabSkillButtons') or [])
            msk = norm(ov.f1(btns[0], 'skillName') or '') if btns else ''
            tree = trees.get(msk)
            tf = ov.fields(tree) if tree else None
            if not tf:
                F(pn, pane, 'NO_TREE', pane, 'no PC skill tree has skillName1 == the pane '
                  'mastery button skill %r' % msk, wl)
                continue
            slots = _tree_slots(tf)
            cells = defaultdict(list)
            shown = defaultdict(list)
            prow = []
            for b in btns:
                bf = ov.fields(b)
                if bf is None:
                    F(pn, pane, 'BUTTON_RECORD', b, 'button record does not resolve', wl)
                    continue
                sn = _first(bf.get('skillName'))
                x, y = _first(bf.get('bitmapPositionX')), _first(bf.get('bitmapPositionY'))
                tail = b.rsplit('\\', 1)[-1]
                cells[(x, y)].append('%s->%s' % (tail, str(sn).rsplit('\\', 1)[-1] if sn else '?'))
                row = dict(button=b, x=x, y=y, circ=_first(bf.get('isCircular')), skill=sn,
                           slot=None, name='', name_tag='', up='', down='', tier=None,
                           req=None, maxl=None, dep='', status=[])
                prow.append(row)
                # L14 POSITION_MISSING (BL-R262-DEBT-8 d)
                if x is None or y is None:
                    F(pn, pane, 'POSITION_MISSING', b, '%s has no %s (the engine has no cell to '
                      'draw it on)' % (tail, ' / '.join(k for k, v in (('bitmapPositionX', x),
                                                                       ('bitmapPositionY', y))
                                                         if v is None)), wl)
                    row['status'].append('POSITION_MISSING')
                if not sn:
                    F(pn, pane, 'SKILL_EMPTY', b, 'button has an empty skillName', wl)
                    row['status'].append('SKILL_EMPTY')
                    continue
                sf = ov.fields(sn)
                if sf is None:
                    F(pn, pane, 'SKILL_RECORD', sn, '%s @(%s,%s) -> %s does not resolve '
                      '(nameless, iconless, unselectable)' % (tail, x, y, sn), wl)
                    row['status'].append('SKILL_RECORD')
                    continue
                shown[norm(sn)].append(b)
                row['slot'] = slots.get(norm(sn))
                # toggled auras / pet modifiers carry tier + max on the buff / pet skill
                _alts = [ov.fields(_first(sf.get(v))) for v in ('buffSkillName', 'petSkillName')
                         if _first(sf.get(v))]
                for _rk, _fk in (('tier', 'skillTier'), ('req', 'skillMasteryLevelRequired'),
                                 ('maxl', 'skillMaxLevel')):
                    row[_rk] = _first(sf.get(_fk))
                    for _a in _alts:
                        if row[_rk] is None and _a:
                            row[_rk] = _first(_a.get(_fk))
                row['dep'] = _first(sf.get('skillDependancy')) or ''
                # L9 TIER_ROW (R-263): drawn row == the tier at which the skill accepts a
                # point. Own skillTier first (non-zero only); with none of its own, the
                # buff / pet skill's tier (the ALT arm, row['tier'] above).
                _own = _first(sf.get('skillTier'))
                _t9, _via = None, ''
                if _own is not None:
                    if int(_own) != 0:
                        _t9 = int(_own)
                elif row['tier'] not in (None, 0):
                    _t9, _via = int(row['tier']), ' (via its buff / pet skill)'
                if _t9 is not None and _ROW_FROM_Y.get(y) != _t9:
                    F(pn, pane, 'TIER_ROW', sn, '%s @(%s,%s) -> %s is drawn on row %s (lit at '
                      'mastery %s) but its skillTier is %d%s (accepts a point at %s)'
                      % (tail, x, y, sn, _ROW_FROM_Y.get(y, 'OFF-GRID'),
                         _TIER_THRESHOLD.get(_ROW_FROM_Y.get(y), '?'), _t9, _via,
                         _TIER_THRESHOLD.get(_t9, '?')), wl)
                    row['status'].append('TIER_ROW')
                if norm(sn) not in slots:
                    F(pn, pane, 'NOT_IN_TREE', sn, '%s @(%s,%s) -> %s is not in %s (drawn as a '
                      'blank frame, unselectable)' % (tail, x, y, sn, tree), wl)
                    row['status'].append('NOT_IN_TREE')
                src = display_source(ov, sf)
                dn = _first(src.get('skillDisplayName')) or ''
                row['name_tag'] = dn
                row['name'] = tags.get(dn, '') if dn else ''
                if not dn:
                    F(pn, pane, 'NAME_EMPTY', sn, '%s -> %s has no skillDisplayName' % (tail, sn), wl)
                    row['status'].append('NAME_EMPTY')
                elif dn not in tags:
                    F(pn, pane, 'NAME_UNRESOLVED', sn, '%s -> %s name tag %r is not in the Text'
                      % (tail, sn, dn), wl)
                    row['status'].append('NAME_UNRESOLVED')
                elif not str(tags.get(dn) or '').strip():
                    # L16 NAME_TEXT_EMPTY (BL-R262-DEBT-8 b): the tag resolves to no text
                    F(pn, pane, 'NAME_TEXT_EMPTY', sn, '%s -> %s name tag %r resolves to empty '
                      'text %r (a nameless node)' % (tail, sn, dn, tags.get(dn)), wl)
                    row['status'].append('NAME_TEXT_EMPTY')
                # L17 MAXLEVEL (BL-R262-DEBT-8 c): skillMaxLevel >= 1, read recursively
                _ml, _mlc = deep_max_level(ov, sf)
                try:
                    _ml_ok = _ml is not None and int(_ml) >= 1
                except (TypeError, ValueError):
                    _ml_ok = False
                if not _ml_ok:
                    F(pn, pane, 'MAXLEVEL', sn, '%s -> %s skillMaxLevel is %s%s (the node can '
                      'never take a point)' % (tail, sn, 'missing' if _ml is None else repr(_ml),
                                               (' (read via %s)' % ' -> '.join(
                                                   str(c).rsplit('\\', 1)[-1] for c in _mlc))
                                               if _mlc else ''), wl)
                    row['status'].append('MAXLEVEL')
                desc = _first(src.get('skillBaseDescription')) or ''
                if desc and desc not in tags:
                    F(pn, pane, 'DESC_UNRESOLVED', sn, '%s -> %s description tag %r is not in '
                      'the Text' % (tail, sn, desc), wl)
                    row['status'].append('DESC_UNRESOLVED')
                for fld in ('skillUpBitmapName', 'skillDownBitmapName'):
                    p = _first(src.get(fld)) or ''
                    row['up' if 'Up' in fld else 'down'] = p
                    ok, detail = icon_ok(p)
                    if not ok:
                        F(pn, pane, 'ICON', '%s:%s' % (sn, fld), '%s -> %s %s=%r does not '
                          'resolve (%s)' % (tail, sn, fld, p, detail), wl)
                        row['status'].append('ICON:' + fld)
            for (x, y), lst in cells.items():
                if len(lst) > 1:
                    F(pn, pane, 'DUPCELL', '%s,%s' % (x, y), 'cell (%s,%s) holds %d buttons: %s'
                      % (x, y, len(lst), ', '.join(lst)), wl)
                    for r in prow:
                        if (r['x'], r['y']) == (x, y):
                            r['status'].append('DUPCELL')
            # L15 OFF_LATTICE_OVERLAP (BL-R262-DEBT-8 a): a button off the cell lattice must
            # not overlap another button (same-cell stacking is L6 DUPCELL above)
            placed = [r for r in prow
                      if isinstance(r['x'], (int, float)) and isinstance(r['y'], (int, float))]
            for r in placed:
                if r['x'] in _COL_FROM_X and r['y'] in _ROW_FROM_Y:
                    continue
                hits = ['%s @(%s,%s)' % (o['button'].rsplit('\\', 1)[-1], o['x'], o['y'])
                        for o in placed
                        if o is not r and (o['x'], o['y']) != (r['x'], r['y'])
                        and abs(o['x'] - r['x']) < _BUTTON_BOX and abs(o['y'] - r['y']) < _BUTTON_BOX]
                if hits:
                    F(pn, pane, 'OFF_LATTICE_OVERLAP', r['button'], '%s @(%s,%s) is off the cell '
                      'lattice (x %s, y %s) and its %dx%d box overlaps %s'
                      % (r['button'].rsplit('\\', 1)[-1], r['x'], r['y'],
                         'on' if r['x'] in _COL_FROM_X else 'OFF', 'on' if r['y'] in _ROW_FROM_Y else 'OFF',
                         _BUTTON_BOX, _BUTTON_BOX, ', '.join(hits)), wl)
                    r['status'].append('OFF_LATTICE_OVERLAP')
            for s, bl in shown.items():
                if len(bl) > 1:
                    F(pn, pane, 'DUPSKILL', s, '%d buttons draw %s: %s' % (len(bl), s, bl), wl)
            for s, i in sorted(slots.items(), key=lambda kv: kv[1]):
                if i == 1:
                    continue
                if s not in shown and s in intended:
                    F(pn, pane, 'HIDDEN_TREE_SKILL', s, 'tree %s skillName%d %s has NO live '
                      'button (no point can ever be invested)' % (tree, i, s), wl)
                dep = ov.f1(s, 'skillDependancy') or ''
                if dep:
                    if norm(dep) not in slots:
                        F(pn, pane, 'info_DEP_OUTSIDE_TREE', s, '%s requires %s, which is '
                          'outside the tree (info)' % (s, dep), wl)
                    elif norm(dep) not in shown and norm(dep) in intended:
                        F(pn, pane, 'DEP_HIDDEN', s, '%s requires %s, which has no live button '
                          '(visible but permanently locked)' % (s, dep), wl)
            rows.setdefault(pn, prow)
    return list(found.values()), rows


def classify(findings, exceptions):
    """-> (failing, reported, excepted, stale). Golden panes + exceptions never fail; an
    exception that did not fire is stale (fails)."""
    failing, reported, excepted = [], [], []
    fired = set()
    for f in findings:
        if f.kind in INFO_KINDS:
            reported.append(f)
            continue
        k = f.key()
        if k in exceptions:
            fired.add(k)
            excepted.append(f)
        elif f.pane_no in GOLDEN_PANES:
            reported.append(f)
        else:
            failing.append(f)
    stale = [k for k in exceptions if k not in fired]
    return failing, reported, excepted, stale


def print_table(rows, pn, tags=None):
    print('\n  NODE TABLE pane %d (%d buttons): col row (x,y) shape | button -> skill [tree slot] '
          '| name | tier/unlock/max | dependency | icons | status' % (pn, len(rows.get(pn, []))))
    for r in sorted(rows.get(pn, []), key=lambda r: (r['x'] or 0, -(r['y'] or 0))):
        col = _COL_FROM_X.get(r['x'], '?')
        tier = _ROW_FROM_Y.get(r['y'], '?')
        shape = 'circle' if str(r['circ']) in ('1', 'True') else 'square'
        unlock = _TIER_THRESHOLD.get(r['tier']) if isinstance(r['tier'], int) else None
        print('   c%s t%s (%s,%s) %-6s | %s -> %s [slot %s] | %r (%s) | tier %s / ML %s%s / max %s | '
              'dep %s | up %s / down %s | %s'
              % (col, tier, r['x'], r['y'], shape, r['button'].rsplit('\\', 1)[-1],
                 str(r['skill']).rsplit('\\', 1)[-1], r['slot'], r['name'], r['name_tag'],
                 r['tier'], unlock, (' (req %s)' % r['req']) if r['req'] else '', r['maxl'],
                 str(r['dep']).rsplit('\\', 1)[-1] or '-', r['up'], r['down'],
                 ','.join(r['status']) or 'OK'))


def report(findings, exceptions, label):
    failing, reported, excepted, stale = classify(findings, exceptions)
    print('=' * 78)
    print('MASTERY LIVE-PANE GATE (R-262) - %s' % label)
    for f in sorted(failing, key=lambda f: (f.pane_no, f.kind, f.subject)):
        print('  FAIL  pane %-2d [%s] %s   {%s}' % (f.pane_no, f.kind, f.msg, ','.join(sorted(f.windows))))
    for f in sorted(excepted, key=lambda f: (f.pane_no, f.kind)):
        debt, why = exceptions[f.key()]
        print('  EXCEPTED pane %-2d [%s] %s -> %s: %s' % (f.pane_no, f.kind, f.msg, debt, why))
    for f in sorted(reported, key=lambda f: (f.pane_no, f.kind)):
        tag = 'GOLDEN-REPORT (%s)' % GOLDEN_PANES[f.pane_no] if f.pane_no in GOLDEN_PANES else 'INFO'
        print('  %s pane %-2d [%s] %s' % (tag, f.pane_no, f.kind, f.msg))
    for k in stale:
        print('  FAIL  [STALE_EXCEPTION] %s %s %s no longer fires - remove it from EXCEPTIONS and '
              'close %s' % (k[0], k[1], k[2], exceptions[k][0]))
    ok = not failing and not stale
    print('RESULT: %s - %d failing, %d excepted (named debts), %d golden/info reported, %d stale '
          'exception(s)' % ('PASS' if ok else 'FAIL', len(failing), len(excepted), len(reported),
                            len(stale)))
    return 0 if ok else 1, failing


# --------------------------------------------------------------------------- entry points
def _load(arz):
    return ArzDatabase.from_arz(Path(arz))


def load_context(arz_path, game_dir, base_arz=None, base_db=None):
    base = base_db if base_db is not None else _load(base_arz or Path(game_dir) / 'Database' / 'database.arz')
    layers = []
    if arz_path:
        layers.append(('mod', _load(arz_path)))
    layers.append(('base', base))
    return Overlay(layers)


def validate(arz_path, game_dir, tags, mod_resources, base_arz=None, table=None,
             exceptions=None, label=None):
    """The build-battery entry point. mod_resources=None -> L5 icons NOT checked (said
    loudly; the caller decides whether that is acceptable). Returns 0 PASS / 1 FAIL."""
    ov = load_context(arz_path, game_dir, base_arz=base_arz)
    resolver = EngineArcResolver(mod_resources, game_dir) if mod_resources else None
    if resolver is None:
        print('  gate_mastery_live_panes: L5 ICON NOT CHECKED (no mod Resources dir)')
    findings, rows = run(ov, tags, resolver)
    from gate_mastery_layout import hook as _layout_hook   # LAYOUT-5 drawing arms (R-266)
    findings, exceptions = _layout_hook(ov, findings, EXCEPTIONS if exceptions is None else exceptions,
                                        resolver)
    rc, _ = report(findings, EXCEPTIONS if exceptions is None else exceptions,
                   label or str(arz_path))
    for pn in (table or []):
        print_table(rows, pn)
    sys.stdout.flush()   # the build runs a subprocess gate next; keep the log in order
    return rc


def _sig(findings):
    return {(str(f.pane_no), f.kind, norm(f.subject)) for f in findings}


def control(arz_path, text_arc, mod_resources, game_dir, sig='build103'):
    if sig not in CONTROL_SIGNATURES:
        raise SystemExit('gate_mastery_live_panes: unknown --sig %r (have %s)'
                         % (sig, sorted(CONTROL_SIGNATURES)))
    want = CONTROL_SIGNATURES[sig]
    ov = load_context(arz_path, game_dir)
    tags = tags_standalone(text_arc, game_dir)
    findings, rows = run(ov, tags, EngineArcResolver(mod_resources, game_dir))
    rc, failing = report(findings, EXCEPTIONS, 'CONTROL (pre-fix, %s) %s' % (sig, arz_path))
    print_table(rows, 9 if sig == 'build103' else 10)
    got = _sig(failing)
    print('\nCONTROL (%s): expected signature %d findings, got %d failing'
          % (sig, len(want), len(got)))
    for s in sorted(want - got):
        print('  MISSING from gate output:', s)
    for s in sorted(got - want):
        print('  UNEXPECTED in gate output:', s)
    if rc == 1 and got == want:
        print('CONTROL RESULT: PASS - the gate is RED on the pre-fix arz with exactly the '
              'pinned %s signature' % sig)
        return 0
    print('CONTROL RESULT: FAIL')
    return 1


def base_control(game_dir):
    ov = load_context(None, game_dir)
    tags = tags_standalone(None, game_dir)
    findings, _ = run(ov, tags, EngineArcResolver(None, game_dir))
    rc, _ = report(findings, {}, 'BASE CONTROL vanilla TQAE database.arz (no mod, no exceptions)')
    print('BASE-CONTROL RESULT: %s' % ('PASS - vanilla AE is GREEN on every live pane' if rc == 0
                                       else 'FAIL - the model is wrong (vanilla must be green)'))
    return rc


def negtest(arz_path, text_arc, mod_resources, game_dir):
    ov = load_context(arz_path, game_dir)
    tags = tags_standalone(text_arc, game_dir)
    res = EngineArcResolver(mod_resources, game_dir)
    intended = intended_visible(ov)

    X3 = r'records\xpack3\ui\skills\mastery 9\panectrl.dbr'
    S15 = r'records\xpack\ui\skills\mastery 9\skill15.dbr'
    S08 = r'records\xpack\ui\skills\mastery 9\skill08.dbr'
    LD = r'records\xpack\skills\dream\drxluciddream.dbr'
    TREE = r'records\xpack\skills\dream\drxdreamskilltree.dbr'
    # R-263 (pane 10, Runemaster): the live tree the golem is appended to + its button
    RM_TREE = r'records\xpack2\skills\runemaster\runemaster_skilltree.dbr'
    RG_BTN = r'records\xpack2\ui\skills\mastery 10\skill23.dbr'
    # the L9 ALT exception (Nature Sylvan Protection): its pet skill's tier
    ROOTWAVE = r'records\skills\nature\drx_nymph_petmodifier_rootwave.dbr'
    _rw_pet = ov.f1(ROOTWAVE, 'petSkillName')
    if not _rw_pet:
        raise SystemExit('negtest: %s has no petSkillName (the L9 ALT exception moved?)'
                         % ROOTWAVE)

    def pf(rec):
        f = ov.fields(rec)
        if f is None:
            raise SystemExit('negtest: %s does not resolve in the given arz (is this the FIXED '
                             'build?)' % rec)
        return copy.deepcopy(f)

    def m_ghost(p):
        f = p.setdefault(norm(X3), pf(X3))
        f['tabSkillButtons'] = f['tabSkillButtons'] + [r'records\xpack3\ui\skills\mastery 9\skill+1.dbr']

    def m_dup(p):
        f = pf(S08)
        f['bitmapPositionX'] = [228]
        p[norm(S08)] = f

    def m_drop(tail):
        def m(p):
            f = p.setdefault(norm(X3), pf(X3))
            f['tabSkillButtons'] = [b for b in f['tabSkillButtons'] if not norm(b).endswith(tail)]
        return m

    def m_field(rec, field, val):
        def m(p):
            f = p.setdefault(norm(rec), pf(rec))
            f[field] = [val]
        return m

    def m_delete(rec):
        def m(p):
            p[norm(rec)] = None
        return m

    def m_pop(rec, field):
        def m(p):
            f = p.setdefault(norm(rec), pf(rec))
            f.pop(field, None)
        return m

    LD_TAG = ov.f1(LD, 'skillDisplayName')
    if not LD_TAG or LD_TAG not in tags:
        raise SystemExit('negtest: Lucid Dream\'s name tag %r does not resolve (the L16 plant '
                         'needs it)' % LD_TAG)

    # want = {(pane, kind)}: the plant must turn exactly that pane RED with that kind
    # (pane 0 = the STALE-exception arm). Kinds are read over EVERY pane (R-263 widened
    # the filter beyond pane 9 for the Runemaster plants).
    plants = [
        ('re-add the base ghost skill+1 (skill not in tree)', m_ghost, {(9, 'NOT_IN_TREE')}, {}),
        ('stack Temporal Rift onto Lucid Dream cell (228,31)', m_dup, {(9, 'DUPCELL')}, {}),
        ('delist Mind Breaker (skill21) from the live pane', m_drop('\\skill21.dbr'), {(9, 'HIDDEN_TREE_SKILL')}, {}),
        ('delist Psionic Artery (skill24): Psionic Burn locked', m_drop('\\skill24.dbr'), {(9, 'HIDDEN_TREE_SKILL'), (9, 'DEP_HIDDEN')}, {}),
        ('unresolved name tag on Lucid Dream', m_field(LD, 'skillDisplayName', 'tagSVCNoSuchTagR262'), {(9, 'NAME_UNRESOLVED')}, {}),
        ('empty name on Lucid Dream', m_field(LD, 'skillDisplayName', ''), {(9, 'NAME_EMPTY')}, {}),
        ('unresolved description tag on Lucid Dream', m_field(LD, 'skillBaseDescription', 'tagSVCNoSuchDescR262'), {(9, 'DESC_UNRESOLVED')}, {}),
        ('unresolved up icon on Lucid Dream', m_field(LD, 'skillUpBitmapName', r'XPack\UI\Icons\Skills\NoSuchIconR262.tex'), {(9, 'ICON')}, {}),
        ('empty down icon on Lucid Dream', m_field(LD, 'skillDownBitmapName', ''), {(9, 'ICON')}, {}),
        ('button points at a missing skill record', m_field(S15, 'skillName', r'records\xpack\skills\dream\drxnosuchskillr262.dbr'), {(9, 'SKILL_RECORD')}, {}),
        ('button record itself deleted', m_delete(S15), {(9, 'BUTTON_RECORD')}, {}),
        ('tree slot 15 emptied (Lucid Dream out of the tree)', m_field(TREE, 'skillName15', ''), {(9, 'NOT_IN_TREE')}, {}),
        ('stale exception (a pinned debt that does not fire)', lambda p: None, {(0, 'STALE')},
         {(norm(X3), 'NOT_IN_TREE', r'records\xpack\skills\dream\drxluciddream.dbr'):
          ('BL-NEGTEST', 'planted stale exception')}),
        # R-263 / L9 + the Rune Golem (pane 10)
        ('L9: Lucid Dream skillTier 7 -> 6 (drawn on row 7)', m_field(LD, 'skillTier', 6), {(9, 'TIER_ROW')}, {}),
        ('R-263: Runemaster tree skillName26 emptied (golem delisted)', m_field(RM_TREE, 'skillName26', ''), {(10, 'NOT_IN_TREE')}, {}),
        ('R-263: Rune Golem button back on row 4 (y 217, tier 5)', m_field(RG_BTN, 'bitmapPositionY', 217), {(10, 'TIER_ROW')}, {}),
        ('R-263: golem name tag unresolved', m_field(_GOLEM, 'skillDisplayName', 'x2tagNoSuchGolemR263'), {(10, 'NAME_UNRESOLVED')}, {}),
        ('R-263: golem down icon unresolved', m_field(_GOLEM, 'skillDownBitmapName', r'_DRX_Textures\Xpack2\UI\skills\runemaster\nosuch_r263.tex'), {(10, 'ICON')}, {}),
        ('L9 ALT: Sylvan Protection pet tier 6 -> 5 (drawn on row 6, R-265)', m_field(_rw_pet, 'skillTier', 5), {(8, 'TIER_ROW')}, {}),
        # BL-R262-DEBT-8 (build108): the four blind-spot arms
        ('L14: Lucid Dream button loses bitmapPositionY', m_pop(S15, 'bitmapPositionY'), {(9, 'POSITION_MISSING')}, {}),
        ('L14: Lucid Dream button loses bitmapPositionX', m_pop(S15, 'bitmapPositionX'), {(9, 'POSITION_MISSING')}, {}),
        ('L15: Lucid Dream button off-lattice x 300 (overlaps the 328,31 button)', m_field(S15, 'bitmapPositionX', 300), {(9, 'OFF_LATTICE_OVERLAP')}, {}),
        ('L16: Lucid Dream name tag resolves to empty text', lambda p: None, {(9, 'NAME_TEXT_EMPTY')},
         {'__tags__': {LD_TAG: '  '}}),
        ('L17: Lucid Dream skillMaxLevel 0', m_field(LD, 'skillMaxLevel', 0), {(9, 'MAXLEVEL')}, {}),
        ('L17: Lucid Dream skillMaxLevel removed (no pet / buff chain)', m_pop(LD, 'skillMaxLevel'), {(9, 'MAXLEVEL')}, {}),
        ('L17 deep: Sylvan Protection pet skill skillMaxLevel 0', m_field(_rw_pet, 'skillMaxLevel', 0), {(8, 'MAXLEVEL')}, {}),
    ]
    findings0, _ = run(ov, tags, res, intended)
    rc0, _ = report(findings0, EXCEPTIONS, 'NEGTEST baseline (unplanted) ' + str(arz_path))
    ok = rc0 == 0
    results = []
    for label, mutate, want, extra_exc in plants:
        patch = {}
        mutate(patch)
        ovp = ov.with_patch(patch)
        exc = dict(EXCEPTIONS)
        extra_exc = dict(extra_exc)
        tag_patch = extra_exc.pop('__tags__', None)
        exc.update(extra_exc)
        tg = {**tags, **tag_patch} if tag_patch else tags
        fs, _ = run(ovp, tg, res, intended_visible(ovp) if patch else intended)
        failing, _, _, stale = classify(fs, exc)
        kinds = {(f.pane_no, f.kind) for f in failing} | ({(0, 'STALE')} if stale else set())
        red = bool(failing or stale)
        hit = want <= kinds
        results.append(red and hit)
        print('  NEG %-58s %s  kinds=%s' % (label, 'RED (as required)' if red and hit else
                                              'MISSED', sorted(kinds)))
    # restoration: the unplanted overlay is still green after all plants (no shared-state leak)
    fsr, _ = run(ov, tags, res, intended)
    rcr = 0 if not any(classify(fsr, EXCEPTIONS)[i] for i in (0, 3)) else 1
    print('  restoration (unplanted re-run): %s' % ('GREEN' if rcr == 0 else 'RED'))
    n = sum(results)
    print('NEGTEST RESULT: %s - %d/%d plants RED, baseline %s, restoration %s'
          % ('PASS' if ok and n == len(plants) and rcr == 0 else 'FAIL', n, len(plants),
             'GREEN' if ok else 'RED', 'GREEN' if rcr == 0 else 'RED'))
    return 0 if ok and n == len(plants) and rcr == 0 else 1


def main(argv):
    args = list(argv[1:])
    table = []
    if '--table' in args:
        i = args.index('--table')
        table = [int(args[i + 1])]
        del args[i:i + 2]
    sig = 'build103'
    if '--sig' in args:
        i = args.index('--sig')
        sig = args[i + 1]
        del args[i:i + 2]
    try:
        if args[:1] == ['--base-control'] and len(args) == 2:
            return base_control(args[1])
        if args[:1] == ['--control'] and len(args) == 5:
            return control(*args[1:], sig=sig)
        if args[:1] == ['--negtest'] and len(args) == 5:
            return negtest(*args[1:])
        if len(args) == 4 and not args[0].startswith('--'):
            arz, text_arc, res, game = args
            tags = tags_standalone(text_arc, game)
            return validate(arz, game, tags, res, table=table)
    except FileNotFoundError as e:
        print('gate_mastery_live_panes: load error: %s' % e)
        return 2
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
