"""
Build Resources/Text.arc for AE Custom Quest deployment.

AE Custom Quest mods load text from Resources/Text.arc containing a single
modstrings.txt file. The game loads base game text first, then overlays mod
text. We only need mod-specific tags in modstrings.txt.

Pipeline:
1. Extract all text from SV 0.98i's Text_EN.arc
2. Consolidate into modstrings.txt (deduplicating tag definitions)
3. Apply Occult mastery label fix
4. Append uber soul tags
5. Pack into Text.arc
"""
import os
import sys
from pathlib import Path
from collections import OrderedDict

sys.path.insert(0, str(Path(__file__).parent))
from arc_patcher import ArcArchive


# Occult mastery fixes (label + missing skill descriptions) authored directly
# into modstrings.txt by this build. Module-level so the mod-tag manifest writer
# can enumerate these as mod-owned tags. The .arz references two of them
# (tagSkillName050 = mastery title, tagNewSkill321DESC = a skill description);
# the two tagMastery* are the mastery-panel labels and tagMasteryDescription05
# is the mastery SELECT-screen blurb.
#
# B-MASTERY-LABEL-1: the ENGINE KEEPS THE FIRST DEFINITION of a duplicated tag
# (byte-proven: with SV's "Rogue Mastery" lines emitted first and this block
# appended at the end, the select screen showed "Rogue"). build_modstrings()
# therefore SKIPS any key in this dict during per-file section emission, making
# this block the SINGLE definition of each key, and a fail-loud duplicate-tag
# gate (check_duplicate_tags) guards the whole file against regressions.
OCCULT_FIX_TAGS = {
    'tagMasteryBrief05': 'Occult',
    'tagMasteryTitle05': 'Occult Mastery',
    # Select-screen mastery description (replaces the vanilla Rogue flavor text
    # SV left in place). Wording drafted from the shipped Occult tree's actual
    # skill set (envenomed blades/knives, Breach + Shadow Grasp, Nether Strike,
    # Darklings + Shadow Stalker summons) - EXACT COPY NEEDS WILL'S SIGN-OFF
    # (Occult is his hand-tuned mastery).
    'tagMasteryDescription05': "The Occultist tempers an assassin's craft with powers drawn from the dark: envenomed blades and flurries of knives for the single kill, and torn-open breaches that grasp, drain, and wither whole packs. Those who walk deepest into the shadow no longer fight alone, for darklings and the shadow stalker answer their call.",
    'tagSkillName050': 'Occult Mastery',
    'tagNewSkill321DESC': 'Infusing the Breach with shadow energy, the Occultist reaches through and grasps enemies, immobilizing them as dark forces sap their life force.',
    # ── B37 Hunting/Occult improvement wave (Will-approved 2026-07-12) ────────
    # Single-definition tags for the H/O wave (DB repoints live in
    # tools/patches/hunting_occult_improvements.py). Emitted once from the fix
    # block; the SV per-file pass skips these keys (they are in _FIX_BLOCK_TAGS),
    # so the golden gate + duplicate-tag gate stay happy. Golden drift on the
    # tag definitions is waived per-key in occult_hunting_golden.json. No em dashes.
    #
    # H2: the two Hunting nodes both labelled "Eviscerate". The SQUARE-icon attack
    # (drxtakedown_eviscerate) keeps "Eviscerate" (tagSkillName090) and gains the
    # description it was missing; the CIRCLE-icon control spin (drxspear_tempest)
    # is renamed "Tempest" (its own record name; its modifier one row up is already
    # "Flayer") and gains a description that reads as the wide fear/confuse/slow
    # control it is - "more like a buff" per Will.
    'tagSVCTempestNAME': 'Tempest',
    'tagSVCTempestDESC': 'A whirling spear storm lashes every enemy around you, filling them with fear, clouding their minds, and slowing their attacks. It is meant to break a crowd apart and hold it, not to kill. ^y(Spear)',
    'tagSVCEviscerateDESC': 'A savage spear cleave that carves through up to three enemies at once, tearing open deep wounds that bleed them for several seconds. ^y(Spear)',
    # H3: two SV authoring errors where the tooltip describes the wrong skill (a
    # "Quillvine grove"). Rewritten to match what the skills actually do.
    'tagSkillDescription171': 'Each shot splinters into a spread of fragmenting arrows that rake the target and nearby foes, adding piercing damage and leaving them bleeding. ^y(Bow)',
    'tagSkillDescription172': 'Trains a barbed strike into your attacks: a chance for each hit to gouge deeper, piercing armor and opening a heavy bleeding wound. ^y(Spear or Bow)',
    # H6: Nether Strike is flagged usable with Bow (the record sets Bow=1) but its
    # tooltip read "^y(All Melee Weapons)", hiding the blink-shot from bow builds.
    # Only the weapon line changes; amgoz's body copy is kept verbatim.
    'tagDRXlethalstrikeDESC': 'Speed through the shadow realm unseen to deliver an attack with terrifying momentum that will greatly multiply damage and penetration. ^y(All Melee Weapons or Bow)',
}

