#!/usr/bin/env python3
r"""GATE (LAYOUT-5, R-265 / R-266): how the live mastery panes are DRAWN - which column a
modifier sits in, where its connector line runs and what that line hooks, which picture a
button shows. The drawing defect class of the build105 all-mastery audit (STRUCTURE-13,
LINEAGE-13): Spirit's Ravages of Time and Necrosis drawn in Dark Covenant's column,
Insidious Miasma's line hooking Distortion Wave's upgrades, Flame Surge's line running behind
its own Burning Bolts, stray dimmed tiles on 18 records, four grafts showing another skill's
picture - every one of them shipped GREEN through tools/gate_mastery_live_panes.py (L1..L9).

THE MODEL (calibrated on the vanilla TQAE database.arz, live AE panes)
---------------------------------------------------------------------
  * panes, trees, overlay (mod over base, case-insensitive): exactly the live-pane gate's
    (tools/gate_mastery_live_panes.py: live_windows, pc_trees, Overlay). This module adds
    ARMS to that gate; it never re-decides what is drawn.
  * binding: a SECONDARY skill (Skill_Modifier, Skill_ProjectileModifier, any
    SkillSecondary_* class including SkillSecondary_PetModifier) attaches to the nearest
    LOWER tree slot that is a primary skill (the engine's slot-order rule). Vanilla: 107 of
    107 drawn secondaries sit in their parent's column, above it.
  * a skill's CHILDREN: the secondaries bound to it, the skills whose skillDependancy is it,
    and, transitively, theirs.
  * where a line lives (the corrected model of the audit's verifier): a skill with a
    buffSkillName (toggled auras, buffs) or a petSkillName (pet modifiers) draws the line of
    that record when it carries one; otherwise its own record's line. Vanilla keeps every
    buff line on the buff record only.
  * a line = skillConnectionOn (lit) / skillConnectionOff (dimmed), one tile per row from the
    owner's row upward: Bottom at the owner, Top at the last row, Middle (plain) or Connect
    (junction, the stub that attaches a skill) in between. `_right` tiles are the SAME column
    drawn in the right-hand gutter (the decoded art runs beside the column with stubs pointing
    left; mastery_conn_model.py's old next-column model was wrong).
  Vanilla AE through this model: 70 lines, every Connect (35) and Top (70) tile lands on a
  child of the line's owner, no Middle tile lies behind a child, 0 parity breaks, 0 empty
  tops, 0 shared pictures, 0 secondaries off their parent's column; exactly 2 Middle tiles lie
  behind an UNRELATED skill (Neidan: Shen Pao behind Convergence, Huangdi's Favor behind
  Jinchan's Blessing) - the vanilla convention pinned below.

THE ARMS (each RED on its plant, see --negtest)
  L10 MOD_COLUMN     a drawn secondary sits in a different column from its slot-order parent,
                     below it, or its parent is not drawn on the pane.
  L11 BAR_PARITY     a record carrying connector tiles (the drawn skill, or the buff / pet
                     record its line is read from) has On and Off of different length or of
                     different tile kinds (the STRUCTURE-11 stray single Off tile).
      BAR_SHAPE      a line that is not Bottom, (Middle | Connect)*, Top, or a tile name that
                     is not a connector tile.
      BAR_TOP        the Top tile lands on an empty cell or above row 7 (a line that stops
                     short or overshoots).
      BAR_HOOK       a Connect or Top tile lands on a skill that is NOT a child of the line's
                     owner (the line visibly attaches the wrong skill), or a Connect tile
                     lands on an empty cell.
      BAR_CHILD_PLAIN a plain Middle tile lies behind a child of the owner (it needs a
                     Connect junction).
      BAR_BEHIND     a plain Middle tile lies behind an unrelated skill. Vanilla does this
                     twice (Neidan), so known cases are pinned CONVENTIONS with their audit
                     ids; a NEW one is RED. Gutter (`_right`) tiles never lie behind a button.
  L13 DUP_ICON       two buttons on one pane show the same up picture, or the same down
                     picture (the display source of L4/L5: the skill, else its pet / buff
                     skill).
  Vet round 1 additions (each RED on its plant, calibrated GREEN on vanilla AE):
      BAR_UNLINKED   a skill drawn in its direct parent's column, above it (a slot-order
                     secondary, or a skill whose skillDependancy is that parent), whose cell
                     no tile of any ANCESTOR's line reaches: the line stops short of it (or
                     only an unrelated line passes the cell). The AE level-40 convention: a
                     row-7 node with NO line on its cell is how vanilla AE draws every one
                     of its eight level-40 modifiers (Ancestral Horn, Storm Wisp, Life Drain,
                     Sylvan Nymph, Psionic Touch, Mines, Poison Gas Bomb, Call of the Hunt),
                     so that one shape is exempt; a row-7 node with a line that does not
                     reach it is not. BL-R266-LAYOUT-5 (build108): the exemption holds only
                     while the PARENT carries a line (its own, or one on its buff / pet
                     record); a parent whose line was deleted leaves its row-7 child RED
                     (negtest plant 'Dark Covenant line deleted'). Calibration: vanilla has
                     ONE row-7 child whose parent carries no line (Lasting Legacy over
                     Ancestral Horn), pinned as VANILLA-WARFARE-1 for --base-control only.
      BAR_TWICE      a drawn skill carries its own line AND the buff / pet record it draws
                     its line from carries one too: two lines for one button, and which one
                     the game draws is unproven (vanilla: never).
      BAR_TILE       a connector tile path that does not resolve in the game's archives
                     (engine archive rule; in the build, mod Resources first, then base;
                     standalone runs resolve against the base game, where every vanilla
                     tile lives, and check a mod-only archive such as DRXtextures only
                     when given `--resources`).
      CELL_PIN       a button whose excepted named-default cell is pinned (PINNED_CELLS)
                     is drawn on another cell: the exceptions above it hold only there.
  L9b TIER_ROW_DEEP  L9's tier check followed RECURSIVELY through petSkillName /
                     buffSkillName when neither the skill nor its first link carries a tier
                     (L9 reads one level; 5 vanilla and 5 mod pet modifiers sit two levels down).

GOLDEN panes 5 (Occult) and 6 (Hunting): reported, never failing (the live-pane gate's
classify). EXCEPTIONS: LAYOUT_EXCEPTIONS below, one id per (pane, kind, subject); an exception
that no longer fires is RED (STALE), exactly as in the live-pane gate. Entries marked
DELETE-ON-MERGE name defects another build107 lane fixes; they go stale (RED) the moment that
lane is merged, which is the signal to delete them.

HOW IT RUNS
  * In the build: gate_mastery_live_panes.validate() calls hook() (one registration line), so
    these arms run on the written arz in the post-write battery with the live-pane gate.
  * Standalone (no Text needed; icons are compared, not resolved):
      py tools/gate_mastery_layout.py <mod.arz> <game dir> [--explain N]
      py tools/gate_mastery_layout.py --base-control <game dir>      vanilla: GREEN (3 conventions)
      py tools/gate_mastery_layout.py --control <build105.arz> <game dir>
                                      RED with exactly the pinned build105 signature
      py tools/gate_mastery_layout.py --negtest <fixed.arz> <game dir>
    any form takes `--resources <mod Resources dir>`: BAR_TILE then resolves mod archives too.
    BL-R266-LAYOUT-5 (build108): without it, every form but --base-control defaults to
    <repo>/work/SoulvizierClassic/Resources when that exists, else to the MAIN checkout's
    (check_build_inputs.MAIN_CHECKOUT; a worktree's work/ is empty), and prints the path used;
    only when neither exists is a tile in a mod-only archive such as DRXtextures not checked.
  exit 0 = PASS, 1 = FAIL, 2 = usage / load error.
"""
import copy
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate_mastery_live_panes as G      # noqa: E402

