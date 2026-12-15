r"""build107 INTEGRATION UNION PROOF (R-265 / R-266): the integrated database must equal build106
plus exactly the union of the five lanes' change sets, field for field.

Model. Every lane was cut from 845ea6d (build105 code), so each lane's change set is
D(L) = diff(build105, lane arz). build106 (the R-264 golem, shipped) is one more change set,
D(b106) = diff(build105, build106). The integrated build was cut from build106 plus the five
lane merges, so for EVERY record r of build105 / any lane / build106 / integrated:

  changers(r) = the change sets that touch r
  expected(r) = build105(r)                       when no change set touches r
              = that set's version of r           when exactly one does
              = the field-level merge             when several do: each field takes the value of
                                                  the one set that changed it (or the common value
                                                  when several changed it identically); two sets
                                                  writing DIFFERENT values to one field = CONFLICT
  integrated(r) must equal expected(r): record present / absent, exact-case name, record header
  class, every field's dtype and values (floats compared at float32 bit level), and field order
  (single-changer records: exactly that set's order; multi-changer records: every set's own
  relative order of the fields it holds is preserved).

Anything else is UNEXPLAINED and fails the proof (exit 1). The output also lists the
integrated-vs-build106 ADDED / REMOVED / MODIFIED records and every record two or more
change sets touched, with its fields and which set owns each.

Usage:
  py tools/debug/b107_union_proof.py <build105.arz> <build106.arz> <integrated.arz> \
      wiring=<arz> layout=<arz> behaviour=<arz> golden=<arz> text=<arz> [--workers N]
  py tools/debug/b107_union_proof.py --text <build106 Text.arc> <integrated Text.arc> \
      <lane>=<lane Text.arc> ...
      Text.arc tags (first definition wins, the engine's rule), per file: every lane's tag
      changes against build106's Text.arc must be present in the integrated Text.arc with the
      lane's value, and no other tag may differ (a tag two lanes change differently = CONFLICT).
"""
import hashlib
import struct
import sys
from collections import OrderedDict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from arz_patcher import ArzDatabase  # noqa: E402

DT_INT, DT_FLOAT, DT_STRING, DT_BOOL = 0, 1, 2, 3


def _canon_values(dtype, values):
    if dtype == DT_FLOAT:
        return tuple(struct.pack('<f', float(v)).hex() for v in values)
    if dtype in (DT_INT, DT_BOOL):
        return tuple(int(v) for v in values)
    return tuple(str(v) for v in values)


def canon_record(db, name):
    """-> (header class, ((field, occurrence), dtype, canon values) in order)."""
    out, seen = [], {}
    for k, tf in db.get_fields(name).items():
        f = k.split('###')[0]
        occ = seen.get(f, 0)
        seen[f] = occ + 1
        out.append(((f, occ), tf.dtype, _canon_values(tf.dtype, tf.values)))
    return db._record_types.get(name, ''), tuple(out)


def _hash_file(path):
    db = ArzDatabase.from_arz(Path(path))
    h = {}
    for n in db.record_names():
        h[n] = hashlib.md5(repr(canon_record(db, n)).encode('utf-8')).hexdigest()
    return path, h


class Lazy:
    def __init__(self, path):
        self.path, self._db = path, None

    @property
    def db(self):
        if self._db is None:
            self._db = ArzDatabase.from_arz(Path(self.path))
        return self._db

    def rec(self, name):
        if not self.db.has_record(name):
            return None
        return canon_record(self.db, name)