# Non-Occult display-string corrections, same single-definition mechanism as
# OCCULT_FIX_TAGS (skipped during per-file SV emission; emitted once in the fix
# block; guarded by the duplicate-tag gate; folded into the mod-tag manifest).
# B-AREA-NAME-1: SV 0.98i's own text ships tagMZoneGoM=Duister (upstream
# leftover), so the Garden of Merchants zone displayed 'Duister' on the minimap.
# NOTE deliberately NOT touched (out of scope per the area-name audit): the
# sibling tagMPortalGoM still reads 'Duister Portal' - flagged for Will.
TEXT_FIX_TAGS = {
    'tagMZoneGoM': 'Garden of Merchants',
    # b46r3 (Will 2026-07-13): area-label region name for crypt_floor1 (the Uber Dungeon). Its
    # 0x17 REGION list was EMPTY, so the top-right banner retained the teleport-origin region
    # "Village of Helos". svaera_plus_portals injects a minted region GUID into crypt's 0x17 REGION
    # list (apply_0x17_region_labels) AND adds the matching SD REGION record (add_sv_region_labels)
    # pointing its display tag here. Named "The Obsidian Halls" to match the build36 treasure-
    # roulette content + the "Traveler: The Obsidian Halls" hub NPC. (Round 2 targeted the wrong
    # 0x17 slot - the audio GUID 59c096c3 - and was a no-op; round 3 uses the REGION list.)
    # DEPLOY COUPLING: this Text tag + the map's new SD region ship together (contract_sd_tags
    # fails loud if this tag is missing when the SD references it).
    'tagSVCRegionObsidianHalls': 'The Obsidian Halls',
    # D7 (Will 2026-07-09) + b79 (Will 2026-07-16): the hidden blood-cave chest reward
    # quest is renamed to "Toxeus the Murderer, Devourer of Blood's Stash" (the exact
    # boss-name possessive; matches tagMonsterHemorrheus = "Toxeus the Murderer, Devourer
    # of Blood"). tagSQECTitle is the chest quest journal/reward title; single-definition
    # here (skipped during SV emission, dup-gated). The reward-popup mirror tagTitleTagTESTER
    # is updated to match below; the chest's in-world container NAME (tagHiddenChestNAME) is
    # renamed just below. No em dashes.
    'tagSQECTitle': "Toxeus the Murderer, Devourer of Blood's Stash",
    # b79 (Will 2026-07-16): the CHEST's in-world display name. The D7 rename only touched
    # the quest title (tagSQECTitle) - the container itself (hidden_bloodcave_chest_01/02/03,
    # all 3 tiers, description=tagHiddenChestNAME, DB-verified as the ONLY 3 records using this
    # tag) still read "Esti's Hidden Chest". Retag it to the boss's possessive. Single-definition
    # override (skipped during SV emission, dup-gated); tagHiddenChestNAME is a DRX/base tag so
    # the override rides this sanctioned block. Only THIS chest renames; "Esti" as a separate SV
    # character elsewhere (if any) is untouched.
    'tagHiddenChestNAME': "Toxeus the Murderer, Devourer of Blood's Hidden Chest",
    # b79 round 2 (Will 2026-07-16): the chest REWARD-QUEST full-text popup. When the
    # player opens the chest the reward panel shows tagSQECTitle (the quest title, renamed
    # above to "Toxeus the Murderer, Devourer of Blood's Stash") over this body line. Round 1
    # renamed the title + container name but MISSED this body tag, so the panel read title
    # "Toxeus..." over body "You found Esti's hidden chest." tagSQECFullText is the LAST
    # residual "Esti" string in the whole Text.arc (the only other "Esti" match is the
    # unrelated base word "Estimated time left" in install.txt). SV source (xuniqueequipment.txt,
    # defined twice, both identical) = "You found Esti's hidden chest. ^n^W&BRewarded :
    # ^n&S^rMythic Formula". Retag the possessive to the boss (matching tagHiddenChestNAME's
    # exact capitalization "Toxeus the Murderer, Devourer of Blood's Hidden Chest") and keep
    # the "^n^W&BRewarded : ^n&S^rMythic Formula" suffix byte-exact. Single-definition override
    # (skipped during SV emission via _FIX_BLOCK_TAGS, so the two identical SV defs cannot trip
    # the duplicate-tag gate); folded into the mod-tag manifest via TEXT_FIX_TAGS.keys().
    'tagSQECFullText': ("You found Toxeus the Murderer, Devourer of Blood's Hidden "
                        "Chest. ^n^W&BRewarded : ^n&S^rMythic Formula"),
    # B-SUPRA-NOTIFY-1: the tester-tag notification strings are ALREADY
    # resolved by QUEST_INTEGRATION_TAGS below (tagLOCATIONTAGTESTER /
    # tagTitleTagTESTER); do not redefine them here or the duplicate-tag gate
    # fails (verified 2026-07-08, build29).
    # D15 (Will, build31): Fortitude + skill-point potions get the same dark
    # red ^M color as the experience potions (tagNewItem6=^MPotion of
    # Experience). Each tag is used by EXACTLY ONE record (arz-wide reverse
    # scan, zero sharing - see BACKLOG D15 recon). SV-upstream tags, so the
    # override rides this sanctioned single-definition block.
    'tagNewItem3': '^MLesser Potion of Fortitude',
    'tagNewItem70': '^MPotion of Fortitude',
    'tagNewItem4': '^MLesser Potion of Learning',
    'tagNewItem69': '^MPotion of Learning',
    # build36 A3 (Sanguine Tithe green-name polish, Will's "the blood harness guys
    # with the green name"): the 3 Sileni (DRX bloodabomination) name tags get the
    # {^G} green prefix so they read green in-game, the same way the Emberscale-
    # source Flameguard Slayer is flagged green. Single-definition override here
    # (skipped during SV per-file emission, emitted once in the fix block) so it
    # cannot trip the duplicate-tag gate; folded into the mod-tag manifest via
    # TEXT_FIX_TAGS.keys() so validate_tags treats them as mod-owned + present.
    'tagAbomDW': '{^G}Sileni - Carver',
    'tagAbomSpear': '{^G}Sileni - Impaler',
    'tagAbomBrute': '{^G}Sileni - Butcher',
    # F7b (build36 fix wave): the grafted Earth Rupture skill is Staff-OR-Bow
    # (lane B graft), but its 0.98i tooltip (tagRuptureDESC in xuniqueequipment.txt)
    # reads "^y(Staff Only)". Overriding it here (single-definition; SV emission
    # skips _FIX_BLOCK_TAGS keys, so no duplicate-tag-gate trip - the exact reason
    # lane B could NOT fix it via the uber_soul_tags data path) corrects the
    # weapon restriction to match the skill.
    # b107 TEXT-LANE-5 (R-266): since b38 renamed the graft (drxrupture) to "Flame
    # Surge" this tag is used ONLY by SV's own Rupture, drxflamesurge, whose record
    # (and drxflamesurge_barrage's) takes Staff=1 + RangedOneHand=1 (thrown), no Bow
    # (SV 0.98i's own flags). The note now names what the record accepts. Way back:
    # restore "^y(Staff or Bow)". The bow-taking graft keeps its own tag below.
    'tagRuptureDESC': ("Connects the player's tumultuous earth energies to their "
                       "weapon, causing projectiles to explode on impact. "
                       "^y(Staff or Thrown)"),
    # ── B100 WEAPON/HAND GATE HONESTY (Will 2026-07-29) ─────────────────────
    # Will asked whether Blade Mastery's chance-to-dodge applies with any
    # weapon or only sword/dagger/axe. Ground truth (full evidence chain in
    # tools/patches/weapon_gate_truth.py): the record
    # records\skills\stealth\drx_dual_blade.dbr is ONE Skill_Passive carrying
    # all four bonuses (dodge %, defensive ability, attack speed %, offensive
    # ability %) behind ONE availability gate - Sword=1, Axe=1, dualWieldOnly=1.
    # Game.dll Skill::SetAvailability (0x10245BC0) returns unavailable
    # (reason 4 = "Skill Requires Equipment") unless BOTH
    # Skill::QualifyingWeapon() - an OR over the two equipped weapon types
    # against the record's list - AND Skill::QualifyingHandState() - which for
    # dualWieldOnly demands EquipManager::GetHandState() in {2,7}, i.e. an
    # actual WEAPON in the off hand - hold. Skill_Passive does not override
    # SetAvailability (vtable slot 54 == Skill::SetAvailability, byte-checked),
    # so passive modifiers are gated exactly like attacks.
    # The old text ("...able to wield two weapons at once ... ^y(Swords/
    # Daggers/Axes)") states the GRANT but never the REQUIREMENT, and its
    # parenthetical reads as "hold one of these", which is neither necessary
    # (a club in the other hand is fine) nor sufficient (sword + shield, or a
    # lone sword, gets nothing at all). The two added clauses are the GAME'S
    # OWN wording for these two fields: "Allows and requires dual wielding."
    # is verbatim x2tagSkillRunesDescription010 (Runemaster Reckless Offense,
    # the one vanilla dualWieldOnly record with a dedicated tooltip), and
    # "Requires at least one <weapons>." is verbatim the shape of
    # tagSkillDescription015 (War Wind - Lacerate). "Dagger" is kept because
    # TQAE has no dagger class: every dagger/knife in this mod, including the
    # mod's own drxitem\supra\wep_dagger.dbr, is Class=WeaponMelee_Sword, so
    # daggers qualify AS swords. amgoz1's first two sentences are untouched.
    # MECHANICS ARE NOT CHANGED HERE - narrowing/widening the gate is a balance
    # call and therefore Will's (WILL_RULINGS R-101). Occult is hand-tuned, so
    # the A7 golden guard carries an owner_approved_overrides entry for this
    # tag: the wording is vetoable in place.
    'tagBladeMasteryDESC': ("The Occultist is able to wield two weapons at once. "
                            "With lighter blades, the Occultist can attack with "
                            "greater proficiency and speed. {^n}{^y}Allows and "
                            "requires dual wielding.  Requires at least one "
                            "sword, dagger, or axe."),
    # B100 sibling, same defect class: Warfare "Parry"
    # (records\skills\warfare\drxdodge attack.dbr) is a Skill_Passive whose ONLY
    # bonus is characterDodgePercent (3..30) and which carries dualWieldOnly=1
    # with an EMPTY qualifying-weapon list - so its dodge is dead unless the
    # player holds a weapon in each hand, and its shipped description never said
    # so. Its old tag (tagSkillDescription192) is SHARED with
    # records\skills\nature\pet\naturepetdodge_1%perlevelx100.dbr (no dual gate),
    # so per the standing re-point-over-edit-a-shared-tag preference (R-41) the
    # record is repointed onto this NEW mod-owned tag by
    # tools/patches/weapon_gate_truth.py and the shared tag is left alone. Body
    # text = the vanilla tagSkillDescription192 wording, byte-for-byte (two
    # spaces after the first sentence, as vanilla), plus the gate clause.
    # No weapon-class clause: this record restricts no weapon class at all.
    'tagParryDESC': ("Even the sturdiest armor has its chinks.  The best way to "
                     "stay alive is to not get hit. {^n}{^y}Allows and requires "
                     "dual wielding."),
    # -- b107 TEXT LANE (R-265/R-266, build105 mastery audit) --
    # TEXT-LANE-3: Lineal Chains + Doom Bond shipped with no description (SV 0.98i);
    # SVAERA's own two strings, verbatim. Wired by build_svc_database MOD_DESC_FIX_TAGS.
    'tagNewSkill340Desc': ("You bind chains at the enemy's legs, immobilizing them "
                           "and hampering their ability to fight."),
    'tagNewSkill341Desc': ("Your Lineal Chains herald the doom of your enemies, "
                           "shattering their nerves and reducing their ability to "
                           "defend themselves."),
    # TEXT-LANE-4: the graft pair keeps its b38 names (Flame Surge / Flame Arch) but
    # gets its own descriptions (the borrowed vanilla 113/103 texts describe a hand
    # spell with three flame jets; 113 is shared by 166 monster records, so it is
    # never overridden). Wording = SVAERA's own text for these two records
    # (tagRuptureDESC / tagFlareDESC there), cut to what the records do and accept:
    # drxrupture Staff=1 Bow=1, one exploding projectile; drxrupture_flare Staff=1
    # Bow=1, fire damage + burn + projectile fumble (shown as stat lines).
    # Repointed by tools/patches/mastery_ui_audit.py _RENAME_FIXES.
    'tagSVCFlameSurgeDESC': ("Connects the player's tumultuous earth energies to "
                             "their weapon, causing projectiles to explode on "
                             "impact. ^y(Staff or Bow)"),
    'tagSVCFlameArchDESC': ("Increases fire damage on staff and bow attacks, turning "
                            "the caster's weapon into an instrument of destruction."),
    # build108 BL-R266-TEXT-6 (BUILD108 NAMED DEFAULT wording): SV's Flare
    # (records\skills\earth\drxflamesurge_flamearch.dbr, used by SV's Rupture
    # drxflamesurge: Staff=1 + RangedOneHand=1, no Bow) said "staff attacks" and
    # "the caster's staff". Mirrors tagSVCFlameArchDESC with the weapons the parent
    # record accepts. Guarded by the B100 CONTRACT (weapon_gate_truth, clause
    # 'staff and thrown attacks'). Way back: delete this entry (SV's text returns).
    'tagFlareDESC': ("Increases fire damage on staff and thrown attacks, turning the "
                     "caster's weapon into an instrument of destruction."),
    # build108 BL-R266-TEXT-13 (BUILD108 NAMED DEFAULT wording): SV's Barrage text
    # promised "Reduces the cost of Rupture"; the record
    # (records\skills\earth\drxflamesurge_barrage.dbr, Staff=1 + RangedOneHand=1)
    # carries skillManaCostReduction 0 and adds burn (offensiveSlowFire*) and
    # projectilePiercing. Text now says what the record does; SVAERA's cost cut is
    # NOT added (a balance change, offered to Will). Way back: delete this entry.
    'tagBarrageDESC': ("Adds burn damage and a chance to pass through enemies to "
                       "Rupture's staff and thrown attacks."),
    # TEXT-LANE-7: the parent displays as War Dance (tagWarDanceNAME); SV's texts
    # named it War Wind. Only the name changes (SVAERA's naming); the rest is SV's
    # own text, which still matches the records (bleed + pierce + more targets,
    # Sword/Axe/Spear; Finesse: negative cooldown + offensive ability + cost cut).
    'tagLacerateDESC': ("Adds bleeding damage to War Dance and increases the number "
                        "of enemies hit. ^y(Sword/Axe/Spear Required)"),
    'tagFinesseDESC': ("Execute War Dance more frequently, and with greater "
                       "precision, striking where the enemy is most vulnerable."),
    # TEXT-LANE-8 (NEW WORDING, built on SVAERA's 'more targets'): Rend Armor's
    # skillTargetNumber is 2 (levels 1-6), 3 (7-11), 4 (12-16); the shared vanilla
    # tagSkillDescription134 says 'three'. Own tag, repointed by
    # tools/patches/tooltip_desc_fixes.py.
    'tagSVCRendArmorDESC': ("Increases the effectiveness of Batter causing it to hit "
                            "more targets, two at first and up to four at higher "
                            "levels, with enough force to dent their armor."),
    # TEXT-LANE-9: both modifiers bind to Insidious Miasma by tree order but are
    # drawn in another column; their texts named no parent. Existing text verbatim
    # plus a NEW note naming the parent. Own tags (tagSkillDescription036 and
    # tagNecrosisDESC stay untouched); repointed by tooltip_desc_fixes.py.
    'tagSVCRavagesOfTimeDESC': ("Accelerates the effects of time on adjacent "
                                "enemies' equipment causing weapons to dull and armor "
                                "to crumble. ^y(Enhances Insidious Miasma)"),
    'tagSVCNecrosisDESC': ("Weakens the constitution of adjacent enemies making them "
                           "more susceptible to attacks that directly damage their "
                           "life. ^y(Enhances Insidious Miasma)"),
    # TEXT-LANE-10: the mastery-select blurb still said Theurgist; the mod names the
    # Spirit class Necromancer. SVAERA's text, verbatim (two spaces as vanilla).
    'tagMasteryDescription07': ("The Necromancer combines offense and defense with "
                                "insidious life stealing skills that leech enemies' "
                                "vitality while bolstering their own.  At higher "
                                "levels the ability to summon a powerful Liche King "
                                "dramatically increases damage-dealing ability."),
    # TEXT-LANE-11 (NAMED DEFAULT = SVAERA's titles): SV renamed Spirit+Nature to
    # Shaman, which the AE Runemaster pair Spirit+Runemaster also uses. SVAERA:
    # Hierophant. (tagCClass35 goes back to base Illusionist via
    # TEXT_BASE_RESTORE_TAGS.) Way back: drop this line and that entry.
    'tagCClass36': 'Hierophant',
    # TEXT-LANE-12: seven spelling errors inherited from SV 0.98i; only the
    # misspelled word changes (SVAERA's spelling where it fixed it).
    'tagConcussiveBlowDESC': ("While wielding a club-type weapon, this skill adds a "
                              "chance to stun enemies on attack, and increases the "
                              "duration of all stuns. ^y(Club/Mace/Maul/Hammer "
                              "Required)"),
    'tagMeteorDESC': ("Create an explosive meteor, whose impact will wreak "
                      "unbelievable devastation over a large area."),
    'tagBonespireDESC': ("Through your very essence, you raze a path ahead of you, "
                         "spiring death up from the ground to attack the living. "
                         "^y(Counts as Weapon Attack)"),
    'tagHeartofFrostDESC': ("While Arctic Shell is active, the air around the player "
                            "becomes icy cold and slows any attackers within its "
                            "perimeter."),
    'tagGloryDESC': ("Your standard garners you and your allies greater renown and "
                     "drives you to near-mythical feats in battle."),
    'tagPhantasmDESC': ("Temporarily summon a phantasm from deep within the dream "
                        "world, an entity that will derange the minds of your enemies "
                        "and disturb the very fabric of reality."),
    'tagNewSkill256Desc': ("A protective grove of quillvines grow around you, "
                           "attacking nearby enemies with barbed branches."),
}