_ROW_FROM_Y = G._ROW_FROM_Y
_COL_FROM_X = G._COL_FROM_X
_TIER_THRESHOLD = G._TIER_THRESHOLD
norm, _first = G.norm, G._first

_TILE_RE = re.compile(r'skillbar(bottom|middle|connect|top)(on|off)01(_right)?\.tex$')
_SECONDARY = ('Skill_Modifier', 'Skill_ProjectileModifier')

P1 = r'records\xpack3\ui\skills\mastery 1\panectrl.dbr'
P2 = r'records\xpack3\ui\skills\mastery 2\panectrl.dbr'
P4 = r'records\xpack3\ui\skills\mastery 4\panectrl.dbr'
P7 = r'records\xpack3\ui\skills\mastery 7\panectrl.dbr'
P8 = r'records\xpack3\ui\skills\mastery 8\panectrl.dbr'
P9 = r'records\xpack3\ui\skills\mastery 9\panectrl.dbr'
P11 = r'records\xpack4\ui\skills\mastery 11\panectrl.dbr'
_DEF = 'records\\skills\\defensive\\'
_SPI = 'records\\skills\\spirit\\'
_DRM = 'records\\xpack\\skills\\dream\\'
_NAT = 'records\\skills\\nature\\'
_WAR = 'records\\skills\\warfare\\'
_NEI = 'records\\xpack4\\skills\\neidan\\'


def _hook_subject(owner, other):
    return '%s>%s' % (owner, other)


# The vanilla convention (calibration): a plain line behind an unrelated skill, twice in
# vanilla Neidan. Applied in every run, including --base-control.
VANILLA_CONVENTIONS = {
    (P11, 'BAR_BEHIND', _hook_subject(_NEI + 'shenpao.dbr', _NEI + 'convergence.dbr')):
        ('VANILLA-NEIDAN-1', 'vanilla AE draws Shen Pao\'s line behind Convergence (unchanged '
         'base pane): the calibration convention'),
    (P11, 'BAR_BEHIND', _hook_subject(_NEI + 'huangdisfavor.dbr', _NEI + 'blessjinchan_new.dbr')):
        ('VANILLA-NEIDAN-2', 'vanilla AE draws Huangdi\'s Favor\'s line behind Jinchan\'s '
         'Blessing (unchanged base pane): the calibration convention'),
}

# BL-R266-LAYOUT-5 (build108) calibration: vanilla AE draws ONE level-40 modifier under a
# parent that carries no line at all (Ancestral Horn, row 6, has no skillConnectionOn and no
# buff / pet line; Lasting Legacy sits on row 7 above it). The tightened level-40 exemption
# (parent must carry a line) turns it RED, so it is pinned here. It is applied ONLY in
# --base-control: the mod's Warfare pane draws neither record (its Ancestral Horn and Lasting
# Legacy are the drx_ records in different columns, BL-R265-WIRING-1), so in a mod run this
# entry would never fire and would go STALE.
VANILLA_ONLY_CONVENTIONS = {
    (P1, 'BAR_UNLINKED', _hook_subject('records\\skills\\warfare\\ancestralhorn.dbr',
                                       'records\\xpack3\\skills\\allmasteries\\warfare_ancestralmod.dbr')):
        ('VANILLA-WARFARE-1', 'vanilla AE draws Lasting Legacy (row 7) above Ancestral Horn (row '
         '6), which carries no line at all (unchanged base pane): the calibration convention of '
         'the build108 level-40 rule'),
}

_CONV = 'VANILLA_CONVENTION (plan build107, accepted; same shape as vanilla Neidan): '
_SHARED = ('the five Spirit / Dream shared records (STRUCTURE-4) force Spirit and Dream to '
           'share one line geometry; correct in the Dream pane')

