r"""GATE (build107 behaviour lane, R-265 / R-266): what the mastery skills and their pets DO.

The build105 all-mastery audit (local/audit106/mastery_audit.json) found a family of
defects that every existing gate passed: a mastery bar whose ladder FALLS mid-way (Defense
elemental resistance 8.0 -> 0.8 at mastery 41), a skill whose only visual and a pet whose
run clips point into SVAERA arcs the mod does not ship (Storm Frost Nova, Dream Image), a
pet that names a special attack that does not exist (Dream Nightmare), sound records that
name files no archive carries (Bone Fiend bite, Dissemination, Thorn Sprites), a chain
visual naming a missing shader (Lineal Chains), and player animation rows that lack a
token vanilla binds on the same weapon row (War Horn, Phalanx, Taunt, Nether Strike,
Volley). This gate holds every one of those classes, one ARM per class, over the 11
mastery trees the HUD can open (PC skillTree1..12 minus the quest reward tree):

  B1 LADDER     no numeric array on a tree skill rises and then FALLS (a mid-ladder drop)
                unless it is byte-equal to vanilla's own array on the same record.
  B2 R266_PIN   Earth Meteor (drxmeteor) skillCooldownTime == 40 (Will's order, R-266).
  B3 SVAERA_ARC every '_DRX_Effects\' / '_DRX_Meshes\' / '_DRX_Textures\' path a record
                names resolves in the mod's OWN shipped arcs (those archive names exist in
                no base arc), and every asset a shipped _DRX_Effects .pfx names resolves.
  B4 SUMMON     every pet-skill reference (skillNameN, specialAttackNSkillName,
                initialSkillName, dyingSkillName, buffSelfSkillName) on every tier of every
                pet a tree skill spawns resolves as a record in mod UNION base.
  B5 SOUND      every sound record a tree skill, a spawned pet, or a skill such a pet casts
                (one hop: the B4 pet-skill fields) names resolves, and every file its
                soundNameN lists resolves (mod arcs, base Resources, base Audio);
                a miss that vanilla ships identically (the same field value on the same
                record, or the same sound record failing the same way) is a vanilla
                convention and is skipped (e.g. the Nature wolves' SpiritAnimalCastPak).
  B6 SHADER     every Class Lightning record a tree skill, spawned pet or pet skill names
                has a Shader and Texture that resolve.
  B7 ANIM_ROW   for every token a castable tree skill names, every weapon row on which the
                base AE PC table binds that token also binds it in the mod's table (both
                tables). Modifiers and passives are never cast directly and are skipped.
                Only indices 1..24 count: Game.dll's PC table loader reads
                <row>SpecialAnim/Speed/Ref 1..24 and nothing past it (0x100f3630: inc edi,
                call, cmp edi,0x18, jl), so a binding at 25+ is a binding the game never sees.
                Speed (BL-R266-BEHAVIOUR-10): each of the 14 bindings the b107 builder adds
                (B107_SPEED_BINDINGS in both tables) carries a SpecialAnimSpeed equal to the
                one base gives the same row and token. The 44 older speedless bindings are
                Will's decision (BL-R266-BEHAVIOUR-6) and are not checked here.

Named exceptions are (arm, subject, detail) triples with a reason; an exception that no
longer fires is itself RED (STALE_EXCEPTION), so the list cannot rot. Occult and Hunting
(R-266 golden) findings are named exceptions only; this lane edits none of their records.

USAGE
  py tools/gate_mastery_behaviour.py <mod.arz> <mod Resources dir> <game dir>
  py tools/gate_mastery_behaviour.py --negtest <fixed.arz> <mod Resources dir> <game dir>
      in-memory plants on the fixed build: every plant must go RED on its own arm, the
      unplanted run GREEN.
  py tools/gate_mastery_behaviour.py --base-control <game dir>
      calibration: vanilla TQAE alone must have zero B4 / B6 findings.
exit 0 = PASS, 1 = FAIL, 2 = usage / load error.
"""
import copy
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arz_patcher import ArzDatabase, DATA_TYPE_STRING, DATA_TYPE_FLOAT   # noqa: E402
from validate_render_chain import EngineArcResolver     # noqa: E402