# b107 TEXT-LANE-1/2 (R-266, the recharge display family + FAILBOAT): tags whose
# correct English value IS the base game's own. SV 0.98i rewrote them (CooldownTime
# to a bare ' Recharge' with no number; nine stat tags to print recharge through
# stand-in fields; four with a '(FAILBOAT)' debug label), which hid every real
# cooldown SV did not mirror and mislabeled real item and soul stats. The SV
# per-file pass SKIPS these keys and nothing re-emits them, so the base definition
# resolves - in every language, from the player's own Text_XX.arc (the B38 i18n
# principle). SVAERA's Text.arc carries the base wording for 11 of the 13 recharge /
# FAILBOAT tags; for SkillCooldownReductionModifier and SkillManaCostReductionModifier
# it appends ' Modifier' ('-X% Recharge Modifier', '-X% Energy Cost Modifier'), and the
# base wording is restored for those two as well (text vet m4-r2; measured 2026-12-15
# against Workshop item 2076433374). The matching record half (the
# stand-in fields removed from player skills) is tools/patches/recharge_display.py;
# the check is tools/gate_recharge_display.py. build_text_arc() fails loud if a key
# here is not defined in the base Text_EN.arc. Way back: delete the entry.
TEXT_BASE_RESTORE_TAGS = (
    'CooldownTime',                             # skillCooldownTime
    'SkillCooldownReductionModifier',           # skillCooldownReductionModifier
    'SkillManaCostReductionModifier',           # skillManaCostReductionModifier
    'DefenseFear',                              # defensiveFear
    'DefenseConvert',                           # defensiveConvert
    'DefenseConfusion',                         # defensiveConfusion
    'DefenseTaunt',                             # defensiveTaunt
    'DamageDurationModifierDefensiveAbility',   # offensiveSlowDefensiveAbilityModifier
    'DamageDurationModifierOffensiveAbility',   # offensiveSlowOffensiveAbilityModifier
    'CharacterRunSpeed',                        # FAILBOAT (TEXT-LANE-2)
    'CharacterSpellCastSpeed',                  # FAILBOAT
    'CharacterAttackSpeed',                     # FAILBOAT
    'DamageModifierPoison',                     # FAILBOAT
    # TEXT-LANE-6: SV defines tagSkillDescription177 twice (Maul, then Quillvines);
    # the de-duplicated text kept the Quillvines copy on Maul. Base = the Maul text.
    'tagSkillDescription177',
    # TEXT-LANE-11: SV's 'Trickster' for Occult+Nature collides with the AE
    # Runemaster pair's 'Trickster'; base (and SVAERA) = Illusionist.
    'tagCClass35',
)