LAYOUT_EXCEPTIONS = dict(VANILLA_CONVENTIONS)
LAYOUT_EXCEPTIONS.update({
    # --- accepted conventions (plan build107 VANILLA_CONVENTION bucket) ---------------------
    (P2, 'BAR_BEHIND', _hook_subject(_DEF + 'drxconcussiveblow.dbr', _DEF + 'drxaxepassive.dbr')):
        ('STRUCTURE-7', _CONV + 'Concussive Blow\'s line to Heave runs behind Hack (row 2).'),
    (P2, 'BAR_BEHIND', _hook_subject(_DEF + 'drxconcussiveblow.dbr', _DEF + 'drxheave_cleave.dbr')):
        ('STRUCTURE-7', _CONV + 'Concussive Blow\'s line to Heave runs behind Cleave (row 5).'),
    (P2, 'BAR_BEHIND', _hook_subject(_DEF + 'drxbattleawareness.dbr', _DEF + 'drx_summonphalanx.dbr')):
        ('STRUCTURE-V1', _CONV + 'Battle Awareness\'s line (on its buff record) runs behind the '
         'grafted Unyielding Phalanx (row 5); no clean free row-5 cell.'),
    (P4, 'BAR_BEHIND', _hook_subject('records\\skills\\storm\\drxspellbreaker.dbr',
                                     'records\\skills\\storm\\drxfrostnova.dbr')):
        ('STRUCTURE-8', _CONV + 'Flash Freeze\'s line to Ice Burst runs behind the grafted Frost '
         'Nova (row 5); no clean free row-5 cell.'),
    (P7, 'BAR_BEHIND', _hook_subject(_DRM + 'drxsandsofsleep.dbr', _SPI + 'drxternion.dbr')):
        ('STRUCTURE-9', _CONV + 'Sands of Sleep\'s shared line runs behind Ternion Attack; '
         + _SHARED + '.'),
    (P7, 'BAR_BEHIND', _hook_subject(_SPI + 'drxternion.dbr', _DRM + 'drxsandsofsleep_troubleddreams.dbr')):
        ('STRUCTURE-9', _CONV + 'Ternion\'s line to Arcane Lore runs behind Troubled Dreams; '
         + _SHARED + '.'),
    (P7, 'BAR_BEHIND', _hook_subject(_DRM + 'drxdistortionwave.dbr', _SPI + 'drxspiritward.dbr')):
        ('STRUCTURE-9', _CONV + 'Distortion Wave\'s shared line runs behind Insidious Miasma; '
         + _SHARED + '.'),
    # --- LAYOUT-1 named default (Spirit: Miasma's upgrades back on SV 0.98i's cells) ---------
    (P7, 'BAR_HOOK', _hook_subject(_DRM + 'drxdistortionwave.dbr', _SPI + 'drxdeathchillaura_ravagesoftime.dbr')):
        ('LAYOUT-1', 'NAMED DEFAULT (R-266): Ravages of Time is back on SV 0.98i\'s cell (328,279), '
         'where Insidious Miasma\'s own line puts its junction; Distortion Wave\'s line (a '
         'shared Dream record, correct in the Dream pane) has its junction on the same cell. '
         + _SHARED + '. Will may overrule (way back: the four b77 button cells).'),
    (P7, 'BAR_HOOK', _hook_subject(_DRM + 'drxdistortionwave.dbr', _SPI + 'drxdeathchillaura_necrosis.dbr')):
        ('LAYOUT-1', 'NAMED DEFAULT (R-266): Necrosis is back on SV 0.98i\'s cell (328,155), where '
         'Insidious Miasma\'s own line ends; Distortion Wave\'s shared line ends on the same cell. '
         + _SHARED + '.'),
    (P7, 'MOD_COLUMN', _DRM + 'drxdistortionwave_chaoticresonance.dbr'):
        ('LAYOUT-1', 'NAMED DEFAULT (R-266): the Spirit-pane copy of the shared Dream modifier '
         'Chaotic Resonance sits on (428,279), the only free tier-3 cell, beside Distortion Wave\'s '
         'column, so Insidious Miasma\'s upgrades can return to SV 0.98i\'s cells. It binds to '
         'Distortion Wave by tree order as before.'),
    (P7, 'MOD_COLUMN', _DRM + 'drxdistortionwave_psionicimmolation.dbr'):
        ('LAYOUT-1', 'NAMED DEFAULT (R-266): the Spirit-pane copy of Psionic Immolation sits on '
         '(228,155), a free tier-5 cell off every line beside Distortion Wave\'s column. It binds '
         'to Distortion Wave by tree order as before.'),
    # --- needs an in-game look (plan NOT FIXING, STRUCTURE-10) -------------------------------
    (P7, 'BAR_HOOK', _hook_subject(_SPI + 'drxlifedrain.dbr', _SPI + 'drxbonepetsummons.dbr')):
        ('STRUCTURE-10', 'NEEDS_IN_GAME_LOOK: Relentless Evil\'s SV 2-tile gutter line lives on '
         'its pet skill; whether the game draws it from there (ending on Bone Fiend) is unproven.'),
    (P9, 'BAR_HOOK', _hook_subject(_DRM + 'drxnightmare_petmodifier_dreamsurge.dbr', _DRM + 'drxphantasm.dbr')):
        ('STRUCTURE-10', 'NEEDS_IN_GAME_LOOK: Dream Surge\'s SV 2-tile gutter line lives on its '
         'pet skill; whether the game draws it from there (ending on Phantasm) is unproven.'),
    (P7, 'BAR_UNLINKED', _hook_subject(_SPI + 'drxskellysummons.dbr', _SPI + 'drxbonepetsummons.dbr')):
        ('STRUCTURE-10', 'NEEDS_IN_GAME_LOOK: the only line on Bone Fiend\'s cell is Relentless '
         'Evil\'s pet gutter line (above), not one of Bone Fiend\'s ancestors; same in build105. '
         'Settled with the in-game look of that line.'),
    (P9, 'BAR_UNLINKED', _hook_subject(_DRM + 'drxnightmare.dbr', _DRM + 'drxphantasm.dbr')):
        ('STRUCTURE-10', 'NEEDS_IN_GAME_LOOK: the only line on Phantasm\'s cell is Dream Surge\'s '
         'pet gutter line (above), not one of Phantasm\'s ancestors; same in build105. Settled '
         'with the in-game look of that line.'),
    # --- build107 integration: the 6 DELETE-ON-MERGE exceptions of fix/b107-wiring are DELETED
    # (Hamstring MOD_COLUMN + Onslaught>Hamstring BAR_CHILD_PLAIN, WIRING-1; Sylvan Protection
    # MOD_COLUMN, Briar Ward>Sylvan Protection BAR_BEHIND and the two DUP_ICON halves, WIRING-2:
    # the wiring lane fixed all six). They now sit in CONTROL_BUILD105 instead. The wiring
    # merge brings one new finding, owned by the wiring lane's named default: -------------------
    (P1, 'MOD_COLUMN', _WAR + 'drx_ancestralmod.dbr'):
        ('BL-R265-WIRING-1', 'NAMED DEFAULT (R-265/R-266, wiring lane): Lasting Legacy now '
         'modifies Ancestral Horn (628,31) by tree order but stays drawn at (328,31): the horn is '
         'on the top row, so vanilla\'s cell directly above it does not exist; which top-row '
         'cell is Will\'s call. Cell-pinned below (same pin as gate_mastery_binding).'),
})

# CELL_PIN: the LAYOUT-1 named-default cells. The LAYOUT-1 exceptions above hold only while
# these four Spirit buttons sit exactly here (vet round 1: an exception keyed by skill alone
# let Psionic Immolation drift to another off-column cell, (128,155), and stay GREEN).
PINNED_CELLS = {
    (P7, _SPI + 'drxdeathchillaura_ravagesoftime.dbr'): (328, 279),
    (P7, _SPI + 'drxdeathchillaura_necrosis.dbr'): (328, 155),
    (P7, _DRM + 'drxdistortionwave_chaoticresonance.dbr'): (428, 279),
    (P7, _DRM + 'drxdistortionwave_psionicimmolation.dbr'): (228, 155),
    # build107 integration: the wiring lane's Lasting Legacy named default (BL-R265-WIRING-1).
    (P1, _WAR + 'drx_ancestralmod.dbr'): (328, 31),
}

