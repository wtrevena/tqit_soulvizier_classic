# MASTERY AUDIT OF BUILD105 - all 11 masteries - the answer to Will's question of 2026-12-13

> **Will asked (verbatim, 2026-12-13, ruling R-264 origin):** *"also are there any other issues across the other masteries that we need to fix?"*
>
> **NOTHING IN THIS DOCUMENT HAS BEEN FIXED.** [2026-12-15: true of build105 and build106; Will has since approved fixing it (R-265, R-266) and the build107 candidate fixes most of it: see the BUILD107 STATUS block below.] Will has approved no fix. Ruling R-264 (`docs/WILL_RULINGS.md`): findings are registered as debts and are not fixed without his word; Occult and Hunting are golden (his hand tuning) and are report only.
>
> **EVERY IN-GAME EFFECT BELOW IS INFERRED FROM FILES** (a static reading of the shipped database, text and archives). Nothing was launched. An effect would be marked "seen in game" if anyone had seen it; no row carries that mark.
>
> **Build:** build105 = `main` `d3b0834`, shipped to Steam, `SoulvizierClassic.arz` md5 `8317da993e1cce43d27bd75b2cc81074` (51,357 records). **Input:** `local/audit106/mastery_audit.json` (gitignored, not durable; md5 `19a4157e4ffe48bd46c341927fd37c74`, 249,087 B): four read-only audits of all 11 masteries (structure, behaviour, text, lineage), each finding re-derived by an independent verifier. Where an auditor and the verifier disagree, **the verifier's verdict and severity win** (section 6 lists every case). **Debts:** `docs/BACKLOG.md`, tail block "2026-12-14 - THE BUILD105 ALL-MASTERY AUDIT REGISTERED".
>
> Severity: P1 = a skill a player can invest in that most likely does nothing; P2 = a clearly wrong player-visible result; P3 = cosmetic, minor or rare. Paths use the database's backslashes.
>
> **BUILD107 STATUS (2026-12-15, appended; the register below is kept as the record of the build105 audit):** Will gave the go-ahead on 2026-12-14 (`docs/WILL_RULINGS.md` R-265, R-266: fix everything the audit found, safe and risky batches; the Occult / Hunting freeze lifted only for these findings and his two Occult orders). Five lanes fixed them and were combined into the **build107 candidate** on branch `fix/mastery-audit-b107` (integrated, NOT yet vetted, NOT on `main`, NOT on DEV or Steam) [**2026-12-15: SHIPPED as build107: vetted, merged to `main`, on DEV and on Steam (ManifestID `3022635418685330509`); the per-id statuses below are unchanged by the ship; record `docs/BACKLOG.md` BUILD107 SHIP RECORD**]. Status per id (details and lanes: `docs/BACKLOG.md` BUILD107 INTEGRATION block; everything is still inferred from files, nothing seen in game):
>
> | Status | Ids |
> |---|---|
> | **FIXED IN BUILD107 (candidate)** | `BL-AUDIT105-1`, `-2`, `-3`, `-4`, `-5`, `-6`, `-7`, `-8`, `-9`, `-10`, `-11`, `-12`, `-13`, `-14`, `-15`, `-17`, `-18`, `-19`, `-20`, `-21`, `-22`, `-23`, `-24`, `-25`, `-26`, `-27`, `-29`, `-32`, `-35`, `-38`, `-39`, `-46` (data; whether the tiles were ever drawn stays unproven), `BL-R262-DEBT-3`, and the ACCEPT row `AUDIT105-D7` (Taunt and CallOfTheHunt weapon rows, fixed anyway); `BL-b100-DEBT-1` answered by a NAMED DEFAULT ("(Staff or Thrown)"), pending Will |
> | **PARTLY FIXED** | `-33` (Volley's bow row yes; Gouge's `Puncture` has no vanilla clip), `-34` (the death-sound record restored; the stalker aura and the minion clip have no lineage asset), `-40` (Tempest's own icon yes; Darklings / Dark Aperture keep their lineage icons) |
> | **CLOSED, NO CHANGE NEEDED** | `-16` (the engine holds an array's last value past its end; vanilla Rune Circle has the same shape), `-47` (no mod quest or item grants an HCDungeon passive; the mod's `x4_other_002_hcdungeon_control.qst` carries none) |
> | **LEFT OPEN** | `-28`, `-37`, `-41` (Will design calls), `-30` (vanilla shape), `-31`, `-42`, `-43`, `-44`, `-45`, `-48` (one in-game look each), `-36` (the Darklings link attack costs 80000 mana in every lineage: Will's call, `BL-R266-GOLDEN-1`), `-49` (summary) |
>
> The NAMED DEFAULTS taken (Spirit layout, Lasting Legacy cell, recharge route, Darklings curve, class titles and others) are listed with their ways back under R-265 and R-266 in `docs/WILL_RULINGS.md`.
>
> **[2026-12-18 BUILD110-SHIP: build110 (R-269 message 9 and R-270, arz only) is ON STEAM (ManifestID `4195962711180284935`, 2026-12-18T21:43:18Z) and on DEV, after the integration vet GO (at `f607bc9` and `9a8c9cf`) and the pre-upload verifier's GO (rounds 0, 1 and 2). It ships Will's answer to `-42` (the five Dream skills out of Spirit); nothing seen in game. Record: `docs/BACKLOG.md` BUILD110 SHIP RECORD.]**
>
> **[2026-12-17 BUILD109-SHIP: build109 (R-268 and R-269, arz only) is ON STEAM (ManifestID `9007984332029221965`, 2026-12-18T01:18:28Z) and on DEV, after the final independent vet GO (at `77bae8c` and `0c324f6`) and the pre-upload verifier's GO (rounds 0 and 1). It ships Will's answers to `-28`, `-37` (mastery levels 41 to 72) and `-36` (the Darklings link attack on), and the Earth speed fix that settles the flat-field question of the FAILBOAT entry; nothing seen in game. Record: `docs/BACKLOG.md` BUILD109 SHIP RECORD.]**
>
> **[2026-12-16 BUILD108-SHIP: SHIPPED as build108. Independent integration vet GO 2026-12-16 (at `799d3d2`, 0 blockers, 0 majors; polish re-vet GO at `26e91f6`), merged to `main` (`9f13628`), on DEV and ON STEAM (ManifestID `1651942742113199338`), after the pre-upload verifier's GO in rounds 0 to 2; the per-id statuses below are unchanged by the ship; nothing seen in game. Record: `docs/BACKLOG.md` BUILD108 SHIP RECORD.]**
>
> **[2026-12-16 ship-prep: the integration is vetted GO, merged to local `main` as `9f13628`, ON DEV and packaged, NOT on Steam, not pushed, not tagged; the status in the parenthesis just below was true when written. Record: BUILD108-DEV GATE RECORD in `docs/BACKLOG.md`.]**
>
> **BUILD108 STATUS (2026-12-16, appended; integrated on `fix/mastery-b108`, NOT vetted as an integration, NOT on `main`, NOT on DEV, NOT on Steam; nothing seen in game):** build108 (`docs/WILL_RULINGS.md` R-267) is Text.arc only; the arz stays build107's `6c2f73e1`. Per id (details: `docs/BACKLOG.md` BUILD108 INTEGRATION block and the in-place annotations):
>
> | Status | Ids |
> |---|---|
> | **CLOSED IN BUILD108** | `-49` (the summary entry, no work owed; the residual 'solid w/ Flayer' cell of the `AUDIT105-E1` doc fix in `docs/HUNTING_IMPROVEMENT_SUGGESTIONS.md` corrected) |
> | **HALF CLOSED** | `BL-b100-DEBT-1`: the contract half (the Rupture family is in the B100 weapon / text contract, and Flare and Barrage now follow Rupture's Staff + thrown flags: `BL-R266-TEXT-6`, `-13`); the Will half (keep "(Staff or Thrown)" or let Rupture take bows) stays open |
> | **GATES HARDENED, ids unchanged** | `-6` (the gates' class: build108 hardens the live-panes, layout, binding, behaviour, golden, recharge-display and golem gates; see the BACKLOG block) |
> | **STILL OPEN** | `-28`, `-37`, `-41` (Will design calls), `-30` (vanilla shape), `-33` (Gouge), `-34` (aura, clip), `-36` (link attack, Will), `-40` (lineage icons), `-31`, `-42`, `-43`, `-44`, `-48` (one in-game look each), `-45` (STRUCTURE-10: deferred to a look in the game under `BL-R266-LAYOUT-4`; no patched arz was built and no gate ran on one; `docs/WILL_TEST_GUIDE.md` BUILD107 item 12 asks for the look; R-267 AS IMPLEMENTED item 6) |

---

## 1. In plain words (worst first)

1. **Warfare, Hamstring:** it is drawn under Onslaught but wired to Ancestral Horn. Points in it most likely do nothing, and it may stay locked until mastery 40. (`BL-AUDIT105-20`, Will decision)
2. **Warfare, Lasting Legacy:** it is wired to Slam instead of Ancestral Horn. Points in it most likely do not make the horn's spirits last longer. (`BL-AUDIT105-21`, Will decision)
3. **Nature, Sylvan Protection:** it is wired to Earthbind, and the Sylvan Nymphs do not carry its root-wave attack at all. Points in it most likely do nothing. (`BL-AUDIT105-22`, Will decision)
4. **Defense, Defense Mastery:** elemental resistance falls from 8% at mastery 40 to 0.8% at 41, and is back to 8% only at 50. (`BL-AUDIT105-1`, safe fix)
5. **Spirit and Dream:** five Dream skills are also in the Spirit tree as the very same records. A character with both masteries sees them twice. What happens to the points is unknown until someone tests it. (`BL-AUDIT105-42`, look first) [2026-12-17 build110 integration: the five records leave the Spirit tree and panes (Will's message 9, R-269); built, not shipped; `BL-AUDIT105-42` closed in code.] [2026-12-18 BUILD110-SHIP: shipped in build110 (ManifestID `4195962711180284935`); not seen in game.]
6. **Earth, Flame Surge and Flame Arch:** the tooltips describe three flame jets from the hands. The skill is one exploding staff or bow shot, and Flame Arch never adds jets. Rupture says "Staff or Bow" but takes a staff or a thrown weapon, not a bow. (`BL-AUDIT105-2` safe fix; `BL-b100-DEBT-1` Will decision)
7. **Nature, Maul:** its tooltip shows Quill Ward's description. (`BL-AUDIT105-3`, safe fix)
8. **Recharge times:** many tooltips show a wrong recharge or none. Meteor says 360 s (real 60), Outsider 360 (120), Colossus Form 360 (180), Death Ward 300 (180), Phantasm 180 (120), Rally 45 (30), Volcanic Orb 4 (1.5), Squall 9 (12). Every Runemaster and Neidan skill with a cooldown, and about 15 more, shows only the word "Recharge". The same text change makes some item tooltips read as recharge lines (Fox Spirit's Cunning). (`BL-AUDIT105-26`, one Will decision for the whole family)
9. **Neidan, Spreading Influence:** it will not take points until you put a point into Shen Pao, an unrelated skill in another column. (`BL-AUDIT105-25`, Will decision)
10. **Spirit, Ravages of Time and Necrosis:** they are drawn under Dark Covenant, but they strengthen Insidious Miasma. (`BL-AUDIT105-23`, `-24`, Will decision)
11. **Storm, Frost Nova:** no frost ring appears when cast; the damage still lands. (`BL-AUDIT105-4`, safe fix)
12. **Dream, Dream Image:** it has no run animation with most weapons and most likely slides. (`BL-AUDIT105-5`, safe fix)
13. **Small text slips:** two Warfare skills have no description, two tooltips say "War Wind" instead of War Dance, Rend Armor states the wrong target count, the selection screen calls Spirit "The Theurgist", seven typos, a yellow "(FAILBOAT)" debug label on Earth Mastery, and two class titles are each used by two different mastery pairs. (`BL-AUDIT105-7`, `-9` to `-13` safe; `-27` Will decision)
14. **Small sound and data slips:** the Bone Fiend's bite, Dissemination's hit and the Thorn Sprites' voices are silent; Maul's last 2 points add nothing; the Nightmare at level 5 keeps trying an attack that does not exist; Lineal Chains lacks its shader; four pairs of different skills share one icon. (`BL-AUDIT105-14` to `-19`, safe fixes)
15. **Mastery levels above 40:** in the nine SV masteries, points 41 to 72 add no attributes, life or mana. This is SV's design; whether to change it is Will's choice. (`BL-AUDIT105-28`, golden half `-37`)
16. **Only a look in game can settle:** whether Runemaster and Neidan skills make sound (probably yes), whether Ancestral Horn can crash on summon (probably not), two possible gaps in skill lines, small dim line stubs, the AE dungeon-reward skill tree, and Heart of War's style codes. (`BL-AUDIT105-43` to `-48`)
17. **Occult and Hunting (Will's hand tuning, report only):** Flash Powder shows a 15 s recharge for a 6 s skill; Darklings die silently, never use their link attack from level 7 and spike in Intelligence at level 13; Dark Invigoration says "All Weapons" but excludes staff and thrown; Nether Strike, Volley and Gouge lack bow (and spear) cast animations; three skills share another skill's icon; Flayer has no down icon. (`BL-AUDIT105-29` to `-41`, `BL-R262-DEBT-3`)

**The Rune Golem (R-263/R-264):** structurally clean in this audit: tree slot 26, a square at (628,155), row 5 = tier 5, a Connect junction on Menhir Wall's bar. If R-264 re-classes it to `Skill_SpawnPet`, the square button can stay as it is as long as `skillTier` stays 5 (vanilla draws `Skill_SpawnPet` as a square, 11 of 11). Its open items stay `BL-R263-DEBT-1/2/3`.

---

## 2. Counts per bucket

| Bucket | Meaning | Issues | Ids |
|---|---|---|---|
| **A SAFE NOW** | small, no tree slot change, no golden mastery, no save risk (still needs Will's go under R-264) | **19** | `BL-AUDIT105-1` .. `-19` |
| **B WILL DECISION** | a slot move under R-26, a design call, or a family-wide choice | **10** | `BL-AUDIT105-20` .. `-28` (9 new) + `BL-b100-DEBT-1` (existing) |
| **C GOLDEN REPORT ONLY** | Occult or Hunting | **14** | `BL-AUDIT105-29` .. `-41` (13 new) + `BL-R262-DEBT-3` (existing) |
| **F NEEDS ONE IN-GAME LOOK** | settle by a look before anything else | **7** | `BL-AUDIT105-42` .. `-48` |
| **D ACCEPT** | the unmodded game ships the same shape | **10** | `AUDIT105-D1` .. `-D10` (one BACKLOG summary entry, `BL-AUDIT105-49`) |
| **E REFUTED / NOT A DEFECT** | refuted, or awareness only | **4** | `AUDIT105-E1` .. `-E4` (same summary entry `BL-AUDIT105-49`) |
| **Total** | | **64** | from 82 source findings (67 audit + 15 verifier) plus 4 coverage notes |

By severity (the 50 A/B/C/F issues, verifier's rating): P1 = 3 (all B), P2 = 12, P3 = 35.

---

## 3. Per mastery

Counts per bucket; one issue that spans several masteries counts once in each. "Clean in" names the audit dimensions that reported that mastery clean after verification.

| # | Mastery | A | B | C | F | D | E | Worst | Headline | Clean in |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Warfare | 5 | 4 | - | 2 | 1 | - | **P1** | Hamstring and Lasting Legacy are wired to the wrong skills | - |
| 2 | Defense | 3 | 2 | - | 2 | 5 | - | P2 | Defense Mastery elemental resistance drops at 41 | lineage (no half-wired or lost skill) |
| 3 | Earth | 5 | 3 | - | 2 | - | - | P2 | Flame Surge / Flame Arch tooltips describe another skill | - |
| 4 | Storm | 3 | 2 | - | 2 | 1 | 1 | P2 | Frost Nova has no visual | - |
| 5 | Occult (golden) | - | 1 | 10 | - | - | - | P2 | Flash Powder recharge display; Darklings sound, link attack, tier 13 spike | structure (nothing confirmed) |
| 6 | Hunting (golden) | - | - | 7 | 1 | - | 1 | P3 | Flayer down icon; bow animations; recharge display | - |
| 7 | Spirit | 3 | 5 | - | 3 | 1 | 2 | P2 | five records shared with Dream; Ravages / Necrosis drawn in the wrong column | - |
| 8 | Nature | 4 | 4 | - | 2 | 1 | 1 | **P1** | Sylvan Protection does nothing | - |
| 9 | Dream | 3 | 2 | - | 4 | - | 2 | P2 | Dream Image run animations; shared records | - |
| 10 | Runemaster | - | 2 | - | 1 | 3 | 1 | P2 | every cooldown shows a bare "Recharge" | structure; Rune Golem node clean |
| 11 | Neidan | - | 2 | - | 1 | - | - | P2 | Spreading Influence locked behind Shen Pao | structure (the auditor's "Neidan fully clean" in lineage was refuted) |
| - | all (tooling, player records) | 1 | - | - | 1 | - | - | P2 | the gates miss the P1 class; AE's 13th skill tree absent | - |

No mastery is clean across all four dimensions.

---

## 4. The register

Fields per issue: mastery and skill; what is wrong; what the player sees (inferred from files); evidence (records, fields); verdict and severity (verifier's); proposed fix; fix size and risk; source finding ids; related existing debt. "Registrar spot check" = re-read by the registrar on the build105 arz for this document (10 claims, section 7).

### 4A. SAFE NOW (19)

#### BL-AUDIT105-1 (A, P2) Defense - Defense Mastery: elemental resistance drops at mastery 41
- **What is wrong:** `defensiveElementalResistance` on `records\skills\defensive\drxdefensivemastery.dbr` (72 values) climbs 0.2 per level to 8.0 at mastery 40, falls to 0.8 at 41, regains 8.0 only at 50 (25.6 at 72). Written by `tools/build_svc_database.py` `apply_mastery_wave1_boosts` (R-27 Wave 1, "elemRes ML1-40 0 -> 0.2/lvl; tail kept"); SV 0.98i is 0 for 1..40, then 0.8 upward. The only mid-ladder drop in the mod (verifier's scan of every tree skill, buff and pet skill).
- **Player sees:** spending Defense mastery points 41 to 49 lowers elemental resistance by up to 7.2%, and the tooltip shows the drop.
- **Evidence:** registrar spot check, values at mastery 37..52: 7.4, 7.6, 7.8, 8.0, 0.8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6, 6.4, 7.2, 8.0, 8.8, 9.6.
- **Verdict / severity:** CONFIRMED, P2.
- **Proposed fix:** keep levels 41-72 at or above 8.0 in `apply_mastery_wave1_boosts`. NAMED DEFAULT (proposed by the registrar, not Will's): clamp mastery 41-49 to 8.0 (the smallest change; nothing new above 50). Alternative, a balance call for Will: add 8.0 to the whole tail (8.8 at 41 to 33.6 at 72).
- **Size / risk:** one builder function, up to 32 values of one field. No slot, save or golden impact (the stat is recomputed from the record).
- **Sources:** BEHAVIOUR-4. **Related:** none.

#### BL-AUDIT105-2 (A, P2) Earth - Flame Surge and Flame Arch tooltips describe a different skill
- **What is wrong:** build38's de-dup (`tools/patches/mastery_ui_audit.py` `_RENAME_FIXES`) gave the grafted second Rupture `records\skills\earth\drxrupture.dbr` the vanilla Flame Surge name and description (`tagSkillName113` / `tagSkillDescription113`: "Three jets of flame erupt from the caster's hands..."). The record is `Skill_AttackWeaponRangedSpread`, Staff=1, Bow=1, `skillProjectileNumber` [1], an exploding projectile, the same class and mana as Rupture. Flame Arch `drxrupture_flare.dbr` (`tagSkillDescription103`, "Increases the damage and number of flame jets created by Flame Surge") carries only `offensiveFireModifier` 23..100, `offensiveSlowFireModifier` and projectile fumble, no projectile-count field. SVAERA's text for both records was correct.
- **Player sees:** a three-jet hand spell in the tooltip; gets a single exploding staff or bow shot; Flame Arch never adds jets; nothing says a staff or bow is needed.
- **Verdict / severity:** CONFIRMED (TEXT and LINEAGE), P2.
- **Proposed fix:** new mod-authored description tags (and optionally names) in `build_text_arc` `TEXT_FIX_TAGS`, set as `skillBaseDescription` on the two records: an exploding staff or bow shot, and a fire / fumble boost. Do NOT override `tagSkillDescription113` or `103` in place: 113 is shared by 166 monster and boss skill records.
- **Size / risk:** 2 records, 2 to 4 tags; arz and Text ship together. No slot, save or golden impact.
- **Sources:** TEXT-1, LINEAGE-6 (the Flame Surge / Flame Arch half). **Related:** BACKLOG build38 "Earth Rupture DE-DUP" (the rename); the Rupture weapon-note half of LINEAGE-6 is `BL-b100-DEBT-1` (B).

#### BL-AUDIT105-3 (A, P2) Nature - Maul shows Quill Ward's description
- **What is wrong:** `tagSkillDescription177` in the mod's `Text.arc` (`modstrings.txt` line 714) is the Quillvines text. SV 0.98i's `skills.txt` defines the tag twice (line 359 Maul, line 700 Quillvines); the mod's de-duplicated text kept the second copy, which overrides the correct base text. `records\skills\nature\drxwolf_petmodifer_maul.dbr` uses the tag.
- **Player sees:** hovering Maul shows "A protective ring of Quillvines grows around you...".
- **Verdict / severity:** CONFIRMED, P2.
- **Proposed fix:** one `TEXT_FIX_TAGS` line: `tagSkillDescription177` = the vanilla Maul text ("A gnawing attack that rends enemy flesh causing bleed damage for a short duration."). Every other user of the tag is a Maul record too.
- **Size / risk:** one text line. None.
- **Sources:** TEXT-2. **Related:** none.

#### BL-AUDIT105-4 (A, P2) Storm - Frost Nova has no visual
- **What is wrong:** the SVAERA graft `records\skills\storm\drxfrostnova.dbr` has one visual: `radiusEffectName` -> `storm_frostnova_fxpak.dbr` -> `records\effects\_drx_effects\storm\storm_frostnova_fx.dbr` `effectFile` = `_DRX_Effects\skills_FX\storm\storm_frostnova.pfx`. That file is in no mod or base archive; SVAERA's `_DRX_Effects.arc` has it; the mod ships no `_DRX_Effects.arc`.
- **Player sees:** casting Frost Nova shows no frost ring; the damage still lands.
- **Verdict / severity:** CONFIRMED, P2.
- **Proposed fix:** NAMED DEFAULT (proposed, not Will's): stage a minimal `_DRX_Effects.arc` holding `storm_frostnova.pfx` and every texture it names (the step 2e mechanism the Rune Golem art uses; open the .pfx first to list them). Alternative: repoint `effectFile` to an existing base-game nova .pfx (changes the look).
- **Size / risk:** small to medium; a new resource arc rides the package (or one field). No slot, save or golden impact; packaging and DEV must carry the new arc (precedent `BL-R262-DEBT-11`, `BL-R263-DEBT-7`).
- **Sources:** BEHAVIOUR-6. **Related:** its hit sound is the `BL-AUDIT105-43` case.

#### BL-AUDIT105-5 (A, P2) Dream - Dream Image has no run animation with most weapons
- **What is wrong:** `records\xpack\skills\dream\pet\anm\anm_dreamcopy.dbr` (the table of `dreamcopypet.dbr`, the only pet of `drx_summoncopy`) has 6 unresolved fields: `bowRunAnim`, `dHandedRunAnim`, `rangedOneHandRunAnim`, `sHandedRunAnim`, `spearRunAnim`, `staffRunAnim` -> 5 files `_DRX_Meshes\Creatures\pc\female\anm\femalepc_{bow,dw,onehand,spear,staff}_run_fix.anm`. The shipped minimal `_DRX_Meshes.arc` (858,542 B, built for the golem) lacks them; SVAERA's has all 5. The table is byte-identical to SVAERA's.
- **Player sees:** when Dream Image runs with a sword, two weapons, a thrown weapon, a spear, a staff or a bow it has no run animation and most likely slides.
- **Verdict / severity:** CONFIRMED, P2.
- **Proposed fix:** NAMED DEFAULT (proposed): add the 5 .anm files from SVAERA's `_DRX_Meshes.arc` to the staged minimal arc (keeps SVAERA's look). Alternative: repoint the 6 fields to base female PC run clips.
- **Size / risk:** small; the `_DRX_Meshes.arc` md5 changes (the golem render gate A9b must stay green). Cosmetic; no slot, save or golden impact.
- **Sources:** BEHAVIOUR-7. **Related:** the pre-existing contracts note `anm_dreamcopy` (`docs/BACKLOG.md` around line 12183; no BL id until now).

#### BL-AUDIT105-6 (A, tooling, P2) All - the gates miss the class behind the P1 issues
- **What is wrong:** no gate catches a modifier attached by slot order to the wrong skill. Missing arms: (a) a modifier's tree-order parent is drawn in its column or reaches it by a bar (vanilla 0 of 107 off, mod 3 of 125: Hamstring, Ravages of Time, Necrosis); (b) meaning: a pet modifier's parent must spawn pets whose tiers carry its pet skill (mod 20 of 21, vanilla 22 of 22), and a modifier whose only field is summon-only must sit on a summon (Lasting Legacy and Sylvan Protection pass a column check, so only this arm catches them); (c) connector bars on the live panes (bar parity, top on a drawn skill, Connect where a skill sits, no plain line behind a skill), reading a buff skill's line from its buff record and probably a pet modifier's from its pet skill, tolerating vanilla's 2 Neidan lines and 8 AE level-40 nodes beyond a bar; (d) L9 tier follows pet and buff chains recursively (5 pet modifiers carry their tier two levels down); (e) no record in two mastery trees; (f) no two buttons on one pane share an up icon; (g) every pet skill a mastery summon references resolves; (h) a modifier's in-tree `skillDependancy` stays in its own chain; (i) `tools/gate_unlock_alignment.py` reads the non-live `records\ingameui` panes 1-8 and never Runemaster or Neidan: repoint to the live panes 1-11; (j) `tools/mastery_conn_model.py` is imported by nothing, reads IT-era panes and assumes a `_right` bar ends in the next column (the decoded art runs beside the same column): retire or fix.
- **Player sees:** nothing directly; these gaps let Hamstring, Lasting Legacy and Sylvan Protection ship green since build36.
- **Verdict / severity:** CONFIRMED; P2 (the verifier raised LINEAGE-13 to match `BL-R262-DEBT-8`; STRUCTURE-13 was P3).
- **Proposed fix:** new arms in `tools/gate_mastery_live_panes.py`, each calibrated to 0 findings on vanilla and each with a `--negtest` plant; today's hits enter as named exceptions keyed to these `BL-AUDIT105` ids (golden panes report-only), so each exception goes STALE when its issue is fixed, by design.
- **Size / risk:** medium (a tooling lane, not small). No game data change.
- **Sources:** STRUCTURE-13, LINEAGE-13. **Related:** `BL-R262-DEBT-8` (sibling blind spots), `BL-R263-DEBT-9`, `BL-R262-DEBT-5`, `BL-R263-DEBT-4`.

#### BL-AUDIT105-7 (A, P3) Warfare - Lineal Chains and Doom Bond have no description
- **What is wrong:** `records\skills\warfare\drxonslaught_hamstring.dbr` (Lineal Chains, `tagNewSkill340`) and `drxwarhorn_doomhorn.dbr` (Doom Bond, `tagNewSkill341`) have no `skillBaseDescription`; SV 0.98i shipped them so. SVAERA added `tagNewSkill340Desc` / `tagNewSkill341Desc`; the mod's text has neither. Every drawn vanilla skill has a description. Doom Bond is correctly attached to Lineal Chains (slot 23 after 22).
- **Player sees:** two Warfare skills with a name and numbers but no sentence saying what they do.
- **Verdict / severity:** CONFIRMED, P3.
- **Proposed fix:** two entries in `MOD_DESC_FIX_TAGS` (`tools/build_svc_database.py`, reused by `build_text_arc`) plus the two strings ported from SVAERA's Text.arc (no em dashes).
- **Size / risk:** 2 fields + 2 strings. None.
- **Sources:** STRUCTURE-5, TEXT-10. **Related:** none.

#### BL-AUDIT105-8 (A, P3) Earth - Flame Surge's line runs past Burning Bolts with no junction
- **What is wrong:** `records\skills\earth\drxrupture.dbr` `skillConnectionOn` / `skillConnectionOff` = [Bottom, Middle, Top] from row 3 to Flame Arch at row 5; its own modifier Burning Bolts (`drxrupture_burning`, slot 28) sits at row 4 on the plain Middle tile. Vanilla always uses a Connect junction where a skill's own upgrade sits. Written by b77.
- **Player sees:** Burning Bolts does not look attached to Flame Surge.
- **Evidence:** registrar spot check: both arrays as stated.
- **Verdict / severity:** CONFIRMED, P3.
- **Proposed fix:** `skillConnectionOn[1]` = `InGameUI\Icons\Skills\SkillBars\SkillBarConnectOn01.tex`, `skillConnectionOff[1]` = `...SkillBarConnectOff01.tex` (existing field, no explicit dtype).
- **Size / risk:** 2 array entries on one record. None.
- **Sources:** STRUCTURE-6. **Related:** none.

#### BL-AUDIT105-9 (A, P3) Earth and items - the "(FAILBOAT)" debug label and the taunt-protection label
- **What is wrong:** the mod's text (SV 0.98i's) rewrites four global stat lines with a yellow "(FAILBOAT)" debug label (`CharacterRunSpeed`, `CharacterSpellCastSpeed`, `CharacterAttackSpeed`, `DamageModifierPoison`) and rewrites `DefenseTaunt` as "{%.0f0}% Health Reduction Resistance" (vanilla: Protection from Taunting). The mod's balance pass gave Earth Mastery `characterRunSpeed` 0.3..12 and `characterSpellCastSpeed` 0.5..20 (`build_svc_database.py` near line 2736; SV and vanilla 0), so the label now shows on a mastery.
- **Player sees:** Earth Mastery reads "+12% Movement Speed (FAILBOAT)" and "+20% Casting Speed (FAILBOAT)"; Scarab Ring shows "(FAILBOAT)"; Runbreaker and Blood Whisper read "100% Health Reduction Resistance" when they give taunt protection.
- **Evidence:** registrar spot check: among player skills only `drxearthmastery.dbr` carries non-zero `characterRunSpeed` / `characterSpellCastSpeed`; `defensiveTaunt` is carried only as a real stat (17 monster and boss passives, 8 attribute paks, 5 weapons), never as a recharge stand-in. So these five lines can be restored without hiding a stand-in number.
- **Verdict / severity:** CONFIRMED; P3 (TEXT-8 lowered P2 -> P3 by the verifier; the DefenseTaunt part comes from TEXT-V4, which the verifier rated P2 as a whole family; the rest of that family is `BL-AUDIT105-26`).
- **Proposed fix:** five `TEXT_FIX_TAGS` lines back to vanilla wording (SVAERA did the same). Whether flat run and cast speed work on AE stays unproven; this fix does not change the stats. [**2026-12-17 (R-269): settled by Will's report of 2026-12-17 while playing build108: the flat field applies as a flat amount (Earth "gives one base movement speed and it is doubling the movement speed"). The Earth mastery's flat run and cast speed were our own build script's mistake (`abb3a69`); build109 moves the approved numbers to the percent fields (`BL-R269-EARTH-1`; in lane, not shipped).**] [**2026-12-17 BUILD109-SHIP: shipped in build109 (ManifestID `9007984332029221965`); not seen in game.**]
- **Size / risk:** 5 text lines. Display only, on skills and items; no save impact.
- **Sources:** TEXT-8, TEXT-V4 (FAILBOAT and DefenseTaunt part). **Related:** BACKLOG build38 gate record note "FAILBOAT debug junk ... recommended for a follow-up cleanup" (no BL id).

#### BL-AUDIT105-10 (A, P3) Warfare - Lacerate and Finesse name "War Wind"
- **What is wrong:** `tagLacerateDESC` ("Adds bleeding damage to War Wind...") and `tagFinesseDESC` ("Execute war wind more frequently...") on `records\skills\warfare\drxwarwind_lacerate.dbr` / `drxwarwind_refinement.dbr`; the parent `drxwarwind.dbr` displays `tagWarDanceNAME` "War Dance". No drawn skill is named War Wind. Inherited from SV 0.98i; SVAERA says War Dance.
- **Player sees:** two tooltips point to a skill the player cannot find.
- **Verdict / severity:** CONFIRMED, P3.
- **Proposed fix:** two `TEXT_FIX_TAGS` lines (SVAERA wording). **Size / risk:** 2 lines; none.
- **Sources:** TEXT-11. **Related:** none.

#### BL-AUDIT105-11 (A, P3) Defense - Rend Armor states the wrong target count
- **What is wrong:** `records\skills\defensive\drxbatter_rendarmor.dbr` `skillTargetNumber` = 2 at levels 1-6, 3 at 7-11, 4 from 12 (SV the same; vanilla a flat 3); `tagSkillDescription134` says "hit three targets".
- **Player sees:** the tooltip says three targets at every level.
- **Verdict / severity:** CONFIRMED, P3.
- **Proposed fix:** a new mod description tag on this record ("two to four targets, more with levels"); do not override tag 134 globally (shared with old unused records). **Size / risk:** 1 field + 1 tag; none.
- **Sources:** TEXT-12. **Related:** none.

#### BL-AUDIT105-12 (A, P3) Spirit - the selection screen calls the class "The Theurgist"
- **What is wrong:** `tagMasteryDescription07` (all four `masterypane.dbr` records: ingameui, xpack, xpack2, xpack4) resolves to base `ui.txt` line 621 "The Theurgist combines offense and defense..."; the mod titles the Spirit class Necromancer (`tagCClass01` "Necromancer //Spirit") and its Spirit texts say Necromancer; SVAERA's text says Necromancer.
- **Player sees:** picks a mastery described as "The Theurgist" and is then titled Necromancer.
- **Verdict / severity:** CONFIRMED, P3.
- **Proposed fix:** one `TEXT_FIX_TAGS` line with SVAERA's Necromancer wording. **Size / risk:** 1 line; none.
- **Sources:** TEXT-14. **Related:** none.

#### BL-AUDIT105-13 (A, P3) Seven masteries - seven tooltip typos
- **What is wrong:** "weilding" (Defense Concussive Blow, `tagConcussiveBlowDESC`), "devestation" (Earth Meteor, `tagMeteorDESC`), "essense" (Spirit Bone Spire, `tagBonespireDESC`), "perimiter" (Storm Heart of Frost, `tagHeartofFrostDESC`), "reknown" (Warfare Glory, `tagGloryDESC`), "Temporarly" (Dream Phantasm, `tagPhantasmDESC`), "enemieswith" (Nature Quill Ward, `tagNewSkill256Desc`); mod `modstrings.txt` lines 2274, 2177, 2159, 2213, 2265, 2293, 1063. All SV 0.98i; SVAERA fixed five.
- **Player sees:** visible typos in seven skill descriptions.
- **Verdict / severity:** CONFIRMED, P3.
- **Proposed fix:** seven `TEXT_FIX_TAGS` lines (SVAERA wording where it exists). **Size / risk:** 7 lines; none.
- **Sources:** TEXT-16. **Related:** none.

#### BL-AUDIT105-14 (A, P3) Spirit (and base monsters) - the Bone Fiend's special bite is silent
- **What is wrong:** the mod carries SV 0.98i's override of the base record `records\xpack\sounds\soundpak\monsters\bonefiend_bite.dbr`: `soundName1..3` = `Sounds\XPack\Monster\Bone Fiend\bonefiend_bite_0{1,2,3}.wav`, in no archive (AE `Audio\Sounds.arc` has no "bonefiend" entry). The base record names `Sounds\Monsters\Egypt\Hyena\HyenaBite0{1,2,3}.wav`, which resolve. Reached via `drxbonepetsummons` -> `bonepetNN.specialAttackSound1`; the override also reaches 31 base monster records (Act IV bone scourges and others).
- **Player sees:** the Bone Fiend pet's special bite, and some base Act IV monsters' special bite, is silent in the mod but not in vanilla.
- **Verdict / severity:** CONFIRMED (wider than the auditor said), P3.
- **Proposed fix:** set `soundName1..3` back to the base hyena files, or stop overriding the record. Note: the repo's `EngineArcResolver` does not search the game's `Audio` folder, so repo tools report base .wav files there as missing.
- **Size / risk:** 3 values; restores base monster sound too (intended). None.
- **Sources:** BEHAVIOUR-15. **Related:** none.

#### BL-AUDIT105-15 (A, P3) Nature - Dissemination hits and Thorn Sprite deaths are silent
- **What is wrong:** (a) `records\skills\nature\drxregrowth_dissemination.dbr` `skillHitSound` = `Records\Sounds\SoundPak\Spells\Lightning\ChainLightningtHitPak.dbr` does not exist; `...\Spells\Storm\ChainLightningtHitPak.dbr` does (SV the same). (b) `records\skills\nature\drxpet\drxpet_effects\snd_sprite_deathpak.dbr` and `snd_sprite_ouchpak.dbr` name `DRXsounds\thornsprite_vox{1,2,3}.wav` and `thornsprite_ouch01.wav`; the files exist in the mod's `DRXsounds.arc` one folder down (`thornsprite\...`).
- **Player sees:** Dissemination hits and Thorn Sprite deaths and hurts make no sound.
- **Verdict / severity:** CONFIRMED (the verifier corrected (b): a one-folder repoint, not missing files), P3.
- **Proposed fix:** (a) one field to the Storm-folder record; (b) 4 `soundName` values with the `thornsprite\` folder added. **Size / risk:** 5 values; none.
- **Sources:** BEHAVIOUR-16 (a, b). **Related:** the lightning-aura part of BEHAVIOUR-16 is vanilla-identical: `AUDIT105-D8`.

#### BL-AUDIT105-16 (A, P3) Nature - Maul's last 2 points add no current-life damage
- **What is wrong:** `records\skills\nature\drxwolf_petskill_maul.dbr` `offensivePercentCurrentLifeMin` has 14 values (6, 6, 8, 8, 8, 10, 10, 10, 12, 12, 12, 13, 14, 15) while the pet skill's `skillMaxLevel` and `skillUltimateLevel` are both 16 (the modifier record carries no level fields of its own). SV the same.
- **Player sees:** Maul levels 15 and 16 add no current-life damage.
- **Evidence:** registrar spot check (array and both level fields as stated).
- **Verdict / severity:** CONFIRMED, P3.
- **Proposed fix:** extend the array to 16 values. NAMED DEFAULT (proposed, not Will's): 16, 17 (the +1 step of the last three values).
- **Size / risk:** one array. No slot, save or golden impact.
- **Sources:** BEHAVIOUR-16 (c). **Related:** none.

#### BL-AUDIT105-17 (A, P3) Dream - the Nightmare at level 5 keeps trying a missing attack
- **What is wrong:** `records\xpack\skills\dream\pet\nightmare_05.dbr` .. `nightmare_20.dbr` name `specialAttack3SkillName` = `records\xpack\skills\dream\drxpet\petskills\dreampet_timefieldbuff.dbr`, which does not exist; tier 5 has `specialAttack3Chance` 100 (delay 24 s), tiers 6..20 chance 0; tiers 1..4 none. R-27 Wave 2 cleared the same missing Time Field buff from `skillName4` and `buffSelfSkillName` but not here; SVAERA cleared all 20; SV 0.98i had it on all 20. The lineage auditor's "Dream: no new lineage defect" was wrong.
- **Player sees:** a level-5 Nightmare is told every 24 s to use a skill that does not exist; most likely nothing happens, at worst it wastes an action.
- **Evidence:** registrar spot check on tiers 5 and 6.
- **Verdict / severity:** CONFIRMED, P3.
- **Proposed fix:** NAMED DEFAULT (proposed, not Will's): SVAERA's shape, clear `specialAttack3SkillName` (and its Chance, Delay, Range) on `nightmare_05..20` (R-26 (5) dangling-reference cleanup inside a record; Pet.tpl skill fields only, no equipment or loot field). Minimal alternative: `specialAttack3Chance` 0 on `nightmare_05` only.
- **Size / risk:** 16 records (or 1 field). Pet.tpl skill fields only.
- **Sources:** BEHAVIOUR-17, LINEAGE-V2. **Related:** `docs/MASTERY_AUDIT_2026-07-09.md` line 539 (already called it dangling).

#### BL-AUDIT105-18 (A, P3) Warfare - Lineal Chains' chain has no shader
- **What is wrong:** `records\skills\warfare\effects\warchain_lightning.dbr` (Class Lightning, used by `drxonslaught_hamstring.dbr` `lightningName`) `Shader` = `Shaders\effects\trailcombine.ssh`, absent from mod and base `Shaders.arc`; no base record names it. SV the same. Its texture resolves.
- **Player sees:** the Lineal Chains link may draw wrongly or not at all.
- **Verdict / severity:** CONFIRMED (missing shader); how it draws is unproven; P3.
- **Proposed fix:** `Shader` = `Shaders\effects\trailadditive.ssh` (a base trail shader), then one look in game. **Size / risk:** one field; none.
- **Sources:** BEHAVIOUR-18. **Related:** none.

#### BL-AUDIT105-19 (A, P3) Warfare, Earth, Storm - four pairs of different skills share one icon
- **What is wrong:** b38 repointed four graft icons to pictures other skills on the same pane already use: Fissure and Onslaught (`OnslaughtUp01.tex`); Flame Arch and Barrage (`FlameArchUp01.tex`); Burning Bolts and Flare (`BarrageUp01.tex`); Frost Nova and Frost Spikes (`FreezeUp01.tex`). SVAERA's own up and down icons for fissure, rupture_burning and frostnova are in SVAERA's `_DRX_Textures.arc` (rupture_flare's SVAERA down icon points at its up icon, SVAERA's quirk). The mod's `_DRX_Textures.arc` holds 4 entries (golem and catalyst). Duplicate-picture groups: vanilla 0, SVAERA 0, mod 8 (3 golden: `BL-AUDIT105-40`; Sylvan Protection: `BL-AUDIT105-22`).
- **Player sees:** four pairs of different skills look identical on the skill screen and the hotbar.
- **Verdict / severity:** CONFIRMED (four pairs), P3.
- **Proposed fix:** add the SVAERA textures (7) to the mod's `_DRX_Textures.arc` and repoint `skillUpBitmapName` / `skillDownBitmapName` on `drx_clubslam_fissure.dbr`, `drxrupture_burning.dbr`, `drxrupture_flare.dbr`, `drxfrostnova.dbr`.
- **Size / risk:** 4 records x 2 fields + a resource arc rebuild. No slot, save or golden impact.
- **Sources:** LINEAGE-7 (four pairs). **Related:** substitution documented in `tools/patches/mastery_ui_audit.py` (no BL id).

### 4B. WILL DECISION (10)

#### BL-AUDIT105-20 (B, P1) Warfare - Hamstring is wired to Ancestral Horn
- **What is wrong:** `records\skills\warfare\drxhamstring.dbr` is built as an Onslaught modifier: `skillDependancy` = `drxonslaught_ignorepain.dbr`, on-hit slows (`offensiveSlowRunSpeedMin` 10..55, `offensiveSlowDefensiveReductionMin` 10..65, `offensiveSlowDefensiveAbilityMin` 4..22), the vanilla Onslaught-modifier text ("An attack aimed at the enemy's legs..."), drawn at (428,217), column 4 row 4, in Onslaught's column (lit at mastery 16). It sits at slot 26 of `records\skills\warfare\drxwarfareskilltree.dbr`, right after Ancestral Horn (slot 25, `Skill_SpawnPet`). A modifier binds to the nearest lower non-modifier slot, so it modifies Ancestral Horn, a summon with no hit to slow. Onslaught's line (`drxonslaught` `skillConnectionOn[3]`, a plain tile) runs behind it. A port defect: Patch 11.D (`restore_legacy_skills`, cloned from SV 0.4.1, where it sat right after Ignore Pain); absent from SV 0.98i and SVAERA. It is also drawn a row below its bound parent's tier (row 4 vs Ancestral Horn tier 7; vanilla 0 such cases).
- **Player sees:** points in Hamstring most likely do nothing (Onslaught never gains the slows); if the game requires a point in the parent first, it stays locked until mastery 40 plus a point in Ancestral Horn. Rests on the repo's tree-order binding law (b70, `tools/patches/mastery_sv_alignment.py`, relied on by R-262 and R-263); not watched in game.
- **Evidence:** registrar spot check of slots 11..29: 11 `drxonslaught`, 12-14 its three modifiers, 15 `drxwarhorn`, ..., 25 `drxancestralhorn` (`Skill_SpawnPet`), 26 `drxhamstring` (`Skill_Modifier`), 27 `drx_clubslam` (`Skill_AttackWave`), 28 `drx_clubslam_fissure`, 29 `drx_ancestralmod` (both `Skill_Modifier`).
- **Verdict / severity:** CONFIRMED by all four dimensions; P1 (TEXT-4 rated P2, the other three P1; the registrar takes the highest verified rating).
- **Options for Will (none chosen):** (1) the real fix: Hamstring to slot 15 (right after Onslaught's three modifiers), War Horn .. Ancestral Horn shift down one (about 11 slots renumbered; combine with `BL-AUDIT105-21`); renumbering is Will's under R-26 / R-264; saves store skills by record path (R-263 save model), so points should follow their skills, but this is unproven on a real Warfare save: prove it on a copy of one first; Onslaught's row-4 tile then becomes a Connect junction. (2) No slot change: a new mod tooltip on `drxhamstring` saying what it really does. (3) Accept as is. Deleting the record is not an option (R-26). A one-point in-game check (read Onslaught's and Ancestral Horn's tooltips) would confirm the binding before any reorder.
- **Size / risk:** (1) one tree record plus a save proof; changes what existing points do. (2) one tag. Not golden.
- **Sources:** STRUCTURE-1 (Hamstring half), BEHAVIOUR-3, TEXT-4, LINEAGE-3. **Related:** BACKLOG round-2 Will candidate "confirm Warfare drxhamstring is a dead graft" (about line 11734, no BL id).

#### BL-AUDIT105-21 (B, P1) Warfare - Lasting Legacy is wired to Slam
- **What is wrong:** the build36 graft `records\skills\warfare\drx_ancestralmod.dbr` (R-28) is an Ancestral Horn modifier: its only effect field is `spawnObjectsTimeToLive` 4.5..34 (byte-identical to SVAERA's record), its text (`x3tagSkillWarfareLastingLegacyDesc`) says the ancestors' spirits remain longer, and `docs/MASTERY_DEVIATIONS_LEDGER.md` calls it a horn modifier. `_GRAFT_SKILLS` in `tools/build_svc_database.py` pinned it at slot 29, after Slam (27) and Fissure (28), so it modifies Slam, which spawns nothing. SVAERA: slot 25 right after the horn (24); vanilla: 23 after 22. b77 drew it at (328,31), column 3 row 7, in Slam's own column, so even a column check passes.
- **Player sees:** a level-40 node promising longer-lasting ancestral warriors; up to 8 points (12 with gear) most likely change nothing (compare the horn's duration before and after investing to confirm).
- **Verdict / severity:** CONFIRMED by all four dimensions; P1 (TEXT-3 P2).
- **Options for Will (none chosen):** (1) reorder so it directly follows `drxancestralhorn`: smallest = swap slots 26 and 29 (Lasting Legacy to 26; Hamstring to 29, where it would bind to Slam and stay dead); full = together with `BL-AUDIT105-20`; R-26, save proof first. (2) No slot change: give Ancestral Horn the longer spirit life directly (`spawnObjectsTimeToLive` on `drxancestralhorn.dbr`) and make Lasting Legacy's tooltip say what it really does. (3) Tooltip only. (4) Accept.
- **Size / risk:** as `BL-AUDIT105-20`. Not golden.
- **Sources:** STRUCTURE-1 (Lasting Legacy half), BEHAVIOUR-2, TEXT-3, LINEAGE-1. **Related:** none.

#### BL-AUDIT105-22 (B, P1) Nature - Sylvan Protection does nothing
- **What is wrong (two halves):** (a) the build36 graft `records\skills\nature\drx_nymph_petmodifier_rootwave.dbr` (`SkillSecondary_PetModifier`, `petSkillName` `drx_nymph_petskill_rootwave.dbr`) sits at slot 27 of `records\skills\nature\drxnatureskilltree.dbr`, right after Earthbind (slot 26, `Skill_AttackRadius`, spawns nothing), so it binds to Earthbind, not the Sylvan Nymph (slot 18). Vanilla binds it at 21 to the nymph; SVAERA at 19. (b) none of the 20 nymph pets `records\skills\nature\pet\sylvannymph_01..20.dbr` lists the pet skill (the mod's override even dropped vanilla's own rootwave entry); vanilla and SVAERA list it on every tier (`skillName5` at level 0 plus `specialAttack3SkillName`); every other mod pet modifier (20 of 21) is carried on every tier. Also: drawn at (328,155), column 3 row 5, on Quill Ward's line (a plain Middle tile of `drxbriarward`), one row below its pet skill's tier 6 (`BL-R263-DEBT-5`), lit at mastery 24 but taking points only at 32; its icon is the nymph's own picture (`SilvanNymphUp01.tex`, b38) while its pet skill carries `XPack3\ui\icons\skills\sylvanprotection_up/down.tex` (which one the game draws is unproven).
- **Player sees:** a nymph upgrade in Quill Ward's column; points most likely do nothing (the nymph never casts the root wave), and it may stay locked until mastery 40.
- **Evidence:** registrar spot check: slots 17..27 as stated; `sylvannymph_20` skill list has no rootwave entry.
- **Verdict / severity:** CONFIRMED by all four dimensions; P1 (BEHAVIOUR-V1 alone P2; the icon pair UNPROVEN).
- **Options for Will (none chosen):** (1) the real fix needs BOTH halves: (a) move the modifier to follow the nymph group (after slots 18..20) and shift Nature's Blessing .. Earthbind (21..26) down one (R-26; prove on a copy of a real Nature save first), and (b) add `skillNameN` = `records\skills\nature\drx_nymph_petskill_rootwave.dbr` at level 0 plus `specialAttack3SkillName` / Chance / Delay / Range copied from SVAERA to the 20 nymphs (skill fields only, the Pet.tpl-safe class). Then the button moves to (528,93) (column 5 row 6, free, tier 6, under the nymph's bar, whose row-6 tile becomes Connect), which also closes `BL-R263-DEBT-5`, and the icon can point at the XPack3 sylvanprotection pair. (b) alone does nothing while (a) stands; moving the button alone would make a dead node look right. (2) Tooltip honesty only, or accept.
- **Size / risk:** a tree record, 20 pet records, 1 button, 1 bar. Renumbers about 6 Nature slots (save-unproven). Not golden.
- **Sources:** STRUCTURE-2, BEHAVIOUR-1, BEHAVIOUR-V1, LINEAGE-2, LINEAGE-7 (Sylvan Protection icon pair). **Related:** `BL-R263-DEBT-5` (the tier/row half, a gate exception), `BL-AUDIT105-6`.

#### BL-AUDIT105-23 (B, P2) Spirit - Ravages of Time and Necrosis are drawn under Dark Covenant
- **What is wrong:** `records\skills\spirit\drxdeathchillaura_ravagesoftime.dbr` and `drxdeathchillaura_necrosis.dbr` (slots 6 and 7, `Skill_Modifier`) bind to Insidious Miasma (`drxspiritward`, slot 5, column 3 row 2; the same order as SV). SV 0.98i drew them at column 3 rows 3 and 5. b77 (`tools/patches/mastery_unlock_alignment.py` lines 167-168, rows A3/A4, marked WILL-VETO, labelled "Death Chill Aura modifiers", the wrong parent) moved them to column 4 rows 3 and 5, between Spirit Lure, Dark Covenant and Unearthly Power. Necrosis now sits on Dark Covenant's own line (`drxdarkcovenantbuff` [Bottom, Middle, Middle, Top], rows 4-7, a plain tile at row 5). Neither tooltip names a parent.
- **Player sees:** reads both as Dark Covenant (or Spirit Lure) upgrades and may never put the point in Insidious Miasma they actually need. The skills themselves work.
- **Verdict / severity:** CONFIRMED; P2 (STRUCTURE-3 P2; TEXT-13, LINEAGE-5, STRUCTURE-V3 P3).
- **Options for Will (none chosen):** (1) no layout change: new description tags that name Insidious Miasma (do not rewrite `tagSkillDescription036` / `tagNecrosisDESC` in place, they are shared). (2) the "fuller Spirit reflow" b77 offered: column 3 rows 3 and 5 now hold the shared Chaotic Resonance and Psionic Immolation, and no column has the needed rows free; decide together with `BL-AUDIT105-24` and `AUDIT105-D3`. Do not make Dark Covenant's row-5 tile a junction (that would attach Necrosis to it more clearly). Either way, correct the b77 docs' "Death Chill Aura" label.
- **Size / risk:** (1) 2 fields + 2 tags; (2) button positions and lines. No slot or save change; not golden.
- **Sources:** STRUCTURE-3, STRUCTURE-V3, TEXT-13, LINEAGE-5. **Related:** `docs/reports/b77_unlock_alignment_fix.md` rows A3/A4 (R-24, WILL-VETO, no BL id).

#### BL-AUDIT105-24 (B, P3) Spirit - Insidious Miasma's own line hooks Distortion Wave's upgrades
- **What is wrong:** Miasma's line lives on its buff record `records\skills\spirit\drxspiritwardbuff.dbr`: `skillConnectionOn` [BottomOn01, connecton01, middleon01, TopOn01] from (328,341) row 2, a junction at row 3 and the top at row 5 in column 3, the cells where SV drew Ravages and Necrosis. After b77 moved those two and the Dream cross-graft filled the cells, the junction and the top land on Chaotic Resonance (328,279) and Psionic Immolation (328,155), which belong to Distortion Wave (slot 28). The build touched only the drawn record (On empty, Off one tile), never this buff line.
- **Player sees:** Distortion Wave's two upgrades look like Insidious Miasma upgrades.
- **Verdict / severity:** the verifier's own finding (bytes read by the verifier; not re-verified independently); P3.
- **Options for Will:** while Ravages and Necrosis stay in column 4, empty `skillConnectionOn` and `skillConnectionOff` on `drxspiritwardbuff` (2 fields; Distortion Wave's own line still covers the column). If they move back to column 3 (`BL-AUDIT105-23` option 2), this line is right again as it is. Decide together with `BL-AUDIT105-23`.
- **Size / risk:** 2 fields. No slot, save or golden impact.
- **Sources:** STRUCTURE-V2. **Related:** `BL-AUDIT105-23`, `BL-AUDIT105-42`.

#### BL-AUDIT105-25 (B, P2) Neidan - Spreading Influence is locked behind Shen Pao
- **What is wrong:** R-27 Wave 2 (`tools/build_svc_database.py` lines 3176-3184, "attaches the ML40 modifier") added `skillDependancy` = `records\xpack4\skills\neidan\shenpao.dbr` to `records\xpack4\skills\neidan\splash.dbr`, on the 07-09 audit's belief (`docs/MASTERY_AUDIT_2026-07-09.md` lines 596 and 613) that the modifier was unattached and meant for Shen Pao. By tree order it was already attached to Huangdi's Favor (`neidanskilltree` slot 19 -> splash slot 20), as in vanilla and SVAERA; its text ("You channel the wrath of Huangdi himself...") and its button (628,31), column 6 under Huangdi's Favor, agree. So the dependency re-attached nothing and only added an unlock requirement in another column (cross-column in-tree dependencies: vanilla 0, mod 1). The lineage auditor's "Neidan fully clean" was wrong.
- **Player sees:** Spreading Influence stays locked under a maxed Huangdi's Favor until a point goes into Shen Pao (column 1); nothing on screen says why. A dependency lock is normal engine behaviour (vanilla gates Echoes of the Ancestors on Shen Pao), not watched here.
- **Evidence:** registrar spot check: mod `splash.dbr` `skillDependancy` = `shenpao.dbr`, Class `Skill_Modifier`; base `splash.dbr` has none.
- **Verdict / severity:** CONFIRMED; P2 (TEXT-5 P2, LINEAGE-V1 P3).
- **Why B and not A:** the dependency is an item of the R-27 Wave 2 plan Will approved on 2026-07-09; its premise turned out false, so undoing it is his call. **Options:** (1) remove `skillDependancy` from `splash.dbr` and delete the Wave 2 build step (back to vanilla), and correct the BACKLOG and ledger wording that says it was attached to Shen Pao; (2) if Will wants it on Shen Pao, that is a slot move under R-26 (and its text names Huangdi); (3) keep it.
- **Size / risk:** (1) one field + one build step; characters without Shen Pao simply gain access. No slot change; not golden.
- **Sources:** TEXT-5, LINEAGE-V1. **Related:** BACKLOG Wave 2 record ("splash attached to shenpao", about line 13007).

#### BL-AUDIT105-26 (B, P2) Nine masteries plus items and souls - the recharge display family
- **What is wrong:** SV's text replaced the vanilla recharge line `CooldownTime` "^a{%.1f0} Second(s) Recharge" with the bare word "Recharge" (mod `modstrings.txt` line 1319) and shows recharge through stand-in fields whose global stat lines it rewrote: `SkillCooldownReductionModifier` and `DefenseFear` = "^b^BRecharge : {%.1f0} Seconds", `DefenseConvert` = "{%.1f0} Seconds to Recharge", and `SkillManaCostReductionModifier`, `DefenseConfusion`, `DamageDurationModifierDefensiveAbility` / `OffensiveAbility` likewise (field/tag pairs read in Game.dll). Results: **(a) 8 stale numbers:** Meteor 360 (real 60), Outsider 360 (120), Colossus Form 360 (180), Death Ward 300 (180), Phantasm 180 (120), Rally 45 (30; the cooldown is on `drxrallybuff.dbr`, cut by `apply_svc_patches.py` D11), Volcanic Orb 4 (1.5), Squall 9 (12; already wrong in SV); `build_svc_database.py` near line 2722 retuned Meteor and Volcanic Orb without the display field. **(b) no number:** 21 drawn skills, including every Runemaster and Neidan skill with a cooldown (Slam, Perfect Block, Unyielding Phalanx, Ring of Flame, Fire Nova, Frost Nova, Earthbind, Dream Image, Rune Storm, Thunder Strike, Runic Mines, Menhir Wall, Guardian Stones, Seal of Fate, Runic Golem, Shen Pao, Dragon's Flame, Chi Realignment, Smoke Cloud, Blessing of Jin Chan, Terracotta Servants), plus 3 recharge-cutting modifiers (Fissure, Accelerated Growth, Fabrical Tear) and 11 skills whose cooldown sits on the buff or pet record (Battle Awareness 4, Earth Enchantment 2, Deathchill Aura 1, Insidious Miasma 1, Death Nova 12, Wraith Shell 10, Poisonous Quills 0.4, Survival Instinct 18, Maul 4, Energy Armor 25, Weakest Chakra 150). **(c) items and souls mislabelled** by the same global lines: Fox Spirit's Cunning reads "Recharge : 25.0 Seconds" and "Recharge : 15.0 Seconds" instead of -25% Energy Cost and -15% Recharge (likewise Helmet of Focused Dao, Yellow Emperor's Mindfulness, Pearl Staff of Shen, Moxie's Legacy); Harness of Command reads "4.0 Seconds to Recharge" instead of 4% mind-control resistance (Orpheus' Garland 5). **(d) stand-ins that are also live stats:** `defensiveFear` on Colossus Form, Death Ward and the Rally buff is real fear resistance; Defense Resilience (`drxadrenaline_resilience.dbr`) `defensiveConvert` [-9.0 .. -25.2] equals its `skillCooldownTime` and is SV's "Seconds to Recharge" stand-in (Warfare Finesse `drxwarwind_refinement.dbr` has the same shape, registrar spot check), while also being a negative mind-control resistance. LINEAGE-10 called that a copy-paste penalty and proposed clearing it the way R-27 Wave 2 cleared the Nature pair. **Registrar's cross-dimension finding:** that Wave 2 clearing is exactly why Accelerated Growth and Fabrical Tear now show no recharge-cut number (registrar spot check: both have a negative `skillCooldownTime` and no `defensiveConvert`; both are in TEXT-V2's bare list). Clearing Resilience alone would trade a possible stat weakness for a lost tooltip line, so it belongs to this decision.
- **Player sees:** wrong recharge numbers on 8 skills; no recharge number on at least 35 skills; several item and soul tooltips that read as recharge lines.
- **Verdict / severity:** CONFIRMED; P2 (TEXT-6, TEXT-7, TEXT-V1, TEXT-V4 P2; TEXT-V2 P3; LINEAGE-10 P3 after the verifier lowered it). The on-screen look is inferred from the format strings.
- **Options for Will (one family-wide decision, none chosen):** (1) per record: set the 8 stale stand-ins to the real cooldown (lowers Rally's ally fear resistance 45 -> 30; Colossus Form and Death Ward stay at 100% or more) and leave the blanks blank; (2) restore only the vanilla `CooldownTime` line (one `TEXT_FIX_TAGS` line): every skill shows its real recharge, and SV skills then also show their stand-in line, stale on the 8, until cleaned; (3) SVAERA's route: restore vanilla wording for `CooldownTime` and every repurposed stat tag, then zero SV's stand-in fields on skills (else they print as stray "-360% Recharge" lines); about 402 records carry `skillCooldownReductionModifier` (217 of them soul or item skills), so this is large, and it changes what golden Occult and Hunting tooltips print (`BL-AUDIT105-29`, `-38`) even without touching their records. Never add `skillCooldownReductionModifier` to buff-class records (there it is a real cooldown cut for all skills). The slice that needs no decision is `BL-AUDIT105-9`.
- **Size / risk:** (1) 8 fields; (2) 1 text line; (3) about 400 records + 9 text lines. No slot or save change in any option; (3) touches golden display.
- **Sources:** TEXT-6, TEXT-7, TEXT-V1, TEXT-V2, TEXT-V4 (all but the FAILBOAT and DefenseTaunt part), LINEAGE-10. **Related:** `BL-AUDIT105-9`, `-29`, `-38`; `docs/MASTERY_AUDIT_2026-07-09.md` lines 144 and 293 (Resilience).

#### BL-b100-DEBT-1 (B, existing debt; P2 by the verifier, P1 in the backlog) Earth - Rupture says "Staff or Bow"
- **What is wrong:** `records\skills\earth\drxflamesurge.dbr` (and `drxflamesurge_barrage.dbr`) allow Staff + RangedOneHand (thrown), not Bow; `tagRuptureDESC` (mod line 4106) ends "^y(Staff or Bow)" (a mod-authored correction of SV's "(Staff Only)"; the flags are SV's). The grafted Flame Surge (`BL-AUDIT105-2`) is the one that takes a bow.
- **Player sees:** a bow user who invests in Rupture finds it unusable; a thrown-weapon user is never told it works.
- **Verdict / severity:** CONFIRMED; verifier P2 (the existing debt says P1).
- **Options (already Will's under `BL-b100-DEBT-1`):** add Bow=1 to the two records (balance) or change the text to "(Staff or Thrown)".
- **Sources:** TEXT-9, LINEAGE-6 (weapon-note half). **What the audit adds:** the verifier's weapon-text scan of all 11 trees found no other mismatch outside golden Occult (`BL-AUDIT105-39`). No new id.

#### BL-AUDIT105-27 (B, P3) Spirit, Nature, Runemaster, Occult - two class titles are shared
- **What is wrong:** SV's renamed titles collide with AE Runemaster titles SV never knew: `tagCClass35` "Trickster // Occult + Nature" (vanilla Illusionist) and `x2tag_class_stealth_rm` "Trickster" (Runemaster + Occult); `tagCClass36` "Shaman // Spirit + Nature" (vanilla Soothsayer) and `x2tag_class_spirit_rm` "Shaman" (Runemaster + Spirit). Vanilla's 66 titles are unique; Game.dll holds exactly the 66 class tags, no gender variants.
- **Player sees:** two different mastery pairs share the title Trickster, two share Shaman.
- **Verdict / severity:** CONFIRMED, P3.
- **Options for Will (a naming call):** override the two Runemaster tags or the two SV tags with unique titles. Text tags only; no Occult record is touched.
- **Size / risk:** 2 text lines. None (titles are not stored in saves as text).
- **Sources:** TEXT-15. **Related:** none.

#### BL-AUDIT105-28 (B, P3) Warfare, Defense, Earth, Storm, Spirit, Nature, Dream - mastery points 41 to 72 add no attributes, life or mana
- **What is wrong:** these masteries go to level 72 (SV 0.98i design) but their strength, dexterity, intelligence, life and mana ladders have 40 values (Nature `characterDexterity` 39), so points 41-72 raise only the few stats with 72 values. The 40-value shape is SV's; the mod edited some 40-value ladders without extending them (Earth `characterMana`, `characterRunSpeed`, `characterSpellCastSpeed`; Storm `characterLife`). Runemaster and Neidan are 40-level masteries with 40 values (base); SVAERA has the same 60/40 split.
- **Player sees:** the attribute, life and mana lines stop growing at mastery 40 (Nature dexterity at 39).
- **Verdict / severity:** CONFIRMED, P3.
- **Options for Will (a design call):** leave SV's design as it is (no change), or extend the ladders past 40. Example record: `drxwarfaremastery.dbr` `skillMaxLevel` 72, `characterStrength` 40 values (2..80).
- **Sources:** BEHAVIOUR-20. **Related:** `BL-AUDIT105-37` (the golden half).
- **2026-12-17 (build109, integrated, not shipped):** Will answered "Extend at same rate" (R-268 C, 2026-12-16): the ladders of these seven masteries now run to 72 by rule P (the orchestrator's NAMED DEFAULT ND-C1); Nature Dexterity is held at 60 at level 40 (ND-C2). Not seen in game. [2026-12-17 BUILD109-SHIP: shipped in build109 (ManifestID `9007984332029221965`).]

### 4C. GOLDEN REPORT ONLY (14) - Occult and Hunting, Will's hand tuning; nothing here is to be changed without his word

#### BL-AUDIT105-29 (C, P2) Occult - Flash Powder's recharge reads 15 s; Blade Fury shows no number
- `records\skills\stealth\drxflashpowder.dbr` `skillCooldownTime` [6.0], stand-in `skillCooldownReductionModifier` [15.0] (SV 15/15: the cooldown differs from SV, the display kept SV's 15). `drxcalculatedstrike_luckyhit.dbr` (Blade Fury) cooldown 6 and no stand-in, so with the mod's `CooldownTime` = "Recharge" it shows no number. **Player sees:** "Recharge : 15.0 Seconds" on a 6-second skill; Blade Fury shows the bare word Recharge. **Verdict:** CONFIRMED, P2. **If Will wants it:** Flash Powder stand-in 15 -> 6; Blade Fury is covered by `BL-AUDIT105-26` option 2 or 3 without touching an Occult record. **Sources:** TEXT-17.

#### BL-AUDIT105-30 (C, P3) Hunting - Eviscerate's line runs behind Tempest
- `records\skills\hunting\drxtakedown_eviscerate.dbr` `skillConnectionOn` [Bottom, Middle, Middle, Middle, Top] from (428,341) to Flayer at row 6; Tempest (`drxspear_tempest`, unrelated) sits at row 3 on a plain tile. **Player sees:** Tempest can look like part of Eviscerate's chain. **Verdict:** CONFIRMED, P3; vanilla Neidan has the same shape (it would be D outside a golden mastery). **If Will wants it:** a Connect tile at row 3 or a layout change. **Sources:** STRUCTURE-14.

#### BL-AUDIT105-31 (C, P3, UNPROVEN, leaning refuted) Occult - Shadow Lore's line
- Shadow Link's drawn record `records\skills\stealth\drxbladehoning.dbr` carries a 3-tile line ending at Dark Invigoration (row 4), added by b70; its buff record `drxbladehoningbuff.dbr` carries the 5-tile line [Bottom, Middle, Connect, Middle, Top] to Shadow Lore (`drxanatomy.dbr`, row 6), unchanged since SV 0.98i. Vanilla draws buff lines from the buff record and never has a line on both. **Player sees:** most likely nothing wrong; if the short line is what shows, Shadow Lore floats with no link. **Verdict:** UNPROVEN (auditor treated it as a defect), P3. **If a look shows the short line:** copy the buff's 5 tiles onto `drxbladehoning` (Will's call). **Sources:** STRUCTURE-16.

#### BL-AUDIT105-32 (C, P3) Occult - Nether Strike has no bow or spear cast animation
- `records\skills\stealth\drxlethalstrike.dbr` allows Axe, Sword, Mace, Spear, Bow; token `LethalStrike` is absent from the bow and spear rows of both PC tables (`records\creature\pc\anm\anm_malepc01.dbr`, `anm_femalepc.dbr`); base binds it on bow (ref 6) and spear (ref 1). Inherited from SV 0.98i's tables. **Player sees:** with a bow or spear the cast may play a plain attack animation; whether it can fail is unproven (vanilla ships partial-row gaps and evidently falls back). **Verdict:** CONFIRMED, P3, vanilla shape class. **If Will wants it:** add `LethalStrike` to those rows (add-only, shared PC tables; no Occult record). **Sources:** BEHAVIOUR-12.

#### BL-AUDIT105-33 (C, P3) Hunting - Volley and Gouge have no bow cast animation
- `drxweaponskill_volley.dbr` (token `TripleHit`) and `drxweaponskill_gouge.dbr` (token `Puncture`) are Spear + Bow pool attacks; neither token is in the bow row of either PC table; vanilla binds `TripleHit` on its bow row. Inherited from SV. **Player sees:** with a bow, Volley and Gouge procs may play a plain attack animation. **Verdict:** the verifier's own finding, P3. **If Will wants it:** add both tokens to the bow row (add-only). **Sources:** BEHAVIOUR-V3.

#### BL-AUDIT105-34 (C, P3) Occult - Darklings die silently; Shadow Stalker's aura and minions lack visuals
- `records\skills\stealth\drxpet\drx_shadowdemon_01..20.dbr` `deathSound1` = `drx_demon_death_soundpak.dbr` (missing); `drx_stalker_skills\skill_shadowplaguebuff.dbr` `skillCastAuraName` = `drx_pet_fx\PlagueFX01.dbr` (missing); `drx_stalker_skills\lildude.dbr` `unarmedAttackAnim1` / `unarmedSpellAttackAnim` = `Creatures\Monster\Sprite\ANM\SpriteFire_Att_SpitFire.anm` (in no archive). All identical to SV 0.98i. **Player sees:** Darklings die silently, the plague aura has no visual, the little minions attack with no animation. **Verdict:** CONFIRMED, P3. **Sources:** BEHAVIOUR-14.

#### BL-AUDIT105-35 (C, P3) Occult - Darklings spike in Intelligence at level 13
- `drx_shadowdemon_12/13/14.dbr` `characterIntelligence` 60 / 161 / 62 (reads like a typo for 61); also a small attack-speed dip at tier 5 (1.38, 1.35, 1.40). SV identical. **Player sees:** a large Intelligence spike at Darklings level 13 that disappears at 14. **Verdict:** the verifier's own finding, P3. **If Will wants it:** 161 -> 61 on `drx_shadowdemon_13.dbr`. **Sources:** BEHAVIOUR-V2.

#### BL-AUDIT105-36 (C, P3) Occult - Darklings from level 7 never use their link attack
- `drx_shadowdemon_07..20` `skillName9` (07-20) and `specialAttackSkillName` (07-19, chance 100) point at `records\skills\stealth\drxpet\xxxdrx_demon_link_attack.dbr` ("xxx" is SV's switch-off prefix; that record does not exist); the real `drx_demon_link_attack.dbr` (`Skill_AttackSpellChaos`) exists. Same in SV 0.98i, 0.9 and 0.4.1. **Player sees:** demons summoned at skill level 7 or higher never use their link attack. **Verdict:** the verifier's own finding, P3. **If Will wants it:** R-26 (4) encourages re-enabling disabled original content (as Wave 2 did for the Liche King "xxx" summons), but in Occult it is his call. **Sources:** LINEAGE-V3.
- **2026-12-17 (build109, integrated, not shipped):** Will turned it on (R-268 B, 2026-12-16): tiers 07..20 now name the real `drx_demon_link_attack.dbr`, cost 80000 -> 21 (the orchestrator's NAMED DEFAULT), tier 20 any range (Will 2026-12-17). **Correction:** the "no regeneration" (0 regen) statement made about the Darklings in `BL-R266-GOLDEN-1`, the build107 QUESTIONS FOR WILL item 11 and the 2026-12-16 dialog was wrong: it read only the pet record's own regeneration field. Every Darkling switches on its own Overflow aura on summon (+1.0 to +4.0 mana per second, +31 to +145 percent regeneration; about 3.7 to 9.8 mana per second), and the attack exists only from tier 7 (pools 63 to 102 mana, not 45 to 102). Not seen in game. [2026-12-17 BUILD109-SHIP: shipped in build109 (ManifestID `9007984332029221965`); not seen in game.]

#### BL-AUDIT105-37 (C, P3) Occult and Hunting - mastery points 41 to 72 add no attributes, life or mana
- `drxstealthmastery.dbr`, `drxhuntingmastery.dbr`: `skillMaxLevel` 72, attribute / life / mana ladders 40 values (Occult identical to SV; Hunting's `characterMana` edited by the mod, kept at 40). **Player sees:** as `BL-AUDIT105-28`. **Verdict:** CONFIRMED, P3. **Sources:** BEHAVIOUR-21.
- **2026-12-17 (build109, integrated, not shipped):** Will answered "Extend at same rate" (R-268 C): the Occult and Hunting ladders now run to 72 by rule P; Hunting `characterMana` 160 at 40 and 288 at 72 by his pick of 2026-12-17, "Extend to 288 (Recommended)". Golden overrides moved in the same build. Not seen in game. [2026-12-17 BUILD109-SHIP: shipped in build109 (ManifestID `9007984332029221965`); not seen in game.]

#### BL-AUDIT105-38 (C, P3) Hunting - Rapid Construction and Art of the Hunt show no recharge number
- `records\skills\hunting\drxmonsterlure_rapidconstruction.dbr` `skillCooldownTime` -3.6 .. -19.8 (cuts Lay Trap's recharge) and `drxartofthehuntbuff.dbr` cooldown 4, neither with a stand-in. **Player sees:** Rapid Construction's tooltip cannot say how much recharge it removes. **Verdict:** the verifier's own finding, P3 (the text auditor had listed Hunting as clean). **If Will wants it:** `BL-AUDIT105-26` option 2 or 3 covers it without touching a Hunting record. **Sources:** TEXT-V3.

#### BL-AUDIT105-39 (C, P3) Occult - Dark Invigoration says "All Weapons"
- `records\skills\stealth\drxopenwound.dbr` (`Skill_Modifier`) allows Axe, Mace, Sword, Spear, Bow; no Staff, no thrown; `tagDRXopenwoundDESC` (mod line 2105) ends "^y(All Weapons)". SV the same flags. **Player sees:** a staff or thrown-weapon Occultist who invests gets nothing while the tooltip says all weapons. **Verdict:** the verifier's own finding, P3. **If Will wants it:** text "(Melee Weapons or Bow)", or add Staff / RangedOneHand. **Sources:** TEXT-V5.

#### BL-AUDIT105-40 (C, P3) Occult and Hunting - three skills share another skill's icon
- Live pane 5: Breach and Darklings both `DRXtextures\skill icons\stealth\demonboomup.tex`; Shadow Grasp and Dark Aperture both `...stealth\breachup.tex`. Live pane 6: Gouge and Tempest both `InGameUI\Icons\Skills\Hunting\GougeUp01.tex` (Tempest's Gouge icon is SV 0.98i's own; SVAERA used `tempestup.tex`). **Player sees:** Darklings looks like Breach, Dark Aperture like Shadow Grasp, Tempest like Gouge. **Verdict:** CONFIRMED, P3. **If Will wants it:** 3 records x 2 icon fields. **Sources:** LINEAGE-8.

#### BL-AUDIT105-41 (C, P3) Occult and Hunting - four vanilla AE skills are not in these trees
- Vanilla `StealthSkillTree` has Poison Mayhem (`rogue_poisongasbomb_spread`) and Blade Barrier (`rogue_bladebarrier`); vanilla `HuntingSkillTree` has Finesse (`hunter_callofthehunt_crits`) and Spear Dance (`hunter_speardance`); none is in our Occult or Hunting tree. SVAERA's Occult has its own `drx_bladebarrier`. **Player sees:** these skills are not in the mod. **Verdict:** CONFIRMED as a fact, P3, awareness only. **Sources:** LINEAGE-12.

#### BL-R262-DEBT-3 (C, existing debt, P3) Hunting - Flayer has no down icon
- `records\skills\hunting\drxtempest_expose.dbr` (live Mastery 6 `Skill24`) `skillDownBitmapName` is empty (also empty in SV 0.98i; SVAERA has a pair); its up icon and name resolve. It is the only unresolved icon of 588 mod icon fields (vanilla 0 of 506). **Player sees:** Flayer likely shows no picture in one button state (which state is unproven). **Verdict:** CONFIRMED, P3. **Sources:** STRUCTURE-15, LINEAGE-9 (icon half). No new id.

### 4F. NEEDS ONE IN-GAME LOOK BEFORE ANYTHING ELSE (7)

#### BL-AUDIT105-42 (F, P2) Spirit and Dream - five skills are the same records in two trees
- **[2026-12-17 build110 integration: CLOSED IN CODE.** Will decided on 2026-12-17 (R-269 message 9) to take the five out of Spirit; build110 (branch `feat/b110-will-1217`, built, not shipped) removes Spirit slots 26..30, the Spirit buttons skill25..29 and their pane entries, so STRUCTURE-4, BEHAVIOUR-8 and LINEAGE-4 no longer apply. [2026-12-18 BUILD110-SHIP: shipped in build110 (ManifestID `4195962711180284935`), on DEV and on Steam; the look in game is owed by Will (`BL-R269-DREAM-1`, `BL-R270-DREAM-SAVE-1`); not seen in game.] The text below was true when written.]
- **What is wrong:** `records\xpack\skills\dream\drxsandsofsleep.dbr`, `drxsandsofsleep_troubleddreams.dbr`, `drxdistortionwave.dbr`, `drxdistortionwave_chaoticresonance.dbr`, `drxdistortionwave_psionicimmolation.dbr` sit in `records\skills\spirit\drxspiritskilltree.dbr` slots 26-30 AND `drxdreamskilltree.dbr` slots 22, 23, 7, 8, 9; both live panes draw them (Spirit `Skill25..29`; Dream `skill14/23/01/02/03`). Records shared across trees: vanilla 0, SV 0.98i 0, SV 0.4.1 0, SVAERA 0, mod 5 (Patch 11.C legacy restore, `docs/MASTERY_DEVIATIONS_LEDGER.md` slot 8 (a)); present since the 2026-07-07 dist copy. In both trees the modifiers bind correctly and each skill is drawn on its tier's row.
- **Player sees:** a Spirit + Dream character sees five skills twice; whether points are shared, counted twice, gated on the right mastery, refunded twice on respec, or survive save and reload is unknown. One-mastery characters are unaffected.
- **Verdict / severity:** structure CONFIRMED by three dimensions; the harm UNPROVEN; P2 (a bad outcome touches saved points, and the check is cheap).
- **The look:** a Spirit + Dream test character puts 1 point in Sands of Sleep from the Spirit pane, checks the Dream pane and the unspent point count, saves, reloads, checks again, then respecs at a mystic. Change nothing unless it misbehaves; then Will decides. Cloning the five records to Spirit paths would strand points existing Spirit characters saved under the Dream paths (saves key skills by record path); R-26 forbids removing them.
- **Sources:** STRUCTURE-4, BEHAVIOUR-8, LINEAGE-4. **Related:** `AUDIT105-D3`, `BL-AUDIT105-24`.

#### BL-AUDIT105-43 (F, P3) Runemaster, Neidan and 8 grafts - may the empty DLC Sounds stand-ins silence skills?
- **What is wrong (possibly):** `scripts/bootstrap_working_mod.ps1` step 2d writes 2,048-byte empty stand-ins `Resources\XPack2\Sounds.arc`, `XPack3\Sounds.arc`, `XPack4\Sounds.arc` (and the language variants) to block DLC sounds. 33 sound files that 28 mastery skills play exist only in the game's `XPackN\Sounds.arc` (e.g. `records\xpack2\sounds\soundpak\player skills\liferune_castpak.dbr` -> `XPack2\sounds\runes\liferune_cast.mp3`; `Neidan_Aura_on.dbr` -> `XPack4\sounds\playerskills\sfx_neidan_aura_on.mp3`; `mastery_firenova.dbr` -> `XPack3/Sounds/PlayerSkills/Mastery_FireNova.mp3`). If a mod archive hides the whole base archive of the same name, those skills are silent. The verifier: the bytes argue against it (the mod's 289-entry `Creatures.arc` does not hide the base 3,520-entry archive; base monsters render), and no repo tool models mod XPackN folders. The 33 / 28 counts were not re-counted.
- **Player sees:** most likely nothing; at worst most Runemaster and Neidan skills, plus Perfect Block, Unyielding Phalanx, Fire Nova, Lightning Dash, Frost Nova, Earthbind, Sylvan Protection and Dream Image, cast and hit in silence.
- **Verdict / severity:** UNPROVEN, P3 (auditor P2; the verifier wins).
- **The look:** listen once to Life Rune (Runemaster) or Aura of Tranquility (Neidan). Only if silent: add `sounds.arc` and `sounds_de/fr/ru.arc` to `$dlcKeepList` in `scripts/bootstrap_working_mod.ps1` so no Sounds stand-ins are written, then redeploy (this would also let DLC ambient sounds through, which the stand-ins were meant to stop).
- **Sources:** BEHAVIOUR-5. **Related:** `docs/PORTAL_PAGE_DLC_CAP.md` (leans whole-archive).

#### BL-AUDIT105-44 (F, P3) Warfare - can the Ancestral Horn spirits' armband crash the game?
- **What is wrong (possibly):** `records\skills\warfare\pets\spectralsoldier_01..20.dbr` (Pet.tpl) `lootForearmItem1` was repointed by `apply_mastery_wave2_boosts` (build32, `e57ca7e`; `db.set_field(..., DATA_TYPE_STRING)` around line 2916 of `tools/build_svc_database.py`) from the non-resolving `Records\Item\EquipmentArmband\Armbands\Default\M_WraithArmband.dbr` (base, SV 0.98i, SVAERA) to `records\item\equipmentarmband\default\m_wraitharmband.dbr` (resolves); `chanceToEquipForearmItem1` 100. The only loot or equipment change on the 475 tree pet records. CLAUDE.md's Pet.tpl hazard says changing equipment or loot values on pets has crashed the game. The verifier: that hazard is about copying Monster.tpl fields onto Pet.tpl; the mod's sanctioned `_set_pet_equipment` (`apply_svc_patches.py` line 619) writes the same kind of field on many shipped soul pets; the deviations ledger records it as outside the crash class. (Registrar note: the call passes an explicit dtype on an existing field, against the dtype law; STRING on a STRING field, so no value was corrupted.)
- **Player sees:** most likely the spirits now wear a wraith armband; a crash on summon is possible but not supported by the evidence.
- **Verdict / severity:** UNPROVEN, P3 (auditor P2).
- **The look:** summon Ancestral Horn once at a high level. If it crashes, restore the original value on the 20 records.
- **Sources:** BEHAVIOUR-9. **Related:** none.

#### BL-AUDIT105-45 (F, P3) Spirit and Dream - is there a gap in the line under Bone Fiend and Phantasm?
- **What is wrong (possibly):** `records\skills\spirit\drxskellysummons.dbr` `skillConnectionOn` [bottom, middle, top] from (528,403) ends at Relentless Evil (row 3) while Bone Fiend (`drxbonepetsummons`, row 4) requires Skeletal Soldier; `records\xpack\skills\dream\drxnightmare.dbr` [Bottom, Middle, Top] from (328,217) ends at Dream Surge (row 6) while Phantasm (`drxphantasm`, row 7) requires Nightmare. But the pet skill under each modifier just below (`drxskelly_petskill_deathtouch`; `pet\drxnightmare_dreamsurge`) carries an SV-authored 2-tile right-gutter line [bottomon01_right, topon01_right] ending exactly on that dependent.
- **Player sees:** either a gap in the line under Bone Fiend and Phantasm, or a right-side line already linking them.
- **Verdict / severity:** UNPROVEN, P3.
- **The look:** open the Spirit and Dream panes and look at those two nodes. Only if a gap shows: lengthen both bars to [Bottom, Middle, Connect, Top] (On and Off). If the pet-skill lines do render, lengthening would draw a second, parallel line.
- **Sources:** STRUCTURE-10. **Related:** none.

#### BL-AUDIT105-46 (F, P3) Seven masteries - 18 stray dimmed line stubs
- **What is wrong (possibly):** 18 drawn records have `skillConnectionOn` empty and one `skillConnectionOff` tile (`SkillBarBottomOff01`; 3 the `_right` variant), e.g. `records\skills\defensive\drxrally.dbr`, `records\skills\storm\drxfreezingblast.dbr`, `records\skills\spirit\drxlifedrain.dbr`, `records\xpack\skills\dream\drxnightmare_petmodifier_dreamsurge.dbr` (full list in the structure auditor's `audit_mod.json`, session scratchpad, not durable). Vanilla 0 of 440; SV 0.98i has both arrays empty. Root cause (verifier): `build_svc_database.py` Phase 2 "Inject display fields into stubs" copies `DISPLAY_FIELDS`, which includes `skillConnectionOff`, and `_get_field` returns only `values[0]`. 16 of the 18 are buff skills whose line the game draws from the buff record (each carries a full matching line), so the stray tile is most likely never read; the 2 pet modifiers (Relentless Evil, Dream Surge) are unknown. **4 of the 18 are golden Hunting records** (`drxartofthehunt`, `drxcallofthehunt`, `drxensnare`, `drxstudyprey`); the auditor had marked this finding not golden.
- **Player sees:** most likely nothing; a small dim stub is possible above Relentless Evil and Dream Surge before any points are spent.
- **Verdict / severity:** UNPROVEN, P3.
- **The look:** with no points spent, look above Relentless Evil (Spirit) and Dream Surge (Dream). Only if a stub shows: remove `skillConnectionOff` from `DISPLAY_FIELDS` (one line; editing the 18 records alone would be rewritten by the next build). That changes the 4 golden Hunting records, so it needs Will's OK and the golden gate will see it.
- **Sources:** STRUCTURE-11. **Related:** none.

#### BL-AUDIT105-47 (F, P3) All - the player records lack AE's 13th skill tree (dungeon reward passives)
- **What is wrong (possibly):** `records\xpack\creatures\pc\malepc01.dbr` and `femalepc01.dbr` list `skillTree1..12`; base lists `skillTree13` = `records\skills\HCDungeon\HCDungeon_Reward_SkillTree.dbr` (dungeon reward passives such as "10% damage vs. Humanity and Giants"). SVAERA dropped it too. Registrar spot check: both mod PCs carry `skillTree1..12` only, and no mod-layer record or field references "hcdungeon" (the tree is served from base, unreferenced). The world's QUESTS registry still carries `x4_other_002_hcdungeon_control.qst` (CLAUDE.md, build22); whether that dungeon is reachable under the mod's DLC travel caps (R-210, R-211) is not proven here.
- **Player sees:** if an AE dungeon reward that grants these passives can be reached, the character has no tree to receive it; what that does is unknown.
- **Verdict / severity:** the verifier's own finding (outside the text dimension), P3.
- **The check:** first statically (does any reachable quest or item grant an HCDungeon reward passive?), then in game only if reachable. If so, add `skillTree13` back on both PC records.
- **Sources:** TEXT-V6 (and the lineage auditor's unproven note). **Related:** none.

#### BL-AUDIT105-48 (F, P3 registrar estimate) Warfare - do Heart of War's "&I" / "&S" codes show as text?
- **What is wrong (possibly):** Heart of War (`records\skills\warfare\drxonslaught_craven.dbr`, mod tag `tagHeartofWarDESC`) reads "As the battle rages on, you don't just &Ifeel &Smore alive; you &Iare &Smore alive." Vanilla game text never uses "&" style codes; SVAERA ships the same text; SV dye names use them too.
- **Player sees:** either emphasis or the literal characters "&I" and "&S" in the tooltip.
- **Verdict / severity:** not a finding of either auditor or verifier (listed as not checked / still open); the registrar rates it P3.
- **The look:** hover Heart of War. Only if the codes show literally: one `TEXT_FIX_TAGS` line without them.
- **Sources:** the text audit's not_checked list and the text verifier's gaps (no finding id). **Related:** none.

### 4D. ACCEPT - the unmodded game ships the same shape (10)

| Id | Mastery | Skill / item | What it is | What the player sees | Why accepted | Sources |
|---|---|---|---|---|---|---|
| AUDIT105-D1 | Defense | Concussive Blow line | `drxconcussiveblow` 7 plain tiles rows 1-7 to Heave (`drxheave` requires it); Hack (row 2) and Cleave (row 5) sit on it; Hack's own right-gutter line links Hack to Cleave | column 1 can read as one long chain | vanilla Neidan draws a plain line behind an unrelated skill twice; no free re-layout (a Will layout call if ever wanted) | STRUCTURE-7 |
| AUDIT105-D2 | Storm | Flash Freeze line | `drxspellbreaker` [Bottom, Middle, Middle, Top] from (428,279) to Ice Burst; the grafted Frost Nova (slot 27, tier 5, no prerequisite) at row 5 on a plain tile; the other free row-5 cells also sit on lines | Frost Nova can look like part of the Flash Freeze chain | vanilla Neidan shape; no clean free cell | STRUCTURE-8 |
| AUDIT105-D3 | Spirit | lines in columns 1 and 3 | Sands of Sleep's line (rows 1-3) behind Ternion (row 2); Ternion's line (rows 2-4) behind Troubled Dreams (row 3); Distortion Wave's line behind Insidious Miasma (row 2); the Sands of Sleep and Distortion Wave lines live on the shared Dream records and are right in the Dream pane | the lines do not say which upgrade belongs to which Spirit skill | vanilla Neidan shape; editing the shared bars would break the Dream pane; tied to `BL-AUDIT105-42`, `-23`, `-24` | STRUCTURE-9 [2026-12-17 build110: the Spirit copies and their lines are gone, Sands of Sleep and Distortion Wave lines stay in the Dream pane] |
| AUDIT105-D4 | Defense | Battle Awareness line | the line on the buff record `drxbattleawarenessbuff` [Bottom, Middle, Connect, Middle, Top] rows 2-6 to Iron Will; the grafted Unyielding Phalanx (`drx_summonphalanx`, slot 27, no prerequisite) at (428,155) row 5 on a plain tile; the other free row-5 cells sit on Adrenaline's and Shield Charge's lines | Unyielding Phalanx can look like a Battle Awareness upgrade | vanilla Neidan shape; no clean free cell | STRUCTURE-V1 |
| AUDIT105-D5 | Defense | Quick Recovery prerequisite | `drxquickrecovery` `skillDependancy` = base `records\skills\defensive\adrenaline.dbr` (not in the mod tree); its tree parent is `drxadrenaline` (slot 3) | probably nothing | vanilla has 16 out-of-tree prerequisites on learnable skills (Disable, Pulverize, Marksmanship, Ternion and others), so the engine evidently does not block on them; optional one-field repoint to `drxadrenaline.dbr` | STRUCTURE-12 (gate info line; `docs/MASTERY_AUDIT_2026-07-09.md` NOTE) |
| AUDIT105-D6 | Runemaster | Rune Golem procs' animation tokens | all 20 golem tiers point `skillName16` at `_drx_runegolem_petskill_multitarget_20_proc.dbr` (token `Cleave`, bound only on tier 20); `explodingstrikes` (token `Hew`, tiers 6-20) bound on none | some golem procs may play no special animation | vanilla tree pets ship 72 unbound pet-skill tokens (Outsider Dire Strike, Terracotta Mortal Strike, Storm Wisp Static Nova, Menhir altar); verifier lowered P2 -> P3. Still tracked as `BL-R263-DEBT-2` in the R-264 golem lane (not re-registered) | BEHAVIOUR-10 |
| AUDIT105-D7 | Warfare, Defense, Runemaster | cast tokens on some weapon rows | both PC tables: the dual-thrown row lacks `CallOfTheHunt` (War Horn `drxwarhorn`, Unyielding Phalanx `drx_summonphalanx`, no weapon flags); the one-hand, two-hand and spear rows lack `Taunt` (`records\skills\default\mp_taunt.dbr`, drawn on no pane); SV 0.98i's tables, not dropped by the mod | with two thrown weapons War Horn and Phalanx may play a plain cast | vanilla ships 14 partial-row gaps on tree skills (Flame Surge, Dragon's Breath bound on the staff row only), so the engine evidently falls back; optional add-only fix (byte-copy the base pairs) | BEHAVIOUR-11 |
| AUDIT105-D8 | Nature | Thorn Sprites' lightning aura sounds | `records\skills\monster skills\auras\damage_lightningbonusbuff.dbr` `skillActivatedSound` / `skillDeactivatedSound` -> `StormStrikeCastPak.dbr` / `StormStrikeUnCastPak.dbr` (missing) | the aura toggles silently | identical in the base AE record | BEHAVIOUR-16 (aura part) |
| AUDIT105-D9 | Defense | Quick Recovery absorption ladder | `defensiveAbsorptionModifier` 8 values; `skillMaxLevel` 6, `skillUltimateLevel` 10 | the last 2 gear-only levels add no absorption | arrays that end between max and ultimate level are a vanilla shape (behaviour calibration) | lineage coverage note (07-09 audit item) |
| AUDIT105-D10 | Runemaster | internal Taunt particle | `records\skills\default\mp_taunt.dbr` (in the Runemaster tree, no button) names a particle path that does not resolve | nothing (not drawn, not castable from the tree) | the same in vanilla | lineage coverage note |

### 4E. REFUTED OR NOT A DEFECT (4)

| Id | Mastery | Subject | Finding | Why it is not a defect | Sources |
|---|---|---|---|---|---|
| AUDIT105-E1 | Hunting | Flayer (`drxtempest_expose.dbr`) modifies Eviscerate, not Tempest | slot 19 right after Eviscerate (18), as in SV 0.98i (SV 0.4.1 and SVAERA put it after Tempest) | REFUTED: its numbers fit Eviscerate (pierce 38..126, bleed 59..158, +5..60 degree angle, +1..3 targets on a 200-degree, 3-target spear cleave), not Tempest (a 300-degree spin with no pierce or bleed); the record name comes from SV's Eviscerate using the token "Tempest"; its text never names Tempest. The golden design as Will tuned it. Only `docs/HUNTING_IMPROVEMENT_SUGGESTIONS.md` (around line 190, "makes Tempest hit") is wrong: correct it when that doc is next touched | BEHAVIOUR-13, LINEAGE-9 (binding half) |
| AUDIT105-E2 | Spirit | Skeletal Soldier and Liche King spear spell-cast clip | `drx_skelly_01..20` and the Liche King table `spearSpellAttackAnim` = `Build\Resources\Creatures\...\SkeletonGrayBlackNEW_OneHand_AttBeta.anm` (the prefix never resolves) | REFUTED: 287 base AE records carry the same prefixed path, so a spear skeleton behaves as vanilla skeletons do | BEHAVIOUR-19 |
| AUDIT105-E3 | Runemaster, Storm, Nature, Spirit, Dream | upstream skills not in our trees | SVAERA Rune of Elements (never in the 07-10 graft list); vanilla Storm Arc Discharge (`storm_stormwisp_petmodifier_arcingchaos`, not in SVAERA either); SV 0.98i Elemental Flurry and second Dissemination (Nature slots 23-24 replaced in place by SV 0.4.1 Thorn Sprites and Fabrical Tear); vanilla Spirit Life Drain, Cascade, Soul Drain, Soul Vortex (R-28 KEEP_OURS); Dream Psionic Beam (`BL-R262-DEBT-1`) | not a defect, awareness for Will: none exists for players and no saved character lost points (16 archived builds: 0 skills left a tree, 0 slot changes). Any addition = a new graft under R-26 / R-28 with its own fully wired lane | LINEAGE-11 |
| AUDIT105-E4 | Dream | 66 dead Dream developer records still ship | hygiene | not player-visible | lineage coverage note (07-09 audit item) |

### 4G. Existing debts re-confirmed on build105 (no new id)

`BL-R262-DEBT-1` (Psionic Beam dropped), `-3` (Flayer down icon, now the C row above), `-4` (Dream in-game check owed), `-5` (`audit_mastery_ui` scans folders), `-6` (Dream Image at (128,31)), `-8` (live-pane gate blind spots; data clean today); `BL-R263-DEBT-1` (the golem is still `Skill_DefensiveGround` with no `petLimit`; R-264 lane pending), `-2` (golem tokens, `AUDIT105-D6`), `-3` (golem retaliation `skillLevel3` absent), `-5` (Sylvan Protection row: understates the problem, now part of `BL-AUDIT105-22`); `BL-b100-DEBT-1` (Rupture weapon note). Fixed since the 07-09 audit and confirmed fixed: B1 to B5 (Meteor, Thunderball and Bone Spire animations; the Shield Smash ladders; Nightmare `skillName1` mastermind), the Phantom Strike self-slow, the Volcanic Orb and Flame Surge dangling particles.

---

## 5. What was not checked

- **Nothing was launched in game** by any lane or by the registrar. Every visual, sound and behaviour above is inferred from decoded records, texture pixels and archive listings.
- Non-English text. Stat lines against descriptions, except counts, targets, durations, weapon notes, active / passive wording and recharge numbers. Balance and damage values beyond ladder shape.
- The quest-reward tree (`skillTree9`), soul-granted skills, multiplayer, the class-selection screen, gamepad panes, the IT-era panes AE does not draw, the old developer pane `records\xpack\ui\skills\mastery 9\11-15-06\panectrl.dbr`.
- Particle (.pfx) internals; textures and shaders inside effect and projectile meshes; the graft pet meshes (Unyielding Phalanx `hadguard01.msh`, Dream Image `phantasm01.msh`) for shader closure (the 32 mastery pet meshes were opened by the behaviour lane).
- Sound file contents (existence only). Pet animations against mesh skeletons. Level arrays on projectile and spawned-monster records. SVAERA's down icons. Near-stacking at real art size.
- Item and soul text beyond what TEXT-V4 found; whether the AE legendaries named there drop in this mod.
- Whether the game prints a "requires" line for dependencies; which mastery pair maps to which class-title tag (code in Game.dll; taken from the mod's notes and vanilla names).
- No lane ran `tools/contracts/run_contracts.py`, a build, or a gate's `--negtest` / `--control` mode; `gate_mastery_live_panes` (PASS, 0 failing, 2 excepted, 1 info), `validate_player_skill_anims` (PASS, 47) and `gate_unlock_alignment` (PASS, 238) were run read-only.
- `BL-R262-DEBT-9` and `BL-R263-DEBT-4/7/8/10` beyond their text. History: 16 archived builds (the 2026-07-07 dist copy through build105), not every build.
- **The registrar re-derived no finding.** It spot-checked 10 claims (section 7) and merged, classified and registered the rest from the verified audit.

## 6. What stays unproven, and where auditor and verifier disagreed

**Unproven (needs the game):**
- The tree-order binding law (a modifier binds to the nearest lower non-modifier slot; b70, `tools/patches/mastery_sv_alignment.py`) is static. What the wrong-parent modifiers do in game (`BL-AUDIT105-20`, `-21`, `-22`; the parent of `-23`) is unproven.
- Whether the engine requires a point in the parent before a modifier takes points, and whether it enforces `skillDependancy` (`-20`, `-22`, `-25`; `BL-R263-DEBT-1` owes the same check for the golem).
- The Spirit + Dream shared records (`-42`); the empty DLC Sounds stand-ins (`-43`); the Ancestral Horn armband (`-44`); pet-skill lines (`-45`); lone Off tiles (`-46`); which record wins when the drawn and the buff record both carry a line (`-31`); `skillTree13` reachability (`-47`); the "&" style codes (`-48`).
- What Dream Image does without run clips (`-5`), how Lineal Chains draws without its shader (`-18`), what the Nightmare does with a missing special (`-17`).
- Whether a cast token missing from one weapon row aborts the cast (`AUDIT105-D7`, `-32`, `-33`); vanilla evidence says it falls back. Whether the engine reads animation slots beyond the template's declared counts (15 melee, 10 others; the mod's tables go to 19, SVAERA's to 23): precedented, not raised.
- The on-screen look of every tooltip (format strings proven, screen not): `-26`, `-9`, `-29`, `-38`; inline "//" comments stripped from class titles (vanilla convention). Which icon the game draws when a pet modifier and its pet skill carry different icons (`-22`). Whether flat run and cast speed work on AE (`-9`). [**2026-12-17: no longer unproven; Will's report proves the flat field applies as a flat amount (R-269, `BL-R269-EARTH-1`).**] Text priority (mod over base; last definition wins inside base) is inferred from vanilla's own duplicate tags. Which record's cooldown the tooltip prints for auras and pet modifiers (`-26`). The `_right` bar geometry (an 80 px tile, the line at x 75-79, stubs pointing left) was decoded from pixels, not seen.

**Disagreements (the verifier wins in every case):**
1. BEHAVIOUR-5 (DLC sound stand-ins): auditor P2 defect; verifier UNPROVEN P3 -> F (`-43`).
2. BEHAVIOUR-9 (Ancestral Horn armband crash): auditor P2; verifier UNPROVEN P3, crash claim weak -> F (`-44`).
3. BEHAVIOUR-10 (golem tokens): auditor P2; verifier P3, vanilla shape; correction: every tier points at the same `_20_proc` record -> D6, stays `BL-R263-DEBT-2`.
4. BEHAVIOUR-13 (Flayer binding): verifier REFUTED -> E1.
5. BEHAVIOUR-19 (skeleton prefix): verifier REFUTED, vanilla convention in 287 records -> E2.
6. STRUCTURE-10 (Bone Fiend / Phantasm bars): verifier UNPROVEN (SV pet-skill lines may already link them) -> F (`-45`).
7. STRUCTURE-11 (stray tiles): verifier UNPROVEN (probably never drawn); the auditor's golden=false was wrong (4 Hunting records) -> F (`-46`) with a golden caveat.
8. STRUCTURE-16 (Shadow Lore line): verifier UNPROVEN, leaning refuted -> C (`-31`).
9. STRUCTURE-7, 8, 9, 12 and 14: real, but vanilla has the shape -> D (14 stays C because Hunting is golden).
10. The structure auditor read lines only from the drawn record; vanilla keeps all 14 buff-skill lines on the buff record. The verifier's model is used here: it removes the auditor's 29 false vanilla "conventions" and adds STRUCTURE-V1 to V3. Vanilla counts corrected to 249 slots / 242 buttons (auditor: 247 / 240).
11. TEXT-8 (FAILBOAT): P2 -> P3.
12. TEXT-6: Squall's wrong number is SV-inherited, not a mod retune; Rally was missing (TEXT-V1). TEXT-7: list incomplete (TEXT-V2, golden TEXT-V3, golden Blade Fury).
13. LINEAGE-6: the Rupture "(Staff or Bow)" half is SV-era text and flags (not mod lineage); the Flame Surge / Flame Arch half is the mod's b38 rename.
14. LINEAGE-7: the Sylvan Protection icon pair is UNPROVEN (the other four pairs CONFIRMED).
15. LINEAGE-10 (Resilience): P2 -> P3. **Registrar addition:** the field is SV's recharge stand-in, so the item moved into the recharge family (`-26`).
16. LINEAGE-11: the vanilla Storm skill is named "Arc Discharge" in game, not "Arcing Chaos".
17. LINEAGE-13 (gates): P3 -> P2.
18. BEHAVIOUR-11: the mod did not drop the tokens (its tables are SV 0.98i's plus additions); `mp_taunt` is not drawn.
19. BEHAVIOUR-15: wider than reported (31 base monsters). BEHAVIOUR-16: the Thorn Sprite files exist one folder down; the aura-sound part is vanilla (D8).
20. "Clean" claims refuted by the verifiers: Neidan fully clean (LINEAGE-V1 -> `-25`), Dream no new lineage defect (LINEAGE-V2 -> `-17`), Hunting text clean (TEXT-V3 -> `-38`).
21. Severity across dimensions for the same issue: the registrar took the highest verified rating (Hamstring and Lasting Legacy P1 although TEXT rated them P2; Ravages / Necrosis P2; Spreading Influence P2).

## 7. Method and provenance

- Input `local/audit106/mastery_audit.json` md5 `19a4157e4ffe48bd46c341927fd37c74` (gitignored); its four auditor and four verifier scratch folders lived in the session scratchpad (`...\scratchpad\audit106\`, not durable).
- Merge rule: one issue per skill and defect; the same defect seen by several dimensions is one issue listing every source id; a finding with parts in different buckets is listed on each issue it feeds (TEXT-V4, LINEAGE-6, LINEAGE-7, LINEAGE-9, BEHAVIOUR-16, STRUCTURE-1). All 82 source ids are mapped.
- Bucket precedence: REFUTED -> E; Occult or Hunting -> C; harm unproven and settled by a look -> F; vanilla ships the shape -> D; slot move, design call or family choice -> B; else A.
- **Registrar spot checks on the build105 arz `8317da99` (repo `tools/arz_patcher.py`, read-only):** (1) Warfare tree slots 11..29; (2) Nature tree slots 17..27 and `sylvannymph_20`'s skill list (no rootwave); (3) Defense Mastery elemental resistance at mastery 37..52; (4) `splash.dbr` dependency (mod Shen Pao, base none); (5) `drxrupture` connector arrays; (6) `nightmare_05/06` special attack 3; (7) Maul pet skill ladder (14 values) and its max / ultimate (16 / 16); (8) both PC records' skill trees (no `skillTree13`) and no mod-layer `hcdungeon` reference; (9) `defensiveTaunt` / flat run and cast speed carriers (no player-skill stand-in; Earth Mastery only); (10) Resilience, Finesse, Accelerated Growth, Fabrical Tear and Fissure `skillCooldownTime` / `defensiveConvert` (the stand-in shape behind `-26`). All ten matched the verified claims.