# The union skip-set: any key in here is emitted ONLY by the fix block.
_FIX_BLOCK_TAGS = {**OCCULT_FIX_TAGS, **TEXT_FIX_TAGS}


def extract_tags(text: str) -> OrderedDict:
    """Parse tag=value lines from a text file, preserving order."""
    tags = OrderedDict()
    for line in text.split('\n'):
        line = line.strip('\r')
        if not line or line.startswith('//'):
            continue
        if '=' in line:
            key, _, value = line.partition('=')
            tags[key.strip()] = value
    return tags


def load_base_en_tags(arc_path: Path) -> dict:
    """Return {tag: value} for the player's base-game Text_EN.arc.

    Union of every '.txt' entry in the arc (commonequipment/monsters/skills/ui/
    x2*/x3*/x4* ...), first-definition-wins (engine semantics). Used by the B38
    i18n de-clobber to detect SV tags that merely re-state the base-game value.
    """
    arc = ArcArchive.from_file(arc_path)
    tags = {}
    for entry in arc.entries:
        name = (getattr(entry, 'name', '') or '')
        if not name.lower().endswith('.txt'):
            continue
        text = arc.get_text(name)
        if not text:
            continue
        for key, value in extract_tags(text).items():
            if key not in tags:
                tags[key] = value
    return tags


def discover_base_text_en():
    """Best-effort discovery of the player's base-game Text_EN.arc from the Steam
    install, so a DIRECT `py build_text_arc.py` run (no SVC_BASE_TEXT_EN env, no 4th
    positional arg) still activates the i18n de-clobber instead of silently emitting
    vanilla tags that override non-English base text. Mirrors scripts/doctor.sh (the
    same discovery the bootstrap's $Config['TQAE_ROOT'] is derived from): honor
    SVC_TQAE_ROOT if set, else the default Steam library, else parse
    libraryfolders.vdf for alternate libraries. Returns an existing Path or None.
    """
    import re
    candidates = []
    root_env = os.environ.get('SVC_TQAE_ROOT')
    if root_env and root_env.strip():
        candidates.append(Path(root_env.strip()))
    default_steam = Path(r'C:\Program Files (x86)\Steam')
    candidates.append(default_steam / 'steamapps' / 'common' /
                      'Titan Quest Anniversary Edition')
    vdf = default_steam / 'steamapps' / 'libraryfolders.vdf'
    if vdf.is_file():
        try:
            for m in re.finditer(r'"path"\s+"([^"]+)"',
                                 vdf.read_text(encoding='utf-8', errors='ignore')):
                lib = m.group(1).replace('\\\\', '\\')
                candidates.append(Path(lib) / 'steamapps' / 'common' /
                                  'Titan Quest Anniversary Edition')
        except Exception:
            pass  # a malformed vdf never blocks the build; fall through to None
    for root in candidates:
        arc = root / 'Text' / 'Text_EN.arc'
        try:
            if arc.is_file():
                return arc
        except OSError:
            continue
    return None