# The build105 `8317da99` signature (--control): the reproduction of LAYOUT-1..4 + the
# six wiring findings (their DELETE-ON-MERGE exceptions were deleted at the build107
# integration, so on build105 they now fail and are pinned here).
CONTROL_BUILD105 = {
    ('7', 'MOD_COLUMN', _SPI + 'drxdeathchillaura_ravagesoftime.dbr'),          # LAYOUT-1
    ('7', 'MOD_COLUMN', _SPI + 'drxdeathchillaura_necrosis.dbr'),               # LAYOUT-1
    ('7', 'BAR_HOOK', _hook_subject(_SPI + 'drxspiritward.dbr',
                                    _DRM + 'drxdistortionwave_chaoticresonance.dbr')),   # V2
    ('7', 'BAR_HOOK', _hook_subject(_SPI + 'drxspiritward.dbr',
                                    _DRM + 'drxdistortionwave_psionicimmolation.dbr')),  # V2
    ('7', 'BAR_BEHIND', _hook_subject(_SPI + 'drxdarkcovenant.dbr',
                                      _SPI + 'drxdeathchillaura_necrosis.dbr')),        # V3
    ('3', 'BAR_CHILD_PLAIN', _hook_subject('records\\skills\\earth\\drxrupture.dbr',
                                           'records\\skills\\earth\\drxrupture_burning.dbr')),  # LAYOUT-2
    # LAYOUT-3: the 14 non-golden drawn records with On empty and one stray Off tile
    ('2', 'BAR_PARITY', _DEF + 'drxrally.dbr'),
    ('2', 'BAR_PARITY', _DEF + 'drxbattleawareness.dbr'),
    ('3', 'BAR_PARITY', 'records\\skills\\earth\\drxfireenchantment.dbr'),
    ('3', 'BAR_PARITY', 'records\\skills\\earth\\drxheatshield.dbr'),
    ('4', 'BAR_PARITY', 'records\\skills\\storm\\drxenergyshield.dbr'),
    ('4', 'BAR_PARITY', 'records\\skills\\storm\\drxfreezingblast.dbr'),
    ('7', 'BAR_PARITY', _SPI + 'drxspiritward.dbr'),
    ('7', 'BAR_PARITY', _SPI + 'drxdarkcovenant.dbr'),
    ('7', 'BAR_PARITY', _SPI + 'drxdeathchillaura.dbr'),
    ('7', 'BAR_PARITY', _SPI + 'drxlifedrain.dbr'),
    ('8', 'BAR_PARITY', _NAT + 'drxplague.dbr'),
    ('8', 'BAR_PARITY', _NAT + 'drxheartofoak.dbr'),
    ('8', 'BAR_PARITY', _NAT + 'drxnaturesblessing.dbr'),
    ('9', 'BAR_PARITY', _DRM + 'drxnightmare_petmodifier_dreamsurge.dbr'),
    # LAYOUT-4: four grafts sharing another skill's picture
    ('1', 'DUP_ICON', r'ingameui\icons\skills\warfare\onslaughtup01.tex'),
    ('3', 'DUP_ICON', r'ingameui\icons\skills\earth\flamearchup01.tex'),
    ('3', 'DUP_ICON', r'ingameui\icons\skills\earth\barrageup01.tex'),
    ('4', 'DUP_ICON', r'ingameui\icons\skills\storm\freezeup01.tex'),
    # vet round 1: the down halves of the same four LAYOUT-4 pictures (DUP_ICON now compares
    # down pictures too) and the four LAYOUT-1 buttons off their pinned cells (CELL_PIN)
    ('1', 'DUP_ICON', r'ingameui\icons\skills\warfare\onslaughtdown01.tex'),
    ('3', 'DUP_ICON', r'ingameui\icons\skills\earth\flamearchdown01.tex'),
    ('3', 'DUP_ICON', r'ingameui\icons\skills\earth\barragedown01.tex'),
    ('4', 'DUP_ICON', r'ingameui\icons\skills\storm\freezedown01.tex'),
    ('7', 'CELL_PIN', _SPI + 'drxdeathchillaura_ravagesoftime.dbr'),
    ('7', 'CELL_PIN', _SPI + 'drxdeathchillaura_necrosis.dbr'),
    ('7', 'CELL_PIN', _DRM + 'drxdistortionwave_chaoticresonance.dbr'),
    ('7', 'CELL_PIN', _DRM + 'drxdistortionwave_psionicimmolation.dbr'),
    # build107 integration: the six wiring findings build105 shows, no longer excepted (their
    # DELETE-ON-MERGE exceptions were deleted when fix/b107-wiring merged).
    ('1', 'MOD_COLUMN', _WAR + 'drxhamstring.dbr'),                                    # WIRING-1
    ('1', 'BAR_CHILD_PLAIN', _hook_subject(_WAR + 'drxonslaught.dbr', _WAR + 'drxhamstring.dbr')),
    ('8', 'MOD_COLUMN', _NAT + 'drx_nymph_petmodifier_rootwave.dbr'),                  # WIRING-2
    ('8', 'BAR_BEHIND', _hook_subject(_NAT + 'drxbriarward.dbr', _NAT + 'drx_nymph_petmodifier_rootwave.dbr')),
    ('8', 'DUP_ICON', r'ingameui\icons\skills\nature\silvannymphup01.tex'),
    ('8', 'DUP_ICON', r'ingameui\icons\skills\nature\silvannymphdown01.tex'),
}


# --------------------------------------------------------------------------- helpers
def is_secondary(cls):
    return bool(cls) and (cls in _SECONDARY or str(cls).startswith('SkillSecondary_'))


def tile(t):
    """-> (kind, right) for a connector tile path, or (None, None) when it is not one."""
    m = _TILE_RE.search(str(t).replace('/', '\\').lower().rsplit('\\', 1)[-1])
    return (m.group(1), bool(m.group(3))) if m else (None, None)


def line_source(ov, sf):
    """(record or None, fields) of the line a drawn skill shows: its buff / pet record when
    that carries a line, else the skill's own record (the corrected model)."""
    for via in ('buffSkillName', 'petSkillName'):
        r = _first(sf.get(via))
        rf = ov.fields(r) if r else None
        if rf and (rf.get('skillConnectionOn') or []):
            return r, rf
    return None, sf


def deep_tier(ov, sf, depth=0):
    """First skillTier along petSkillName / buffSkillName, recursively (depth <= 5)."""
    if depth > 5:
        return None, []
    for via in ('petSkillName', 'buffSkillName'):
        r = _first(sf.get(via))
        rf = ov.fields(r) if r else None
        if not rf:
            continue
        t = _first(rf.get('skillTier'))
        if t is not None:
            return t, [r]
        t, chain = deep_tier(ov, rf, depth + 1)
        if t is not None:
            return t, [r] + chain
    return None, []


def _pane_model(ov, pane, tree):
    """Drawn skills of one pane: pos {skill: (x, y, button)}, cell {(x, y): skill},
    parent {secondary: primary}, kids {skill: set(children)}, fields cache."""
    tf = ov.fields(tree) or {}
    slots = G._tree_slots(tf)
    order = [s for s, _ in sorted(slots.items(), key=lambda kv: kv[1])]
    cls = {s: _first((ov.fields(s) or {}).get('Class')) for s in order}
    parent, last = {}, None
    for s in order[1:]:                       # slot 1 = the mastery skill
        if is_secondary(cls[s]):
            parent[s] = last
        else:
            last = s
    pos, cell = {}, {}
    for b in (ov.fields(pane) or {}).get('tabSkillButtons') or []:
        bf = ov.fields(b)
        if not bf:
            continue
        sn = _first(bf.get('skillName'))
        if not sn or not ov.fields(sn):
            continue
        k = norm(sn)
        if k == (order[0] if order else None):
            continue                          # the mastery button
        x, y = _first(bf.get('bitmapPositionX')), _first(bf.get('bitmapPositionY'))
        pos[k] = (x, y, b)
        cell.setdefault((x, y), k)
    rel = defaultdict(set)                    # skill -> direct children
    for c, p in parent.items():
        if p:
            rel[p].add(c)
    for s in pos:
        d = _first((ov.fields(s) or {}).get('skillDependancy'))
        if d:
            rel[norm(d)].add(s)
    kids = {}
    for s in pos:
        seen, todo = set(), list(rel.get(s, ()))
        while todo:
            c = todo.pop()
            if c in seen:
                continue
            seen.add(c)
            todo.extend(rel.get(c, ()))
        kids[s] = seen
    return pos, cell, parent, kids, cls, slots


