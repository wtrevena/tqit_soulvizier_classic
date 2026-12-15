"""occult_hunting_recharge - GOLDEN-6: the recharge stand-ins inside Occult + Hunting (build107, R-266).

THE DEFECT (audit TEXT-17, TEXT-V3; the golden half of TEXT-LANE-1). SV's text replaced the base
CooldownTime line with the bare word 'Recharge' and rewrote global stat tags so a skill printed
its recharge through a STAND-IN field (skillCooldownReductionModifier, defensiveFear,
defensiveConvert, defensiveConfusion) holding the cooldown again. The stand-ins go stale (Flash
Powder: stand-in 15, real cooldown 6 since Will's F5 rework) and skills without one print a bare
'Recharge' (Blade Fury, Rapid Construction, Art of the Hunt's buff).

THIS MODULE MIRRORS THE TEXT LANE'S NAMED DEFAULT (the SVAERA route: soa restored the base
wording and dropped the stand-ins) inside the two golden masteries only. The rule, applied to
every golden-captured Occult/Hunting skill record that carries a NON-ZERO stand-in:
  - on a non-buff Skill_* record the field is a stand-in: removed;
  - on a buff / passive record (SkillBuff_*, Skill_Passive*) it is a live stat: removed only
    where SVAERA's twin of the same record lacks it (true for all four here).
Zero-valued template defaults print nothing in either text regime and are left alone. With the
text lane's CooldownTime restored, each of these skills prints its real skillCooldownTime.

ROUTE (one-line way back): set ROUTE = 'fallback' if the text lane ships its FALLBACK instead (SV
wording kept): then only Flash Powder's stand-in is corrected 15 -> 6 and nothing is removed. The
golden waivers cover both routes (same drift keys). Dropping this module restores build105.

Records and fields touched (build105 value asserted first, fail-loud):
"""

MODULE_NAME = "GOLDEN-6 Occult/Hunting recharge stand-ins (mirror of the text lane's SVAERA route)"

ROUTE = 'svaera'        # NAMED DEFAULT; 'fallback' = Flash Powder 15 -> 6 only

_S = r'records\skills\stealth' + '\\'
_H = r'records\skills\hunting' + '\\'
_CD = 'skillCooldownReductionModifier'
_FEAR = 'defensiveFear'
_CONV = 'defensiveConvert'
_CONF = 'defensiveConfusion'

# (record, Class at build105, stand-in field, build105 values, skillCooldownTime at build105)
STANDINS = (
    # ---- Occult (mastery 5) ----
    (_S + 'drx_scrap.dbr', 'Skill_AttackProjectile', _CD, [8.0], [8.0]),
    (_S + 'drx_summon_shadow_stalker.dbr', 'Skill_SpawnPet', _CD, [60.0], [60.0]),
    (_S + 'drxcalculatedstrike.dbr', 'Skill_AttackWeaponCharge', _FEAR,
     [6.0, 5.75, 5.5, 5.25, 5.0, 4.75, 4.5, 4.0, 3.25, 2.5, 1.75, 1.0],
     [6.0, 5.75, 5.5, 5.25, 5.0, 4.75, 4.5, 4.0, 3.25, 2.5, 1.75, 1.0]),
    (_S + 'drxdarklings.dbr', 'Skill_AttackProjectileSpawnPet', _CD, [30.0], [30.0]),
    (_S + 'drxdarklings_darkaperture.dbr', 'Skill_Modifier', _CONV,
     [-5.4, -6.3, -7.2, -8.1, -9.0, -9.9, -10.8, -12.6, -13.5, -14.4, -15.3, -17.4],
     [-5.4, -6.3, -7.2, -8.1, -9.0, -9.9, -10.8, -12.6, -13.5, -14.4, -15.3, -17.4]),
    (_S + 'drxflashpowder.dbr', 'Skill_AttackRadius', _CD, [15.0], [6.0]),
    (_S + 'drxlaytrap.dbr', 'Skill_AttackProjectileAreaEffect', _CD,
     [9.75, 9.5, 9.25, 9.0, 8.75, 8.5, 8.25, 8.0, 7.75, 7.5, 7.25, 7.0, 6.75, 6.5, 6.25, 6.0],
     [9.75, 9.5, 9.25, 9.0, 8.75, 8.5, 8.25, 8.0, 7.75, 7.5, 7.25, 7.0, 6.75, 6.5, 6.25, 6.0]),
    (_S + 'drxlaytrap_petmodifier_multishotbolttrap.dbr', 'Skill_AttackProjectileSpawnPet', _CD,
     [60.0], [60.0]),
    (_S + 'drxlethalstrike.dbr', 'Skill_AttackWeaponBlink', _FEAR, [14.0], [14.0]),
    (_S + 'drxpoisongasbomb.dbr', 'Skill_ProjectileModifier', _CONF, [2.0], [2.0]),
    (_S + 'drxpoisongasbomb_shrapnel.dbr', 'Skill_ProjectileModifier', _CONF, [2.0], [2.0]),
    (_S + 'drxthrowingknife.dbr', 'Skill_AttackProjectileBurst', _CD, [6.0], [6.0]),
    # ---- Hunting (mastery 6) ----
    (_H + 'drxcallofthehuntbuff.dbr', 'SkillBuff_Passive', _FEAR, [180.0], [180.0]),
    (_H + 'drxcorneredrage.dbr', 'Skill_PassiveOnLifeBuffSelf', _FEAR, [180.0], [180.0]),
    (_H + 'drxensnarebuff.dbr', 'SkillBuff_DebufTrap', _FEAR, [3.0], [3.0]),
    (_H + 'drxmonsterlure.dbr', 'Skill_AttackProjectileSpawnPet', _CD, [20.0], [20.0]),
    (_H + 'drxspear_tempest.dbr', 'Skill_AttackWeapon', _CD, [10.0], [10.0]),
    (_H + 'drxstudypreybuff.dbr', 'SkillBuff_Debuf', _FEAR, [8.0], [8.0]),
    (_H + 'drxtakedown.dbr', 'Skill_AttackWeaponCharge', _FEAR, [8.0], [8.0]),
    (_H + 'drxtakedown_eviscerate.dbr', 'Skill_AttackWeapon', _CD, [6.0], [6.0]),
)
_FLASH = _S + 'drxflashpowder.dbr'

