"""gate_class_titles - b107 TEXT-LANE-11 (R-266): every class title the game can show
resolves to text and no two mastery pairs share one.

The defect class (build105): SV 0.98i renamed the classic titles without knowing the
AE Runemaster pairs, so 'Trickster' (Occult + Nature, tagCClass35) and 'Shaman'
(Spirit + Nature, tagCClass36) each also named a Runemaster pair: 64 unique titles
for 66 pairs. The fix restored tagCClass35 to the base 'Illusionist' and gave
tagCClass36 SVAERA's 'Hierophant' (build_text_arc).

The 66 title tags (engine-fixed names, no record references them; base Text_EN):
  tagCClass01..36            the 8 classic masteries and their 28 pairs
  xtagCharacterClass01..09   Dream and its 8 pairs
  x2tag_class_*_rm           Runemaster and its 9 pairs
  x4tagNeidan + 10 pairs     Neidan and its 10 pairs
AE also defines a second Runemaster family, x2tagCClass01..10, with the same titles;
it is checked as an alternate (the 56 others plus it must be unique too), so the
check holds whichever family the engine reads.

Resolution = the mod Text.arc first, then the base Text_EN.arc (engine order). Titles
compare case-insensitively on the part before any '//' (SV writes 'Shaman // Spirit
+ Nature'; whether the engine strips that suffix is an in-game question, outside
this check).

usage:
  py tools/gate_class_titles.py [<Text.arc>] [--game <TQAE dir>]
  py tools/gate_class_titles.py --negtest [<Text.arc>]
build_text_arc() calls problems() on every Text build (fail-loud).
exit 0 = PASS, 1 = FAIL, 2 = usage / load error.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

GAME = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Titan Quest Anniversary Edition')

_RM = ('rm', 'warfare', 'defense', 'earth', 'storm', 'hunting', 'stealth', 'nature',
       'spirit', 'dream')
_NEIDAN = ('', 'Storm', 'Defense', 'Earth', 'Nature', 'Warfare', 'Hunting', 'Spirit',
           'Rogue', 'Dream', 'Rune')
COMMON = ([f'tagCClass{i:02d}' for i in range(1, 37)]
          + [f'xtagCharacterClass{i:02d}' for i in range(1, 10)]
          + [f'x4tagNeidan{s}' for s in _NEIDAN])
RUNEMASTER = [f'x2tag_class_{m}_rm' for m in _RM]
RUNEMASTER_ALT = [f'x2tagCClass{i:02d}' for i in range(1, 11)]
assert len(COMMON) + len(RUNEMASTER) == 66


def _title(v):
    return v.split('//')[0].strip().lower()


def problems(mod_tags, base_tags):
    """[str] = every unresolved or shared class title. Empty = PASS."""
    bad = []
    for fam_name, fam in (('Runemaster x2tag_class_*_rm', RUNEMASTER),
                          ('Runemaster x2tagCClass (alternate)', RUNEMASTER_ALT)):
        seen = {}
        for k in COMMON + fam:
            v = mod_tags.get(k, base_tags.get(k))
            if not v or not _title(v):
                bad.append(f"{k}: resolves to nothing ({fam_name} set)")
                continue
            seen.setdefault(_title(v), []).append(k)
        for t, ks in sorted(seen.items()):
            if len(ks) > 1:
                bad.append(f"title {t!r} shared by {ks} ({fam_name} set)")
    return sorted(set(bad))


def _tags(arc_path):
    import gate_recharge_display as grd
    return grd._text_tags(arc_path)


def run(mod_tags, base_tags):
    bad = problems(mod_tags, base_tags)
    for line in bad:
        print("  FAIL " + line)
    print(f"gate_class_titles: {'PASS' if not bad else 'FAIL'} "
          f"({len(COMMON) + len(RUNEMASTER)} titles; problems {len(bad)})")
    return 0 if not bad else 1


def negtest(mod_tags, base_tags):
    results = []

    def check(label, tags, expect_fail):
        rc = run(tags, base_tags)
        good = (rc == 1) == expect_fail
        results.append((label, good))
        print(f"  NEGTEST {label}: {'RED' if rc else 'GREEN'} -> {'ok' if good else 'WRONG'}")

    check('baseline clean', mod_tags, False)
    for label, k, v in (
            ('N1 tagCClass36 back to Shaman', 'tagCClass36', 'Shaman // Spirit + Nature'),
            ('N2 tagCClass35 back to Trickster', 'tagCClass35', 'Trickster // Occult + Nature'),
            ('N3 Neidan pair collides with a classic pair', 'x4tagNeidanRogue', 'Assassin'),
            ('N4 a title resolves to nothing', 'xtagCharacterClass05', ' // Dream + Storm')):
        t = dict(mod_tags)
        t[k] = v
        check(label, t, True)
    bad = [l for l, g in results if not g]
    print(f"gate_class_titles --negtest: {'PASS' if not bad else 'FAIL'} "
          f"({len(results) - len(bad)}/{len(results)} as expected)"
          f"{' WRONG: ' + str(bad) if bad else ''}")
    return 0 if not bad else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('text', nargs='?')
    ap.add_argument('--game', default=str(GAME))
    ap.add_argument('--negtest', action='store_true')
    a = ap.parse_args(argv)
    wt = HERE.parent
    txt = Path(a.text) if a.text else next(
        (p for p in (wt / 'local/build107/Resources/Text.arc',
                     wt / 'work/SoulvizierClassic/Resources/Text.arc') if p.is_file()),
        wt / 'work/SoulvizierClassic/Resources/Text.arc')
    base_arc = Path(a.game) / 'Text' / 'Text_EN.arc'
    for p in (txt, base_arc):
        if not p.is_file():
            print(f"gate_class_titles: missing input {p}")
            return 2
    print(f"gate_class_titles: text {txt}\n  base {base_arc}")
    mod_tags, base_tags = _tags(txt), _tags(base_arc)
    return negtest(mod_tags, base_tags) if a.negtest else run(mod_tags, base_tags)


if __name__ == '__main__':
    sys.exit(main())