def _tail(s):
    return str(s).rsplit('\\', 1)[-1]


# --------------------------------------------------------------------------- the arms
def layout_findings(ov, explain=None, resolver=None):
    """Run the arms over every live pane. -> list of gate_mastery_live_panes.Finding.
    resolver: an EngineArcResolver for BAR_TILE (None = tile paths not resolved)."""
    found = {}
    _tile_ok = {}

    def tile_resolves(t):
        k = norm(t)
        if k not in _tile_ok:
            _tile_ok[k] = resolver.resolve(t) if resolver is not None else (True, 'not checked')
        return _tile_ok[k]

    def F(pn, pane, kind, subject, msg, win):
        f = G.Finding(pn, pane, kind, subject, msg)
        k = f.key()
        if k not in found:
            found[k] = f
        found[k].windows.add(win)

    trees = G.pc_trees(ov)
    for win in G.live_windows(ov):
        wf = ov.fields(win)
        _wp = str(win).replace('/', '\\').split('\\')
        wl = (_wp[1] if len(_wp) > 2 else str(win)).lower()
        for pn in range(1, G.MAX_PANES + 1):
            pane = _first(wf.get('skillCtrlPane%d' % pn))
            pf = ov.fields(pane) if pane else None
            if not pf:
                continue                      # PANE_MISSING is the live-pane gate's finding
            btns = list(pf.get('tabSkillButtons') or [])
            msk = norm(ov.f1(btns[0], 'skillName') or '') if btns else ''
            tree = trees.get(msk)
            if not tree or not ov.fields(tree):
                continue                      # NO_TREE is the live-pane gate's finding
            pos, cell, parent, kids, cls, slots = _pane_model(ov, pane, tree)
            say = (lambda *a: print(*a)) if explain == pn else (lambda *a: None)
            say('\n  LAYOUT EXPLAIN pane %d %s (%s)' % (pn, pane, wl))
            icons = defaultdict(list)
            cover = defaultdict(set)              # (x, y) -> owners whose line has a tile there
            for (pp, sk), xy in PINNED_CELLS.items():
                k = norm(sk)
                if norm(pp) == norm(pane) and k in pos and tuple(pos[k][:2]) != xy:
                    F(pn, pane, 'CELL_PIN', k, '%s is drawn @(%s,%s), but its named-default cell '
                      '(the one its exceptions were granted for) is pinned at (%s,%s)'
                      % (_tail(k), pos[k][0], pos[k][1], xy[0], xy[1]), wl)
            for s, (x, y, b) in sorted(pos.items(), key=lambda kv: (kv[1][0] or 0, -(kv[1][1] or 0))):
                sf = ov.fields(s) or {}
                row = _ROW_FROM_Y.get(y)
                # L10 MOD_COLUMN
                if s in parent:
                    p = parent[s]
                    if not p or p not in pos:
                        F(pn, pane, 'MOD_COLUMN', s, '%s @(%s,%s) is a secondary skill whose slot-'
                          'order parent %s is not drawn on this pane' % (_tail(s), x, y, p), wl)
                    elif pos[p][0] != x:
                        F(pn, pane, 'MOD_COLUMN', s, '%s @(%s,%s) column %s, but its slot-order '
                          'parent %s is drawn in column %s @(%s,%s)'
                          % (_tail(s), x, y, _COL_FROM_X.get(x, x), _tail(p),
                             _COL_FROM_X.get(pos[p][0], pos[p][0]), pos[p][0], pos[p][1]), wl)
                    elif (pos[p][1] or 0) < (y or 0):
                        F(pn, pane, 'MOD_COLUMN', s, '%s @(%s,%s) is drawn BELOW its slot-order '
                          'parent %s @(%s,%s)' % (_tail(s), x, y, _tail(p), pos[p][0], pos[p][1]), wl)
                # L11 BAR_PARITY on the drawn record and on the line record
                src, lf = line_source(ov, sf)
                for rec, rf in ((s, sf), (src, lf if src else None)):
                    if not rf:
                        continue
                    on = list(rf.get('skillConnectionOn') or [])
                    off = list(rf.get('skillConnectionOff') or [])
                    if not on and not off:
                        continue
                    if len(on) != len(off) or [tile(t) for t in on] != [tile(t) for t in off]:
                        F(pn, pane, 'BAR_PARITY', rec, '%s (drawn as %s @(%s,%s)): skillConnectionOn '
                          '%s vs skillConnectionOff %s - lit and dimmed lines differ'
                          % (_tail(rec), _tail(s), x, y, [_tail(t) for t in on],
                             [_tail(t) for t in off]), wl)
                on = list(lf.get('skillConnectionOn') or [])
                via = (' (line on %s)' % _tail(src)) if src else ''
                # BAR_TWICE: a line on the drawn record as well as on its line record
                own = list(sf.get('skillConnectionOn') or [])
                if src and own:
                    F(pn, pane, 'BAR_TWICE', s, '%s @(%s,%s) carries its own line %s AND draws its '
                      'line from %s, which carries %s: two lines for one button'
                      % (_tail(s), x, y, [_tail(t) for t in own], _tail(src),
                         [_tail(t) for t in on]), wl)
                # BAR_TILE: every connector tile path of the line resolves
                for t in on + list(lf.get('skillConnectionOff') or []):
                    ok_t, det_t = tile_resolves(t)
                    if not ok_t:
                        F(pn, pane, 'BAR_TILE', '%s:%s' % (src or s, t), '%s @(%s,%s)%s connector '
                          'tile %r does not resolve (%s)' % (_tail(s), x, y, via, t, det_t), wl)
                say('   c%s r%s %-44s %s%s' % (_COL_FROM_X.get(x, '?'), row, _tail(s),
                                              [tile(t)[0] + ('_R' if tile(t)[1] else '') if tile(t)[0]
                                               else _tail(t) for t in on], via))
                if on:
                    kinds = [tile(t) for t in on]
                    shape_ok = (all(k for k, _ in kinds) and len(kinds) >= 2
                                and kinds[0][0] == 'bottom' and kinds[-1][0] == 'top'
                                and all(k in ('middle', 'connect') for k, _ in kinds[1:-1]))
                    if not shape_ok:
                        F(pn, pane, 'BAR_SHAPE', s, '%s @(%s,%s)%s line %s is not Bottom, '
                          '(Middle|Connect)*, Top' % (_tail(s), x, y, via,
                                                      [_tail(t) for t in on]), wl)
                    if row is None:
                        F(pn, pane, 'BAR_TOP', s, '%s @(%s,%s)%s carries a line but is off the '
                          'row lattice' % (_tail(s), x, y, via), wl)
                        continue
                    for i, (k, right) in enumerate(kinds):
                        if i == 0 or not k:
                            continue
                        r = row + i
                        if r > 7:
                            F(pn, pane, 'BAR_TOP', s, '%s @(%s,%s)%s line of %d tiles runs above '
                              'row 7' % (_tail(s), x, y, via, len(kinds)), wl)
                            break
                        yy = 465 - 62 * r
                        cover[(x, yy)].add(s)
                        occ = cell.get((x, yy))
                        child = occ in kids.get(s, ())
                        say('       row %d %-8s%s -> %s%s' % (r, k, '_R' if right else '',
                                                             _tail(occ) if occ else '(empty)',
                                                             ' [child]' if child else ''))
                        if k == 'top' and not occ:
                            F(pn, pane, 'BAR_TOP', s, '%s @(%s,%s)%s line ends on an EMPTY cell '
                              '(%s,%s) row %d' % (_tail(s), x, y, via, x, yy, r), wl)
                        elif k in ('top', 'connect') and not occ:
                            F(pn, pane, 'BAR_HOOK', _hook_subject(s, '%s,%s' % (x, yy)),
                              '%s @(%s,%s)%s puts a junction on an EMPTY cell (%s,%s)'
                              % (_tail(s), x, y, via, x, yy), wl)
                        elif k in ('top', 'connect') and not child:
                            F(pn, pane, 'BAR_HOOK', _hook_subject(s, occ),
                              '%s @(%s,%s)%s line %s tile at row %d hooks %s, which is not its '
                              'child (not bound to it, does not require it)'
                              % (_tail(s), x, y, via, k, r, _tail(occ)), wl)
                        elif k == 'middle' and occ and child:
                            F(pn, pane, 'BAR_CHILD_PLAIN', _hook_subject(s, occ),
                              '%s @(%s,%s)%s line runs behind its own child %s at row %d with a '
                              'plain tile (needs a Connect junction)' % (_tail(s), x, y, via,
                                                                         _tail(occ), r), wl)
                        elif k == 'middle' and occ and not right:
                            F(pn, pane, 'BAR_BEHIND', _hook_subject(s, occ),
                              '%s @(%s,%s)%s line runs behind the unrelated %s at row %d (plain '
                              'tile)' % (_tail(s), x, y, via, _tail(occ), r), wl)
                # L13 DUP_ICON (the display source of L4 / L5)
                up = _first(G.display_source(ov, sf).get('skillUpBitmapName')) or ''
                if up:
                    icons[norm(up)].append('%s->%s' % (_tail(b), _tail(s)))
                dn = _first(G.display_source(ov, sf).get('skillDownBitmapName')) or ''
                if dn and norm(dn) != norm(up):
                    icons[norm(dn)].append('%s->%s' % (_tail(b), _tail(s)))
                # L9b TIER_ROW_DEEP
                if _first(sf.get('skillTier')) is None:
                    one = [ov.fields(_first(sf.get(v))) for v in ('buffSkillName', 'petSkillName')
                           if _first(sf.get(v))]
                    if not any(a and _first(a.get('skillTier')) is not None for a in one):
                        t, chain = deep_tier(ov, sf)
                        if t not in (None, 0) and row != int(t):
                            F(pn, pane, 'TIER_ROW_DEEP', s, '%s @(%s,%s) is drawn on row %s (lit at '
                              '%s) but its tier, %s levels down (%s), is %s'
                              % (_tail(s), x, y, row if row else 'OFF-GRID',
                                 _TIER_THRESHOLD.get(row, '?'), len(chain),
                                 ' -> '.join(_tail(c) for c in chain), t), wl)
            # BAR_UNLINKED: a child drawn above its direct parent in the same column that no
            # ancestor's line reaches (the line stops short, or only an unrelated line passes)
            def parent_has_line(p):
                """BL-R266-LAYOUT-5: the level-40 exemption needs a line on the parent, its
                own or one on its buff / pet record (a deleted line is not the convention)."""
                pf_ = ov.fields(p) or {}
                if pf_.get('skillConnectionOn') or []:
                    return True
                src_, _lf = line_source(ov, pf_)
                return bool(src_)

            for c, (cx, cy, _cb) in sorted(pos.items()):
                crow = _ROW_FROM_Y.get(cy)
                ps = {parent[c]} if parent.get(c) else set()
                dep = _first((ov.fields(c) or {}).get('skillDependancy'))
                if dep:
                    ps.add(norm(dep))
                for p in sorted(ps):
                    if crow is None or p not in pos or pos[p][0] != cx:
                        continue
                    prow = _ROW_FROM_Y.get(pos[p][1])
                    if prow is None or prow >= crow:
                        continue
                    if crow == 7 and not cover.get((cx, cy)) and parent_has_line(p):
                        continue                  # the AE level-40 convention (see docstring)
                    if not any(c in kids.get(o, ()) for o in cover.get((cx, cy), ())):
                        F(pn, pane, 'BAR_UNLINKED', _hook_subject(p, c), '%s @(%s,%s) sits above '
                          'its parent %s @(%s,%s) in the same column, but no line of an ancestor '
                          'reaches its cell (lines there: %s)'
                          % (_tail(c), cx, cy, _tail(p), pos[p][0], pos[p][1],
                             sorted(_tail(o) for o in cover.get((cx, cy), ())) or 'none'), wl)
            for ic, users in icons.items():
                if len(users) > 1:
                    F(pn, pane, 'DUP_ICON', ic, '%d buttons show the same picture %s: %s'
                      % (len(users), ic, ', '.join(users)), wl)
    return list(found.values())