def build_modstrings(sv_arc_path: Path, uber_tags_path: Path = None,
                     extra_tags: dict = None, base_en_tags: dict = None,
                     protected_tags: set = None) -> str:
    """Build modstrings.txt content from SV 0.98i Text_EN.arc.

    base_en_tags (B38 i18n de-clobber): when supplied (key->value for the
    player's base-game Text_EN.arc), any SV per-file tag whose value is
    byte-identical to the base-game value is NOT re-emitted. Re-emitting such a
    tag is a no-op in English (the engine resolves the identical value from the
    base Text_EN.arc it loads UNDERNEATH modStrings.txt) but OVERRIDES the
    localized value in every non-English base Text_XX.arc, forcing that string
    back to English - the Steam "cant change the language" defect.

    protected_tags are the mod-authored tags the build gates require to be
    present in Text.arc (collect_mod_authored_tags); they are NEVER dropped by
    the de-clobber even when base-identical (e.g. xtagMysteriousPortal ==
    'Mysterious Portal' in both, but validate_tags requires it).
    """
    arc = ArcArchive.from_file(sv_arc_path)
    protected = protected_tags or set()
    i18n_skipped = 0

    text_files = [
        'commonequipment.txt',
        'monsters.txt',
        'skills.txt',
        'uniqueequipment.txt',
        'ui.txt',
        'dialog.txt',
        'install.txt',
        'menu.txt',
        'npc.txt',
        'quest.txt',
        'tutorial.txt',
        'xcommonequipment.txt',
        'xdialog.txt',
        'xinstall.txt',
        'xmenu.txt',
        'xmonsters.txt',
        'xnpc.txt',
        'xquest.txt',
        'xskills.txt',
        'xtutorial.txt',
        'xui.txt',
        'xuniqueequipment.txt',
    ]

    all_tags = OrderedDict()
    sections = []
    # First-wins claim set: the FIRST SV file to define a key owns the emit/drop
    # decision for it. Tracked separately from all_tags so that an i18n-DROPPED
    # first occurrence still blocks a later file's DIFFERENT value from leaking
    # in and changing the effective English string (the tagGate01 trap).
    seen_keys = set()

    for fname in text_files:
        text = arc.get_text(fname)
        if text is None:
            print(f"  WARNING: {fname} not found in arc")
            continue

        tags = extract_tags(text)
        print(f"  {fname}: {len(tags)} tags")

        section_lines = [f'//{fname} - START']
        for key, value in tags.items():
            # B-MASTERY-LABEL-1 / B-AREA-NAME-1: keys owned by the fix block
            # (Occult labels + text corrections) are NEVER emitted from the SV
            # source files - the fix block below is their single definition.
            # (The engine keeps the FIRST definition of a duplicated tag, so
            # emitting SV's "Rogue Mastery" / "Duister" lines here made the
            # appended fix block a dead letter.)
            if key in _FIX_BLOCK_TAGS or key in TEXT_BASE_RESTORE_TAGS:
                continue
            # First-wins: a later SV file may redefine a tag with a different
            # value (e.g. xuniqueequipment.txt tagGate01='Magnificent gate' vs
            # commonequipment.txt tagGate01='Gate'). The engine keeps the FIRST
            # definition, so any later definition is dead weight (and would trip
            # the duplicate-tag gate). Skip it. CLAIMING the key here (before the
            # i18n drop below) is what makes the drop safe: a dropped first
            # occurrence still blocks the later value from being emitted, so the
            # effective English value never changes.
            if key in seen_keys:
                continue
            seen_keys.add(key)
            # B38 i18n de-clobber: on this FIRST-WINS definition, drop the tag if
            # its SV value is byte-identical to the base-game Text_EN value. It
            # resolves to the SAME string in English from the base text loaded
            # underneath modStrings.txt (zero English change) while, if
            # re-emitted, it would clobber the localized value in every
            # non-English base Text_XX.arc. Protected mod-owned tags
            # (gate-required, e.g. xtagMysteriousPortal) are never dropped.
            if (base_en_tags is not None and key not in protected
                    and base_en_tags.get(key) == value):
                i18n_skipped += 1
                continue
            all_tags[key] = value
            section_lines.append(f'{key}={value}')
        section_lines.append(f'//{fname} - END')
        sections.append('\r\n'.join(section_lines))

    # Apply the fix block: Occult mastery fixes (labels + select-screen
    # description + missing skill descriptions) + text corrections
    # (TEXT_FIX_TAGS, e.g. the tagMZoneGoM 'Duister' -> 'Garden of Merchants'
    # zone-name fix). These keys were SKIPPED during per-file emission above,
    # so each line below is that tag's SINGLE definition (first-wins safe).
    fix_lines = ['//Occult mastery label fix + text corrections - START']
    for key, value in _FIX_BLOCK_TAGS.items():
        all_tags[key] = value
        fix_lines.append(f'{key}={value}')
    fix_lines.append('//Occult mastery label fix + text corrections - END')
    sections.append('\r\n'.join(fix_lines))
    print(f"  Applied fix-block tags ({len(OCCULT_FIX_TAGS)} Occult + "
          f"{len(TEXT_FIX_TAGS)} text corrections)")

    # Add uber soul tags
    uber_count = 0
    if uber_tags_path and uber_tags_path.exists():
        # Staleness guard: the soul tag list (uber_soul_tags.txt) is written by
        # build_svc_database.py alongside SoulvizierClassic.arz. Within one build
        # the tag list is written first, then the (large) .arz seconds later, so
        # the .arz is normally a little newer. A LARGE gap means the .arz was
        # rebuilt in a separate session without regenerating tags, so the tags
        # are stale and Text.arc would be built against an old soul roster (the
        # tagSoulSVC9005/9006 orphan bug). We only warn here; the authoritative
        # content check is the tools/validate_tags.py gate.
        _STALE_GAP_SECONDS = 600  # 10 min: well past a same-build .arz write
        sibling_arz = uber_tags_path.parent / 'SoulvizierClassic.arz'
        if sibling_arz.exists() and \
                sibling_arz.stat().st_mtime - uber_tags_path.stat().st_mtime \
                > _STALE_GAP_SECONDS:
            print(f"  WARNING: {sibling_arz.name} is much newer than "
                  f"{uber_tags_path.name}; soul tags may be stale. "
                  f"Rebuild the .arz and Text.arc together, then run "
                  f"validate_tags.py.")
        uber_text = uber_tags_path.read_text(encoding='utf-8')
        uber_lines = ['//uber_soul_tags - START']
        for line in uber_text.strip().split('\n'):
            line = line.strip()
            if line and '=' in line:
                key, _, value = line.partition('=')
                all_tags[key.strip()] = value
                uber_lines.append(f'{key.strip()}={value}')
                uber_count += 1
        uber_lines.append('//uber_soul_tags - END')
        sections.append('\r\n'.join(uber_lines))
    print(f"  Added {uber_count} uber soul tags")

    # Add any extra tags
    if extra_tags:
        extra_lines = ['//extra_tags - START']
        for key, value in extra_tags.items():
            all_tags[key] = value
            extra_lines.append(f'{key}={value}')
        extra_lines.append('//extra_tags - END')
        sections.append('\r\n'.join(extra_lines))
        print(f"  Added {len(extra_tags)} extra tags")

    print(f"  Total unique tags: {len(all_tags)}")
    if base_en_tags is not None:
        print(f"  i18n de-clobber: dropped {i18n_skipped} vanilla tags "
              f"byte-identical to base-game Text_EN (localized base text now "
              f"shows in non-English languages; English unchanged)")

    return '\r\n'.join(sections) + '\r\n'


def check_duplicate_tags(modstrings: str):
    """FAIL-LOUD duplicate-tag gate (B-MASTERY-LABEL-1 hardening).

    The engine keeps the FIRST definition of a tag duplicated inside
    modstrings.txt, so a second CONFLICTING definition is at best dead weight
    and at worst (when the intended value is the later one, as with the Occult
    mastery fix) a silent display bug. Returns the list of
    (tag, [values...]) conflicts; callers raise on non-empty. Exact-duplicate
    re-definitions (same value twice) are reported as warnings only.
    """
    from collections import OrderedDict
    defs = OrderedDict()
    for line in modstrings.split('\n'):
        line = line.strip('\r').strip()
        if not line or line.startswith('//') or '=' not in line:
            continue
        key, _, value = line.partition('=')
        defs.setdefault(key.strip(), []).append(value)
    conflicts = [(k, vs) for k, vs in defs.items() if len(set(vs)) > 1]
    exact_dups = [(k, vs) for k, vs in defs.items()
                  if len(vs) > 1 and len(set(vs)) == 1]
    for k, vs in exact_dups:
        print(f"  WARNING duplicate tag (same value {len(vs)}x, harmless): {k}")
    return conflicts