PC_RECORD = r'records\xpack\creatures\pc\malepc01.dbr'
PC_ANM_TABLES = (r'records\creature\pc\anm\anm_malepc01.dbr',
                 r'records\creature\pc\anm\anm_femalepc.dbr')
METEOR = r'records\skills\earth\drxmeteor.dbr'
METEOR_CD = 40.0          # R-266: "change meteor recharge from 60 to like 40"
SVAERA_ARCS = ('_drx_effects', '_drx_meshes', '_drx_textures')
ANIM_IDX_MAX = 24         # Game.dll PC anim-table loader reads indices 1..24 (see B7)
GOLDEN = ('Occult', 'Hunting')
# the (row, token) pairs tools/build_svc_database.py _B107_ANIM_ROW_TOKENS copies from base
# into both PC tables (7 per table, 14 bindings); B7 holds each one's speed to base's
B107_SPEED_BINDINGS = (('sHanded', 'Taunt'), ('dHanded', 'Taunt'), ('spear', 'Taunt'),
                       ('spear', 'LethalStrike'), ('bow', 'LethalStrike'),
                       ('bow', 'TripleHit'), ('dualRanged', 'CallOfTheHunt'))
_TREE_MASTERY = (('warfare', 'Warfare'), ('defensive', 'Defense'), ('earth', 'Earth'),
                 ('storm', 'Storm'), ('stealth', 'Occult'), ('hunting', 'Hunting'),
                 ('nature', 'Nature'), ('spirit', 'Spirit'), ('dream', 'Dream'),
                 ('runemaster', 'Runemaster'), ('neidan', 'Neidan'))
_PET_SKILL_RE = re.compile(r'^(skillName\d+|specialAttack\d+SkillName|initialSkillName|'
                           r'dyingSkillName|buffSelfSkillName)$')
_ASSET_RE = re.compile(rb'[A-Za-z0-9_][A-Za-z0-9_\\/ .\-]*?\.(?:tex|ssh|pfx|msh)', re.I)

# (arm, subject record lowercased, detail substring lowercased) -> reason
EXCEPTIONS = {
    ('B4', r'records\skills\stealth\drxpet\drx_shadowdemon_', 'xxxdrx_demon_link_attack'):
        "Occult Darklings tiers 07..20 name the switched-off 'xxx' link attack. GOLDEN-2c "
        "withdrawn (golden lane round 2): the real attack costs 80000 mana vs a 45..102 pool "
        "(SV switched it off twice), so repointing would change nothing; Will's call "
        "(BL-R266-GOLDEN-1). KEPT at the build107 integration",
    # build107 integration: the B5 exception for drxpet\drx_demon_death_soundpak.dbr is
    # DELETED: the golden lane's GOLDEN-3 adds that SoundPak record at the missing path (SV's
    # own drx_pet_fx soundpak, 15 fields), so the reference resolves and it went STALE.
    ('B5', r'records\skills\stealth\drxpet\drx_', 'xxxrecords\\sounds\\soundpak\\spells\\'):
        "Occult Darklings pet skills (drx_1stboom_chain_synergy skillHitSound, drx_petskill_boom "
        "and _display skillSwipeSound) carry SV 0.98i's own 'xxx'-prefixed switch-off of a "
        "sound record (byte-equal in SV 0.98i). Golden (R-266): report only; the integrator "
        "DROPS this exception if the golden lane changes them",
}


def _norm(p):
    return str(p).replace('/', '\\').lower().strip()