def hook(ov, findings, exceptions, resolver=None):
    """The registration point in gate_mastery_live_panes.validate(): append these arms'
    findings and their named exceptions. -> (findings, exceptions). resolver: the live-pane
    gate's EngineArcResolver (mod Resources, then base) for BAR_TILE; None = not resolved."""
    merged = dict(exceptions)
    merged.update(LAYOUT_EXCEPTIONS)
    if resolver is None:
        print('  gate_mastery_layout: BAR_TILE NOT CHECKED (no resolver)')
    return list(findings) + layout_findings(ov, resolver=resolver), merged


class _StandaloneTileResolver:
    """Standalone runs without the mod Resources: resolve against the base game (where every
    vanilla connector tile lives). A ref into an archive the base game does not have (the
    mod's DRXtextures `_right` tiles) is NOT CHECKED here, said in its detail; the build's run
    (mod Resources first) and `--resources DIR` check it."""

    def __init__(self, game_dir):
        from validate_render_chain import EngineArcResolver, XPACK_SCOPES
        self.r, self.scopes = EngineArcResolver(None, game_dir), XPACK_SCOPES

    def resolve(self, ref):
        ok, det = self.r.resolve(ref)
        parts = str(ref).replace('/', '\\').split('\\')
        if (not ok and len(parts) >= 2 and parts[0].lower() not in self.scopes
                and self.r._arc_in(self.r.game / 'Resources', parts[0]) is None):
            return True, 'mod archive %s.arc: not checked standalone' % parts[0]
        return ok, det


def _base_resolver(game_dir, mod_resources=None):
    """Standalone runs: the engine rule over the mod Resources when given, else the base game
    with mod-only archives not checked (_StandaloneTileResolver)."""
    if mod_resources:
        from validate_render_chain import EngineArcResolver
        return EngineArcResolver(mod_resources, game_dir)
    return _StandaloneTileResolver(game_dir)


_RES_REL = Path('work') / 'SoulvizierClassic' / 'Resources'