def main(argv):
    workers = 8
    if '--workers' in argv:
        i = argv.index('--workers'); workers = int(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    if len(argv) != 9:
        print(__doc__); return 2
    p105, p106, pint = argv[1:4]
    lanes = OrderedDict()
    for a in argv[4:]:
        k, v = a.split('=', 1); lanes[k] = v
    sets = OrderedDict([('b106', p106)] + list(lanes.items()))
    paths = [p105, pint] + list(sets.values())
    print('hashing %d databases with %d workers ...' % (len(paths), workers))
    with Pool(min(workers, len(paths))) as pool:
        H = dict(pool.map(_hash_file, paths))
    h105, hint = H[p105], H[pint]
    hs = {k: H[v] for k, v in sets.items()}

    # exact-case name checks
    def lower_map(h):
        m = {}
        for n in h:
            m.setdefault(n.lower(), []).append(n)
        return m
    bad = 0
    lm105 = lower_map(h105)
    for label, h in [('integrated', hint)] + list(hs.items()):
        for low, ns in lower_map(h).items():
            if len(ns) > 1:
                print('FAIL  %s has two records differing only in case: %s' % (label, ns)); bad += 1
            if low in lm105 and ns[0] != lm105[low][0]:
                print('NOTE  %s renames the case of %s -> %s' % (label, lm105[low][0], ns[0]))

    # change sets at record level
    def rec_changes(h):
        ch = {}
        for n in set(h105) | set(h):
            a, b = h105.get(n), h.get(n)
            if a != b:
                ch[n] = 'ADDED' if a is None else ('REMOVED' if b is None else 'MODIFIED')
        return ch
    D = {k: rec_changes(h) for k, h in hs.items()}
    for k, d in D.items():
        c = {t: sum(1 for v in d.values() if v == t) for t in ('ADDED', 'REMOVED', 'MODIFIED')}
        print('D(%s) vs build105: ADDED %d / REMOVED %d / MODIFIED %d' % (k, c['ADDED'], c['REMOVED'], c['MODIFIED']))
    DI = rec_changes(hint)

    touched = set().union(*[set(d) for d in D.values()])
    # 1. records no change set touches must be byte-equal (canonically) to build105
    untouched_diff = sorted(set(DI) - touched)
    for n in untouched_diff:
        print('FAIL  UNEXPLAINED record %s: %s in integrated vs build105, no change set touches it' % (n, DI[n]))
        bad += 1

    L = {'b105': Lazy(p105), 'int': Lazy(pint)}
    for k, v in sets.items():
        L[k] = Lazy(v)
    multi = []
    for n in sorted(touched):
        owners = [k for k, d in D.items() if n in d]
        base = L['b105'].rec(n)
        got = L['int'].rec(n)
        if len(owners) == 1:
            exp = L[owners[0]].rec(n)
            if exp != got:
                bad += 1
                print('FAIL  %s (owner %s): integrated differs from the owner\'s version' % (n, owners[0]))
                _explain(exp, got)
            continue
        # multi-owner: field-level merge
        versions = {k: L[k].rec(n) for k in owners}
        multi.append((n, owners))
        if base is None or any(v is None for v in versions.values()) or got is None:
            ok = got is not None and all(v == got for v in versions.values())
            if not ok:
                bad += 1
                print('FAIL  %s: added/removed by several sets with different results %s' % (n, owners))
            continue
        bf = {key: (dt, vals) for key, dt, vals in base[1]}
        hdrs = {k: v[0] for k, v in versions.items()}
        exp_hdr = base[0]
        hdr_ch = {k: h for k, h in hdrs.items() if h != base[0]}
        if len(set(hdr_ch.values())) > 1:
            bad += 1; print('FAIL  %s: header class CONFLICT %s' % (n, hdr_ch))
        elif hdr_ch:
            exp_hdr = list(hdr_ch.values())[0]
        if got[0] != exp_hdr:
            bad += 1; print('FAIL  %s: header %r, expected %r' % (n, got[0], exp_hdr))
        vf = {k: {key: (dt, vals) for key, dt, vals in v[1]} for k, v in versions.items()}
        keys = set(bf)
        for k in vf:
            keys |= set(vf[k])
        gf = {key: (dt, vals) for key, dt, vals in got[1]}
        exp = {}
        owner_of = {}
        for key in keys:
            b = bf.get(key)
            changes = {k: vf[k].get(key) for k in vf if vf[k].get(key) != b}
            if not changes:
                if b is not None:
                    exp[key] = b
                continue
            vals = set(changes.values())
            if len(vals) > 1:
                bad += 1; print('FAIL  %s field %s: CONFLICT %s' % (n, key, changes)); continue
            v = vals.pop()
            owner_of[key] = sorted(changes)
            if v is not None:
                exp[key] = v
        for key in sorted(set(exp) | set(gf)):
            if exp.get(key) != gf.get(key):
                bad += 1
                print('FAIL  %s field %s: integrated %s, expected %s (owners %s)'
                      % (n, key, gf.get(key), exp.get(key), owner_of.get(key, 'none')))
        # order: each set's relative order of its own fields preserved in the integrated order
        gorder = [key for key, _, _ in got[1]]
        gpos = {key: i for i, key in enumerate(gorder)}
        for k, v in versions.items():
            seq = [key for key, _, _ in v[1] if key in gpos]
            if [gpos[x] for x in seq] != sorted(gpos[x] for x in seq):
                bad += 1; print('FAIL  %s: field order of set %s not preserved' % (n, k))
        print('MULTI %s  owners=%s' % (n, ','.join(owners)))
        for key in sorted(owner_of):
            print('        %-42s <- %s  value %s' % ('%s[%d]' % key, '+'.join(owner_of[key]),
                                                     _short(exp.get(key))))

    # integrated vs build106
    h106 = hs['b106']
    add = sorted(set(hint) - set(h106)); rem = sorted(set(h106) - set(hint))
    mod = sorted(n for n in set(hint) & set(h106) if hint[n] != h106[n])
    print('\nINTEGRATED vs BUILD106: ADDED %d / REMOVED %d / MODIFIED %d' % (len(add), len(rem), len(mod)))
    for n in add:
        print('  ADDED    %s  [%s]' % (n, ','.join(k for k, d in D.items() if n in d)))
    for n in rem:
        print('  REMOVED  %s  [%s]' % (n, ','.join(k for k, d in D.items() if n in d)))
    lane_only = set().union(*[set(d) for k, d in D.items() if k != 'b106'])
    for n in mod:
        own = [k for k, d in D.items() if n in d and k != 'b106']
        print('  MODIFIED %s  [%s]' % (n, ','.join(own) or 'NONE'))
        if not own:
            bad += 1; print('FAIL  %s differs from build106 but no lane touches it' % n)
    # every lane-touched record must differ from build106 unless the lane's change equals b106's
    for n in sorted(lane_only):
        if n not in set(add) | set(rem) | set(mod):
            bad += 1; print('FAIL  %s: a lane changed it but integrated equals build106' % n)
    gol = [n for n in D['b106']]
    print('\nbuild106 golem records (D(b106)): %s' % gol)
    for n in gol:
        others = [k for k, d in D.items() if n in d and k != 'b106']
        same = hint.get(n) == h106.get(n)
        print('  %s: integrated == build106 %s; lanes touching it: %s' % (n, same, others or 'none'))
        if not same or others:
            bad += 1
    print('\nmulti-owner records: %d' % len(multi))
    print('UNION PROOF: %s (%d problem(s))' % ('PASS' if bad == 0 else 'FAIL', bad))
    return 0 if bad == 0 else 1


def _arc_tags(path):
    """{(file lower, tag): value} with the first definition per file winning, plus the
    merged {tag: value} over all files (first definition wins across files in arc order)."""
    from arc_patcher import ArcArchive
    arc = ArcArchive.from_file(Path(path))
    per, merged = {}, {}
    ents = arc.entries.values() if isinstance(arc.entries, dict) else arc.entries
    for e in ents:
        n = getattr(e, 'name', '') or ''
        data = arc.get_file(n)
        if not data:
            continue
        text = (data.decode('utf-16') if data[:2] in (b'\xff\xfe', b'\xfe\xff')
                else data.decode('utf-8-sig', errors='replace'))
        for line in text.splitlines():
            if '=' not in line or line.lstrip().startswith('//'):
                continue
            k, _, v = line.partition('=')
            k = k.strip()
            per.setdefault((n.lower(), k), v)
            merged.setdefault(k, v)
    return per, merged


def text_main(argv):
    if len(argv) < 5:
        print(__doc__); return 2
    base_p, int_p = argv[2], argv[3]
    lanes = OrderedDict(a.split('=', 1) for a in argv[4:])
    _, base = _arc_tags(base_p)
    _, got = _arc_tags(int_p)
    exp, owner, bad = dict(base), {}, 0
    for k, p in lanes.items():
        _, lt = _arc_tags(p)
        ch = {t for t in set(base) | set(lt) if base.get(t) != lt.get(t)}
        print('D(%s) vs build106 Text: %d tag(s) changed (%d added, %d removed, %d modified)'
              % (k, len(ch), sum(1 for t in ch if t not in base), sum(1 for t in ch if t not in lt),
                 sum(1 for t in ch if t in base and t in lt)))
        for t in ch:
            if t in owner and exp.get(t) != lt.get(t):
                bad += 1; print('FAIL  tag %s: CONFLICT %s vs %s' % (t, owner[t], k))
            owner.setdefault(t, k)
            if lt.get(t) is None:
                exp.pop(t, None)
            else:
                exp[t] = lt[t]
    for t in sorted(set(exp) | set(got)):
        if exp.get(t) != got.get(t):
            bad += 1
            print('FAIL  tag %s: integrated %r, expected %r (owner %s)'
                  % (t, got.get(t), exp.get(t), owner.get(t, 'none')))
    chg = sorted(t for t in set(base) | set(got) if base.get(t) != got.get(t))
    print('INTEGRATED vs BUILD106 Text: %d tag(s) differ, all owned by: %s'
          % (len(chg), sorted({owner.get(t, 'NONE') for t in chg})))
    for t in chg:
        print('  %-8s %s' % ('ADDED' if t not in base else ('REMOVED' if t not in got else 'MODIFIED'), t))
    print('TEXT UNION PROOF: %s (%d problem(s))' % ('PASS' if bad == 0 else 'FAIL', bad))
    return 0 if bad == 0 else 1


def _short(v):
    if v is None:
        return 'REMOVED'
    dt, vals = v
    s = repr(vals)
    return 'dt%d %s' % (dt, s if len(s) < 90 else s[:87] + '...')


def _explain(exp, got):
    if exp is None or got is None:
        print('        expected %s, integrated %s' % ('absent' if exp is None else 'present',
                                                       'absent' if got is None else 'present'))
        return
    if exp[0] != got[0]:
        print('        header %r vs %r' % (got[0], exp[0]))
    ef = {k: (d, v) for k, d, v in exp[1]}
    gf = {k: (d, v) for k, d, v in got[1]}
    for k in sorted(set(ef) | set(gf)):
        if ef.get(k) != gf.get(k):
            print('        %s: integrated %s, owner %s' % (k, _short(gf.get(k)), _short(ef.get(k))))
    if [k for k, _, _ in exp[1]] != [k for k, _, _ in got[1]]:
        print('        field ORDER differs')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--text':
        sys.exit(text_main(sys.argv))
    sys.exit(main(sys.argv))