# Quest text tags the integrated SV area questlines reference but that are ABSENT
# from SV 0.98i's own Text_EN.arc source. open_bloodcave_portal.qst's hidden-chest
# reward (Action_GiveItem) uses these two as its locationTag/titleTag; upstream left
# them as raw "TESTER" placeholders, so without a definition the reward popup would
# show literal "tagLOCATIONTAGTESTER"/"tagTitleTagTESTER" in-game. We resolve them to
# the same strings the quest's real journal entry uses (tagSQECLocation/tagSQECTitle).
QUEST_INTEGRATION_TAGS = {
    'tagLOCATIONTAGTESTER': 'The Blood Cave',
    # D7 (Will 2026-07-09) + b79 (Will 2026-07-16): mirror the renamed chest title
    # (tagSQECTitle -> "Toxeus the Murderer, Devourer of Blood's Stash") so the
    # reward-popup title matches the journal.
    'tagTitleTagTESTER': "Toxeus the Murderer, Devourer of Blood's Stash",
}


# Manifest of every tag this mod's build AUTHORS into its Text.arc, written next
# to Text.arc so tools/validate_tags.py can gate on "written-set membership"
# (a referenced tag is mod-owned iff it is in this manifest) instead of a fixed
# prefix allowlist. This is what makes the gate false-positive-free: base-game
# tags the .arz merely carries forward (tagNewMonster*, tagItem*, ...) are NOT
# in the manifest, so they are never required to appear in the mod's Text.arc
# even though they are referenced.
MOD_AUTHORED_TAGS_MANIFEST = 'mod_authored_tags.txt'


def _read_tag_keys(path: Path) -> set:
    """Return the set of 'key' tokens from a key=value tag list file."""
    keys = set()
    if not path or not Path(path).exists():
        return keys
    for line in Path(path).read_text(encoding='utf-8').split('\n'):
        line = line.strip('\r').strip()
        if not line or line.startswith('//') or '=' not in line:
            continue
        key, _, _ = line.partition('=')
        keys.add(key.strip())
    return keys


def collect_mod_authored_tags(uber_tags_path: Path = None) -> set:
    """Return the authoritative set of tags this mod build authors into Text.arc.

    Union of the build's own tag emitters, gathered from their single sources of
    truth so the manifest cannot drift from what the build actually writes:
      - build_text_arc.py OCCULT_FIX_TAGS keys (Occult label + skill fixes)
      - build_text_arc.py QUEST_INTEGRATION_TAGS keys (quest-reward placeholders)
      - build_svc_database.py MOD_DESC_FIX_TAGS values (skillBaseDescription tags
        the DB wires onto DRX skills, e.g. tagbreachDESC / tagNewSkill321DESC)
      - uber_soul_tags.txt keys (soul + legacy + extended tags, incl. tagD2Boss*)

    Every member is a tag the mod defines in modstrings.txt; none is a base-game
    tag that resolves from the engine's own text, so requiring these to be
    present in Text.arc yields zero false positives.
    """
    tags = set(OCCULT_FIX_TAGS.keys())
    tags |= set(TEXT_FIX_TAGS.keys())
    tags |= set(QUEST_INTEGRATION_TAGS.keys())

    # Portal description tag referenced by the portal NPC records the DB build
    # creates (build_svc_database.py, description=xtagMysteriousPortal). Its
    # display string comes from the upstream SV text; require it so an orphan is
    # caught (the old prefix validator covered it via the xtagMysteriousPortal prefix).
    tags.add('xtagMysteriousPortal')

    # MOD_DESC_FIX_TAGS lives in build_svc_database.py (the DB build wires these
    # description tags onto skill records). Import defensively so a rename there
    # fails loud rather than silently narrowing the manifest.
    try:
        from build_svc_database import MOD_DESC_FIX_TAGS
        tags |= set(MOD_DESC_FIX_TAGS.values())
    except Exception as exc:  # pragma: no cover - guard against refactors
        print(f"  WARNING: could not import MOD_DESC_FIX_TAGS from "
              f"build_svc_database.py ({exc}); description-fix tags "
              f"(tagbreachDESC, ...) will be omitted from the mod-tag manifest.")

    tags |= _read_tag_keys(uber_tags_path)
    return tags


# Golden freeze protection for the i18n de-clobber. The Occult/Hunting golden
# gate (tools/validate_mastery_golden.py) captures the exact Text.arc definition
# of every name/desc tag referenced by the tuned Occult (mastery 5) + Hunting
# (mastery 6) skill records. Those tags are Will's HAND-TUNED mastery text and a
# frozen design contract - they must stay defined in Text.arc verbatim (else the
# golden diff fails) and must NEVER be de-clobbered, even when a vanilla-style
# name tag (e.g. tagSkillName090) happens to be byte-identical to the base game.
GOLDEN_TAGS_JSON = 'occult_hunting_golden.json'


def load_golden_protected_tags() -> set:
    """Return the tag keys frozen by the Occult/Hunting golden snapshot."""
    import json
    path = Path(__file__).resolve().parent / GOLDEN_TAGS_JSON
    if not path.exists():
        print(f"  WARNING: golden {GOLDEN_TAGS_JSON} not found next to "
              f"build_text_arc.py; Occult/Hunting tags are NOT protected from "
              f"the i18n de-clobber (the golden gate may then fail).")
        return set()
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        return set((data.get('tags') or {}).keys())
    except Exception as exc:  # pragma: no cover - guard against corruption
        print(f"  WARNING: could not read golden tags from {GOLDEN_TAGS_JSON} "
              f"({exc}); Occult/Hunting tags NOT protected from de-clobber.")
        return set()


def write_mod_tag_manifest(output_dir: Path, uber_tags_path: Path = None) -> Path:
    """Write the mod-authored-tag manifest next to Text.arc; return its path."""
    manifest_path = Path(output_dir) / MOD_AUTHORED_TAGS_MANIFEST
    tags = collect_mod_authored_tags(uber_tags_path)
    lines = [
        '// Authoritative list of tags authored into Text.arc by the '
        'SoulvizierClassic build.',
        '// Written by tools/build_text_arc.py; consumed by '
        'tools/validate_tags.py as the',
        '// mod-owned tag set (written-set membership). One tag key per line. '
        'Do not hand-edit.',
    ]
    lines.extend(sorted(tags))
    manifest_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f"  Mod-tag manifest: {manifest_path} ({len(tags)} tags)")
    return manifest_path