def default_resources():
    """BL-R266-LAYOUT-5: the mod Resources dir for a standalone run given no --resources:
    <repo>/work/SoulvizierClassic/Resources when it exists (a main checkout), else the MAIN
    checkout's (a worktree, whose work/ is empty; check_build_inputs.MAIN_CHECKOUT). Prints
    the path used. None (said loudly) when neither exists: mod-only tiles are then NOT
    checked, as before."""
    repo = Path(__file__).resolve().parent.parent
    cands = [('this checkout', repo / _RES_REL)]
    try:
        from check_build_inputs import MAIN_CHECKOUT
    except Exception as e:             # noqa: BLE001 - read-only import, report and go on
        MAIN_CHECKOUT = None
        print('  gate_mastery_layout: check_build_inputs.MAIN_CHECKOUT not importable (%s)' % e)
    if MAIN_CHECKOUT is not None:
        cands.append(('main checkout', Path(MAIN_CHECKOUT) / _RES_REL))
    for label, p in cands:
        if p.is_dir():
            print('  gate_mastery_layout: no --resources given; using the %s default %s'
                  % (label, p))
            return str(p)
    print('  gate_mastery_layout: no --resources given and no default exists (%s): mod-only '
          'archives are NOT checked' % ', '.join(str(p) for _, p in cands))
    return None


# --------------------------------------------------------------------------- entry points
def _report(findings, exceptions, label):
    return G.report(findings, exceptions, 'LAYOUT ARMS (LAYOUT-5) - ' + label)


def validate(arz_path, game_dir, explain=None, mod_resources=None):
    ov = G.load_context(arz_path, game_dir)
    rc, _ = _report(layout_findings(ov, explain, _base_resolver(game_dir, mod_resources)), LAYOUT_EXCEPTIONS,
                    str(arz_path))
    return rc


def base_control(game_dir):
    ov = G.load_context(None, game_dir)
    rc, _ = _report(layout_findings(ov, resolver=_base_resolver(game_dir)),
                    {**VANILLA_CONVENTIONS, **VANILLA_ONLY_CONVENTIONS},
                    'BASE CONTROL vanilla TQAE (only the 3 pinned vanilla conventions)')
    print('BASE-CONTROL RESULT: %s' % ('PASS - vanilla AE is GREEN on every arm' if rc == 0
                                       else 'FAIL - the model is wrong (vanilla must be green)'))
    return rc


def control(arz_path, game_dir, mod_resources=None):
    ov = G.load_context(arz_path, game_dir)
    findings = layout_findings(ov, resolver=_base_resolver(game_dir, mod_resources))
    failing, _, _, _ = G.classify(findings, LAYOUT_EXCEPTIONS)
    _report(findings, LAYOUT_EXCEPTIONS, 'CONTROL (build105) ' + str(arz_path))
    got = {(str(f.pane_no), f.kind, norm(f.subject)) for f in failing}
    want = {(p, k, norm(s)) for p, k, s in CONTROL_BUILD105}
    for s in sorted(want - got):
        print('  MISSING from gate output:', s)
    for s in sorted(got - want):
        print('  UNEXPECTED in gate output:', s)
    ok = got == want
    print('CONTROL RESULT: %s - %d pinned build105 findings, %d failing'
          % ('PASS (RED with exactly the pinned signature)' if ok else 'FAIL', len(want), len(got)))
    return 0 if ok else 1