class Ctx:
    """mod-first record lookup over mod UNION base, plus asset resolution."""

    def __init__(self, db, base, mod_resources, game_dir):
        self.db, self.base = db, base
        self.mmap = {_norm(n): n for n in db.record_names()}
        self.bmap = {_norm(n): n for n in base.record_names()}
        self.game = Path(game_dir)
        self.eng = EngineArcResolver(mod_resources, game_dir)
        self.mod_res = Path(mod_resources)

    def lookup(self, p):
        k = _norm(p)
        if k in self.mmap:
            return self.db, self.mmap[k]
        if k in self.bmap:
            return self.base, self.bmap[k]
        return None, None

    def fields(self, p):
        d, r = self.lookup(p)
        if not r:
            return None
        return {k.split('###')[0]: tf.values for k, tf in d.get_fields(r).items()}

    def base_fields(self, p):
        r = self.bmap.get(_norm(p))
        if not r:
            return None
        return {k.split('###')[0]: tf.values for k, tf in self.base.get_fields(r).items()}

    def is_mod(self, p):
        return _norm(p) in self.mmap

    def asset_ok(self, ref):
        ok, _ = self.eng.resolve(ref)
        if ok:
            return True
        parts = str(ref).replace('/', '\\').split('\\')
        if len(parts) >= 2:   # sounds live in <game>\Audio\<Arc>.arc
            names = self.eng._names(self.eng._arc_in(self.game / 'Audio', parts[0]))
            if names and '/'.join(parts[1:]).lower() in names:
                return True
        return False

    def mod_arc_ok(self, ref):
        """resolve ONLY in the mod's own Resources arcs (the SVAERA-only arc names)."""
        parts = str(ref).replace('/', '\\').split('\\')
        if len(parts) < 2:
            return False
        names = self.eng._names(self.eng._arc_in(self.mod_res, parts[0]))
        return bool(names) and '/'.join(parts[1:]).lower() in names

    def mod_arc_bytes(self, ref):
        parts = str(ref).replace('/', '\\').split('\\')
        arc = self.eng._arc(self.eng._arc_in(self.mod_res, parts[0]))
        if arc is None:
            return None
        inner = '/'.join(parts[1:]).lower()
        for e in arc.entries:
            if e.name and e.name.lower().replace('\\', '/') == inner and e.entry_type == 3:
                return arc.decompress(e)
        return None


def _s(v):
    return str(v[0]).strip() if v and str(v[0]).strip() else ''


def tree_skills(ctx):
    """[(mastery, slot, path)] for the 11 mastery trees (quest reward tree skipped)."""
    pc = ctx.fields(PC_RECORD)
    if not pc:
        raise SystemExit('behaviour gate: PC record missing: %s' % PC_RECORD)
    out = []
    for t in range(1, 13):
        tp = _s(pc.get(f'skillTree{t}'))
        if not tp or _norm(tp).startswith('records\\quests'):
            continue
        mastery = next((m for key, m in _TREE_MASTERY if key in _norm(tp)), None)
        tf = ctx.fields(tp)
        if mastery is None or tf is None:
            raise SystemExit('behaviour gate: skillTree%d %s does not resolve to a known '
                             'mastery tree' % (t, tp))
        for s in range(1, 41):
            sp = _s(tf.get(f'skillName{s}'))
            if sp:
                out.append((mastery, s, sp))
    return out


def spawned_pets(ctx, skills):
    """{pet path lowercased: (mastery, summon skill path, pet path)} over every tier."""
    pets = {}
    for mastery, _slot, sp in skills:
        f = ctx.fields(sp) or {}
        for p in f.get('spawnObjects') or []:
            p = str(p).strip()
            if p:
                pets.setdefault(_norm(p), (mastery, sp, p))
    return pets


def _numeric(v):
    return v and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)


def mid_ladder_drop(vals):
    """index (0-based) of the first fall after a strict rise, for a non-negative ladder
    that is non-decreasing up to it; None if the ladder never does that."""
    v = [float(x) for x in vals]
    if len(v) < 3 or min(v) < 0:
        return None
    for i in range(1, len(v)):
        if v[i] < v[i - 1] - 1e-6:
            rose = any(v[j] > v[j - 1] + 1e-6 for j in range(1, i))
            return i if rose else None
    return None


