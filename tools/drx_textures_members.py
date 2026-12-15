#!/usr/bin/env python3
r"""drx_textures_members - the SVAERA skill icons byte-copied into the mod's shipped minimal
assets/runegolem/_DRX_Textures.arc (build107 LAYOUT-4, R-266).

WHY: four SVAERA grafts (Fissure, Burning Bolts, Flame Arch = drxrupture_flare, Frost Nova)
lost their own icons at b38, which repointed them to pictures other skills on the same pane
already show. SVAERA's own icons live in SVAERA's _DRX_Textures.arc (1,567 members), which
the mod does not ship; the mod ships a MINIMAL arc of the same name (build36: the Rune Golem
icons). This tool appends exactly the eight needed members, byte-for-byte (md5-pinned), in
SVAERA's own native member-name form (lowercase, forward slashes, as every base and SVAERA
arc stores them). Existing members are never touched (ArcArchive.add_file appends).

  py tools/drx_textures_members.py            add any missing member, verify all (idempotent)
  py tools/drx_textures_members.py --check    verify only; exit 1 if a member is missing or
                                              differs (no write)
Inputs: SVAERA's arc = <SVAERA_customquest.arz dir>/../Resources/_DRX_Textures.arc, the arz
resolved through tools/check_build_inputs.py (md5 of the arc pinned below).
"""
import hashlib
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(_TOOLS))
from arc_patcher import ArcArchive      # noqa: E402

TARGET = _TOOLS.parent / 'assets' / 'runegolem' / '_DRX_Textures.arc'
SVAERA_ARC_MD5 = 'fbfeb184b70c96d9a26841a8049fe4f0'

# member name (SVAERA's, verbatim) -> md5 of the decompressed .tex
MEMBERS = {
    'ingameui/icons/skills/warfare/fissure_up.tex': '8a4b400f86a5250fb11d84e9568b7977',
    'ingameui/icons/skills/warfare/fissure_down.tex': '31069c60f49edbaba63ff0568fe8992a',
    'ingameui/icons/skills/earth/rupture_burning_up.tex': '414806173d0917b12404d6d2f84adcff',
    'ingameui/icons/skills/earth/rupture_burning_down.tex': 'f210a49e930d4d8cbfe7c36f39f03c16',
    'ingameui/icons/skills/earth/rupture_flare_up.tex': 'cf327f454099fcbeb9f1aa1cb47292f9',
    'ingameui/icons/skills/earth/rupture_flare_down.tex': '13d12564c79b241da449d862f2bbf586',
    'ingameui/icons/skills/storm/frostnova_up.tex': '5030a09566628d4f1430cb93287b5103',
    'ingameui/icons/skills/storm/frostnova_down.tex': 'f4f12fb0ad1faf8c2d5d598a181f1f25',
}


def _md5(b):
    return hashlib.md5(b).hexdigest()


def _svaera_arc():
    import check_build_inputs
    arz = Path(check_build_inputs.resolve('svaera_arz', None))
    p = arz.parent.parent / 'Resources' / '_DRX_Textures.arc'
    if not p.is_file() or _md5(p.read_bytes()) != SVAERA_ARC_MD5:
        raise SystemExit('drx_textures_members: SVAERA _DRX_Textures.arc missing or not the '
                         'pinned %s: %s' % (SVAERA_ARC_MD5, p))
    return ArcArchive.from_file(p)


def check(arc):
    bad = []
    for name, want in MEMBERS.items():
        got = arc.get_file(name)
        if got is None or _md5(got) != want:
            bad.append('%s: %s' % (name, 'missing' if got is None else 'md5 ' + _md5(got)))
    return bad


def main(argv):
    arc = ArcArchive.from_file(TARGET)
    if '--check' in argv:
        bad = check(arc)
        for b in bad:
            print('  FAIL', b)
        print('drx_textures_members --check: %s (%d members pinned, %s)'
              % ('PASS' if not bad else 'FAIL', len(MEMBERS), TARGET))
        return 0 if not bad else 1
    src = None
    added = 0
    for name, want in MEMBERS.items():
        cur = arc.get_file(name)
        if cur is not None and _md5(cur) == want:
            continue
        if cur is not None:
            raise SystemExit('drx_textures_members: %s present with a different md5 %s; '
                             'refusing to overwrite' % (name, _md5(cur)))
        src = src or _svaera_arc()
        data = src.get_file(name)
        if data is None or _md5(data) != want:
            raise SystemExit('drx_textures_members: SVAERA member %s missing or md5 differs'
                             % name)
        arc.add_file(name, data)
        added += 1
    if added:
        arc.write(TARGET)
        arc = ArcArchive.from_file(TARGET)
    bad = check(arc)
    print('drx_textures_members: %d added, %d entries now, %s -> %s md5 %s'
          % (added, len(arc.entries), 'PASS' if not bad else 'FAIL: ' + '; '.join(bad),
             TARGET.name, _md5(TARGET.read_bytes())))
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