def negtest(arz_path, game_dir, mod_resources=None):
    ov = G.load_context(arz_path, game_dir)

    def pf(rec):
        f = ov.fields(rec)
        if f is None:
            raise SystemExit('negtest: %s does not resolve (is this the FIXED build?)' % rec)
        return copy.deepcopy(f)

    def m_fields(rec, **kv):
        def m(p):
            f = p.setdefault(norm(rec), pf(rec))
            for k, v in kv.items():
                f[k] = list(v) if isinstance(v, list) else [v]
        return m

    def both(*ms):
        def m(p):
            for x in ms:
                x(p)
        return m

    UI7 = 'records\\ingameui\\player skills\\mastery 7\\%s.dbr'
    RUP = 'records\\skills\\earth\\drxrupture.dbr'
    BAR = 'InGameUI\\Icons\\Skills\\SkillBars\\SkillBar%s%s01.tex'

    def bar(*tiles):
        return ([BAR % (t, 'On') for t in tiles], [BAR % (t, 'Off') for t in tiles])

    _tri = _first(pf(_WAR + 'drxbattlestandard_petmodifier_triumph.dbr').get('petSkillName'))
    _tri_deep = _first(pf(_tri).get('buffSkillName')) if _tri else None
    if not _tri_deep:
        raise SystemExit('negtest: the Triumph two-level tier chain moved')
    plants = [
        ('L10: Necrosis button to (128,155), away from Miasma\'s column',
         m_fields(UI7 % 'skill08', bitmapPositionX=128), {(7, 'MOD_COLUMN')}, {}),
        ('L10/V2: the build105 Spirit cells (Ravages c4 r3, Chaotic Resonance c3 r3)',
         both(m_fields(UI7 % 'skill07', bitmapPositionX=428), m_fields(UI7 % 'skill28', bitmapPositionX=328)),
         {(7, 'MOD_COLUMN'), (7, 'BAR_HOOK')}, {}),
        ('L11 CHILD_PLAIN: Flame Surge line back to [Bottom, Middle, Top]',
         m_fields(RUP, skillConnectionOn=bar('Bottom', 'Middle', 'Top')[0],
                  skillConnectionOff=bar('Bottom', 'Middle', 'Top')[1]), {(3, 'BAR_CHILD_PLAIN')}, {}),
        ('L11 HOOK: Flame Surge line one row longer (Top on Spontaneous Combustion)',
         m_fields(RUP, skillConnectionOn=bar('Bottom', 'Connect', 'Connect', 'Top')[0],
                  skillConnectionOff=bar('Bottom', 'Connect', 'Connect', 'Top')[1]), {(3, 'BAR_HOOK')}, {}),
        ('L11 TOP: Miasma buff line to row 6 (Top on the empty (328,93))',
         m_fields(_SPI + 'drxspiritwardbuff.dbr',
                  skillConnectionOn=bar('Bottom', 'Connect', 'Middle', 'Connect', 'Top')[0],
                  skillConnectionOff=bar('Bottom', 'Connect', 'Middle', 'Connect', 'Top')[1]),
         {(7, 'BAR_TOP')}, {}),
        ('L11 TOP: Dark Covenant buff line above row 7',
         m_fields(_SPI + 'drxdarkcovenantbuff.dbr',
                  skillConnectionOn=bar('Bottom', 'Middle', 'Middle', 'Middle', 'Top')[0],
                  skillConnectionOff=bar('Bottom', 'Middle', 'Middle', 'Middle', 'Top')[1]),
         {(7, 'BAR_TOP')}, {}),
        ('L11 SHAPE: Flame Surge line [Bottom, Connect] (no Top)',
         m_fields(RUP, skillConnectionOn=bar('Bottom', 'Connect')[0],
                  skillConnectionOff=bar('Bottom', 'Connect')[1]), {(3, 'BAR_SHAPE')}, {}),
        ('L11 PARITY: the stray Off tile back on Rally (STRUCTURE-11)',
         m_fields(_DEF + 'drxrally.dbr', skillConnectionOff=[BAR % ('Bottom', 'Off')]),
         {(2, 'BAR_PARITY')}, {}),
        ('L11 PARITY: Flame Surge Off tile kind differs from On',
         m_fields(RUP, skillConnectionOff=bar('Bottom', 'Middle', 'Top')[1]), {(3, 'BAR_PARITY')}, {}),
        ('L11 BEHIND: Psionic Immolation onto Dark Covenant\'s line (428,155)',
         m_fields(UI7 % 'skill29', bitmapPositionX=428), {(7, 'BAR_BEHIND')}, {}),
        ('L13 DUP_ICON: Fissure back on Onslaught\'s picture',
         m_fields(_WAR + 'drx_clubslam_fissure.dbr',
                  skillUpBitmapName='InGameUI\\Icons\\Skills\\Warfare\\OnslaughtUp01.tex'),
         {(1, 'DUP_ICON')}, {}),
        ('L9b TIER_ROW_DEEP: Triumph\'s tier two levels down 6 -> 5',
         m_fields(_tri_deep, skillTier=5), {(1, 'TIER_ROW_DEEP')}, {}),
        # vet round 1 additions (the vetter's GREEN plants P1, P8, P2, P3, P4, P5)
        ('BAR_UNLINKED: Flame Surge line [Bottom, Top] leaves Flame Arch (row 5) unlinked',
         m_fields(RUP, skillConnectionOn=bar('Bottom', 'Top')[0],
                  skillConnectionOff=bar('Bottom', 'Top')[1]), {(3, 'BAR_UNLINKED')}, {}),
        ('BAR_UNLINKED: Miasma buff line [Bottom, Top] leaves Necrosis to Distortion Wave\'s line',
         m_fields(_SPI + 'drxspiritwardbuff.dbr', skillConnectionOn=bar('Bottom', 'Top')[0],
                  skillConnectionOff=bar('Bottom', 'Top')[1]), {(7, 'BAR_UNLINKED')}, {}),
        ('BAR_TWICE: Death Chill Aura gets its own [Bottom, Top] beside its buff line',
         m_fields(_SPI + 'drxdeathchillaura.dbr', skillConnectionOn=bar('Bottom', 'Top')[0],
                  skillConnectionOff=bar('Bottom', 'Top')[1]), {(7, 'BAR_TWICE')}, {}),
        ('CELL_PIN: Psionic Immolation to another off-column cell (128,155)',
         m_fields(UI7 % 'skill29', bitmapPositionX=128), {(7, 'CELL_PIN')}, {}),
        ('BAR_TILE: Flame Surge junction tile in a wrong folder (SkillBar\\ for SkillBars\\)',
         m_fields(RUP, skillConnectionOn=[BAR % ('Bottom', 'On'),
                                          'InGameUI\\Icons\\Skills\\SkillBar\\SkillBarConnectOn01.tex',
                                          BAR % ('Top', 'On')]), {(3, 'BAR_TILE')}, {}),
        ('DUP_ICON (down): Fissure shares only Onslaught\'s down picture',
         m_fields(_WAR + 'drx_clubslam_fissure.dbr',
                  skillDownBitmapName='InGameUI\\Icons\\Skills\\Warfare\\OnslaughtDown01.tex'),
         {(1, 'DUP_ICON')}, {}),
        # BL-R266-LAYOUT-5 (build108): the level-40 exemption needs the parent's line
        ('BAR_UNLINKED: Dark Covenant line deleted (pane 7; row-7 Unearthly Power left unlinked)',
         m_fields(_SPI + 'drxdarkcovenantbuff.dbr', skillConnectionOn=[], skillConnectionOff=[]),
         {(7, 'BAR_UNLINKED')}, {}),
        ('STALE: a pinned layout exception that does not fire', lambda p: None, {(0, 'STALE')},
         {(P7, 'MOD_COLUMN', _SPI + 'drxdarkcovenant_unearthlypower.dbr'): ('BL-NEGTEST', 'planted')}),
        ('Convention guard: the 2 vanilla Neidan lines unpinned go RED',
         lambda p: None, {(11, 'BAR_BEHIND')}, {'__drop__': VANILLA_CONVENTIONS}),
    ]
    res = _base_resolver(game_dir, mod_resources)
    f0 = layout_findings(ov, resolver=res)
    rc0, _ = _report(f0, LAYOUT_EXCEPTIONS, 'NEGTEST baseline (unplanted) ' + str(arz_path))
    results = []
    for label, mutate, want, extra in plants:
        patch = {}
        mutate(patch)
        ovp = ov.with_patch(patch) if patch else ov
        exc = dict(LAYOUT_EXCEPTIONS)
        drop = extra.get('__drop__') if isinstance(extra, dict) else None
        if drop:
            for k in drop:
                exc.pop(k, None)
        else:
            exc.update(extra)
        failing, _, _, stale = G.classify(layout_findings(ovp, resolver=res), exc)
        kinds = {(f.pane_no, f.kind) for f in failing} | ({(0, 'STALE')} if stale else set())
        ok = bool(failing or stale) and want <= kinds
        results.append(ok)
        print('  NEG %-70s %s  kinds=%s' % (label, 'RED (as required)' if ok else 'MISSED',
                                           sorted(kinds)))
    failing_r, _, _, stale_r = G.classify(layout_findings(ov, resolver=res), LAYOUT_EXCEPTIONS)
    rcr = 0 if not (failing_r or stale_r) else 1
    print('  restoration (unplanted re-run): %s' % ('GREEN' if rcr == 0 else 'RED'))
    n = sum(results)
    ok = rc0 == 0 and n == len(plants) and rcr == 0
    print('NEGTEST RESULT: %s - %d/%d plants RED, baseline %s, restoration %s'
          % ('PASS' if ok else 'FAIL', n, len(plants), 'GREEN' if rc0 == 0 else 'RED',
             'GREEN' if rcr == 0 else 'RED'))
    return 0 if ok else 1


def main(argv):
    args = list(argv[1:])
    explain = None
    if '--explain' in args:
        i = args.index('--explain')
        explain = int(args[i + 1])
        del args[i:i + 2]
    res = None
    if '--resources' in args:            # the mod Resources dir: BAR_TILE checks mod archives too
        i = args.index('--resources')
        res = args[i + 1]
        del args[i:i + 2]
    if res is None and args[:1] != ['--base-control']:
        res = default_resources()
    try:
        if args[:1] == ['--base-control'] and len(args) == 2:
            return base_control(args[1])
        if args[:1] == ['--control'] and len(args) == 3:
            return control(args[1], args[2], res)
        if args[:1] == ['--negtest'] and len(args) == 3:
            return negtest(args[1], args[2], res)
        if len(args) == 2 and not args[0].startswith('--'):
            return validate(args[0], args[1], explain, res)
    except FileNotFoundError as e:
        print('gate_mastery_layout: load error: %s' % e)
        return 2
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