def check(ctx):
    """Return a list of (arm, mastery, subject, detail) findings (exceptions not applied)."""
    out = []
    skills = tree_skills(ctx)
    pets = spawned_pets(ctx, skills)

    # ---- B1 LADDER --------------------------------------------------------------------
    for mastery, slot, sp in skills:
        if not ctx.is_mod(sp):
            continue   # resolved from base = vanilla itself
        f = ctx.fields(sp) or {}
        bf = ctx.base_fields(sp) or {}
        for k, v in f.items():
            if not _numeric(v):
                continue
            i = mid_ladder_drop(v)
            if i is None:
                continue
            bv = bf.get(k)
            if bv is not None and len(bv) == len(v) and all(
                    abs(float(a) - float(b)) < 1e-6 for a, b in zip(bv, v)):
                continue   # vanilla's own array
            out.append(('B1', mastery, sp, '%s falls %.4g -> %.4g at level %d' % (
                k, float(v[i - 1]), float(v[i]), i + 1)))

    # ---- B2 R-266 Meteor pin ----------------------------------------------------------
    mf = ctx.fields(METEOR) or {}
    cd = mf.get('skillCooldownTime')
    if not cd or any(abs(float(x) - METEOR_CD) > 1e-6 for x in cd):
        out.append(('B2', 'Earth', METEOR, 'skillCooldownTime %r != %s (R-266)' % (cd, METEOR_CD)))

    # ---- B3 SVAERA-only arc closure (whole arz) ---------------------------------------
    pfx_seen = set()
    for n in ctx.db.record_names():
        for k, tf in ctx.db.get_fields(n).items():
            for val in tf.values:
                if not isinstance(val, str):
                    continue
                ref = val.strip()
                first = _norm(ref).split('\\', 1)[0]
                if first not in SVAERA_ARCS:
                    continue
                if not ctx.mod_arc_ok(ref):
                    out.append(('B3', '-', n, '%s = %s not in the shipped %s.arc' % (
                        k.split('###')[0], ref, ref.replace('/', '\\').split('\\')[0])))
                elif _norm(ref).endswith('.pfx') and _norm(ref) not in pfx_seen:
                    pfx_seen.add(_norm(ref))
                    data = ctx.mod_arc_bytes(ref) or b''
                    for m in _ASSET_RE.findall(data):
                        s = m.decode('latin-1')
                        ok = ctx.mod_arc_ok(s) if _norm(s).split('\\', 1)[0] in SVAERA_ARCS \
                            else ctx.asset_ok(s)
                        if not ok:
                            out.append(('B3', '-', ref, 'pfx names unresolved %s' % s))

    # ---- B4 SUMMON chain ----------------------------------------------------------------
    for _k, (mastery, sp, p) in sorted(pets.items()):
        pf = ctx.fields(p)
        if pf is None:
            out.append(('B4', mastery, sp, 'spawnObjects %s does not resolve' % p))
            continue
        for k, v in pf.items():
            if _PET_SKILL_RE.match(k) and _s(v) and ctx.lookup(_s(v))[1] is None:
                out.append(('B4', mastery, p, '%s = %s does not resolve' % (k, _s(v))))

    # ---- B5 SOUND chain + B6 Lightning shader -------------------------------------------
    subjects = [(m, sp) for m, _s_, sp in skills] + [(m, p) for (m, _sp, p) in pets.values()]
    seen = {_norm(x) for _m, x in subjects}
    for _k, (mastery, _sp, p) in sorted(pets.items()):   # one hop: the skills pets cast
        for k, v in sorted((ctx.fields(p) or {}).items()):
            if _PET_SKILL_RE.match(k) and _s(v) and _norm(_s(v)) not in seen:
                seen.add(_norm(_s(v)))
                subjects.append((mastery, _s(v)))
    for mastery, subj in subjects:
        if not ctx.is_mod(subj):
            continue
        f = ctx.fields(subj) or {}
        for k, v in f.items():
            ref = _s(v)
            if not ref.lower().endswith('.dbr'):
                continue
            if 'Sound' in k:
                sf = ctx.fields(ref)
                if sf is None:
                    bsubj = ctx.base_fields(subj) or {}
                    if _s(bsubj.get(k)) != ref:   # else vanilla ships the same dead ref
                        out.append(('B5', mastery, subj, '%s = %s does not resolve' % (k, ref)))
                    continue
                bad = [_s(sv) for sk, sv in sf.items()
                       if re.match(r'^soundName\d+$', sk) and _s(sv) and not ctx.asset_ok(_s(sv))]
                if bad:
                    bsf = ctx.base_fields(ref)
                    vanilla = bsf is not None and all(
                        _s(bsf.get(sk)) == _s(sv) for sk, sv in sf.items()
                        if re.match(r'^soundName\d+$', sk))
                    if not vanilla:
                        out.append(('B5', mastery, subj, '%s -> %s names unresolved %s' % (
                            k, ref, ', '.join(bad))))
            else:
                lf = ctx.fields(ref)
                if lf and _s(lf.get('Class')) == 'Lightning':
                    for fk in ('Shader', 'Texture'):
                        a = _s(lf.get(fk))
                        if not a or not ctx.asset_ok(a):
                            out.append(('B6', mastery, ref, '%s = %r does not resolve' % (fk, a)))

    # ---- B7 ANIM rows: mod row binds every token base binds on that row -----------------
    tokens = {}
    for mastery, _slot, sp in skills:
        f = ctx.fields(sp) or {}
        tok = _s(f.get('skillSpecialAnimationName'))
        cls = _s(f.get('Class')).lower()
        if tok and not ('modifier' in cls or 'secondary' in cls or cls.startswith('skill_passive')):
            tokens.setdefault(tok.lower(), (mastery, sp))
    for tbl in PC_ANM_TABLES:
        mrows, brows = _anim_rows(ctx.fields(tbl) or {}), _anim_rows(ctx.base_fields(tbl) or {})
        for tok, (mastery, sp) in sorted(tokens.items()):
            for row, btoks in sorted(brows.items()):
                if tok in btoks and tok not in mrows.get(row, set()):
                    out.append(('B7', mastery, tbl, 'row %s lacks %r (base binds it; %s)' % (
                        row, tok, sp)))
    # B7 speed (BL-R266-BEHAVIOUR-10): each of the b107 builder's 14 bindings (7 per
    # table) carries the SpecialAnimSpeed base gives the same row and token
    for tbl in PC_ANM_TABLES:
        out += _b107_speed_findings(ctx.fields(tbl) or {}, ctx.base_fields(tbl) or {}, tbl)
    return out