def build_text_arc(sv_arc_path: Path, output_path: Path,
                   uber_tags_path: Path = None,
                   base_en_arc_path: Path = None):
    """Build the final Text.arc file."""
    print(f"Building modstrings.txt from: {sv_arc_path}")

    # B38 i18n de-clobber: load the player's base-game Text_EN.arc so the build
    # can DROP every SV tag whose value is identical to the base game's. Those
    # redundant re-definitions are no-ops in English but OVERRIDE the localized
    # value in every non-English base Text_XX.arc (the Steam "cant change the
    # language" defect). The mod-authored manifest is protected from the drop
    # (gate-required tags such as xtagMysteriousPortal stay). Disable with
    # SVC_NO_I18N_DECLOBBER=1 (reverts to the old clobbering behavior).
    base_en_tags = None
    if os.environ.get('SVC_NO_I18N_DECLOBBER') == '1':
        print("  i18n de-clobber DISABLED via SVC_NO_I18N_DECLOBBER=1 "
              "(modStrings.txt will re-emit + override non-English base text)")
    elif base_en_arc_path and Path(base_en_arc_path).exists():
        base_en_tags = load_base_en_tags(Path(base_en_arc_path))
        print(f"  i18n de-clobber ENABLED: {len(base_en_tags)} base-game "
              f"Text_EN tags loaded ({base_en_arc_path})")
    else:
        print("  WARNING: i18n de-clobber SKIPPED - no base-game Text_EN.arc "
              "supplied. modStrings.txt will re-emit vanilla tags and OVERRIDE "
              "non-English base text (the language-switch bug). Pass the base "
              "Text_EN.arc as arg 4 or set SVC_BASE_TEXT_EN.")

    # b107: TEXT_BASE_RESTORE_TAGS are emitted by NOTHING, so each must resolve from
    # the base game's own text; a key the base does not define would show raw.
    _restore_src = base_en_tags
    if _restore_src is None and base_en_arc_path and Path(base_en_arc_path).exists():
        _restore_src = load_base_en_tags(Path(base_en_arc_path))
    if _restore_src is None:
        print("  WARNING: TEXT_BASE_RESTORE_TAGS not checked against the base "
              "Text_EN.arc (none supplied); run tools/gate_recharge_display.py")
    else:
        _missing = [k for k in TEXT_BASE_RESTORE_TAGS if k not in _restore_src]
        if _missing:
            raise SystemExit(
                f"TEXT_BASE_RESTORE_TAGS: {_missing} not defined in the base "
                f"Text_EN.arc; they would resolve to nothing. Remove them from "
                f"TEXT_BASE_RESTORE_TAGS or define them in TEXT_FIX_TAGS.")
        if '{%' not in _restore_src.get('CooldownTime', ''):
            raise SystemExit("TEXT_BASE_RESTORE_TAGS: base CooldownTime has no "
                             "number placeholder; the recharge line would be blank")
        print(f"  Base-restore tags OK: {len(TEXT_BASE_RESTORE_TAGS)} SV overrides "
              f"dropped, each resolves from the base text")

    # Protected from the de-clobber = the mod-authored manifest (validate_tags
    # requires these in Text.arc) UNION the Occult/Hunting golden-frozen tags
    # (validate_mastery_golden requires their exact Text.arc definitions; they
    # are also Will's hand-tuned mastery text). Neither is ever dropped.
    protected = collect_mod_authored_tags(uber_tags_path)
    protected |= load_golden_protected_tags()
    modstrings = build_modstrings(sv_arc_path, uber_tags_path,
                                  extra_tags=QUEST_INTEGRATION_TAGS,
                                  base_en_tags=base_en_tags,
                                  protected_tags=protected)

    # ── Duplicate-tag gate (fail-loud, B-MASTERY-LABEL-1 hardening) ─────────
    # The engine keeps the FIRST definition of a duplicated tag, so a second
    # conflicting definition is a silent display bug (the "Rogue" mastery
    # label). A build with any conflicting duplicate does NOT ship.
    conflicts = check_duplicate_tags(modstrings)
    if conflicts:
        for k, vs in conflicts[:20]:
            print(f"  DUPLICATE-TAG OFFENDER: {k} defined {len(vs)}x with "
                  f"conflicting values: {[v[:60] for v in vs]}")
        raise SystemExit(
            f"Duplicate-tag gate FAILED: {len(conflicts)} tag(s) defined more "
            f"than once with conflicting values in modstrings.txt (the engine "
            f"keeps the FIRST, so later intended values are silently dead). "
            f"Fix the emitters; see offenders above.")
    print(f"  Duplicate-tag gate OK: no conflicting duplicate definitions")

    # b107 TEXT-LANE-11: all 66 class titles resolve and are unique (fail-loud).
    if _restore_src is not None:
        from gate_class_titles import problems as _class_title_problems
        _ct = _class_title_problems(extract_tags(modstrings), _restore_src)
        if _ct:
            raise SystemExit(f"Class-title gate FAILED: {_ct}")
        print("  Class-title gate OK: 66 titles resolve, none shared")

    print(f"\nBuilding Text.arc...")
    # We need to create a new arc with just modstrings.txt
    # Use SVAERA's Text.arc as a template for the structure
    encoded = b'\xff\xfe' + modstrings.encode('utf-16-le')
    print(f"  modstrings.txt: {len(modstrings)} chars, {len(encoded)} bytes")

    # Create arc from scratch - we need a minimal arc with one file
    arc = create_single_file_arc(encoded, 'modstrings.txt')
    size = arc.write(output_path)
    print(f"  Written: {output_path} ({size} bytes)")

    # Verify
    arc2 = ArcArchive.from_file(output_path)
    data = arc2.get_file('modstrings.txt')
    if data and len(data) == len(encoded):
        text_back = arc2.get_text('modstrings.txt')
        if 'tagNewHero' in text_back and 'tagMasteryBrief05=Occult' in text_back:
            print("  Verification: OK (tags found)")
        else:
            print("  WARNING: Tags not found in verification read")
    else:
        print(f"  WARNING: Size mismatch in verification ({len(data) if data else 0} vs {len(encoded)})")

    # Emit the authoritative mod-authored-tag manifest alongside Text.arc so the
    # validate_tags.py build gate can use written-set membership.
    write_mod_tag_manifest(Path(output_path).parent, uber_tags_path)

    # ── A7 golden freeze guard, Text half (fail-loud) ───────────────────────
    # The arz build already gated the DB half; with the fresh Text.arc in hand
    # we re-check the FULL pair, so any drift in an Occult/Hunting name/desc
    # tag definition (value, duplication, or definition order - the engine
    # keeps the FIRST definition) fails the Text build too. The arz is derived
    # from the uber_soul_tags.txt location (same Database dir, same build).
    arz_path = Path(uber_tags_path).resolve().parent / 'SoulvizierClassic.arz'
    if arz_path.exists():
        from validate_mastery_golden import validate as _validate_golden
        if _validate_golden(str(arz_path), str(output_path)) != 0:
            raise SystemExit(
                "Occult/Hunting golden freeze guard FAILED on arz + Text.arc; "
                "this Text build does not ship (A7 gate)")
    else:
        print(f"  WARNING: A7 golden guard SKIPPED - no arz at {arz_path} "
              f"(build the database first for the full gate)")

    # ── B100 weapon/hand gate honesty, TEXT half (fail-loud) ───────────────
    # Process law #4 for the tooltip<->gating-field coupling. The DB build's
    # weapon_gate_truth.verify() proved the contracted records still carry the
    # gate their tooltips describe; here, with the fresh Text.arc in hand, we
    # prove the other direction - each contracted record's tag still RESOLVES
    # and its rendered string still STATES that gate. Editing the description
    # without the record (or the record without the description) reds the
    # build instead of shipping a tooltip that lies about when the skill's
    # bonuses are alive. See docs/WILL_RULINGS.md R-100.
    if arz_path.exists():
        from validate_weapon_gate_text import validate as _validate_weapon_gate
        if _validate_weapon_gate(str(arz_path), str(output_path),
                                 base_en_arc_path) != 0:
            raise SystemExit(
                "B100 weapon/hand gate text gate FAILED on arz + Text.arc; "
                "this Text build does not ship")
    else:
        print(f"  WARNING: B100 weapon-gate text gate SKIPPED - no arz at "
              f"{arz_path} (build the database first for the full gate)")

    return output_path


