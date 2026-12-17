#!/usr/bin/env python3
r"""PUSH GATE 1/4: dist == work for EVERY packaged file (BL-R266-SHIP-2).

THE DEFECT CLASS
----------------
SteamCMD uploads dist\workshop\content, which only scripts/package_workshop.ps1 fills
from work\SoulvizierClassic. Nothing else keeps the two in sync, so a stale dist can ship
straight past every other gate. Push gate 1/4 used to hash four coupled artifacts (arz,
Text, Levels, Quests); every other packaged file (Creatures.arc, BL-R257-DEBT-1; the three
_DRX arcs, BL-R266-LAYOUT-8; the XPack stubs; ...) could be stale or missing in dist and
the upload would still go out.

THE INVARIANT
-------------
The dist wrapper holds exactly what package_workshop.ps1 would copy from work, byte for
byte, and nothing else. The copy rule is mirrored exactly:
  Database\SoulvizierClassic.arz       -> database\SoulvizierClassic.arz
  every top-level Resources\*.arc      -> resources\<name>
  every file under every Resources subfolder, recursively -> resources\<sub>\...
  Maps\** (only when it holds files)   -> maps\**
Names are compared case-insensitively (Windows). Each pair is md5-compared. A mismatch,
a file missing on either side, or a dist file with no work source exits 1 and names
every offender. Nothing is written to work or dist.

USAGE
  py tools/check_dist_coupling.py --work <work\SoulvizierClassic> --dist <dist\workshop\content\SoulvizierClassic>
  py tools/check_dist_coupling.py --negtest --work <work mod dir> --scratch <scratch dir>
      copies the work files into TWO scratch trees (a scratch work and a scratch dist
      packaged by the same rule), then plants defects ONLY in the scratch dist: a control
      that must pass, a flipped byte in _DRX_Effects.arc, a deleted Creatures.arc and an
      extra file, each of which must exit 1 naming the file. Never plants into a real
      work, dist or DEV folder.

EXIT  0 = every packaged file equal; 1 = a mismatch, missing or extra file; 2 = usage.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path


def md5(path, _chunk=1 << 22):
    h = hashlib.md5()
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(_chunk), b''):
            h.update(block)
    return h.hexdigest()


def _files_under(root):
    return sorted(p for p in Path(root).rglob('*') if p.is_file())


def expected_pairs(work):
    """[(dist-relative path as package_workshop.ps1 writes it, work source Path)].
    Mirrors package_workshop.ps1's copy rule exactly (see the module docstring)."""
    work = Path(work)
    pairs = [(Path('database') / 'SoulvizierClassic.arz',
              work / 'Database' / 'SoulvizierClassic.arz')]
    res = work / 'Resources'
    if res.is_dir():
        for p in sorted(res.iterdir()):
            if p.is_file() and p.name.lower().endswith('.arc'):
                pairs.append((Path('resources') / p.name, p))
        for sub in sorted(d for d in res.iterdir() if d.is_dir()):
            for f in _files_under(sub):
                pairs.append((Path('resources') / sub.name / f.relative_to(sub), f))
    maps = work / 'Maps'
    if maps.is_dir():
        files = _files_under(maps)
        if files:
            for f in files:
                pairs.append((Path('maps') / f.relative_to(maps), f))
    return pairs


def _key(rel):
    return str(rel).replace('/', '\\').lower()


def check(work, dist, out=print):
    """Returns the list of offender lines (empty = coupled)."""
    work, dist = Path(work), Path(dist)
    problems = []
    if not work.is_dir():
        return [f'work mod dir not found: {work}']
    if not dist.is_dir():
        return [f'dist wrapper dir not found: {dist}']
    pairs = expected_pairs(work)
    dist_files = {_key(p.relative_to(dist)): p for p in _files_under(dist)}
    seen = set()
    equal = 0
    for rel, src in pairs:
        k = _key(rel)
        seen.add(k)
        dst = dist_files.get(k)
        if not src.is_file():
            problems.append(f'MISSING IN WORK: {src} (expected source of dist {rel})')
            continue
        if dst is None:
            problems.append(f'MISSING IN DIST: {rel} (work source {src})')
            continue
        hw, hd = md5(src), md5(dst)
        if hw != hd:
            problems.append(f'MISMATCH: {rel}  work={hw[:8]}  dist={hd[:8]}')
        else:
            equal += 1
            out(f'  OK {rel} ({hw[:8]})')
    for k, p in sorted(dist_files.items()):
        if k not in seen:
            problems.append(f'EXTRA IN DIST (no work source): {p.relative_to(dist)}')
    out(f'dist coupling: {equal} of {len(pairs)} packaged files equal; '
        f'{len(dist_files)} files in dist')
    return problems