def _row_token_indices(f, row, tok):
    out = []
    for k, v in f.items():
        m = re.match(r'(.+?)SpecialAnimRef(\d+)$', k)
        if m and m.group(1) == row and _s(v).lower() == tok.lower() \
                and 1 <= int(m.group(2)) <= ANIM_IDX_MAX:
            out.append(int(m.group(2)))
    return sorted(out)


def _b107_speed_findings(mf, bf, tbl):
    out = []
    for row, tok in B107_SPEED_BINDINGS:
        # Collect EVERY base index's speed for this row and token: the b107 builder keeps
        # the LAST base index it walks, so a base row that binds the token twice with
        # different speeds is ambiguous and is RED here rather than silently agreeing
        # with one side (vet minor BEHAVIOUR-10-firstvslast).
        bspeeds = set()
        for i in _row_token_indices(bf, row, tok):
            v = bf.get('%sSpecialAnimSpeed%d' % (row, i))
            if v:
                bspeeds.add(round(float(v[0]), 6))
        if not bspeeds:
            out.append(('B7', '-', tbl, 'speed: base row %s binds %r with no SpecialAnimSpeed '
                        '(the b107 spec expects one)' % (row, tok)))
            continue
        if len(bspeeds) > 1:
            out.append(('B7', '-', tbl, 'speed: base row %s binds %r at several indices with '
                        'different speeds %s' % (row, tok, sorted(bspeeds))))
            continue
        bspeed = next(iter(bspeeds))
        for i in _row_token_indices(mf, row, tok):
            v = mf.get('%sSpecialAnimSpeed%d' % (row, i))
            if not v:
                out.append(('B7', '-', tbl, 'speed: row %s index %d binds %r with no '
                            'SpecialAnimSpeed (base speed %.4g)' % (row, i, tok, bspeed)))
            elif abs(float(v[0]) - bspeed) > 1e-6:
                out.append(('B7', '-', tbl, 'speed: row %s index %d binds %r at speed %.4g, '
                            'base %.4g' % (row, i, tok, float(v[0]), bspeed)))
    return out


