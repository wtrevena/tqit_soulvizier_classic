"""PERMANENT UNLOCK-ALIGNMENT GATE (b77, fail-loud like the A7 golden guard).

Every LIVE mastery skill button (one listed in its mastery's
panectrl.tabSkillButtons) must obey, on the FINAL written .arz:

  1. skillTier == the row the button is DRAWN on (bitmapPositionY -> row via
     Y = 465 - 62*tier), so a skill's real unlock cost matches its visual row
     (Will's 2026-07-16 directive). Only checked for buttons whose skill record
     carries a skillTier (petmodifiers / positional-only leaves have none -> skip,
     mirroring the b74 audit's "tiered skills" scope).
  2. effective unlock gate == the tier threshold, i.e.
     skillMasteryLevelRequired <= pointThreshold(drawn_row), so no hidden
     secondary floor lifts a skill above its row - EXCEPT the by-construction
     REQ-EXCEEDS-ROW waivers below (SV-faithful modifier / leaf chain-slots;
     vanilla ships 14 of the same class; each cited to the b74 audit JSON).

pointThreshold(tier 1..7) = 1 / 4 / 10 / 16 / 24 / 32 / 40.
rows t1..t7 -> Y {403,341,279,217,155,93,31}; columns X {128,228,328,428,528,628}.

Wired into the DB build right after the A7 golden guard (build_svc_database.py) so a
green build is unlock-aligned by construction. A planted drifted tier fails the gate
(negative test: --negtest).

PANES (R-265/R-266 WIRING-5, audit LINEAGE-13): the LIVE panes the AE HUD draws, read
exactly as tools/gate_mastery_live_panes.py reads them - the mod arz OVER the base arz,
every skillCtrlPaneN of the AE skills windows: xpack3 mastery 1-10 plus the xpack4
Neidan pane 11 (the base layer can serve a pane, so the base arz is required; resolved
through tools/check_build_inputs.py when not given). Until build107 this gate read the
non-live ingameui twins of panes 1-8 (then byte-equal to the live ones) and never read
Runemaster (10) or Neidan (11). Panes 1-9 must be the mod's own (R-262).

usage:
  validate : py tools/gate_unlock_alignment.py <arz> [<base database.arz>]
  negtest  : py tools/gate_unlock_alignment.py <arz> [<base database.arz>] --negtest
exit codes: 0 = PASS, 1 = one or more live buttons drift, 2 = usage/load error.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_mastery_live_panes import load_context, live_windows, norm, MAX_PANES  # noqa: E402

_ROW_FROM_Y = {403: 1, 341: 2, 279: 3, 217: 4, 155: 5, 93: 6, 31: 7}
_TIER_THRESHOLD = {1: 1, 2: 4, 3: 10, 4: 16, 5: 24, 6: 32, 7: 40}

# The mod must own the live panes 1-9 (fix_mastery_panel_buttons writes 1-8, R-262 the
# Dream pane 9); else the base game's pane would be drawn instead.
_REQUIRED_PANES = set(range(1, 10))

# ── REQ-EXCEEDS-ROW WAIVER MANIFEST (13 b74 audit §5 + 2 vanilla Runemaster) ────────────────────────
# skill basename (no .dbr, lowercase) -> SV-faithful citation. Each is tier==row
# (only skillMasteryLevelRequired lifts the effective gate above the row threshold);
# vanilla ships 14 of the same modifier/leaf chain-slot class. 11 of 13 match SV098's
# own skillMasteryLevelRequired byte-for-byte (gt_tier_req in tools/unlock_alignment_audit.json);
# 2 overlays (warwind_refinement, soulsiphontotem) have no SV098 GT and are +1 benign.
_REQ_WAIVERS = {
    "drxdualwieldtechnique_crosscut": "SV098 req24 on row4/thr16 (dual-wield leaf; audit §5)",
    "drxwarwind":                     "SV098 req15 on row2/thr4  (War Dance; audit §5)",
    "drxwarwind_lacerate":            "SV098 req25 on row4/thr16 (War Dance modifier; audit §5)",
    "drxwarwind_refinement":          "overlay, no SV098 GT, +1 benign (audit §5)",
    "drxbatter_rendarmor":            "SV098 req15 on row3/thr10 (Batter modifier; audit §5)",
    "drxrally_defiance":              "SV098 req30 on row5/thr24 (Rally modifier; audit §5)",
    "drxringofflame":                 "SV098 req10 on row1/thr1  (Ring of Flame; audit §5)",
    "drxensnare_barbednetting":       "SV098 req24 on row3/thr10 (Ensnare modifier; audit §5)",
    "drxherbalism":                   "SV098 req5  on row2/thr4  (Herbalism; audit §5)",
    "drxweaponskill_gouge":           "SV098 req5  on row1/thr1  (Weapon Skill leaf; audit §5)",
    "drxvisionofdeath":               "SV098 req5  on row1/thr1  (Vision of Death; audit §5)",
    "drxsoulsiphontotem":             "overlay, no SV098 GT, +1 benign (audit §5)",
    "drxplague_fatigue":              "SV098 req18 on row4/thr16 (Plague modifier; audit §5)",
    # build107 (pane 10 now read): two VANILLA AE Runemaster records the mod never edits
    # (served from the base arz, byte-identical) - vanilla's own shape of this class.
    "arcattack":                      "vanilla AE req15 on row2/thr4 (Runemaster, base record)",
    "shamanrage":                     "vanilla AE req12 on row2/thr4 (Runemaster, base record)",
}


def _first(v):
    return (v[0] if v else None) if isinstance(v, list) else v


def _live_panes(ov):
    """[(pane number, pane record)] over every live AE skills window, de-duplicated."""
    out, seen = [], set()
    for win in live_windows(ov):
        wf = ov.fields(win)
        for pn in range(1, MAX_PANES + 1):
            p = wf.get('skillCtrlPane%d' % pn)
            p = p[0] if isinstance(p, list) and p else p
            if p and (pn, norm(p)) not in seen:
                seen.add((pn, norm(p)))
                out.append((pn, p))
    return out


def validate(arz_path, plant_drift=False, base_arz=None):
    print("=" * 72)
    print("UNLOCK-ALIGNMENT GATE (b77; live panes 1-11 since build107)")
    print("  arz :", arz_path)
    if base_arz is None:
        import check_build_inputs
        base_arz = check_build_inputs.resolve('base_arz', None, verbose=False)
    print("  base:", base_arz)
    ov = load_context(arz_path, str(Path(base_arz).resolve().parent.parent),
                      base_arz=str(base_arz))

    if plant_drift:
        # negative test: pick a live, tiered button and corrupt its tier so the gate
        # MUST fail. Fire Nova (Earth m3 skill25) is a known live tier-7 button post-fix.
        target = "records\\skills\\earth\\drx_firenova.dbr"
        f = ov.fields(target)
        if f is not None:
            f = dict(f)
            f["skillTier"] = [3]                      # 3 != drawn row7 -> must be caught
            ov = ov.with_patch({norm(target): f})
            print("  [negtest] planted drxfirenova skillTier=3 (drawn row7) - gate MUST fail")

    checked = tier_drift = req_over = waived = skipped = 0
    fails = []
    panes = _live_panes(ov)
    for need in sorted(_REQUIRED_PANES - {pn for pn, p in panes if ov.where(p) == 'mod'}):
        fails.append("m%d live pane is NOT in the mod arz (the base game's pane would be "
                     "drawn instead - R-262)" % need)
    for mslot, pc in panes:
        lst = (ov.fields(pc) or {}).get("tabSkillButtons") or []
        for k, entry in enumerate(lst):
            bf = ov.fields(entry)
            if bf is None or k == 0 or "\\mastery.dbr" in str(entry).lower():
                continue
            y = _first(bf.get("bitmapPositionY"))
            if y is None:
                continue
            row = _ROW_FROM_Y.get(int(y))
            if row is None:
                fails.append("m%d %s OFF-GRID (y=%s not a lattice row)"
                             % (mslot, str(entry).rsplit('\\', 1)[-1], y))
                continue
            sn = _first(bf.get("skillName"))
            sf = ov.fields(sn) if sn else None
            if sf is None:
                fails.append("m%d %s dangling skillName %r (no skill record)"
                             % (mslot, str(entry).rsplit('\\', 1)[-1], sn))
                continue
            sk = sn
            checked += 1
            base = str(sk).replace('/', '\\').rsplit('\\', 1)[-1].lower()[:-4]
            tier = _first(sf.get("skillTier"))
            req = _first(sf.get("skillMasteryLevelRequired"))
            try:
                reqn = int(req) if req is not None else 0
            except (TypeError, ValueError):
                reqn = 0
            thr = _TIER_THRESHOLD[row]
            # 1. tier == drawn row (only for tiered skills)
            if tier is not None:
                if int(tier) != row:
                    tier_drift += 1
                    fails.append("m%d %s (%s): skillTier=%s but DRAWN row%d (thr%d) - "
                                 "TIER-DRIFT" % (mslot, base, sk, tier, row, thr))
            else:
                skipped += 1
            # 2. req <= row threshold, unless waived
            if reqn > thr:
                if base in _REQ_WAIVERS:
                    waived += 1
                else:
                    req_over += 1
                    fails.append("m%d %s (%s): skillMasteryLevelRequired=%d > row%d "
                                 "threshold %d and NOT waived - REQ-OVER"
                                 % (mslot, base, sk, reqn, row, thr))

    print("  live buttons checked        : %d (%d tiered, %d positional-only)"
          % (checked, checked - skipped, skipped))
    print("  REQ-EXCEEDS-ROW waivers hit : %d / %d in manifest" % (waived, len(_REQ_WAIVERS)))
    if fails:
        for f in fails:
            print("  FAIL:", f)
        print("RESULT: FAIL - %d tier-drift + %d req-over (see above)"
              % (tier_drift, req_over))
        return 1
    print("RESULT: PASS - every live button's skillTier == drawn row and "
          "req <= threshold (waivers aside)")
    return 0


def main(argv):
    args = argv[1:]
    if not args:
        print(__doc__)
        return 2
    neg = "--negtest" in args
    args = [a for a in args if a != "--negtest"]
    if not args or len(args) > 2:
        print("usage: py tools/gate_unlock_alignment.py <arz> [<base database.arz>] [--negtest]")
        return 2
    rc = validate(args[0], plant_drift=neg, base_arz=args[1] if len(args) == 2 else None)
    if neg:
        # invert: the negative test PASSES iff the gate FAILED on the planted drift.
        if rc == 0:
            print("NEGTEST RESULT: FAIL - gate did NOT catch the planted drift")
            return 1
        print("NEGTEST RESULT: PASS - gate correctly caught the planted drift")
        return 0
    return rc


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
