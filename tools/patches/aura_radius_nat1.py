r"""NAT-1 late half of BL-AURA-RADIUS (build110 lane pets, audit 2026-12-17).

tools/patches/aura_radius.py no longer widens the 13 payloads that enemies cast too
(roster key `nat1_splits`); they stay at their Soulvizier 0.98i radius for the
monster side. This module, placed just before the no-op 'visuals' so every pet
builder (r247_boss_forms builds toxeus_hunt_1..3, for example) has run, gives the
player side its own copies: one delivery copy per delivery the player pets use
(buffSkillName repointed to the payload copy) and one payload copy widened like the
original was (party radius), under records\skills\svc_player_auras\ ; then every
pinned player Pet caster is repointed to its copy. No existing path is renamed or
removed. The gate lives in aura_radius.verify() (post-finalization) and in
`py tools/patches/aura_radius.py --verify|--negtest <arz>`.
"""
try:
    from . import aura_radius as _AR
except ImportError:  # standalone import with tools/patches on sys.path
    import aura_radius as _AR

MODULE_NAME = "Aura radius NAT-1 split (player copies of auras enemies also cast)"


def apply(db, tags):
    _AR.apply_nat1_split(db)