def _anim_rows(f):
    rows = {}
    for k, v in f.items():
        m = re.match(r'(.+?)SpecialAnimRef(\d+)$', k)
        if m and _s(v) and 1 <= int(m.group(2)) <= ANIM_IDX_MAX:
            rows.setdefault(m.group(1), set()).add(_s(v).lower())
    return rows


def _excepted(finding):
    arm, _m, subj, detail = finding
    for (ea, es, ed), _why in EXCEPTIONS.items():
        if ea == arm and _norm(subj).startswith(es) and ed in detail.lower():
            return (ea, es, ed)
    return None


def evaluate(ctx, verbose=True):
    """(red findings, stale exceptions)."""
    found = check(ctx)
    red, used = [], set()
    for fnd in found:
        ex = _excepted(fnd)
        if ex:
            used.add(ex)
            if verbose:
                print('  EXCEPTION %s %s :: %s (%s)' % (fnd[0], fnd[2], fnd[3], EXCEPTIONS[ex]))
        else:
            red.append(fnd)
    stale = [e for e in EXCEPTIONS if e not in used]
    return red, stale


def load(arz_path, mod_resources, game_dir):
    db = ArzDatabase.from_arz(Path(arz_path))
    base = ArzDatabase.from_arz(Path(game_dir) / 'Database' / 'database.arz')
    return Ctx(db, base, mod_resources, game_dir)


def validate(arz_path, mod_resources, game_dir, ctx=None):
    ctx = ctx or load(arz_path, mod_resources, game_dir)
    print('=' * 72)
    print('MASTERY BEHAVIOUR GATE (build107: ladder, Meteor pin, SVAERA arcs, summon chain, '
          'sounds, shader, anim rows)')
    red, stale = evaluate(ctx)
    for arm, mastery, subj, detail in red:
        print('  %s FAIL [%s] %s :: %s' % (arm, mastery, subj, detail))
    for e in stale:
        print('  STALE_EXCEPTION %s %s %s :: %s' % (e[0], e[1], e[2], EXCEPTIONS[e]))
    if red or stale:
        print('RESULT: FAIL (%d finding(s), %d stale exception(s))' % (len(red), len(stale)))
        return 1
    print('RESULT: PASS (7 arms, %d named exception(s) in use)' % len(EXCEPTIONS))
    return 0


