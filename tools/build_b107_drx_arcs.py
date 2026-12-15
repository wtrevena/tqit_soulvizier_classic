r"""build107 behaviour lane (R-265): add SVAERA's own art for two mastery grafts to the
committed minimal arcs under assets/runegolem/ (staged by bootstrap step 2e).

  BEHAVIOUR-7  Dream Image (records\xpack\skills\dream\pet\anm\anm_dreamcopy.dbr, byte-identical
               to SVAERA's) names 5 run clips '_DRX_Meshes\Creatures\pc\female\anm\
               femalepc_{bow,dw,onehand,spear,staff}_run_fix.anm' that only SVAERA's
               _DRX_Meshes.arc carries. They are ADDED to assets/runegolem/_DRX_Meshes.arc
               (the golem members are kept as they are).
  BEHAVIOUR-6  Storm Frost Nova's only visual (storm_frostnova_fx.dbr effectFile
               '_DRX_Effects\skills_FX\storm\storm_frostnova.pfx') lives only in SVAERA's
               _DRX_Effects.arc. A NEW minimal assets/runegolem/_DRX_Effects.arc holds the
               .pfx plus the one texture of its closure that also lives only there
               ('_DRX_Effects\textures\343_whiteflame01.tex'); everything else the .pfx
               names resolves in base AE (Effects.arc, Shaders.arc).

Every member is byte-copied (decompressed bytes, md5-pinned below) from the md5-pinned
SVAERA arcs under SVAERA's own member name; nothing is authored. The script is idempotent
and deterministic (arc_patcher's fixed record FILETIME): re-running it on top of whatever
_DRX_Meshes.arc is committed (e.g. after the build106 golem lane) adds the same 5 members.

usage: py tools/build_b107_drx_arcs.py [--svaera-resources <dir>] [--out-dir <dir>] [--check]
  --check  build into memory and compare with the committed arcs; exit 1 on any difference.
Way back: delete assets/runegolem/_DRX_Effects.arc and its bootstrap list entry; rebuild
_DRX_Meshes.arc without the 5 members (git checkout of the pre-b107 arc).
"""
import argparse
import hashlib
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arc_patcher import ArcArchive          # noqa: E402

REPO = Path(__file__).resolve().parent.parent
ASSETS = REPO / 'assets' / 'runegolem'
SRC_PINS = {'_DRX_Meshes.arc': '8c9e7492c91d237079473516af6f9203',
            '_DRX_Effects.arc': '994ad3a24cdb65d6454e9a3db508e696'}
# (target arc, SVAERA member name, md5 of the decompressed member = the pin)
MEMBERS = (
    ('_DRX_Meshes.arc', 'creatures/pc/female/anm/femalepc_bow_run_fix.anm', '2a655251cee909b59e757be300cd24d7'),
    ('_DRX_Meshes.arc', 'creatures/pc/female/anm/femalepc_dw_run_fix.anm', 'ab9ed506cc41fc67b11a32b82b2fdf92'),
    ('_DRX_Meshes.arc', 'creatures/pc/female/anm/femalepc_onehand_run_fix.anm', '12feffacf04324706a47834eaa5ad0ad'),
    ('_DRX_Meshes.arc', 'creatures/pc/female/anm/femalepc_spear_run_fix.anm', '84d9f51a55104b962853fb68cff684b9'),
    ('_DRX_Meshes.arc', 'creatures/pc/female/anm/femalepc_staff_run_fix.anm', '52f8996f73547899303a7d2ba958caa3'),
    ('_DRX_Effects.arc', 'skills_fx/storm/storm_frostnova.pfx', '7a7bf8cd12a1532f79e59581ff3e9c13'),
    ('_DRX_Effects.arc', 'textures/343_whiteflame01.tex', 'bb67792a28f39185a967b0d932a30252'),
)


def _md5(b):
    return hashlib.md5(b).hexdigest()


def _svaera_resources(given):
    if given:
        return Path(given)
    import check_build_inputs
    arz = check_build_inputs.resolve('svaera_arz', None)
    return Path(arz).resolve().parent.parent / 'Resources'


def build(svaera_res, out_dir):
    out = {}
    src = {}
    for name, pin in SRC_PINS.items():
        p = Path(svaera_res) / name
        if not p.is_file() or _md5(p.read_bytes()) != pin:
            raise SystemExit(f'SVAERA {name} missing or not the pinned bytes ({pin}): {p}')
        src[name] = ArcArchive.from_file(p)
    targets = {}
    cur = ASSETS / '_DRX_Meshes.arc'
    if not cur.is_file():
        raise SystemExit(f'committed golem arc missing: {cur}')
    targets['_DRX_Meshes.arc'] = ArcArchive.from_file(cur)
    targets['_DRX_Effects.arc'] = ArcArchive()
    for arc, member, want in MEMBERS:
        data = src[arc].get_file(member)
        if data is None:
            raise SystemExit(f'SVAERA {arc} lacks {member}')
        if _md5(data) != want:
            raise SystemExit(f'SVAERA {arc}:{member} md5 {_md5(data)} != pin {want}')
        have = targets[arc].get_file(member)
        if have is None:
            targets[arc].add_file(member, data)
        elif have != data:
            raise SystemExit(f'{arc}:{member} already present with DIFFERENT bytes')
        out.setdefault(arc, []).append((member, len(data), _md5(data)))
    paths = {}
    for arc, a in targets.items():
        p = Path(out_dir) / arc
        a.write(p)
        paths[arc] = p
    return paths, out




def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--svaera-resources')
    ap.add_argument('--out-dir', default=str(ASSETS))
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args(argv[1:])
    res = _svaera_resources(a.svaera_resources)
    if a.check:
        with tempfile.TemporaryDirectory() as td:
            paths, out = build(res, td)
            bad = 0
            for arc, p in paths.items():
                c = ASSETS / arc
                same = c.is_file() and c.read_bytes() == p.read_bytes()
                print(f'  {arc}: built {_md5(p.read_bytes())} committed '
                      f'{_md5(c.read_bytes()) if c.is_file() else "-"} -> '
                      f'{"SAME" if same else "DIFFERENT"}')
                bad += not same
            return 1 if bad else 0
    paths, out = build(res, a.out_dir)
    for arc, p in paths.items():
        b = p.read_bytes()
        print(f'{arc}: {len(b)} B md5 {_md5(b)} -> {p}')
        for member, size, md5 in out.get(arc, []):
            print(f'   + {member} ({size} B, md5 {md5})')
        for e in ArcArchive.from_file(p).entries:
            if e.name:
                print(f'     member {e.name}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