__doc__ += ''.join('  %s :: %s %r\n' % (r.rsplit('\\', 1)[-1], f, v) for r, _c, f, v, _cd in STANDINS)


def _norm(p):
    return str(p).replace('/', '\\').lower()


def _vals(db, rec, field):
    for k, tf in (db.get_fields(rec) or {}).items():
        if k.split('###')[0] == field:
            return list(tf.values)
    return None


def _same(a, b):
    return a is not None and len(a) == len(b) and all(abs(float(x) - float(y)) < 0.01
                                                      for x, y in zip(a, b))


def apply(db, tags=None):
    print("\n=== GOLDEN-6: Occult/Hunting recharge stand-ins (route %s) ===" % ROUTE)
    if ROUTE not in ('svaera', 'fallback'):
        raise SystemExit('occult_hunting_recharge: unknown ROUTE %r' % ROUTE)
    m = {_norm(n): n for n in db.record_names()}
    resolved = []
    for path, cls, field, was, cd in STANDINS:
        rec = m.get(_norm(path))
        if rec is None:
            raise SystemExit('occult_hunting_recharge: record missing %s' % path)
        got_cls = db.get_field_value(rec, 'Class')
        if got_cls != cls:
            raise SystemExit('occult_hunting_recharge: %s Class %r, expected %r (drift)'
                             % (rec, got_cls, cls))
        if not _same(_vals(db, rec, field), was):
            raise SystemExit('occult_hunting_recharge: %s %s=%r, expected %r (drift)'
                             % (rec, field, _vals(db, rec, field), was))
        cur_cd = _vals(db, rec, 'skillCooldownTime')
        # Flash Powder: Will's F5 rework (apply_svc_patches._apply_flashpowder_rework) sets its
        # cooldown 15 -> 6 inside run_registry_gates, i.e. AFTER this registry module runs, so at
        # apply() time it still reads SV's 15 (the shipped arz reads 6). Accept either.
        if _norm(path) == _norm(_FLASH) and _same(cur_cd, [15.0]):
            cur_cd = [6.0]
        if not _same(cur_cd, cd):
            raise SystemExit('occult_hunting_recharge: %s skillCooldownTime=%r, expected %r (drift)'
                             % (rec, _vals(db, rec, 'skillCooldownTime'), cd))
        resolved.append((rec, field))
    if ROUTE == 'fallback':
        rec = m[_norm(_FLASH)]
        db.set_field(rec, _CD, 6.0)          # existing FLOAT field: no dtype
        print('  fallback route: Flash Powder skillCooldownReductionModifier 15 -> 6 (nothing removed)')
        return
    for rec, field in resolved:
        if not db.remove_field(rec, field):
            raise SystemExit('occult_hunting_recharge: could not remove %s from %s' % (field, rec))
        print('  removed stand-in %-30s from %s' % (field, rec))
    print('=== GOLDEN-6: %d stand-ins removed (%d Occult, %d Hunting) ===\n' % (
        len(resolved), sum(1 for r, _ in resolved if '\\stealth\\' in _norm(r)),
        sum(1 for r, _ in resolved if '\\hunting\\' in _norm(r))))


def verify(db, tags=None):
    m = {_norm(n): n for n in db.record_names()}
    bad = []
    for path, _cls, field, _was, _cd in STANDINS:
        rec = m.get(_norm(path))
        v = _vals(db, rec, field) if rec else None
        if ROUTE == 'svaera' and v is not None and any(float(x) != 0 for x in v):
            bad.append('%s still carries %s=%r' % (path, field, v))
        if ROUTE == 'fallback' and _norm(path) == _norm(_FLASH) and not _same(v, [6.0]):
            bad.append('Flash Powder stand-in %r != 6' % (v,))
    if bad:
        raise SystemExit('occult_hunting_recharge verify FAIL:\n  ' + '\n  '.join(bad))
    print('  occult_hunting_recharge verify OK (route %s, %d records)' % (ROUTE, len(STANDINS)))