def negtest(arz_path, mod_resources, game_dir):
    ctx = load(arz_path, mod_resources, game_dir)
    db = ctx.db

    def rec(p):
        r = ctx.mmap.get(_norm(p))
        if not r:
            raise SystemExit('negtest: %s not in the mod arz (is this the FIXED build?)' % p)
        return r

    DM = r'records\skills\defensive\drxdefensivemastery.dbr'
    FX = r'records\effects\_drx_effects\storm\storm_frostnova_fx.dbr'
    DC = r'records\xpack\skills\dream\pet\anm\anm_dreamcopy.dbr'
    NM = r'records\xpack\skills\dream\pet\nightmare_05.dbr'
    BF = r'records\xpack\sounds\soundpak\monsters\bonefiend_bite.dbr'
    DS = r'records\skills\nature\drxregrowth_dissemination.dbr'
    WC = r'records\skills\warfare\effects\warchain_lightning.dbr'
    DSURGE = r'records\xpack\skills\dream\pet\drxnightmare_dreamsurge.dbr'
    MT = r'records\xpack\creatures\pc\malepc01.dbr'

    def p_ladder():   # the build105 shape: 0.2/level to 8.0 at 40, then SV's 0.8 at 41
        v = db.get_field_value(rec(DM), 'defensiveElementalResistance')
        db.set_field(rec(DM), 'defensiveElementalResistance',
                     list(v[:40]) + [round(0.8 * (i + 1), 1) for i in range(len(v) - 40)])

    def p_meteor():
        db.set_field(rec(METEOR), 'skillCooldownTime', 60.0)

    def p_fx():
        db.set_field(rec(FX), 'effectFile', r'_DRX_Effects\skills_FX\storm\nosuch_b107.pfx')

    def p_anim():
        db.set_field(rec(DC), 'bowRunAnim', r'_DRX_Meshes\Creatures\pc\female\anm\nosuch_b107.anm')

    def p_pet():
        if db.get_field_value(rec(NM), 'specialAttack3SkillName') is not None:
            raise SystemExit('negtest: nightmare_05 still carries specialAttack3SkillName')
        db.set_field(rec(NM), 'specialAttack3SkillName',      # a NEW field: explicit dtype
                     r'records\xpack\skills\dream\drxpet\petskills\dreampet_timefieldbuff.dbr',
                     DATA_TYPE_STRING)

    def p_sound():
        db.set_field(rec(BF), 'soundName1', r'Sounds\XPack\Monster\Bone Fiend\bonefiend_bite_01.wav')

    def p_soundrec():
        db.set_field(rec(DS), 'skillHitSound',
                     r'Records\Sounds\SoundPak\Spells\Lightning\ChainLightningtHitPak.dbr')

    def p_shader():
        db.set_field(rec(WC), 'Shader', r'Shaders\effects\trailcombine.ssh')

    def p_row():
        t = rec(PC_ANM_TABLES[0])
        for k, tf in db.get_fields(t).items():
            if k.split('###')[0].startswith('bowSpecialAnimRef') and tf.values \
                    and str(tf.values[0]).strip().lower() == 'triplehit':
                tf.values = ['Rest']
                db._modified.add(t)
                return
        raise SystemExit('negtest: no TripleHit on the bow row (FIXED build?)')

    def p_row_far():  # Volley moved past the loader's 1..24 read range
        t = rec(PC_ANM_TABLES[0])
        for k, tf in db.get_fields(t).items():
            if k.split('###')[0].startswith('bowSpecialAnimRef') and tf.values \
                    and str(tf.values[0]).strip().lower() == 'triplehit':
                tf.values = ['Rest']
                db._modified.add(t)
                db.set_field(t, 'bowSpecialAnimRef30', 'TripleHit', DATA_TYPE_STRING)  # new
                return
        raise SystemExit('negtest: no TripleHit on the bow row (FIXED build?)')

    def p_petsound():  # a skill a pet casts (one hop) names a missing sound record
        db.set_field(rec(DSURGE), 'skillHitSound',
                     r'records\sounds\soundpak\spells\storm\nosuch_b107pak.dbr')

    def p_speed():    # P1 (BL-R266-BEHAVIOUR-10): the b107 Taunt binding loses its speed
        t = rec(PC_ANM_TABLES[0])
        if str(db.get_field_value(t, 'sHandedSpecialAnimRef19') or '').strip().lower() \
                != 'taunt':
            raise SystemExit('negtest: anm_malepc01 sHanded 19 is not Taunt (FIXED build?)')
        if not db.remove_field(t, 'sHandedSpecialAnimSpeed19'):
            raise SystemExit('negtest: anm_malepc01 has no sHandedSpecialAnimSpeed19')

    def p_speed_ambig():  # P2: BASE binds Taunt twice in the row at different speeds
        bt = ctx.bmap.get(_norm(PC_ANM_TABLES[0]))
        if not bt:
            raise SystemExit('negtest: %s not in the base arz' % PC_ANM_TABLES[0])
        if ctx.base.get_field_value(bt, 'sHandedSpecialAnimRef23') is not None:
            raise SystemExit('negtest: base anm_malepc01 already has sHandedSpecialAnimRef23')
        ctx.base.set_field(bt, 'sHandedSpecialAnimRef23', 'Taunt', DATA_TYPE_STRING)  # new
        ctx.base.set_field(bt, 'sHandedSpecialAnimSpeed23', 9.0, DATA_TYPE_FLOAT)    # new

    real_bytes = ctx.mod_arc_bytes

    def p_pfx():      # a shipped .pfx that names an asset no arc carries
        def fake(ref):
            data = real_bytes(ref)
            return None if data is None else data + b'\x00_DRX_Effects\\textures\\nosuch_b107.tex\x00'
        ctx.mod_arc_bytes = fake

    plants = [('B1', 'Defense elemental resistance falls at 41', DM, p_ladder),
              ('B3', 'Frost Nova pfx names an unshipped texture', None, p_pfx),
              ('B2', 'Meteor recharge back to 60', METEOR, p_meteor),
              ('B3', 'Frost Nova pfx not shipped', FX, p_fx),
              ('B3', 'Dream Image bow run clip not shipped', DC, p_anim),
              ('B4', 'Nightmare names the missing Time Field skill', NM, p_pet),
              ('B5', 'Bone Fiend bite names a file AE lacks', BF, p_sound),
              ('B5', 'Dissemination hit sound record in the wrong folder', DS, p_soundrec),
              ('B6', 'Lineal Chains names a missing shader', WC, p_shader),
              ('B7', 'Volley token gone from the bow row', PC_ANM_TABLES[0], p_row),
              ('B7', 'Volley bound only at index 30 (past the loader)', PC_ANM_TABLES[0],
               p_row_far),
              ('B7', 'P1 Taunt sHanded 19 speed removed (b107 binding)', PC_ANM_TABLES[0],
               p_speed),
              ('B7', 'P2 base binds Taunt sHanded twice, different speeds',
               ('base', PC_ANM_TABLES[0]), p_speed_ambig),
              ('B5', 'Nightmare Dream Surge (pet skill) hit sound missing', DSURGE,
               p_petsound)]
    ok = True
    red, stale = evaluate(ctx, verbose=False)
    if red or stale:
        print('NEGTEST: the UNPLANTED fixed build is not GREEN (%d red, %d stale)' % (
            len(red), len(stale)))
        for r_ in red:
            print('   ', r_)
        ok = False
    else:
        print('NEGTEST clean run: GREEN')
    for arm, what, target, plant in plants:
        tdb = db
        if isinstance(target, tuple):   # ('base', path): a plant in the BASE arz
            tdb, r = ctx.base, ctx.bmap.get(_norm(target[1]))
        else:
            r = rec(target) if target else None
        saved = copy.deepcopy(tdb.get_fields(r)) if r else None
        plant()
        red, _st = evaluate(ctx, verbose=False)
        hit = [x for x in red if x[0] == arm]
        others = [x for x in red if x[0] != arm]
        if r:
            tdb._decoded_cache[r] = saved
        ctx.mod_arc_bytes = real_bytes
        verdict = 'RED' if hit and not others else 'NOT-RED'
        print('NEGTEST %s %-55s -> %s (%d hit%s)' % (arm, what, verdict, len(hit),
                                                    '' if not others else ', OTHER ARMS %s' % others))
        if hit:
            print('        first hit: %s :: %s' % (hit[0][2], hit[0][3]))
        if verdict != 'RED':
            ok = False
    red, stale = evaluate(ctx, verbose=False)
    if red or stale:
        print('NEGTEST: plants did not restore cleanly')
        ok = False
    print('NEGTEST RESULT: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


def base_control(game_dir):
    """Calibration: the vanilla TQAE database.arz alone (no mod, no exceptions). Only the
    arms with a vanilla meaning run: B4 summon chain and B6 Lightning shader (B1/B5/B7 skip
    vanilla-identical data by construction; B2/B3 name mod-only things). Must be GREEN."""
    base = ArzDatabase.from_arz(Path(game_dir) / 'Database' / 'database.arz')
    ctx = Ctx(base, base, Path(game_dir) / 'Resources', game_dir)
    sk = tree_skills(ctx)
    print('  base-control coverage: %d vanilla tree skills, %d spawned pet records' % (
        len(sk), len(spawned_pets(ctx, sk))))
    hits = [x for x in check(ctx) if x[0] in ('B4', 'B6')]
    for x in hits:
        print('  BASE-CONTROL %s [%s] %s :: %s' % x)
    print('BASE-CONTROL RESULT: %s (%d vanilla finding(s) on B4/B6)' % (
        'PASS' if not hits else 'FAIL', len(hits)))
    return 0 if not hits else 1


def main(argv):
    args = list(argv[1:])
    if args[:1] == ['--base-control'] and len(args) == 2:
        return base_control(args[1])
    neg = '--negtest' in args
    args = [a for a in args if a != '--negtest']
    if len(args) != 3:
        print(__doc__)
        return 2
    if neg:
        return negtest(*args)
    return validate(*args)


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