def create_single_file_arc(data: bytes, filename: str) -> ArcArchive:
    """Create a new ArcArchive with a single file entry.

    AE expects a specific structure with empty entries for each directory
    level in the file path (even though modstrings.txt has no path).
    """
    import struct
    import zlib

    arc = ArcArchive()
    arc.version = 1

    # Build string table
    name_bytes = filename.encode('utf-8') + b'\x00'
    arc.raw_string_table = name_bytes

    # Compress data into parts
    PART_SIZE = 262144
    parts = []
    pos = 0
    while pos < len(data):
        chunk = data[pos:pos + PART_SIZE]
        compressed = zlib.compress(chunk, 6)
        parts.append(type('Part', (), {
            'offset': 0, 'comp_size': len(compressed),
            'decomp_size': len(chunk), 'compressed_data': compressed
        })())
        pos += PART_SIZE

    total_comp = sum(p.comp_size for p in parts)

    # Create file entry with proper 44-byte record
    raw_record = bytearray(44)
    struct.pack_into('<I', raw_record, 0, 3)  # entry_type = file
    struct.pack_into('<I', raw_record, 4, 0)  # data_offset (set by write)
    struct.pack_into('<I', raw_record, 8, total_comp)
    struct.pack_into('<I', raw_record, 12, len(data))
    # bytes 16-27: metadata (zeros)
    struct.pack_into('<I', raw_record, 28, len(parts))  # num_parts
    struct.pack_into('<I', raw_record, 32, 0)  # file_index
    struct.pack_into('<I', raw_record, 36, len(filename.encode('utf-8')))
    struct.pack_into('<I', raw_record, 40, 0)  # string_offset

    from arc_patcher import ArcEntry
    entry = ArcEntry(bytes(raw_record))
    entry.name = filename
    entry.parts = []

    for p in parts:
        from arc_patcher import FilePart
        entry.parts.append(FilePart(0, p.comp_size, p.decomp_size, p.compressed_data))

    arc.entries = [entry]
    return arc


SV098I_TEXT_KEY = 'sv098i_text_arc'


def _file_md5(path: Path) -> str:
    import hashlib
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def resolve_sv_text_arc(given, require_gates: bool) -> Path:
    """build108 BL-R266-LAYOUT-9 (b): the UPSTREAM SV 0.98i Text_EN.arc (argv[1]).

    Resolved through tools/check_build_inputs.resolve('sv098i_text_arc'): an
    existing explicit path is used as given; otherwise the md5-pinned ladder
    ($SVC_SV098I_TEXT_ARC, the in-repo cache, the main checkout's cache, then the
    candidates), so a worktree with an empty upstream/ still builds. resolve()
    hashes only the ladder, so under SVC_REQUIRE_GATES=1 an explicit path is
    md5-checked against the pin as well (critic m4): a wrong file named on the
    command line is refused rather than used. Prints the path used."""
    import check_build_inputs as cbi
    try:
        p = Path(cbi.resolve(SV098I_TEXT_KEY, given=given))
    except cbi.MissingInput as exc:
        raise SystemExit(f"SV 0.98i Text_EN.arc (argv[1]) does not resolve:\n{exc}")
    want = cbi.EXPECTED_MD5[SV098I_TEXT_KEY]
    if require_gates:
        got = _file_md5(p)
        if got != want:
            raise SystemExit(
                f"SV 0.98i Text_EN.arc (argv[1]) md5 MISMATCH under "
                f"SVC_REQUIRE_GATES=1: {p} has md5 {got}, the pinned SV 0.98i "
                f"Text_EN.arc is {want}. Refusing to build Text.arc from a "
                f"different source (pass the real SV 0.98i Text_EN.arc, or "
                f"leave argv[1] absent to use the md5-pinned ladder).")
    print(f"  SV 0.98i Text_EN.arc (argv[1]) used: {p}"
          f"{' (md5 ' + want + ' checked)' if require_gates else ''}")
    return p


def resolve_base_text_en(given, sv_path: Path, require_gates: bool):
    """build108 BL-R266-TEXT-11: the player's BASE-GAME Text_EN.arc.

    Precedence (unchanged): argv[4], then $SVC_BASE_TEXT_EN, then
    discover_base_text_en(). The FIRST of these that is supplied decides: an
    explicit argv[4] or $SVC_BASE_TEXT_EN naming a missing file is UNRESOLVED
    (it does not fall through to discovery, as before). Discovery runs only
    when neither is supplied.
      (1) no existing file resolves: with SVC_REQUIRE_GATES=1 the build stops
          with the named failure 'BASE TEXT_EN UNRESOLVED'; otherwise the old
          warning (the i18n de-clobber and the base checks are skipped).
      (2) the resolved file is never the SV 0.98i Text_EN (md5 29505ac2, or the
          same file as the resolved argv[1]): stops with the named failure
          'BASE TEXT_EN IS SV 0.98i TEXT_EN, never SV Text_EN'.
    Prints the path used. Returns a Path or None."""
    import check_build_inputs as cbi
    if given is not None:
        source, path = 'argv[4]', Path(given)
    elif os.environ.get('SVC_BASE_TEXT_EN'):
        source, path = '$SVC_BASE_TEXT_EN', Path(os.environ['SVC_BASE_TEXT_EN'])
    else:
        source, path = 'discovery', discover_base_text_en()
    if path is None or not path.is_file():
        what = ('discovery found no base-game Text_EN.arc ($SVC_TQAE_ROOT, the '
                'default Steam library, libraryfolders.vdf)' if path is None
                else f'{source} names a file that does not exist: {path}')
        if require_gates:
            raise SystemExit(
                f"BASE TEXT_EN UNRESOLVED under SVC_REQUIRE_GATES=1: {what}. The "
                f"i18n de-clobber, the TEXT_BASE_RESTORE_TAGS check, the class-title "
                f"gate and the B100 text gate all need the base-game Text_EN.arc. "
                f"Pass it as argv[4] or set SVC_BASE_TEXT_EN.")
        print(f"  WARNING: base-game Text_EN.arc not resolved ({what}); the i18n "
              f"de-clobber will be SKIPPED (modStrings.txt will override non-English "
              f"base text). Set SVC_BASE_TEXT_EN to the base Text_EN.arc to enable it.")
        return None
    sv_pin = cbi.EXPECTED_MD5[SV098I_TEXT_KEY]
    same_file = False
    try:
        same_file = sv_path is not None and path.resolve() == Path(sv_path).resolve()
    except OSError:
        pass
    if same_file or _file_md5(path) == sv_pin:
        raise SystemExit(
            f"BASE TEXT_EN IS SV 0.98i TEXT_EN, never SV Text_EN: {source} resolved "
            f"to {path} (md5 pin {sv_pin} / the argv[1] file). The base must be the "
            f"player's own TQAE Text\\Text_EN.arc; SV's text as the base would make "
            f"the i18n de-clobber drop SV's own tags.")
    if source == 'discovery':
        print("  NOTE: no SVC_BASE_TEXT_EN / 4th arg given; auto-resolved base-game "
              "Text_EN.arc from the game install.")
    print(f"  base-game Text_EN.arc used ({source}): {path}")
    return path


if __name__ == '__main__':
    # Reproducible builds: pin PYTHONHASHSEED=0 (see build_svc_database._pin_hashseed).
    # PYTHONHASHSEED must be fixed BEFORE interpreter startup, so re-exec once with
    # it set if it was not already pinned. Text.arc is already order-stable; this
    # keeps the whole DB-lane pipeline uniformly deterministic regardless of the
    # launching environment.
    if os.environ.get('PYTHONHASHSEED') != '0':
        os.environ['PYTHONHASHSEED'] = '0'
        import subprocess
        sys.exit(subprocess.call([sys.executable, *sys.argv]))

    if len(sys.argv) < 3:
        print("Usage: build_text_arc.py <sv_text_en.arc> <output_text.arc> "
              "[uber_tags.txt] [base_game_Text_EN.arc]")
        print("  base_game_Text_EN.arc (or env SVC_BASE_TEXT_EN) enables the "
              "i18n de-clobber (see build_text_arc docstring).")
        sys.exit(1)

    require_gates = os.environ.get('SVC_REQUIRE_GATES') == '1'
    sv_path = resolve_sv_text_arc(sys.argv[1], require_gates)
    out_path = Path(sys.argv[2])
    uber_path = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    base_en_path = resolve_base_text_en(sys.argv[4] if len(sys.argv) > 4 else None,
                                        sv_path, require_gates)

    build_text_arc(sv_path, out_path, uber_path, base_en_path)