def _run_self(work, dist):
    r = subprocess.run([sys.executable, str(Path(__file__).resolve()),
                        '--work', str(work), '--dist', str(dist)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, r.stdout + r.stderr


def _package_copy(work, dist):
    """Copy work into a scratch dist by the mirrored package rule."""
    if dist.exists():
        shutil.rmtree(dist)
    for rel, src in expected_pairs(work):
        dst = dist / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)


def negtest(real_work, scratch):
    real_work, scratch = Path(real_work).resolve(), Path(scratch).resolve()
    # the plants go only under the scratch dir, never into a real work or dist tree:
    # refuse a scratch dir that overlaps the real work tree or the repo's work/ or dist/.
    repo = real_work.parent.parent
    for real in (real_work, repo / 'work', repo / 'dist'):
        if scratch == real or real in scratch.parents or scratch in real.parents:
            print(f'NEGTEST refused: scratch {scratch} overlaps the real tree {real}')
            return False
    swork = scratch / 'work' / 'SoulvizierClassic'
    sdist = scratch / 'dist' / 'SoulvizierClassic'
    print(f'NEGTEST copying the packaged work files into {swork} and {sdist} ...')
    if swork.exists():
        shutil.rmtree(swork)
    for rel, src in expected_pairs(real_work):
        # scratch work keeps the work layout (Database/Resources/Maps)
        rel_work = src.relative_to(real_work)
        dst = swork / rel_work
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    _package_copy(swork, sdist)
    n = len(expected_pairs(swork))
    print(f'NEGTEST scratch trees ready: {n} packaged files')

    results = []

    def case(label, want_rc, must_name=None):
        rc, text = _run_self(swork, sdist)
        ok = rc == want_rc and (must_name is None or must_name.lower() in text.lower())
        offenders = [l for l in text.splitlines()
                     if l.startswith(('MISMATCH', 'MISSING', 'EXTRA'))]
        print(f'  {"PASS" if ok else "FAIL"}  {label}: exit {rc} (want {want_rc})'
              + (f'; names {must_name}' if must_name else '')
              + (f'\n          {offenders}' if offenders else ''))
        results.append(ok)

    case('control: scratch dist == scratch work', 0)

    # P1: one byte flipped in the scratch dist _DRX_Effects.arc
    eff = sdist / 'resources' / '_DRX_Effects.arc'
    with open(eff, 'r+b') as fh:
        fh.seek(1024)
        b = fh.read(1)
        fh.seek(1024)
        fh.write(bytes([b[0] ^ 0xFF]))
    case('plant P1: one byte flipped in dist _DRX_Effects.arc', 1, '_DRX_Effects.arc')
    with open(eff, 'r+b') as fh:
        fh.seek(1024)
        fh.write(b)

    # P2: scratch dist Creatures.arc deleted
    cre = sdist / 'resources' / 'Creatures.arc'
    held = scratch / 'held_Creatures.arc'
    shutil.move(str(cre), str(held))
    case('plant P2: dist Creatures.arc deleted', 1, 'Creatures.arc')
    shutil.move(str(held), str(cre))

    # P3: an extra scratch dist file with no work source
    extra = sdist / 'resources' / 'XPack2' / 'stale_extra.arc'
    extra.parent.mkdir(parents=True, exist_ok=True)
    extra.write_bytes(b'not packaged by package_workshop')
    case('plant P3: an extra dist file', 1, 'stale_extra.arc')
    extra.unlink()

    # P4: a work file with no dist copy is also named (a new arc added after packaging)
    new = swork / 'Resources' / 'NewAfterPackage.arc'
    new.write_bytes(b'added to work after package_workshop ran')
    case('plant P4: a work .arc missing from dist', 1, 'NewAfterPackage.arc')
    new.unlink()

    # P5: names compare case-insensitively (Windows): a case-only rename is still equal
    lv = sdist / 'resources' / 'Levels.arc'
    tmp = sdist / 'resources' / 'levels_tmp.arc'
    lv.rename(tmp)
    tmp.rename(sdist / 'resources' / 'LEVELS.ARC')
    case('plant P5: a case-only rename in dist stays equal', 0)
    (sdist / 'resources' / 'LEVELS.ARC').rename(tmp)
    tmp.rename(lv)

    case('control again after restoring every plant', 0)
    ok = all(results)
    print(f'NEGTEST {"PASS" if ok else "FAIL"} ({sum(results)}/{len(results)})')
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--work', required=True, help='the work mod dir (work\\SoulvizierClassic)')
    ap.add_argument('--dist', help='the dist wrapper dir (dist\\workshop\\content\\SoulvizierClassic)')
    ap.add_argument('--negtest', action='store_true')
    ap.add_argument('--scratch', help='--negtest: scratch dir for the two copied trees')
    a = ap.parse_args()
    if a.negtest:
        if not a.scratch:
            print('--negtest needs --scratch <dir>')
            return 2
        return 0 if negtest(a.work, a.scratch) else 1
    if not a.dist:
        print('--dist is required (or --negtest)')
        return 2
    problems = check(a.work, a.dist)
    if problems:
        for p in problems:
            print(p)
        print(f'ABORT: dist != work ({len(problems)} offender(s)). dist/workshop is STALE: '
              f'run package_workshop.ps1 first, then re-run the upload.')
        return 1
    print('dist coupling: PASS (every packaged file equal, no missing or extra file)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
