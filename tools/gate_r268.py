r"""gate_r268 - build109 integrator runner for the three R-268 gates (Will 2026-12-16 and
2026-12-17 answers; see docs/WILL_RULINGS.md R-268).

It runs, on one arz:
  A  tools/gate_recharge_r268.py   validate (R1..R4; needs no Resources)
  C  tools/gate_mastery_growth.py  validate (G0..G5; needs no Resources)
  B  tools/gate_darklings_link.py  validate (K1..K4 always; K5 link assets only when BOTH
                                   the mod Resources dir and the TQAE dir are given)
  D  tools/gate_mastery_speed_fields.py validate (F1 F2; Will's report of 2026-12-17, the
                                   Earth mastery flat run and cast speed; with the TQAE dir
                                   the base-game tree records are in scope too)
and prints exactly one RESULT line.

API   validate(arz, mod_resources=None, game_dir=None, require_assets=True) -> int
      0 PASS, 1 FAIL, 2 usage / load error or K5 unavailable while require_assets is True.
      Without both directories and require_assets=False, K5 is reported as SKIPPED.

Wired into tools/build_svc_database.py (unconditional, after the A9/A9b/B107 if/else and
before A7) and into scripts/upload_workshop.ps1 as push gate 5/6 on the DIST pair (5/5 until build110 added 6/6).

usage:
  py tools/gate_r268.py <arz> <mod Resources dir> <TQAE dir>
  py tools/gate_r268.py --no-assets <arz>          (K5 skipped, named as skipped)
  py tools/gate_r268.py --negtest <arz> <mod Resources dir> <TQAE dir> <build108 arz>
--negtest delegates to each gate's own negtest: gate_recharge_r268 --negtest on the
build108 arz (its control needs the unmodified arz), gate_mastery_growth --negtest and
gate_darklings_link --negtest and gate_mastery_speed_fields --negtest on <arz>. PASS only
if all four PASS.
"""
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))


def validate(arz, mod_resources=None, game_dir=None, require_assets=True):
    import gate_recharge_r268
    import gate_mastery_growth
    import gate_darklings_link
    import gate_mastery_speed_fields
    have_assets = bool(mod_resources) and bool(game_dir)
    print('=' * 72)
    print('R-268 GATES (build109): recharge A, growth C, link B (K5 %s), speed fields D'
          % ('run' if have_assets else 'not run'))
    rc = {}
    rc['A recharge'] = gate_recharge_r268.validate(str(arz))
    rc['C growth'] = gate_mastery_growth.validate(str(arz))
    if have_assets:
        rc['B link'] = gate_darklings_link.validate(str(arz), str(mod_resources), str(game_dir),
                                                    require_assets=True)
    else:
        rc['B link'] = gate_darklings_link.validate(str(arz), None, None,
                                                    require_assets=require_assets)
    rc['D speed fields'] = gate_mastery_speed_fields.validate(
        str(arz), str(mod_resources) if mod_resources else None,
        str(game_dir) if game_dir else None)
    bad = {k: v for k, v in rc.items() if v != 0}
    if bad:
        worst = 1 if any(v == 1 for v in bad.values()) else 2
        print('gate_r268 RESULT: FAIL (%s)' % ', '.join('%s rc=%d' % kv for kv in bad.items()))
        return worst
    if have_assets:
        print('gate_r268 RESULT: PASS (A R1..R4, C G0..G5, B K1..K5, D F1..F2)')
    else:
        print('gate_r268 RESULT: PASS (A R1..R4, C G0..G5, B K1..K4, D F1..F2; K5 SKIPPED: no '
              'Resources given, require_assets=False)')
    return 0


def negtest(arz, mod_resources, game_dir, base_arz):
    import gate_recharge_r268
    import gate_mastery_growth
    import gate_darklings_link
    import gate_mastery_speed_fields
    rc = {
        'A recharge': gate_recharge_r268.negtest(str(base_arz)),
        'C growth': gate_mastery_growth.negtest(str(arz)),
        'B link': gate_darklings_link.negtest(str(arz), str(mod_resources), str(game_dir)),
        'D speed fields': gate_mastery_speed_fields.negtest(str(arz)),
    }
    bad = {k: v for k, v in rc.items() if v != 0}
    print('gate_r268 NEGTEST RESULT: %s' % (
        'FAIL (%s)' % ', '.join('%s rc=%d' % kv for kv in bad.items()) if bad else
        'PASS (all four gate negtests PASS)'))
    return 1 if bad else 0


def main(argv):
    a = list(argv[1:])
    if len(a) == 5 and a[0] == '--negtest':
        return negtest(*a[1:])
    if len(a) == 2 and a[0] == '--no-assets':
        return validate(a[1], None, None, require_assets=False)
    if len(a) == 3 and not any(x.startswith('--') for x in a):
        return validate(a[0], a[1], a[2], require_assets=True)
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
